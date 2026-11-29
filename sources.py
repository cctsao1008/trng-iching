"""Heaven and Earth observation adapters and historical source API facade.

Provider transport, market adapters, native parsing and Myriad Phenomena acquisition
are separate modules. Legacy source imports remain available to research scripts.
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from iching import line_from_trend
from method_profiles import (HEAVEN_EARTH_CONTRACT_VERSION, EARTH_KERNEL_SHA256,
                             HEAVEN_EARTH_PROFILES, WOOD_COMPOSITE_SOURCE,
                             WOOD_COMPOSITE_PROFILE, MYRIAD_PROFILE, MYRIAD_ORDER,
                             MYRIAD_PRODUCTS)
from transport import (
    TRNG_API_URL, QRNG_ENDPOINTS, _HEX_3_BYTES, QRNG_MAX_BYTES, MAX_BYTES,
    TIMEOUT, UA, SOURCES, SOLAR, WATER, WOOD, TransportError, transport_failure,
    NoRedirect, utcnow, iso, endpoint, WINDOWS_SCRIPT, windows_fetch,
    urllib_fetch, _decode_response, validate_payload, acquire_observation,
    acquire_trng_bytes,
)
from observations.common import epoch, aware, number, grid_floor, base, utc_label
from observations.market import (
    LEGACY_WOOD_PROFILE, LEGACY_WOOD_SOURCE, LEGACY_WOOD_PRICE_FIELD,
    TWSE_INDEX, TAIFEX_TX, reject, evaluate_wood, wood_schedule, wood_requests,
    parse_twse_index, _TAIFEX_TX_COLUMNS, _check_taifex_tx_header, parse_taifex_tx,
    replay_wood_composite, observe_wood_composite,
)
from observations.native import FLAGS, parse_solar, parse_solar_product, parse_water
from observations.myriad import (
    NATIVE_RESEARCH_SOURCE_IDS, _native_bounds, native_source_url, parse_usgs_geomag,
    parse_nmdb_nest, inspect_native_rows, acquire_native_observation, myriad_window,
    myriad_block_trend, parse_intermagnet_iaga, acquire_intermagnet, observe_myriad_domain,
)

_LOG = logging.getLogger("trng_iching.sources")

HEAVEN_EARTH_HTTP={'Metal':'metal','Wood':'wood-demo','Water':'water','Fire':'fire'}


def normalize(domain, rows, anchor, sha, evidence='retrospective_observation', receipt=None):
    """Select exact native-grid endpoints, validate them, and derive one line."""
    if domain not in ('Metal','Fire','Water','Earth') or not aware(anchor):
        raise ValueError('bad domain or anchor')
    out=base(domain,anchor,evidence,sha,receipt)
    source,unit,cadence,cap,_=HEAVEN_EARTH_PROFILES[domain]
    if receipt is not None and not aware(epoch(receipt)):
        raise ValueError('naive receipt')
    def fail(reason,**kw):
        _LOG.debug("domain=%s endpoint validation failed reason=%s", domain, reason)
        return out|dict(reason=reason,**kw)
    solar = domain in ('Metal','Fire')
    indexed={}
    for row in rows:
        t=row['time']
        if not aware(t):
            return fail('naive_epoch')
        if t>anchor:
            continue
        t=t.astimezone(timezone.utc)
        indexed.setdefault(t,[]).append(row)
    if _LOG.isEnabledFor(logging.DEBUG):
        _LOG.debug("domain=%s rows_at_or_before_anchor=%s distinct_epochs=%s earliest_observation_utc=%s",
                   domain, sum(map(len, indexed.values())), len(indexed),
                   min(indexed).isoformat() if indexed else None)
    if not indexed:
        return fail('no_observation')
    if not solar and any(len(group)>1 for group in indexed.values()):
        return fail('duplicate_epoch')
    # Select timestamps before applying QC; never search backward for a better triple.
    t=grid_floor(anchor,360) if domain=='Earth' else max(indexed)
    times=[t-timedelta(minutes=m) for m in (60,30,0)]
    age=(anchor-t).total_seconds()
    out.update(endpoint_times=[x.isoformat() for x in times],age_seconds=age)
    if _LOG.isEnabledFor(logging.DEBUG):
        _LOG.debug("domain=%s latest_observation_utc=%s selected_endpoint_utc=%s observation_age_seconds=%.3f",
                   domain, max(indexed).isoformat(), t.isoformat(), age)
        _LOG.debug("domain=%s required_endpoint_times=%s endpoint_record_counts=%s missing_endpoint_times=%s",
                   domain, [x.isoformat() for x in times],
                   [len(indexed.get(x, [])) for x in times],
                   [x.isoformat() for x in times if x not in indexed])
    if solar:
        # Choose labels before inspecting values, QC or source identity.
        # Every active record remains represented; no winner selection.
        duplicates=[dict(time=x.isoformat(),count=len(group),
                         required_endpoint=x in times,
                         records=[dict(source=r['source'],value=str(r['value']),
                                       eligible=r['eligible'],native_qc=r['qc']) for r in group])
                    for x,group in sorted(indexed.items()) if len(group)>1]
        out['duplicate_diagnostics']=dict(policy='required_endpoint_unique_v0.1',
            active_rows_at_or_before_anchor=sum(map(len,indexed.values())),
            distinct_epochs=len(indexed),duplicate_groups=len(duplicates),
            required_duplicate_groups=sum(g['required_endpoint'] for g in duplicates),
            groups=duplicates)
    if age>cap or (domain=='Earth' and age>=cap):
        return fail('stale')
    if solar and any(len(indexed.get(x,[]))>1 for x in times):
        return fail('duplicate_epoch')
    if any(x not in indexed for x in times):
        return fail('missing_endpoint')
    selected=[indexed[x][0] for x in times]
    out['endpoints']=[dict(time=r['time'].isoformat(),value=str(r['value']),source=r['source'],native_qc=r['qc'],eligible=r['eligible']) for r in selected]
    if any(r['source']!=source for r in selected):
        return fail('source_mismatch')
    if any(grid_floor(r['time'],cadence)!=r['time'] for r in selected):
        return fail('off_grid')
    if any(r['eligible'] is not True for r in selected):
        return fail('ineligible_endpoint')
    values=[number(r['value']) for r in selected]
    if any(v is None for v in values):
        return fail('invalid_value')
    # A zero difference remains unresolved; do not invent a replacement line.
    result=line_from_trend(values)
    _LOG.debug("domain=%s trend conversion reason=%s", domain, result['reason'])
    return out|result|dict(status='candidate_resolved' if result['line'] is not None else 'incomplete')

def from_http(domain,meta,body,anchor):
    """Bind the verified transport record to its normalized observation."""
    if epoch(meta['anchor'])!=anchor or not anchor<=epoch(meta['requested_at'])<=epoch(meta['received_at']):
        raise ValueError('transport time mismatch')
    if meta['source']!=HEAVEN_EARTH_HTTP[domain] or meta['endpoint']!=endpoint(HEAVEN_EARTH_HTTP[domain],anchor):
        raise ValueError('transport source mismatch')
    sha=hashlib.sha256(body).hexdigest()
    if sha!=meta['entity_sha256']:
        raise ValueError('response digest mismatch')
    doc=_decode_response(
        meta['endpoint'],
        dict(status=meta['http_status'],url=meta['endpoint'],content_type=meta['content_type']),
        body,
        parse_float=Decimal,
    )
    receipt=meta['received_at']
    if domain=='Wood':
        r=evaluate_wood(doc,anchor,source=LEGACY_WOOD_SOURCE,received_at=epoch(receipt))
        out=base(domain,anchor,'request_anchored_demo',sha,receipt)
        out.update(
            status=r['status'],
            line=r['line'],
            reason=r['reason'],
            profile=LEGACY_WOOD_PROFILE,
            native_adapter=r,
            source_identity_is_endpoint_asserted=True,
        )
        for k in ('values','deltas','signs','endpoints'):
            if k in r:
                out[k]=r[k]
        if 'endpoint_close_utc' in r:
            out['endpoint_times']=r['endpoint_close_utc']
            out['age_seconds']=(anchor-epoch(r['endpoint_close_utc'][-1])).total_seconds()
    else:
        rows=parse_water(doc) if domain=='Water' else parse_solar(domain,doc)
        out=normalize(domain,rows,anchor,sha,'request_anchored_observation',receipt)
    out.update(transport=meta,source_qc_validated=False,publication_finality_verified=False)
    return out


def observe_domain(domain, anchor):
    """Fetch and normalize one external domain; orchestration belongs in main."""
    if domain == 'Wood':
        return observe_wood_composite(anchor)
    meta, body = acquire_observation(HEAVEN_EARTH_HTTP[domain], anchor=anchor)
    return from_http(domain, meta, body, anchor)

# ---------------------------------------------------------------------------
# Same-run observation evidence validation
# ---------------------------------------------------------------------------


def _require_observation(condition, message):
    if not condition:
        raise ValueError(message)


def _observation_utc(value):
    """Require UTC evidence timestamps; never silently assume a timezone."""
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace('Z', '+00:00'))
    _require_observation(isinstance(value, datetime) and value.utcoffset() == timedelta(0),
                         'Heaven and Earth requires UTC timestamps')
    return value


def _validate_observation_identity(record, domain, anchor):
    """Validate contract identity, resolved line state and selected endpoint times."""
    r = record
    source, unit, *_ = HEAVEN_EARTH_PROFILES[domain]
    _require_observation(r['domain'] == domain and r['contract'] == HEAVEN_EARTH_CONTRACT_VERSION
                 and r['source'] == source and r['unit'] == unit, 'domain identity')
    _require_observation(r['status'] == 'candidate_resolved' and r['reason'] == 'ok'
                 and type(r['line']) is int and r['line'] in (6, 7, 8, 9), 'domain state')
    _require_observation(_observation_utc(r['anchor']) == anchor, 'domain anchor')
    times = [_observation_utc(t) for t in r['endpoint_times']]
    _require_observation(len(times) == 3 and times[0] < times[1] < times[2] <= anchor, 'endpoint order')
    _require_observation(r['age_seconds'] == (anchor - times[-1]).total_seconds(), 'endpoint age')
    return times


def _validate_observation_provenance(r, domain, anchor, completed):
    """Check local model or HTTP receipt provenance against the same run."""
    if domain == 'Earth':
        _require_observation(r['input_sha256'] == EARTH_KERNEL_SHA256 and anchor <= _observation_utc(r['computed_at']) <= completed,
                     'Earth computation provenance')
    elif domain == 'Wood':
        _, specs = wood_requests(anchor)
        records = r['component_requests']
        _require_observation(len(records) == len(specs), 'Wood component count')
        for spec, item in zip(specs, records):
            _require_observation(all(item.get(k) == v for k, v in spec.items())
                                 and anchor <= _observation_utc(item['requested_at'])
                                 <= _observation_utc(item['received_at']) <= completed
                                 and re.fullmatch(r'[0-9a-f]{64}', item['sha256']) is not None,
                                 'Wood component provenance')
        digest = hashlib.sha256(json.dumps(records, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        _require_observation(digest == r['input_sha256']
                             and records[-1]['received_at'] == r['received_at'], 'Wood digest or receipt')
    else:
        m = r['transport']
        _require_observation(m['source'] == HEAVEN_EARTH_HTTP[domain] and m['endpoint'] == endpoint(HEAVEN_EARTH_HTTP[domain], anchor)
                     and m['status'] == 'transport_shape_pass' and m['http_status'] == 200
                     and m['entity_sha256'] == r['input_sha256'], 'transport identity')
        _require_observation(isinstance(r['input_sha256'], str) and len(r['input_sha256']) == 64
                     and all(c in '0123456789abcdef' for c in r['input_sha256']), 'digest shape')
        _require_observation(_observation_utc(m['anchor']) == anchor <= _observation_utc(m['requested_at'])
                     <= _observation_utc(m['received_at']) == _observation_utc(r['received_at']) <= completed,
                     'transport chronology')
        _require_observation(m['ready_for_cast'] is False and type(m['qrng_requests']) is int
                     and m['qrng_requests'] == 0, 'transport safety')


def _replay_selected_observation(r, domain, anchor, times):
    """Reapply native QC, endpoint selection and R-Trend without external I/O."""
    from astronomy import validate_earth_endpoint

    if domain == 'Wood':
        _require_observation(r['profile'] == WOOD_COMPOSITE_PROFILE
                             and [e['time'] for e in r['endpoints']] == r['endpoint_times'], 'Wood profile')
        trend = replay_wood_composite(r['endpoints'], anchor)
        replay = trend | dict(status='candidate_resolved' if trend['line'] is not None else 'incomplete')
    else:
        if domain in ('Metal', 'Fire'):
            diag = r['duplicate_diagnostics']
            _require_observation(diag['policy'] == 'required_endpoint_unique_v0.1'
                         and diag['required_duplicate_groups'] == 0
                         and all(_observation_utc(g['time']) not in times and g['required_endpoint'] is False
                                 for g in diag['groups']), 'solar duplicate endpoints')
        endpoints = r['endpoints']
        _require_observation(len(endpoints) == 3 and [_observation_utc(e['time']) for e in endpoints] == times,
                     'selected endpoint identity')
        rows = []
        for e in endpoints:
            qc = e['native_qc']
            value = number(e['value'])
            if domain in ('Metal', 'Fire'):
                _require_observation(qc['active'] is True and qc['source'] == 'SOLAR1'
                             and set(qc['flags']) == set(FLAGS[domain])
                             and all(type(v) is int and v == 0 for v in qc['flags'].values())
                             and value is not None and value > 0, 'solar QC')
                if domain == 'Fire':
                    den, temp = number(qc['density']), number(qc['temperature'])
                    _require_observation(den is not None and temp is not None and den > 0 and temp > 0
                                 and value == den * temp * Decimal('1.380649e-8'), 'Fire derivation')
            elif domain == 'Water':
                f = qc['flags']
                _require_observation(qc['q'] == 'p' and len(f) == 4 and f[0].isascii() and f[0].isdigit()
                             and f[1:] == ['0', '0', '0'] and value is not None
                             and value == value.to_integral_value(), 'Water QC')
            else:
                validate_earth_endpoint(e)
            rows.append(dict(time=_observation_utc(e['time']), source=e['source'], value=e['value'],
                             eligible=e['eligible'], qc=qc))
        replay = normalize(
            domain,
            rows,
            anchor,
            r['input_sha256'],
            r['evidence_kind'],
            r.get('received_at'),
        )
        _require_observation(replay['endpoint_times'] == r['endpoint_times'], 'selected endpoint replay')
    return replay


def validate_selected_observation(record, domain, anchor, completed):
    """Return the verified line before entropy acquisition.

    Checks in-process evidence consistency, not independent provider
    authentication, historical completeness, or publication finality.
    """
    r = record
    times = _validate_observation_identity(r, domain, anchor)
    _validate_observation_provenance(r, domain, anchor, completed)
    replay = _replay_selected_observation(r, domain, anchor, times)
    _require_observation(replay['status'] == 'candidate_resolved', 'endpoint replay incomplete')
    for key in ('line', 'values', 'deltas', 'signs'):
        _require_observation(json.dumps(replay[key]) == json.dumps(r[key]), 'endpoint replay mismatch: ' + key)
    return r['line']


# Historical research imports. Keep serialized identifiers and legacy callable names stable.
PHYSICAL_PROFILE = MYRIAD_PROFILE
PHYSICAL_ORDER = MYRIAD_ORDER
PHYSICAL_PRODUCTS = MYRIAD_PRODUCTS
physical_window = myriad_window
physical_block_trend = myriad_block_trend
observe_physical_domain = observe_myriad_domain
PROFILE = LEGACY_WOOD_PROFILE
SOURCE = LEGACY_WOOD_SOURCE
PRICE = LEGACY_WOOD_PRICE_FIELD
VERSION = HEAVEN_EARTH_CONTRACT_VERSION
KERNEL = EARTH_KERNEL_SHA256
PROFILES = HEAVEN_EARTH_PROFILES
HTTP = HEAVEN_EARTH_HTTP
PHYSICAL_SOURCE_IDS = NATIVE_RESEARCH_SOURCE_IDS
_physical_bounds = _native_bounds
physical_source_url = native_source_url
parse_physical_geomag = parse_usgs_geomag
parse_physical_nest = parse_nmdb_nest
inspect_physical_rows = inspect_native_rows
acquire_physical_observation = acquire_native_observation
parse_physical_iaga = parse_intermagnet_iaga
acquire_physical_intermagnet = acquire_intermagnet
