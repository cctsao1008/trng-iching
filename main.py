"""Unified deterministic observation-to-hexagram pipeline; interpretation is external.

Optional astronomy/calendar failures never trigger a redraw or erase a valid cast.
"""

from __future__ import annotations

import argparse
import json
import logging
import traceback
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from astronomy import PinnedEphemeris, UTC_PLUS_8, calculate_reference
from iching import cast_from_hex, top_line_entropy, YARROW_METHOD, YARROW_TOP_METHOD
from method_profiles import (
    HEAVEN_EARTH_LINE_ORDERS, HEAVEN_EARTH_LINE_ORDER_VERSION, HEAVEN_EARTH_MODE,
)
from human_view import TRADITIONS, render_human, render_no_hexagram
from lunisolar import calculate_four_pillars, lookup_hko_date, sync_hko_years
from transport import QRNG_ENDPOINTS, TransportError, acquire_trng_bytes

ROOT = Path(__file__).resolve().parent

_LOG = logging.getLogger("trng_iching."+__name__)


# ---------------------------------------------------------------------------
# Opt-in project diagnostics (never enable third-party HTTP debug logging)
# ---------------------------------------------------------------------------

def _configure_debug(enabled: bool) -> None:
    """Keep project diagnostics on stderr and independent of record output."""
    logger = logging.getLogger("trng_iching")
    logger.propagate = False
    logger.handlers.clear()
    logger.setLevel(logging.DEBUG if enabled else logging.CRITICAL + 1)
    if enabled:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("[%(levelname)s][%(name)s] %(message)s"))
        logger.addHandler(handler)


def _debug_failure(phase: str, exc: Exception) -> None:
    """Log exception type and frame locations, never exception text or locals."""
    if _LOG.isEnabledFor(logging.DEBUG):
        frames = " -> ".join(
            f"{frame.f_code.co_name}:{lineno}"
            for frame, lineno in traceback.walk_tb(exc.__traceback__)
        )
        _LOG.debug("phase=%s error_type=%s stack=%s", phase, type(exc).__name__, frames)


def _failure_reason(exc):
    """Public diagnostic fields only; never expose provider response text."""
    if not isinstance(exc, TransportError):
        return dict(code='acquisition_or_adapter_failed')
    reason = dict(code=exc.code)
    if exc.http_status is not None:
        reason['http_status'] = exc.http_status
    if getattr(exc, 'provider', None) in ('TWSE', 'TAIFEX'):
        reason['provider'] = exc.provider
    return reason


def _context_error(component: str, exc: Exception) -> dict:
    """Fixed component/code pair for an optional reference failure.

    Exception text can embed local paths or caller-supplied arguments, so only
    the exception class selects the code; the text never reaches the record.
    """
    code = ('reference_file_missing' if isinstance(exc, FileNotFoundError)
            else 'reference_invalid' if isinstance(exc, ValueError)
            else 'reference_unavailable')
    return {"component": component, "error": code}


def _public_calendar(raw: dict) -> dict:
    """Audit view of a calendar lookup without the local cache directory."""
    provenance = dict(raw.get("provenance", {}))
    if "cache_file" in provenance:
        provenance["cache_file"] = Path(provenance["cache_file"]).name
    return {**raw, "provenance": provenance}


# ---------------------------------------------------------------------------
# Time conversion helpers
# ---------------------------------------------------------------------------

def _utc_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("--at requires an explicit timezone (Z or +HH:MM)")
    return parsed.astimezone(timezone.utc)


def _iso_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(
        timespec="microseconds"
    ).replace("+00:00", "Z")


# ---------------------------------------------------------------------------
# Shared reference context (calendar, astronomy, and four pillars)
# ---------------------------------------------------------------------------

def _cast_context(
    *, sample: dict | None, cast: dict, cast_time: datetime | None,
    ephemeris_path: Path, reference_file: Path, audit: bool,
    ephemeris_session: PinnedEphemeris | None = None,
) -> dict:
    """One immutable cast, plus independent optional reference components."""
    physical = sample is None
    is_live = not physical and sample.get("source") in QRNG_ENDPOINTS
    result = {
        "schema_version": "0.3.0",
        "mode": "live_myriad_phenomena_cast" if physical else "live_trng_cast" if is_live else "manual_reference_cast",
        "status": "cast_only" if cast_time is None else "pending",
        "capture": {
            "cast_time_utc": _iso_utc(cast_time) if cast_time else None,
            "cast_time_utc_plus_8": (
                cast_time.astimezone(UTC_PLUS_8).isoformat(timespec="microseconds")
                if cast_time else None
            ),
            "cast_time_source": (
                "physical_request_anchor" if physical else
                "trng_client_receive_time" if is_live else
                "manual_reference_time" if cast_time else "not_provided"
            ),
        },
        "randomness": None if physical else sample if audit else {
            "source": sample["source"],
            "raw_hex": sample["raw_hex"],
            "request_time_utc": sample.get("request_time_utc"),
            "receive_time_utc": sample.get("receive_time_utc"),
            "is_live_trng": is_live,
        },
        "cast": cast,
        "context": {
            "calendar": {"status": "not_requested"},
            "astronomy": {"status": "not_requested"},
            "ganzhi": {"status": "not_requested"},
        },
    }
    if physical:
        result.pop("randomness")
    _LOG.debug("reference context requested=%s", cast_time is not None)
    if cast_time is None:
        return result

    context = result["context"]
    errors = []
    try:
        raw_calendar = lookup_hko_date(
            day=cast_time.astimezone(UTC_PLUS_8).date(),
            path=reference_file,
        )
        context["calendar"] = _public_calendar(raw_calendar) if audit else {
            "status": raw_calendar["status"],
            "gregorian_date": raw_calendar["gregorian_date"],
            "lunar": raw_calendar["lunar"],
            "source": "Hong Kong Observatory",
        }
    except Exception as exc:
        _debug_failure("calendar", exc)
        context["calendar"] = {"status": "unavailable"}
        errors.append(_context_error("calendar", exc))

    solar_longitude = None
    try:
        if ephemeris_session is not None:
            raw_astronomy = ephemeris_session.snapshot(cast_time)
        else:
            with PinnedEphemeris(ephemeris_path) as ephemeris:
                raw_astronomy = ephemeris.snapshot(cast_time)
        solar_longitude = raw_astronomy["sun_apparent_ecliptic_longitude_degrees"]
        context["astronomy"] = raw_astronomy if audit else {
            "status": raw_astronomy["status"],
            "reference_instant_utc": raw_astronomy["reference_instant_utc"],
            "sun_apparent_ecliptic_longitude_degrees":
                raw_astronomy["sun_apparent_ecliptic_longitude_degrees"],
            "moon_apparent_ecliptic_longitude_degrees":
                raw_astronomy["moon_apparent_ecliptic_longitude_degrees"],
            "moon_sun_ecliptic_difference_degrees":
                raw_astronomy["moon_sun_ecliptic_difference_degrees"],
            "current_solar_term": {
                "index": raw_astronomy["current_solar_term"]["index"],
                "name_zh_tw": raw_astronomy["current_solar_term"]["name_zh_tw"],
            },
            "source": "JPL DE440s / Skyfield",
        }
    except Exception as exc:
        _debug_failure("astronomy", exc)
        context["astronomy"] = {"status": "unavailable"}
        errors.append(_context_error("astronomy", exc))

    try:
        pillars = calculate_four_pillars(
            cast_time_utc=cast_time,
            sun_longitude_degrees=solar_longitude,
        )
        context["ganzhi"] = pillars if audit else {
            key: pillars[key]
            for key in ("status", "convention", "year", "month", "day", "hour")
        }
    except Exception as exc:
        _debug_failure("ganzhi", exc)
        context["ganzhi"] = {"status": "unavailable"}
        errors.append(_context_error("ganzhi", exc))

    result["status"] = (
        "complete" if not errors and all(
            entry.get("status") not in ("partial", "unavailable")
            for entry in context.values()
        ) else "partial"
    )
    _LOG.debug("reference context status=%s", result["status"])
    if errors:
        result["errors"] = errors
    return result


# ---------------------------------------------------------------------------
# Quantum casting and offline reference replay
# ---------------------------------------------------------------------------

def _manual_reference_cast(args: argparse.Namespace) -> dict:
    """Validate hex and supplied timestamp before optional context."""
    _LOG.debug("manual reference conversion; no QRNG request")
    cast = cast_from_hex(args.reference_hex, audit=args.audit, method=YARROW_METHOD)
    cast_time = _utc_timestamp(args.at) if args.at is not None else None
    sample = {
        "source": "user_provided_reference",
        "raw_hex": args.reference_hex.lower(),
        "request_time_utc": None,
        "receive_time_utc": None,
        "is_live_trng": False,
    }
    return _cast_context(
        sample=sample, cast=cast, cast_time=cast_time,
        ephemeris_path=args.ephemeris, reference_file=args.reference,
        audit=args.audit,
    )


class _QuantumAcquisitionError(RuntimeError):
    """A live quantum sample could not be acquired or converted into a cast."""


def _live_cast(args: argparse.Namespace) -> dict:
    """Exactly one TRNG request, regardless of optional JPL/HKO availability."""
    _LOG.debug("Quantum acquisition started provider=%s", args.source or "trng.info")
    try:
        sample = acquire_trng_bytes(args.source or "trng.info")
        cast_time = _utc_timestamp(sample["receive_time_utc"])
        cast = _form_once(cast_time, lambda: cast_from_hex(sample["raw_hex"], audit=args.audit, method=YARROW_METHOD))
    except _CastingTimeAlreadyFormed:
        raise
    except Exception as exc:
        _debug_failure("quantum_acquisition_or_conversion", exc)
        raise _QuantumAcquisitionError(type(exc).__name__) from exc
    return _cast_context(
        sample=sample, cast=cast, cast_time=cast_time,
        ephemeris_path=args.ephemeris, reference_file=args.reference,
        audit=args.audit,
    )



# ---------------------------------------------------------------------------
# Shared JSON projection and terminal output
# ---------------------------------------------------------------------------

def _present_cast_result(result: dict, *, audit: bool) -> dict:
    """Project existing cast data into the versioned public JSON interface.

    Internal cast calculations and provenance stay unchanged. Presentation only
    runs after all calculations; an incomplete context never triggers a redraw.
    """
    cast = result["cast"]
    context = result["context"]
    calendar = context["calendar"]
    astronomy = context["astronomy"]
    ganzhi = context["ganzhi"]

    compact = {
        "schema_version": "0.5.0" if "randomness" in result else "0.4.0",
        "mode": result["mode"],
        "status": result["status"],
        "timestamp": result["capture"]["cast_time_utc_plus_8"],
        **({"randomness": {"source": result["randomness"]["source"],
                           "raw_hex": result["randomness"]["raw_hex"],
                           "line_method": cast["method"]}}
           if "randomness" in result else {}),
        "hexagram": {
            "lines_bottom_to_top": cast["lines_bottom_to_top"],
            "moving_lines": cast["moving_lines"],
            "primary": {
                "number": cast["primary"]["number"],
                "name": cast["primary"]["display_name"],
            },
            "relating": {
                "number": cast["relating"]["number"],
                "name": cast["relating"]["display_name"],
            },
        },
        "calendar": (
            {
                "lunar": {
                    key: calendar["lunar"][key]
                    for key in ("year", "month", "day", "is_leap_month")
                }
            }
            if calendar.get("status") == "official_reference_lookup"
            else None
        ),
        "solar_term": (
            astronomy["current_solar_term"]["name_zh_tw"]
            if astronomy.get("status") == "calculated"
            else None
        ),
        "ganzhi": (
            {key: ganzhi.get(key) for key in ("year", "month", "day", "hour")}
            if ganzhi.get("status") in ("calculated", "partial")
            else None
        ),
    }
    if result.get("errors"):
        compact["errors"] = result["errors"]
    if audit:
        compact["audit"] = {
            "capture": result["capture"],
            **({"randomness": result["randomness"]} if "randomness" in result else {}),
            "cast": result["cast"],
            "context": result["context"],
        }
    return compact


def _write_human(value: str) -> None:
    # Windows console uses Python's Unicode console writer; redirected streams
    # may have a legacy encoding. Emit UTF-8 when necessary.
    try:
        sys.stdout.write(value)
    except UnicodeEncodeError:
        if not hasattr(sys.stdout, "buffer"):
            raise
        sys.stdout.flush()
        sys.stdout.buffer.write(value.encode("utf-8"))
        sys.stdout.buffer.flush()


# ---------------------------------------------------------------------------
# Heaven and Earth transaction: prerequisites, observation acquisition, and assembly
# ---------------------------------------------------------------------------

# Preserve source acquisition order; only the symbolic assembly order changes.
_HEAVEN_EARTH_ACQUISITION_DOMAINS = HEAVEN_EARTH_LINE_ORDERS['mph-line-order-v1'][:-1]
_HEAVEN_EARTH_DOMAINS = HEAVEN_EARTH_LINE_ORDERS[HEAVEN_EARTH_LINE_ORDER_VERSION][:-1]
_HEAVEN_EARTH_TIMESTAMP_SEMANTICS = 'client request and reception, not TRNG hardware generation'


def _heaven_earth_require(condition, message):
    if not condition:
        raise ValueError(message)


def _heaven_earth_utc(value):
    from datetime import datetime, timedelta
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace('Z', '+00:00'))
    _heaven_earth_require(isinstance(value, datetime) and value.utcoffset() == timedelta(0),
                 'Heaven and Earth requires UTC timestamps')
    return value


def _heaven_earth_check_dependencies():
    """Required only for Heaven and Earth; leave Quantum startup independent of Wood dependencies."""
    from importlib.metadata import version
    from zoneinfo import ZoneInfo
    import exchange_calendars as xc
    import pandas  # Verify actual imports before external acquisition.
    import skyfield
    _heaven_earth_require(version('exchange-calendars') == xc.__version__ == '4.13.1', 'calendar version mismatch')
    _heaven_earth_require(version('skyfield') == skyfield.__version__ == '1.55', 'Skyfield version mismatch')
    ZoneInfo('Asia/Taipei')


# Expected observation rejections are distinct from execution failures.
# Unknown reasons fail closed as errors, not ordinary abstentions.
_UNRESOLVED_REASONS = frozenset({
    'no_observation', 'stale', 'missing_endpoint', 'duplicate_epoch',
    'source_mismatch', 'off_grid', 'ineligible_endpoint', 'invalid_value',
    'zero_change', 'nonfinite', 'missing_expected_session', 'duplicate_date',
    'invalid_expected_row',
})


def _heaven_earth_observe_and_cast(*, source, session, audit=False):
    """Single Heaven and Earth cast; caller owns the verified kernel session.

    The returned redacted diagnostic is separate from the in-process cast.
    Assembly success is not a claim of complete reference or presentation.
    """
    import sys
    import sources as s
    from astronomy import JPL_DE440S_SHA256, EARTH_SKYFIELD_VERSION
    from iching import cast_from_lines

    summary = dict(status='aborted', source=source, events=[], domains=[],
                   resolved_domains=0, five_domain_http_attempts=0, qrng_logical_attempts=0,
                   qrng_response_validated=False, top_line_validated=False, hexagram_assembled=False,
                   ready_for_production=False, actual_source_use_approved=False,
                   source_policy_review='DEFERRED_TO_P3_NOT_APPROVED')
    phase = 'input'
    formed = None
    try:
        _heaven_earth_require(source in s.QRNG_ENDPOINTS, 'invalid QRNG source')
        phase = 'dependency_preflight'
        _heaven_earth_check_dependencies()
        _heaven_earth_require(session.kernel is not None and session.ts is not None
                     and session.digest == JPL_DE440S_SHA256
                     and session.skyfield_version == EARTH_SKYFIELD_VERSION, 'verified open kernel required')
        # Freeze a single anchor for every observation domain in this cast.
        anchor = _heaven_earth_utc(s.utcnow())
        summary['anchor_utc'] = anchor.isoformat()
        phase = 'casting_time_guard'
        _check_casting_time(anchor)
        _LOG.debug("Heaven and Earth common anchor=%s", summary['anchor_utc'])
        phase = 'five_domain_acquisition'
        summary['events'].append(phase)
        records = []
        for domain in _HEAVEN_EARTH_ACQUISITION_DOMAINS:
            _LOG.debug("domain=%s acquisition started", domain)
            try:
                if domain == 'Earth':
                    rows, digest = session.earth_observations(anchor)
                    r = s.normalize(domain, rows, anchor, digest, 'local_model_candidate')
                    r.update(computed_at=_heaven_earth_utc(s.utcnow()).isoformat(), model_reproduction_verified=False)
                else:
                    summary['five_domain_http_attempts'] += 1
                    r = s.observe_domain(domain, anchor)
            except Exception as exc:
                _debug_failure(domain, exc)
                detail = _failure_reason(exc)
                r = dict(domain=domain, status='incomplete', reason=detail['code'],
                         error_type=type(exc).__name__, failure_detail=detail)
            records.append(r)
            _LOG.debug("domain=%s status=%s reason=%s http_status=%s",
                       domain, r['status'], r['reason'],
                       (r.get('transport') or {}).get('http_status'))
            summary['domains'].append(dict(domain=domain, status=r['status'], reason=r['reason'],
                                           http_status=(r.get('failure_detail') or r.get('transport') or {}).get('http_status'),
                                           error_type=r.get('error_type'),
                                           **({'failure_detail': r['failure_detail']} if 'failure_detail' in r else {})))
        completed = _heaven_earth_utc(s.utcnow())
        summary['five_domain_completed_at_utc'] = completed.isoformat()
        summary['resolved_domains'] = sum(r['status'] == 'candidate_resolved' for r in records)
        phase = 'five_domain_preflight'
        summary['events'].append(phase)
        _LOG.debug("Heaven and Earth preflight resolved_domains=%s/5", summary['resolved_domains'])
        _heaven_earth_require(summary['five_domain_http_attempts'] == 4 and completed >= anchor,
                     'invalid acquisition count or chronology')
        if summary['resolved_domains'] != 5:
            unresolved = [r for r in records if r['status'] != 'candidate_resolved']
            if all(r['status'] == 'incomplete'
                   and r['reason'] in _UNRESOLVED_REASONS
                   and not r.get('error_type') for r in unresolved):
                summary.update(status='unresolved', failure_phase=phase, error_type=None)
                summary['events'].append('no_hexagram')
                _LOG.debug("QRNG acquisition skipped; observations unresolved")
                return summary, None
            raise ValueError('incomplete five-domain evaluation')
        # Reject unresolved or inconsistent observations before consuming entropy.
        lines_by_domain = {domain: s.validate_selected_observation(r, domain, anchor, completed)
                           for r, domain in zip(records, _HEAVEN_EARTH_ACQUISITION_DOMAINS)}
        records_by_domain = dict(zip(_HEAVEN_EARTH_ACQUISITION_DOMAINS, records))
        # Keep lines, selected evidence and audit evidence in the same symbolic order.
        lines = [lines_by_domain[domain] for domain in _HEAVEN_EARTH_DOMAINS]
        records = [records_by_domain[domain] for domain in _HEAVEN_EARTH_DOMAINS]
        before = _heaven_earth_utc(s.utcnow())
        _heaven_earth_require(before >= completed, 'preflight chronology')
        summary['preflight_completed_at_utc'] = before.isoformat()
        summary['events'].append('five_domain_preflight_pass')
        # Exactly one QRNG invocation is allowed after all five domains pass.
        phase = 'qrng_acquisition'
        summary['events'].append(phase)
        summary['qrng_logical_attempts'] = 1
        _LOG.debug("Heaven and Earth preflight passed; QRNG acquisition started provider=%s", source)
        sample = s.acquire_trng_bytes(source)
        after = _heaven_earth_utc(s.utcnow())
        phase = 'qrng_response_validation'
        summary['events'].append(phase)
        transport = 'windows_powershell_system_proxy' if sys.platform == 'win32' else 'python_urllib'
        _heaven_earth_require(type(sample) is dict and sample['source'] == source
                     and sample['source_endpoint'] == s.QRNG_ENDPOINTS[source]
                     and sample['source_transport'] == transport
                     and sample['timestamp_semantics'] == _HEAVEN_EARTH_TIMESTAMP_SEMANTICS, 'QRNG identity')
        req, rec = _heaven_earth_utc(sample['request_time_utc']), _heaven_earth_utc(sample['receive_time_utc'])
        _heaven_earth_require(before <= req <= rec <= after, 'QRNG chronology')
        raw = sample['raw_hex']
        # Exact six-digit validation is performed by the shared decoder.
        entropy = top_line_entropy(raw, method=YARROW_TOP_METHOD)
        summary.update(qrng_response_validated=True, qrng_request_time_utc=req.isoformat(),
                       qrng_receive_time_utc=rec.isoformat())
        phase = 'top_line_validation'
        summary['events'].append(phase)
        # All six nibbles contribute to one folded quantum line.
        value = entropy['top_line_value']
        _heaven_earth_require(value in (6, 7, 8, 9), 'quantum top-line value')
        summary['top_line_validated'] = True
        summary['events'].append('top_line_validation_pass')
        # Once formed, the hexagram survives later context or output failures.
        phase = 'assembly'
        cast = _form_once(anchor, lambda: cast_from_lines(lines + [value], audit=audit))
        cast['method'] = YARROW_TOP_METHOD
        formed = dict(anchor=anchor, sample=sample, cast=cast, records=records)
        summary.update(status='assembled', hexagram_assembled=True)
        summary['events'].append('assembly_pass')
    except Exception as exc:
        _debug_failure(phase, exc)
        if summary['qrng_logical_attempts'] == 0:
            _LOG.debug("QRNG acquisition skipped; preflight did not pass")
        summary.update(failure_phase=phase, error_type=type(exc).__name__)
        if phase == 'qrng_acquisition':
            summary['qrng_failure'] = _failure_reason(exc)
        summary['events'].append('abort')
    return summary, formed


# ---------------------------------------------------------------------------
# Heaven and Earth record projection and transaction completion
# ---------------------------------------------------------------------------

_HEAVEN_EARTH_BOUNDARY = 'selected_endpoints_not_full_history_or_independent_provider_authentication'


def _heaven_earth_project(formed, summary, args, session):
    """Project the already formed cast; never acquire again."""
    import hashlib
    import sources as s

    context = _cast_context(sample=formed['sample'], cast=formed['cast'],
                            cast_time=formed['anchor'], ephemeris_path=args.ephemeris,
                            reference_file=args.reference, audit=args.audit,
                            ephemeris_session=session)
    # Heaven and Earth context is anchored to observation time, not QRNG receipt time.
    context['mode'] = HEAVEN_EARTH_MODE
    context['capture']['cast_time_source'] = 'live_common_five_domain_anchor_not_qrng_receive_time'
    record = _present_cast_result(context, audit=args.audit)
    # Compact selected-endpoint provenance, not a source-byte replay artifact.
    keys = ('domain', 'source', 'status', 'anchor', 'endpoint_times', 'input_sha256', 'line')
    evidence = [{k: r[k] for k in keys} for r in formed['records']]
    wood = next(r for r in formed['records'] if r['domain'] == 'Wood')
    component_http_attempts = 3 + len(wood['component_requests'])
    digest = hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(',', ':'),
                                       allow_nan=False).encode()).hexdigest()
    summary['selected_evidence_sha256'] = digest
    raw = formed['sample']['raw_hex']
    entropy = top_line_entropy(raw, method=formed['cast']['method'])
    group = entropy['top_line_bits']
    record['heaven_earth'] = dict(source_kind='fresh_observation',
                         upstream_contract_version=s.HEAVEN_EARTH_CONTRACT_VERSION,
                         line_order_version=HEAVEN_EARTH_LINE_ORDER_VERSION,
                         domains_bottom_to_top=[*_HEAVEN_EARTH_DOMAINS, 'Quantum'],
                         request_anchor_utc=summary['anchor_utc'],
                         timestamp_semantics=context['capture']['cast_time_source'],
                         preflight_completed_at_utc=summary['preflight_completed_at_utc'],
                         qrng_request_time_utc=summary['qrng_request_time_utc'],
                         qrng_receive_time_utc=summary['qrng_receive_time_utc'],
                         top_line_bits=group, events=list(summary['events']),
                         five_domain_http_attempts=4, qrng_logical_attempts=1,
                         component_http_attempts=component_http_attempts,
                         network_count_semantics='logical_interface_invocations_not_packet_count',
                         actual_source_use_approved=False,
                         ready_for_production=False, source_policy_review='DEFERRED_TO_P3_NOT_APPROVED',
                         selected_evidence_sha256=digest, domain_evidence=evidence,
                         validation_boundary=_HEAVEN_EARTH_BOUNDARY)
    if args.audit:
        record['audit']['heaven_earth'] = dict(wood_components=wood['component_requests'], wood_endpoints=wood['endpoints'],
                                     domain_evidence=[{**e, **{k: r[k] for k in ('values', 'deltas', 'signs')}}
                                                      for e, r in zip(evidence, formed['records'])],
                                     entropy=entropy)
    return record


def _heaven_earth_minimal(formed):
    """Assembly-only recovery record, not a canonical saved-view record."""
    cast = formed['cast']
    return dict(schema_version='heaven-earth-assembly-only-v0.2', mode=HEAVEN_EARTH_MODE,
                status='presentation_partial', timestamp=_iso_utc(formed['anchor']),
                heaven_earth=dict(line_order_version=HEAVEN_EARTH_LINE_ORDER_VERSION,
                         domains_bottom_to_top=[*_HEAVEN_EARTH_DOMAINS, 'Quantum']),
                randomness=dict(source=formed['sample']['source'], raw_hex=formed['sample']['raw_hex'],
                                line_method=cast['method']),
                hexagram={k: cast[k] for k in ('lines_bottom_to_top', 'moving_lines', 'primary', 'relating')},
                ready_for_production=False)


# ---------------------------------------------------------------------------
# No-hexagram outcome (not a formed casting record)
# ---------------------------------------------------------------------------

def _no_hexagram(method, status, reasons):
    return dict(schema_version='cast-outcome-v1', method=method, status=status,
                hexagram_formed=False, reasons=reasons)


def _emit_no_hexagram(args, outcome):
    """Show the outcome without creating a cast record or reading classical text."""
    try:
        if args.view == 'human':
            _write_human(render_no_hexagram(outcome))
        else:
            sys.stdout.write(json.dumps(outcome, ensure_ascii=True, indent=2) + '\n')
        if args.json_out is not None:
            # --json-out is reserved for formed casting records.
            print("No cast record saved; no hexagram formed.", file=sys.stderr)
    except Exception as exc:
        _debug_failure("outcome_output", exc)
        print("ERROR [OutcomeOutputFailed]: No hexagram was formed.", file=sys.stderr)
        return 1
    return 3 if outcome['status'] == 'unresolved' else 1


def _heaven_earth_no_hexagram(summary):
    reasons = [
        dict(domain=d['domain'], **d.get('failure_detail', {'code': d['reason']}))
        for d in summary.get('domains', [])
        if d['status'] != 'candidate_resolved'
    ]
    if summary.get('qrng_failure'):
        reasons.append(dict(domain='Quantum', **summary['qrng_failure']))
    if summary['status'] != 'unresolved' and not reasons:
        code = ('casting_time_already_formed'
                if summary.get('error_type') == '_CastingTimeAlreadyFormed'
                else 'execution_failed')
        reasons.append(dict(domain=None, code=code))
    outcome = _no_hexagram('heaven-earth',
                          'unresolved' if summary['status'] == 'unresolved' else 'error',
                          reasons)
    outcome['anchor_utc'] = summary.get('anchor_utc')
    outcome['qrng_logical_attempts'] = summary['qrng_logical_attempts']
    outcome['failure_phase'] = summary.get('failure_phase')
    outcome['error_type'] = summary.get('error_type')
    return outcome


def _heaven_earth_run(args):
    """Single Heaven and Earth transaction using the common JSON and Human View contract.

    Diagnostics are opt-in on success and emitted on failure. Never
    automatically save, retry or redraw.
    """
    from records import validate_heaven_earth_record

    summary = dict(mode=HEAVEN_EARTH_MODE, status='aborted', source=args.source or 'trng.info',
                   hexagram_assembled=False, five_domain_http_attempts=0, qrng_logical_attempts=0,
                   actual_source_use_approved=False, ready_for_production=False,
                   source_policy_review='DEFERRED_TO_P3_NOT_APPROVED')
    formed = record = human = payload = None
    output_attempted = False
    phase = 'preflight'
    try:
        # Fail before loading the kernel or requesting any source.
        _heaven_earth_check_dependencies()
        with PinnedEphemeris(args.ephemeris) as session:
            summary, formed = _heaven_earth_observe_and_cast(source=summary['source'],
                                                     session=session, audit=args.audit)
            summary['mode'] = HEAVEN_EARTH_MODE
            if formed is not None:
                phase = 'projection'
                record = _heaven_earth_project(formed, summary, args, session)
                validate_heaven_earth_record(record)
                payload = json.dumps(record, ensure_ascii=True, indent=2, allow_nan=False) + '\n'
                summary['reference_context'] = ('COMPLETE' if record['status'] == 'complete' else 'PARTIAL')
                summary['events'].append('projection_pass')
            else:
                summary['reference_context'] = 'NOT_RUN'
        if formed is not None:
            # Saved records describe assembly/context, not success of the output channel.
            summary['classical_text'] = 'NOT_REQUESTED'
            if args.text:
                summary['classical_text'] = 'PENDING'
            if args.json_out is not None:
                phase = 'save'
                with args.json_out.open('x', encoding='utf-8', newline='\n') as out:
                    out.write(payload)
                summary['save'] = 'PASS'
            if args.view == 'human':
                phase = 'human_view'
                # Display-only: already validated inputs, not added to the saved record.
                human = render_human(record, classical=args.text, observations=formed['records'],
                                     source_details=args.source_details,
                                     traditions=args.traditions)
                summary['events'].append('human_view_pass')
                if args.text:
                    summary['classical_text'] = 'PASS'
            phase = 'output'
            if args.view == 'human':
                if args.audit and args.json_out is None:
                    output_attempted = True
                    sys.stdout.write(payload + '\n')
                output_attempted = True
                _write_human(human)
            elif args.view == 'json':
                output_attempted = True
                sys.stdout.write(payload)
            summary['presentation'] = ('NOT_REQUESTED' if args.view == 'summary' else 'PASS')
            if summary['reference_context'] != 'COMPLETE':
                summary['status'] = 'LIVE_HEAVEN_EARTH_CONTEXT_PARTIAL'
            elif args.view == 'summary':
                summary['status'] = 'LIVE_HEAVEN_EARTH_SUMMARY_PASS'
            else:
                summary['status'] = 'LIVE_HEAVEN_EARTH_END_TO_END_PASS'
    except Exception as exc:
        _debug_failure(phase, exc)
        summary.update(status='LIVE_HEAVEN_EARTH_PRESENTATION_PARTIAL' if formed is not None else 'aborted',
                       failure_phase=phase, error_type=type(exc).__name__, presentation='FAILED')
        if args.text and summary.get('classical_text') == 'PENDING':
            summary['classical_text'] = 'FAILED' if phase == 'human_view' else 'NOT_RUN'
        if formed is not None:
            summary['hexagram_assembled'] = True
            # Recover the formed record if projection fails, except in summary view.
            if args.view != 'summary' and not output_attempted:
                recovery = payload or json.dumps(_heaven_earth_minimal(formed), ensure_ascii=True, indent=2) + '\n'
                sys.stdout.write(recovery)
    # Keep diagnostics separate from the normal JSON or Human View output.
    summary['disclosure'] = 'Redacted diagnostic summary; no raw entropy, observed values, lines or hexagram'
    ok = summary['status'] in ('LIVE_HEAVEN_EARTH_SUMMARY_PASS', 'LIVE_HEAVEN_EARTH_END_TO_END_PASS')
    _LOG.debug("Heaven and Earth finished status=%s qrng_attempts=%s assembled=%s",
               summary['status'], summary['qrng_logical_attempts'],
               summary['hexagram_assembled'])
    if formed is None:
        outcome = _heaven_earth_no_hexagram(summary)
        if args.view == 'summary':
            outcome['diagnostics'] = summary
        elif args.audit or args.debug:
            sys.stderr.write(json.dumps(summary, ensure_ascii=True, indent=2, allow_nan=False) + '\n')
        return _emit_no_hexagram(args, outcome)
    if args.view == 'summary' or args.audit or not ok:
        stream = sys.stdout if args.view == 'summary' else sys.stderr
        stream.write(json.dumps(summary, ensure_ascii=True, indent=2, allow_nan=False) + '\n')
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# Myriad Phenomena casting readiness gate
# ---------------------------------------------------------------------------

# One process-local casting-time guard for Quantum, Heaven and Earth, and Myriad Phenomena.
# Reference replay and rendering are not new live formations.
from threading import Lock


class _CastingTimeAlreadyFormed(ValueError):
    """Another live or candidate cast already formed at this process-local instant."""


_FORMED_TIMES = set()
_FORMED_LOCK = Lock()


def _casting_instant(casting_time):
    if not isinstance(casting_time, datetime) or casting_time.utcoffset() is None:
        raise ValueError('casting time must be timezone-aware')
    return casting_time.astimezone(timezone.utc)


def _require_unformed(instant):
    if instant in _FORMED_TIMES:
        raise _CastingTimeAlreadyFormed('casting time already formed in this process')


def _check_casting_time(casting_time):
    """Early check when the anchor is known before acquisition; no reservation."""
    instant = _casting_instant(casting_time)
    with _FORMED_LOCK:
        _require_unformed(instant)
    return instant


def _form_once(casting_time, assemble, *, is_formed=None):
    """Serialize formation, not observation acquisition; remember successful instants only."""
    instant = _casting_instant(casting_time)
    with _FORMED_LOCK:
        _require_unformed(instant)
        result = assemble()
        if is_formed is None or is_formed(result):
            _FORMED_TIMES.add(instant)
        return result


def _myriad_run(args: argparse.Namespace) -> int:
    """Experimental live cast using six fixed natural sources, without QRNG."""
    from iching import cast_from_lines
    from method_profiles import MYRIAD_ORDER, MYRIAD_PROFILE
    from observations.myriad import myriad_window, observe_myriad_domain
    from transport import utcnow
    from records import validate_myriad_record

    anchor = utcnow()
    start, end = myriad_window(anchor)
    evidence = []
    reasons = []
    record = cast = None
    try:
        _check_casting_time(anchor)
        with PinnedEphemeris(args.ephemeris) as session:
            for domain in MYRIAD_ORDER:
                try:
                    item = observe_myriad_domain(domain, start=start, end=end,
                                                   session=session, anchor=anchor)
                    evidence.append(item)
                    if item['line'] is None:
                        reasons.append(dict(domain=domain, code=item['reason']))
                except Exception as exc:
                    _debug_failure('physical_' + domain, exc)
                    reasons.append(dict(domain=domain, **_failure_reason(exc)))
            if reasons:
                outcome = _no_hexagram('mph', 'unresolved', reasons)
                outcome.update(anchor_utc=_iso_utc(anchor),
                               window_start_utc=_iso_utc(start), window_end_utc=_iso_utc(end))
                return _emit_no_hexagram(args, outcome)
            cast = _form_once(anchor, lambda: cast_from_lines(
                [item['line'] for item in evidence], audit=args.audit))
            context = _cast_context(sample=None, cast=cast, cast_time=anchor,
                                    ephemeris_path=args.ephemeris, reference_file=args.reference,
                                    audit=args.audit, ephemeris_session=session)
            record = _present_cast_result(context, audit=args.audit)
            record['myriad_phenomena'] = dict(
                profile=MYRIAD_PROFILE, experimental=True, ready_for_production=False,
                domains_bottom_to_top=list(MYRIAD_ORDER),
                request_anchor_utc=_iso_utc(anchor), window_start_utc=_iso_utc(start),
                window_end_utc=_iso_utc(end), block_seconds=1800, fixed_lag_seconds=1800,
                time_semantics='native_label_means_not_continuous_measurement_support',
                uncertainty_semantics='reported_value_trends_no_calibrated_error_bound',
                domain_evidence=evidence)
            validate_myriad_record(record)
        payload = json.dumps(record, ensure_ascii=True, indent=2, allow_nan=False) + '\n'
        if args.json_out is not None:
            with args.json_out.open('x', encoding='utf-8', newline='\n') as output:
                output.write(payload)
        if args.view == 'human':
            human = render_human(record, classical=args.text, traditions=args.traditions,
                                 source_details=args.source_details)
            if args.audit and args.json_out is None:
                sys.stdout.write(payload + '\n')
            _write_human(human)
        else:
            sys.stdout.write(payload)
        return 0
    except Exception as exc:
        _debug_failure('physical_execution', exc)
        if cast is not None:
            recovery = record if record is not None else dict(
                schema_version='myriad-phenomena-assembly-only-v0.1', mode='live_myriad_phenomena_cast',
                status='presentation_partial', timestamp=_iso_utc(anchor), cast=cast,
                domain_evidence=evidence)
            sys.stdout.write(json.dumps(recovery, ensure_ascii=True, indent=2) + '\n')
            print('ERROR: Myriad Phenomena cast formed; output or validation failed.', file=sys.stderr)
            return 1
        code = ('casting_time_already_formed' if isinstance(exc, _CastingTimeAlreadyFormed)
                else 'execution_failed')
        return _emit_no_hexagram(args, _no_hexagram('mph', 'error',
                                                   [dict(domain=None, code=code)]))


# ---------------------------------------------------------------------------
# Command-line interface and dispatch
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    """Define the shared casting, reference and read-only view commands."""
    # Abbreviated options are rejected: a new option must never change what an
    # existing abbreviation means (or turn a typo into a live cast).
    parser = argparse.ArgumentParser(description="TRNG I Ching deterministic research CLI",
                                     allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)

    astronomy = commands.add_parser(
        "astronomy", allow_abbrev=False, help="Compute astronomical reference data without acquiring TRNG"
    )
    astronomy.add_argument(
        "--at", required=True,
        help="UTC or offset-aware ISO 8601 timestamp, e.g. 2026-11-23T05:01:47Z",
    )
    astronomy.add_argument(
        "--start", required=True, help="UTC search start (YYYY-MM-DD)"
    )
    astronomy.add_argument(
        "--days", type=int, default=45, help="Search days (1 to 400)"
    )
    astronomy.add_argument(
        "--ephemeris", type=Path, default=ROOT / "data" / "de440s.bsp",
        help="Pinned local JPL kernel",
    )

    sync = commands.add_parser(
        "calendar-sync", allow_abbrev=False, help="Explicitly sync HKO year tables to a compact local reference"
    )
    sync.add_argument("--years", type=int, nargs="+", required=True)
    sync.add_argument("--reference", type=Path, default=ROOT / "data" / "calendar_reference.json")

    lookup = commands.add_parser(
        "calendar", allow_abbrev=False, help="Lookup an official Chinese lunar date without HTTP or astronomy"
    )
    lookup.add_argument("--date", required=True, help="Gregorian date YYYY-MM-DD")
    lookup.add_argument("--reference", type=Path, default=ROOT / "data" / "calendar_reference.json")

    cast_parser = commands.add_parser(
        "cast", allow_abbrev=False, help="Casting methods and local calendar/JPL context",
        epilog="Exit status: 0 completed; 1 error (a formed cast's JSON is still printed); "
               "2 invalid command line, nothing acquired; 3 unresolved, no hexagram. "
               "Options must be spelled in full.",
    )
    cast_parser.add_argument(
        "--method", choices=("quantum", "heaven-earth", "mph"), default="quantum",
        help="quantum: Quantum; heaven-earth: five-phase observations and quantum; mph: six natural observations",
    )
    cast_input = cast_parser.add_mutually_exclusive_group()
    cast_input.add_argument(
        "--source", choices=tuple(QRNG_ENDPOINTS),
        help="Quantum randomness provider (default: trng.info)",
    )
    cast_input.add_argument(
        "--hex", dest="reference_hex",
        help="Manual fixed six-hex-digit verification; never calls TRNG",
    )
    cast_parser.add_argument(
        "--at",
        help="Reference time for --hex only; enables integrated offline context",
    )
    cast_parser.add_argument(
        "--ephemeris", type=Path, default=ROOT / "data" / "de440s.bsp",
        help="Pinned local JPL kernel",
    )
    cast_parser.add_argument(
        "--reference", type=Path, default=ROOT / "data" / "calendar_reference.json",
        help="Offline official HKO month-start index",
    )

    cast_parser.add_argument(
        "--audit", action="store_true",
        help="Include full provenance, bit groups and conversion conventions",
    )

    cast_parser.add_argument("--view", choices=("summary", "json", "human"),
                             help="Default JSON; summary is a redacted Heaven and Earth diagnostic")
    cast_parser.add_argument("--json-out", type=Path,
                             help="Optionally save the same cast JSON to a new file")
    view = commands.add_parser("view", allow_abbrev=False, help="Render a saved cast without TRNG")
    view.add_argument("--input", type=Path, required=True)
    for command in (astronomy, sync, lookup, cast_parser, view):
        command.add_argument("--debug", action="store_true",
                             help="Emit redacted execution diagnostics to stderr")
    for command in (cast_parser, view):
        command.add_argument("--text", action="store_true", help="Show local classical text in Human View")
        command.add_argument("--traditions", nargs="*", choices=TRADITIONS, metavar="NAME",
                             help="Show Interpretation References in Human View (source lookups, no"
                                  " judgment): bianzhan, meihua, najia; no name shows all three")
        command.add_argument("--source-details", action="store_true",
                             help="Add detailed literary provenance for --text/--traditions output")

    return parser


def _validate_cast_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Reject incompatible options before any acquisition or file write."""
    if args.command in ("cast", "view"):
        traditions = args.traditions is not None
        if args.source_details and not (args.text or traditions):
            parser.error("--source-details requires --text or --traditions")
    if args.command == "cast":
        if args.view is None:
            args.view = "json"
        if args.method == "mph":
            # Physical observations cannot be replaced by quantum or manual input.
            if args.source is not None or args.reference_hex is not None or args.at is not None:
                parser.error("Myriad Phenomena does not accept --source, --hex or --at")
            if args.view == "summary":
                parser.error("Summary view is Heaven and Earth only")
        elif args.method == "heaven-earth":
            if args.reference_hex is not None or args.at is not None:
                parser.error("Heaven and Earth does not accept --hex or --at")
            if args.view == "summary" and (args.audit or args.json_out is not None):
                parser.error("Heaven and Earth summary view cannot be combined with audit or saving")
        else:
            if args.view == "summary":
                parser.error("Summary view is Heaven and Earth only")
            if args.at is not None and args.reference_hex is None:
                parser.error("--at requires --hex; live casts use actual TRNG receive time")
        for flag, used in (("--text", args.text), ("--traditions", traditions),
                           ("--source-details", args.source_details)):
            if used and args.view != "human":
                parser.error(f"{flag} requires --view human")
        if args.json_out is not None and args.json_out.exists():
            parser.error("--json-out must be a new file; existing records are not overwritten")


def main(argv: list[str] | None = None) -> int:
    """Dispatch one command and return its process exit status."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    _configure_debug(args.debug)
    _LOG.debug("command=%s method=%s", args.command, getattr(args, "method", None))
    _validate_cast_args(parser, args)
    if args.command == "cast" and args.method == "mph":
        return _myriad_run(args)
    if args.command == "cast" and args.method == "heaven-earth":
        return _heaven_earth_run(args)
    try:
        if args.command == "view":
            result = json.loads(args.input.read_text(encoding="utf-8-sig"))
            _write_human(render_human(result, classical=args.text, traditions=args.traditions,
                                      source_details=args.source_details))
            return 0
        if args.command == "astronomy":
            if not 1 <= args.days <= 400:
                raise ValueError("--days must be between 1 and 400")
            result = calculate_reference(
                cast_time_utc=_utc_timestamp(args.at),
                start_date=date.fromisoformat(args.start),
                days=args.days,
                ephemeris_path=args.ephemeris,
            )
        elif args.command == "calendar-sync":
            result = sync_hko_years(years=args.years, path=args.reference)
        elif args.command == "calendar":
            result = lookup_hko_date(
                day=date.fromisoformat(args.date), path=args.reference
            )
        elif args.command == "cast":
            if args.reference_hex is not None:
                result = _manual_reference_cast(args)
            else:
                if args.at is not None:
                    raise ValueError(
                        "--at requires --hex; live casts use actual TRNG receive time"
                    )
                result = _live_cast(args)
        else:
            raise ValueError(f"Unsupported command: {args.command}")
    except _CastingTimeAlreadyFormed:
        return _emit_no_hexagram(
            args, _no_hexagram('quantum', 'error',
                               [dict(domain=None, code='casting_time_already_formed')]))
    except _QuantumAcquisitionError as exc:
        outcome = _no_hexagram('quantum', 'error',
                               [dict(domain='Quantum', **_failure_reason(exc.__cause__))])
        outcome['error_type'] = str(exc)
        return _emit_no_hexagram(args, outcome)
    except Exception as exc:
        _debug_failure("command_execution", exc)
        print(f"ERROR [{type(exc).__name__}]: {exc}", file=sys.stderr)
        return 1

    if args.command == "cast":
        result = _present_cast_result(result, audit=args.audit)

    # Keep the canonical JSON ASCII-safe for existing consumers.
    payload = json.dumps(result, ensure_ascii=True, indent=2) + "\n"
    try:
        if args.command == "cast" and args.json_out is not None:
            try:
                with args.json_out.open("x", encoding="utf-8", newline="\n") as output:
                    output.write(payload)
            except OSError:
                # Preserve the already acquired record even if file saving fails.
                sys.stdout.write(payload)
                raise
        if args.command == "cast" and args.view == "human":
            json_emitted = args.audit and args.json_out is None
            if json_emitted:
                sys.stdout.write(payload + "\n")
                sys.stdout.flush()
            try:
                human = render_human(result, classical=args.text, traditions=args.traditions,
                                     source_details=args.source_details)
            except Exception:
                # The cast is already formed. Expose it even if optional
                # presentation fails, without saving or requesting entropy again.
                if not json_emitted:
                    sys.stdout.write(payload)
                    sys.stdout.flush()
                raise
            _write_human(human)
        else:
            sys.stdout.write(payload)
    except Exception as exc:
        _debug_failure("output", exc)
        print(f"ERROR [{type(exc).__name__}]: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
