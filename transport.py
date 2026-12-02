"""Shared strict HTTP transport, provider endpoint definitions and payload validation."""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler

_LOG = logging.getLogger("trng_iching."+__name__)

# ---------------------------------------------------------------------------
# Provider endpoints and transport limits
# ---------------------------------------------------------------------------

TRNG_API_URL = "https://api.trng.info/random/bytes?length=3"
QRNG_ENDPOINTS = {
    "trng.info": TRNG_API_URL,
    "lfdr.de": "https://lfdr.de/qrng_api/qrng?length=3&format=HEX",
}
_HEX_3_BYTES = re.compile(r"[0-9a-fA-F]{6}\Z")
QRNG_MAX_BYTES = 4096
MAX_BYTES = 16 * 1024 * 1024

TIMEOUT = 15

UA = 'trng-iching/0.4'

SOURCES = ('metal', 'fire', 'water', 'wood-demo')

SOLAR = 'https://services.swpc.noaa.gov/json/rtsw/'

WATER = 'https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?'

WOOD = 'https://eodhd.com/api/eod/VTI.US?'

# ---------------------------------------------------------------------------
# Transport adapters and strict HTTP/JSON validation
# ---------------------------------------------------------------------------


class TransportError(RuntimeError):
    """Provider failure with safe machine-readable diagnostics."""

    def __init__(self, message, *, code='invalid_response', http_status=None):
        super().__init__(message)
        self.code = code
        self.http_status = http_status


def transport_failure(status=None, kind=None):
    if status and status != 200:
        return TransportError('provider HTTP error', code='http_error', http_status=status)
    if kind == 'Timeout':
        return TransportError('provider request timed out', code='request_timeout')
    return TransportError('provider connection failed', code='connection_failed')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def utcnow():
    return datetime.now(timezone.utc)


def transport_label():
    """Provenance label of this platform's transport, recorded with every acquisition."""
    return 'windows_powershell_system_proxy' if sys.platform == 'win32' else 'python_urllib'


def default_fetch():
    """This platform's one-shot fetch: PowerShell (system proxy) on Windows, urllib elsewhere."""
    return windows_fetch if sys.platform == 'win32' else urllib_fetch


def iso(t):
    return t.astimezone(timezone.utc).isoformat()


def endpoint(source, anchor):
    """Build the frozen source URL for the common UTC anchor."""
    if anchor.utcoffset() is None:
        raise ValueError('anchor must include timezone')
    anchor = anchor.astimezone(timezone.utc)
    if source == 'metal':
        return SOLAR + 'rtsw_mag_1m.json'
    if source == 'fire':
        return SOLAR + 'rtsw_wind_1m.json'
    if source == 'water':
        end = anchor.replace(second=0,microsecond=0)
        start = end - timedelta(hours=2)
        return WATER + urlencode(dict(
            begin_date=start.strftime('%Y%m%d %H:%M'),
            end_date=end.strftime('%Y%m%d %H:%M'),
            station='9414290',
            product='water_level',
            datum='MLLW',
            time_zone='gmt',
            units='metric',
            application='TRNG_IChing_Research',
            format='json',
        ))
    if source == 'wood-demo':
        return WOOD + urlencode(dict(
            api_token='demo',
            **{
                'from': (anchor - timedelta(days=20)).date().isoformat(),
                'to': anchor.date().isoformat(),
            },
            period='d',
            fmt='json',
        ))
    raise ValueError('unsupported source')

WINDOWS_SCRIPT = r'''
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$proxy = [System.Net.WebRequest]::GetSystemWebProxy()
$proxy.Credentials = [System.Net.CredentialCache]::DefaultNetworkCredentials
[System.Net.WebRequest]::DefaultWebProxy = $proxy
try {
    $argsMap = @{}
    if ($env:TRNG_ICHING_FORM) {
        $argsMap = @{Method='Post'; Body=$env:TRNG_ICHING_FORM; ContentType='application/x-www-form-urlencoded'}
    }
    $r = Invoke-WebRequest @argsMap -Uri $env:TRNG_ICHING_URL -Headers @{'Accept'='application/json, text/csv, */*'; 'User-Agent'='Mozilla/5.0'} -TimeoutSec ([int]$env:TRNG_ICHING_TIMEOUT) -MaximumRedirection 0 -UseBasicParsing -ErrorAction Stop
} catch {
    $status = 0
    if ($_.Exception.Response -ne $null) {
        try { $status = [int]$_.Exception.Response.StatusCode } catch {}
    }
    $kind = [string]$_.Exception.Status
    if ($kind -notmatch '^[A-Za-z]+$') { $kind = 'Unknown' }
    [Console]::Error.WriteLine("TRNG_HTTP_STATUS=$status TRNG_TRANSPORT_KIND=$kind")
    exit 1
}
if ([int]$r.StatusCode -ne 200) { throw 'Unexpected HTTP status' }
if ($r.RawContentStream.Length -gt ([long]$env:TRNG_ICHING_MAX_BYTES)) { throw 'Response too large' }
$b = $r.RawContentStream.ToArray()
if ($b.Length -gt ([long]$env:TRNG_ICHING_MAX_BYTES)) { throw 'Response too large' }
@{status=[int]$r.StatusCode;url=$r.BaseResponse.ResponseUri.AbsoluteUri;content_type=[string]$r.Headers['Content-Type'];http_date=[string]$r.Headers['Date'];last_modified=[string]$r.Headers['Last-Modified'];body_b64=[Convert]::ToBase64String($b)} | ConvertTo-Json -Compress
'''


def windows_fetch(url, *, max_bytes=MAX_BYTES, timeout=TIMEOUT, form=None):
    """Use the Windows system proxy; preserve response bytes and metadata."""
    env = os.environ.copy()
    env['TRNG_ICHING_URL'] = url
    env['TRNG_ICHING_MAX_BYTES'] = str(max_bytes)
    env['TRNG_ICHING_TIMEOUT'] = str(timeout)
    env['TRNG_ICHING_FORM'] = urlencode(form) if form is not None else ''
    try:
        r = subprocess.run(
            ['powershell.exe','-NoLogo','-NoProfile','-NonInteractive','-Command',WINDOWS_SCRIPT],
            env=env,
            capture_output=True,
            timeout=timeout + 15,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        match = re.search(rb'TRNG_HTTP_STATUS=(\d{1,3}) TRNG_TRANSPORT_KIND=([A-Za-z]+)',
                          exc.stderr or b'')
        if match:
            status, kind = int(match[1]), match[2].decode('ascii')
            _LOG.debug("Windows HTTP failed status=%s transport_kind=%s exit=%s",
                       status, kind, exc.returncode)
            raise transport_failure(status, kind) from None
        _LOG.debug("Windows transport failed before diagnostic status exit=%s", exc.returncode)
        raise transport_failure() from None
    except subprocess.TimeoutExpired:
        raise transport_failure(kind='Timeout') from None
    except OSError:
        raise transport_failure() from None
    try:
        envelope = json.loads(r.stdout.decode('utf-8-sig'))
        body = base64.b64decode(envelope.pop('body_b64'), validate=True)
    except (ValueError, KeyError, TypeError) as exc:
        raise TransportError('invalid Windows transport envelope') from exc
    return envelope,body


def urllib_fetch(url, *, max_bytes=MAX_BYTES, timeout=TIMEOUT, form=None):
    """Acquire a bounded response without following redirects."""
    opener = build_opener(NoRedirect())
    req = Request(url, data=urlencode(form).encode('ascii') if form is not None else None,
                  headers={'Accept':'application/json, text/csv, */*','User-Agent':UA,'Accept-Encoding':'identity'})
    try:
        with opener.open(req,timeout=timeout) as r:
            return (
                dict(
                    status=r.status,
                    url=r.geturl(),
                    content_type=r.headers.get('Content-Type', ''),
                    http_date=r.headers.get('Date'),
                    last_modified=r.headers.get('Last-Modified'),
                ),
                r.read(max_bytes + 1),
            )
    except HTTPError as exc:
        raise transport_failure(exc.code) from None
    except TimeoutError:
        raise transport_failure(kind='Timeout') from None
    except URLError as exc:
        raise transport_failure(kind='Timeout' if isinstance(exc.reason, TimeoutError) else None) from None
    except OSError:
        raise transport_failure() from None


def _decode_response(url, meta, body, *, max_bytes=MAX_BYTES, parse_float=float):
    """Enforce status, URL, size, media type and strict JSON decoding."""
    if type(meta.get('status')) is not int or meta['status'] != 200:
        raise TransportError('unexpected HTTP status')
    if meta.get('url') != url:
        raise TransportError('unexpected response URL')
    if not isinstance(body,bytes) or not 0 < len(body) <= max_bytes:
        raise TransportError('empty or oversized body')
    if 'json' not in str(meta.get('content_type','')).lower():
        raise TransportError('expected JSON content type')
    def no_constant(x):
        raise ValueError('nonfinite JSON constant')
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    try:
        doc=json.loads(
            body.decode('utf-8-sig'),
            parse_float=parse_float,
            parse_constant=no_constant,
            object_pairs_hook=unique,
        )
    except (UnicodeError,ValueError) as exc:
        raise TransportError('invalid JSON') from exc
    return doc


def validate_payload(source, url, meta, body):
    """Validate the source-native response shape before domain parsing."""
    doc = _decode_response(url, meta, body)
    if source=='water':
        if (
            not isinstance(doc, dict)
            or 'error' in doc
            or not isinstance(doc.get('metadata'), dict)
            or str(doc['metadata'].get('id')) != '9414290'
            or not isinstance(doc.get('data'), list)
            or not doc['data']
        ):
            raise TransportError('invalid water response shape or station')
        rows=doc['data']
        required={'t','v','f','q'}
    else:
        if not isinstance(doc,list) or not doc:
            raise TransportError('expected nonempty JSON array')
        rows=doc
        required = (
            {'time_tag', 'source', 'active', 'bt'} if source == 'metal'
            else {'time_tag', 'source', 'active', 'proton_density', 'proton_temperature'} if source == 'fire'
            else {'date', 'adjusted_close', 'close', 'open', 'high', 'low', 'volume'}
        )
    if not all(isinstance(r,dict) and required <= r.keys() for r in rows):
        raise TransportError('unexpected row shape')
    return len(rows)

# ---------------------------------------------------------------------------
# One-shot external observation and QRNG acquisition
# ---------------------------------------------------------------------------


def acquire_observation(source, *, anchor=None, fetch=None, clock=utcnow):
    """Acquire once and bind response bytes to client timing and a digest."""
    anchor=clock() if anchor is None else anchor
    url=endpoint(source,anchor)
    transport=transport_label()
    fetch=fetch or default_fetch()
    requested=clock()
    start=time.monotonic()
    _LOG.debug("source=%s transport=%s request started", source, transport)
    meta,body=fetch(url)  # exactly one logical invocation, no fallback
    received=clock()
    latency=time.monotonic()-start
    if requested<anchor or received<requested:
        raise TransportError('client clock moved backwards')
    _LOG.debug("source=%s HTTP status=%s elapsed_seconds=%.6f response_bytes=%s",
               source, meta.get('status'), latency, len(body))
    count=validate_payload(source,url,meta,body)
    _LOG.debug("source=%s validated_rows=%s", source, count)
    record=dict(
        status='transport_shape_pass',
        source=source,
        anchor=iso(anchor),
        requested_at=iso(requested),
        received_at=iso(received),
        elapsed_seconds=round(latency,6),
        transport=transport,
        http_status=meta['status'],
        endpoint=url,
        content_type=meta.get('content_type'),
        http_date=meta.get('http_date'),
        last_modified=meta.get('last_modified'),
        entity_bytes=len(body),
        entity_sha256=hashlib.sha256(body).hexdigest(),
        row_count=count,
        source_qc_validated=False,
        publication_finality_verified=False,
        historical_as_of_verified=False,
        ready_for_cast=False,
        qrng_requests=0,
    )
    return record,body


def acquire_trng_bytes(source: str = "trng.info") -> dict:
    """Acquire one three-byte sample through the shared strict transport."""
    if source not in QRNG_ENDPOINTS:
        raise ValueError(f"Unsupported randomness source: {source}")
    endpoint = QRNG_ENDPOINTS[source]
    requested_at = utcnow()
    _LOG.debug("QRNG provider=%s request started", source)
    meta, body = default_fetch()(endpoint, max_bytes=QRNG_MAX_BYTES)
    transport = transport_label()
    received_at = utcnow()
    _LOG.debug("QRNG provider=%s transport=%s HTTP status=%s elapsed_seconds=%.6f",
               source, transport, meta.get('status'),
               (received_at - requested_at).total_seconds())
    if received_at < requested_at:
        raise TransportError("client clock moved backwards")
    document = _decode_response(endpoint, meta, body, max_bytes=QRNG_MAX_BYTES)
    if not isinstance(document, dict):
        raise ValueError("QRNG response must be a JSON object")
    field = "data" if source == "trng.info" else "qrn"
    if source == "lfdr.de" and (type(document.get("length")) is not int or document["length"] != 3):
        raise ValueError("LfD QRNG response length must be 3 bytes")
    raw_hex = document.get(field)
    if not isinstance(raw_hex, str):
        raise ValueError(f"QRNG response must contain a '{field}' hex string")
    if _HEX_3_BYTES.fullmatch(raw_hex) is None:
        raise ValueError("TRNG data must contain exactly 3 bytes (6 hex digits)")
    _LOG.debug("QRNG provider=%s three-byte response validated", source)
    return {
        "source": source,
        "source_endpoint": endpoint,
        "source_transport": transport,
        "raw_hex": raw_hex.lower(),
        "request_time_utc": requested_at.isoformat().replace("+00:00", "Z"),
        "receive_time_utc": received_at.isoformat().replace("+00:00", "Z"),
        "timestamp_semantics": "client request and reception, not TRNG hardware generation",
    }
