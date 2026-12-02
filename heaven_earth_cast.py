"""Heaven and Earth transaction: prerequisites, five-domain acquisition, the single
QRNG request, assembly and record projection.

Nothing here writes to stdout; ``main.py`` owns output, saving and recovery display.
"""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timedelta

from casting import (
    cast_context, check_casting_time, debug_failure, failure_reason, form_once, no_hexagram,
    present_cast_result,
)
from iching import top_line_entropy, YARROW_TOP_METHOD
from method_profiles import (
    HEAVEN_EARTH_CONTRACT_VERSION, HEAVEN_EARTH_LINE_ORDERS, HEAVEN_EARTH_LINE_ORDER_VERSION, HEAVEN_EARTH_MODE,
    SOURCE_POLICY_REVIEW,
)
from timeutil import iso_utc, parse_iso
from transport import QRNG_ENDPOINTS, acquire_trng_bytes, transport_label, utcnow

_LOG = logging.getLogger("trng_iching."+__name__)


# Preserve source acquisition order; only the symbolic assembly order changes.
_HEAVEN_EARTH_ACQUISITION_DOMAINS = HEAVEN_EARTH_LINE_ORDERS['mph-line-order-v1'][:-1]
_HEAVEN_EARTH_DOMAINS = HEAVEN_EARTH_LINE_ORDERS[HEAVEN_EARTH_LINE_ORDER_VERSION][:-1]
_HEAVEN_EARTH_TIMESTAMP_SEMANTICS = 'client request and reception, not TRNG hardware generation'


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _utc(value):
    if isinstance(value, str):
        value = parse_iso(value)
    _require(isinstance(value, datetime) and value.utcoffset() == timedelta(0),
                 'Heaven and Earth requires UTC timestamps')
    return value


def check_dependencies():
    """Required only for Heaven and Earth; leave Quantum startup independent of Wood dependencies."""
    from importlib.metadata import version
    from zoneinfo import ZoneInfo
    import exchange_calendars as xc
    import pandas  # noqa: F401  (verify the import before any external acquisition)
    import skyfield
    _require(version('exchange-calendars') == xc.__version__ == '4.13.1', 'calendar version mismatch')
    _require(version('skyfield') == skyfield.__version__ == '1.55', 'Skyfield version mismatch')
    ZoneInfo('Asia/Taipei')


# Expected observation rejections are distinct from execution failures.
# Unknown reasons fail closed as errors, not ordinary abstentions.
_UNRESOLVED_REASONS = frozenset({
    'no_observation', 'stale', 'missing_endpoint', 'duplicate_epoch',
    'source_mismatch', 'off_grid', 'ineligible_endpoint', 'invalid_value',
    'zero_change', 'nonfinite', 'missing_expected_session', 'duplicate_date',
    'invalid_expected_row',
})


def observe_and_cast(*, source, session, audit=False):
    """Single Heaven and Earth cast; caller owns the verified kernel session.

    The returned redacted diagnostic is separate from the in-process cast.
    Assembly success is not a claim of complete reference or presentation.
    """
    from observations import heaven_earth as observed  # lazy: keeps Quantum startup free of market deps
    from astronomy import JPL_DE440S_SHA256, EARTH_SKYFIELD_VERSION
    from iching import cast_from_lines

    summary = dict(status='aborted', source=source, events=[], domains=[],
                   resolved_domains=0, five_domain_http_attempts=0, qrng_logical_attempts=0,
                   qrng_response_validated=False, top_line_validated=False, hexagram_assembled=False,
                   ready_for_production=False, actual_source_use_approved=False,
                   source_policy_review=SOURCE_POLICY_REVIEW)
    phase = 'input'
    formed = None
    try:
        _require(source in QRNG_ENDPOINTS, 'invalid QRNG source')
        phase = 'dependency_preflight'
        check_dependencies()
        _require(session.kernel is not None and session.ts is not None
                     and session.digest == JPL_DE440S_SHA256
                     and session.skyfield_version == EARTH_SKYFIELD_VERSION, 'verified open kernel required')
        # Freeze a single anchor for every observation domain in this cast.
        anchor = _utc(utcnow())
        summary['anchor_utc'] = anchor.isoformat()
        phase = 'casting_time_guard'
        check_casting_time(anchor)
        _LOG.debug("Heaven and Earth common anchor=%s", summary['anchor_utc'])
        phase = 'five_domain_acquisition'
        summary['events'].append(phase)
        records = []
        for domain in _HEAVEN_EARTH_ACQUISITION_DOMAINS:
            _LOG.debug("domain=%s acquisition started", domain)
            try:
                if domain == 'Earth':
                    rows, digest = session.earth_observations(anchor)
                    r = observed.normalize(domain, rows, anchor, digest, 'local_model_candidate')
                    r.update(computed_at=_utc(utcnow()).isoformat(), model_reproduction_verified=False)
                else:
                    summary['five_domain_http_attempts'] += 1
                    r = observed.observe_domain(domain, anchor)
            except Exception as exc:
                debug_failure(domain, exc)
                detail = failure_reason(exc)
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
        completed = _utc(utcnow())
        summary['five_domain_completed_at_utc'] = completed.isoformat()
        summary['resolved_domains'] = sum(r['status'] == 'candidate_resolved' for r in records)
        phase = 'five_domain_preflight'
        summary['events'].append(phase)
        _LOG.debug("Heaven and Earth preflight resolved_domains=%s/5", summary['resolved_domains'])
        _require(summary['five_domain_http_attempts'] == 4 and completed >= anchor,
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
        lines_by_domain = {domain: observed.validate_selected_observation(r, domain, anchor, completed)
                           for r, domain in zip(records, _HEAVEN_EARTH_ACQUISITION_DOMAINS)}
        records_by_domain = dict(zip(_HEAVEN_EARTH_ACQUISITION_DOMAINS, records))
        # Keep lines, selected evidence and audit evidence in the same symbolic order.
        lines = [lines_by_domain[domain] for domain in _HEAVEN_EARTH_DOMAINS]
        records = [records_by_domain[domain] for domain in _HEAVEN_EARTH_DOMAINS]
        before = _utc(utcnow())
        _require(before >= completed, 'preflight chronology')
        summary['preflight_completed_at_utc'] = before.isoformat()
        summary['events'].append('five_domain_preflight_pass')
        # Exactly one QRNG invocation is allowed after all five domains pass.
        phase = 'qrng_acquisition'
        summary['events'].append(phase)
        summary['qrng_logical_attempts'] = 1
        _LOG.debug("Heaven and Earth preflight passed; QRNG acquisition started provider=%s", source)
        sample = acquire_trng_bytes(source)
        after = _utc(utcnow())
        phase = 'qrng_response_validation'
        summary['events'].append(phase)
        transport = transport_label()
        _require(type(sample) is dict and sample['source'] == source
                     and sample['source_endpoint'] == QRNG_ENDPOINTS[source]
                     and sample['source_transport'] == transport
                     and sample['timestamp_semantics'] == _HEAVEN_EARTH_TIMESTAMP_SEMANTICS, 'QRNG identity')
        req, rec = _utc(sample['request_time_utc']), _utc(sample['receive_time_utc'])
        _require(before <= req <= rec <= after, 'QRNG chronology')
        raw = sample['raw_hex']
        # Exact six-digit validation is performed by the shared decoder.
        entropy = top_line_entropy(raw, method=YARROW_TOP_METHOD)
        summary.update(qrng_response_validated=True, qrng_request_time_utc=req.isoformat(),
                       qrng_receive_time_utc=rec.isoformat())
        phase = 'top_line_validation'
        summary['events'].append(phase)
        # All six nibbles contribute to one folded quantum line.
        value = entropy['top_line_value']
        _require(value in (6, 7, 8, 9), 'quantum top-line value')
        summary['top_line_validated'] = True
        summary['events'].append('top_line_validation_pass')
        # Once formed, the hexagram survives later context or output failures.
        phase = 'assembly'
        cast = form_once(anchor, lambda: cast_from_lines(lines + [value], audit=audit))
        cast['method'] = YARROW_TOP_METHOD
        formed = dict(anchor=anchor, sample=sample, cast=cast, records=records)
        summary.update(status='assembled', hexagram_assembled=True)
        summary['events'].append('assembly_pass')
    except Exception as exc:
        debug_failure(phase, exc)
        if summary['qrng_logical_attempts'] == 0:
            _LOG.debug("QRNG acquisition skipped; preflight did not pass")
        summary.update(failure_phase=phase, error_type=type(exc).__name__)
        if phase == 'qrng_acquisition':
            summary['qrng_failure'] = failure_reason(exc)
        summary['events'].append('abort')
    return summary, formed


# ---------------------------------------------------------------------------
# Record projection and recovery record
# ---------------------------------------------------------------------------

_HEAVEN_EARTH_BOUNDARY = 'selected_endpoints_not_full_history_or_independent_provider_authentication'


def project(formed, summary, *, ephemeris, reference, audit, session):
    """Project the already formed cast; never acquire again."""

    context = cast_context(sample=formed['sample'], cast=formed['cast'],
                            cast_time=formed['anchor'], ephemeris_path=ephemeris,
                            reference_file=reference, audit=audit,
                            ephemeris_session=session)
    # Heaven and Earth context is anchored to observation time, not QRNG receipt time.
    context['mode'] = HEAVEN_EARTH_MODE
    context['capture']['cast_time_source'] = 'live_common_five_domain_anchor_not_qrng_receive_time'
    record = present_cast_result(context, audit=audit)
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
                         upstream_contract_version=HEAVEN_EARTH_CONTRACT_VERSION,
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
                         ready_for_production=False, source_policy_review=SOURCE_POLICY_REVIEW,
                         selected_evidence_sha256=digest, domain_evidence=evidence,
                         validation_boundary=_HEAVEN_EARTH_BOUNDARY)
    if audit:
        record['audit']['heaven_earth'] = dict(wood_components=wood['component_requests'], wood_endpoints=wood['endpoints'],
                                     domain_evidence=[{**e, **{k: r[k] for k in ('values', 'deltas', 'signs')}}
                                                      for e, r in zip(evidence, formed['records'])],
                                     entropy=entropy)
    return record


def assembly_only_record(formed):
    """Assembly-only recovery record, not a canonical saved-view record."""
    cast = formed['cast']
    return dict(schema_version='heaven-earth-assembly-only-v0.2', mode=HEAVEN_EARTH_MODE,
                status='presentation_partial', timestamp=iso_utc(formed['anchor']),
                heaven_earth=dict(line_order_version=HEAVEN_EARTH_LINE_ORDER_VERSION,
                         domains_bottom_to_top=[*_HEAVEN_EARTH_DOMAINS, 'Quantum']),
                randomness=dict(source=formed['sample']['source'], raw_hex=formed['sample']['raw_hex'],
                                line_method=cast['method']),
                hexagram={k: cast[k] for k in ('lines_bottom_to_top', 'moving_lines', 'primary', 'relating')},
                ready_for_production=False)


# ---------------------------------------------------------------------------
# No-hexagram outcome
# ---------------------------------------------------------------------------

def no_hexagram_outcome(summary):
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
    outcome = no_hexagram('heaven-earth',
                          'unresolved' if summary['status'] == 'unresolved' else 'error',
                          reasons)
    outcome['anchor_utc'] = summary.get('anchor_utc')
    outcome['qrng_logical_attempts'] = summary['qrng_logical_attempts']
    outcome['failure_phase'] = summary.get('failure_phase')
    outcome['error_type'] = summary.get('error_type')
    return outcome
