"""Shared canonical Heaven and Earth compact-record projection (no acquisition)."""
import hashlib
import json

from datetime import timedelta, timezone
from trng_iching.iching import top_line_entropy, YARROW_TOP_METHOD
from trng_iching.method_profiles import (
    HEAVEN_EARTH_CONTRACT_VERSION, HEAVEN_EARTH_LINE_ORDER,
    HEAVEN_EARTH_LINE_ORDER_VERSION, HEAVEN_EARTH_MODE, SOURCE_POLICY_REVIEW,
)
from trng_iching.timeutil import parse_iso

_HEAVEN_EARTH_DOMAINS = HEAVEN_EARTH_LINE_ORDER[:-1]
_HEAVEN_EARTH_BOUNDARY = 'selected_endpoints_not_full_history_or_independent_provider_authentication'
TIMESTAMP_SEMANTICS = 'live_common_five_domain_anchor_not_qrng_receive_time'

def compact_provenance(records, summary, raw_hex, line_method):
    """Project native selected evidence in symbolic order; preserve schema 0.5.0."""
    # Compact selected-endpoint provenance, not a source-byte replay artifact.
    keys = ('domain', 'source', 'status', 'anchor', 'endpoint_times', 'input_sha256', 'line')
    evidence = [{k: r[k] for k in keys} for r in records]
    wood = next(r for r in records if r['domain'] == 'Wood')
    from trng_iching.observations.wood_daily import ATTRIBUTION
    evidence[2].update(wood_profile=wood['profile'], wood_endpoints=wood['endpoints'], wood_attribution=ATTRIBUTION)
    component_http_attempts = 3 + len(wood['component_requests'])
    digest = hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(',', ':'),
                                       allow_nan=False).encode()).hexdigest()
    raw = raw_hex
    entropy = top_line_entropy(raw, method=line_method)
    group = entropy['top_line_bits']
    provenance = dict(source_kind='fresh_observation',
                         upstream_contract_version=HEAVEN_EARTH_CONTRACT_VERSION,
                         line_order_version=HEAVEN_EARTH_LINE_ORDER_VERSION,
                         domains_bottom_to_top=[*_HEAVEN_EARTH_DOMAINS, 'Quantum'],
                         request_anchor_utc=summary['anchor_utc'],
                         timestamp_semantics=TIMESTAMP_SEMANTICS,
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
    return provenance, evidence, wood, entropy


def project_browser_formed(formed, summary):
    """Project a successful actual browser transaction, initially with partial context.

    No I/O, no retries, no fixture conversion. This function is deliberately
    not connected to a Worker operation or public cast control until Wood is
    cleared and a real five-domain transaction is available. Provenance checks
    are consistency checks, not independent authentication.
    """
    from trng_iching.observations.heaven_earth import validate_selected_observation
    from trng_iching.heaven_earth_fixture import assemble_validated_lines
    from trng_iching.lunisolar import calculate_four_pillars
    from trng_iching.records import validate_heaven_earth_record, validate_record_context

    def require(ok, message):
        if not ok:
            raise ValueError(message)

    require(summary.get('status') == 'assembled' and summary.get('hexagram_assembled') is True
            and summary.get('actual_source_use_approved') is False
            and summary.get('ready_for_production') is False
            and summary.get('five_domain_http_attempts') == 4
            and summary.get('qrng_logical_attempts') == 1
            and 'fixture_only' not in summary and 'fixture_only' not in formed,
            'not an actual assembled transaction')
    anchor = parse_iso(formed['anchor_utc'])
    completed = parse_iso(summary['five_domain_completed_at_utc'])
    before = parse_iso(summary['preflight_completed_at_utc'])
    require(anchor.utcoffset() == completed.utcoffset() == before.utcoffset() == timedelta(0)
            and anchor == parse_iso(summary['anchor_utc']) <= completed <= before,
            'browser observation chronology')
    records = [json.loads(raw) for raw in formed['records_json']]
    require([r.get('domain') for r in records] == list(_HEAVEN_EARTH_DOMAINS),
            'browser evidence order')
    expected_kinds = {'Water':'request_anchored_observation', 'Earth':'local_model_candidate',
                      'Wood':'request_anchored_snapshot', 'Fire':'request_anchored_observation',
                      'Metal':'request_anchored_observation'}
    for r in records:
        require(r.get('evidence_kind') == expected_kinds[r['domain']], 'non-live evidence kind')
        if r['domain'] in ('Metal','Water','Fire'):
            require(r.get('transport', {}).get('transport') == 'browser_fetch', 'browser observation transport')
    five = [validate_selected_observation(r, d, anchor, completed)
            for r,d in zip(records, _HEAVEN_EARTH_DOMAINS)]
    sample = formed['sample']
    identities = {'trng.info': ('https://api.trng.info/random/bytes?length=3','browser_fetch'),
                  'lfdr.de': ('https://trng-iching-relay.chiacheng-tsao.workers.dev/qrng/lfd','cloudflare_worker_relay_v1')}
    source = sample.get('source')
    require(source in identities and source == summary.get('source')
            and (sample.get('source_endpoint'), sample.get('source_transport')) == identities[source]
            and sample.get('timestamp_semantics') == 'client request and reception, not TRNG hardware generation'
            and sample.get('request_time_utc') == summary.get('qrng_request_time_utc')
            and sample.get('receive_time_utc') == summary.get('qrng_receive_time_utc'), 'browser QRNG identity')
    request, receipt = parse_iso(sample['request_time_utc']), parse_iso(sample['receive_time_utc'])
    require(request.utcoffset() == receipt.utcoffset() == timedelta(0) and before <= request <= receipt,
            'browser QRNG chronology')
    raw = sample['raw_hex']
    cast = assemble_validated_lines(five, raw)
    require(cast == formed['cast'], 'browser assembly mismatch')
    provenance, _, _, _ = compact_provenance(records, summary, raw, YARROW_TOP_METHOD)
    pillars = calculate_four_pillars(cast_time_utc=anchor, sun_longitude_degrees=None)
    randomness = dict(source=source, raw_hex=raw, line_method=YARROW_TOP_METHOD)
    if source == 'lfdr.de':
        randomness['transport'] = dict(method=identities[source][1], url=identities[source][0])
    record = dict(schema_version='0.5.0', mode=HEAVEN_EARTH_MODE, status='partial',
                  timestamp=anchor.astimezone(timezone(timedelta(hours=8))).isoformat(),
                  randomness=randomness, hexagram=cast['hexagram'], calendar=None,
                  solar_term=None, ganzhi={k:pillars[k] for k in ('year','month','day','hour')},
                  errors=[dict(component='calendar',error='reference_unavailable'),
                          dict(component='astronomy',error='reference_unavailable')],
                  heaven_earth=provenance)
    validate_heaven_earth_record(record)
    validate_record_context(record)
    return record
