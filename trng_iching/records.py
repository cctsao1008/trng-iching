"""Saved casting-record integrity checks; no acquisition or presentation.

These checks verify internal consistency, not independent provider authenticity.
"""
import hashlib
import json
from bisect import bisect_right
from datetime import datetime, timedelta, timezone
from pathlib import Path
from trng_iching.timeutil import parse_iso

from trng_iching.lunisolar import BRANCHES, STEMS, calculate_four_pillars, lookup_hko_date
from trng_iching.iching import cast_from_lines, line_from_trend, cast_from_hex, top_line_entropy, YARROW_METHOD, YARROW_TOP_METHOD
from trng_iching.method_profiles import (
    HEAVEN_EARTH_LINE_ORDER, HEAVEN_EARTH_LINE_ORDER_VERSION, HEAVEN_EARTH_MODE,
    MYRIAD_MODE, SOURCE_POLICY_REVIEW,
)


def heaven_earth_record_domains(m):
    """Return the symbolic line order after checking the record states the current one."""
    if (m.get('line_order_version') != HEAVEN_EARTH_LINE_ORDER_VERSION
            or m.get('domains_bottom_to_top') != list(HEAVEN_EARTH_LINE_ORDER)):
        raise ValueError('Invalid Heaven and Earth line order')
    return HEAVEN_EARTH_LINE_ORDER


def validate_heaven_earth_record(record: dict) -> None:
    """Check saved record consistency, not provider authenticity or finality."""
    import hashlib
    from trng_iching.iching import cast_from_lines, line_from_trend
    from trng_iching.method_profiles import (HEAVEN_EARTH_PROFILES, HEAVEN_EARTH_CONTRACT_VERSION,
        LEGACY_HEAVEN_EARTH_CONTRACT_VERSION, WOOD_COMPOSITE_SOURCE, WOOD_DAILY_PROFILE)
    from trng_iching.transport import QRNG_ENDPOINTS
    from trng_iching.observations.market import wood_requests, replay_wood_composite
    from trng_iching.observations import wood_daily

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def utc(value):
        instant = parse_iso(value)
        require(instant.utcoffset() == timedelta(0), 'Heaven and Earth evidence must use UTC')
        return instant

    require(record.get('schema_version') == '0.5.0' and record.get('mode') == HEAVEN_EARTH_MODE
            and record.get('status') in ('complete', 'partial'), 'Invalid Heaven and Earth record mode/status')
    h, m, sample = record['hexagram'], record['heaven_earth'], record['randomness']
    domains = heaven_earth_record_domains(m)
    wood_index = domains.index('Wood')
    lines = h['lines_bottom_to_top']
    expected = cast_from_lines(lines)
    require(h['moving_lines'] == expected['moving_lines'] and all(
        h[k] == {'number': expected[k]['number'], 'name': expected[k]['display_name']}
        for k in ('primary', 'relating')), 'Inconsistent Heaven and Earth hexagram')
    require(sample['source'] in QRNG_ENDPOINTS, 'Invalid Heaven and Earth QRNG source')
    if 'transport' in sample:
        require(sample['source'] == 'lfdr.de' and sample['transport'] == {
            'method': 'cloudflare_worker_relay_v1',
            'url': 'https://trng-iching-relay.chiacheng-tsao.workers.dev/qrng/lfd',
        } and 'audit' not in record, 'Invalid Heaven and Earth relay transport')
    raw = sample['raw_hex']
    method = YARROW_TOP_METHOD
    require(sample.get('line_method') == method, 'Invalid Heaven and Earth line method')
    entropy = top_line_entropy(raw, method=method)
    require(entropy['top_line_value'] == lines[5] and m['top_line_bits'] == entropy['top_line_bits'],
            'Inconsistent Heaven and Earth top line')
    legacy = m.get('upstream_contract_version') == LEGACY_HEAVEN_EARTH_CONTRACT_VERSION
    require(m['source_kind'] == 'fresh_observation'
            and (legacy or m.get('upstream_contract_version') == HEAVEN_EARTH_CONTRACT_VERSION), 'Invalid Heaven and Earth contract')
    requests = wood_requests if legacy else wood_daily.requests
    replay_wood = replay_wood_composite if legacy else wood_daily.replay
    require(all(m[k] is False for k in ('actual_source_use_approved', 'ready_for_production'))
            and m['source_policy_review'] == SOURCE_POLICY_REVIEW
            and 'ready_for_cast' not in m, 'Invalid Heaven and Earth release flags')
    require(type(m['five_domain_http_attempts']) is int and m['five_domain_http_attempts'] == 4
            and type(m['qrng_logical_attempts']) is int and m['qrng_logical_attempts'] == 1,
            'Invalid Heaven and Earth logical acquisition count')
    require(type(m.get('component_http_attempts')) is int
            and m['component_http_attempts'] == 3 + len(requests(utc(m['request_anchor_utc']))[1]),
            'Invalid component acquisition count')
    require(m['network_count_semantics'] == 'logical_interface_invocations_not_packet_count'
            and m['validation_boundary'] == 'selected_endpoints_not_full_history_or_independent_provider_authentication',
            'Invalid Heaven and Earth evidence boundary')
    require(m['events'] == ['five_domain_acquisition','five_domain_preflight','five_domain_preflight_pass',
                            'qrng_acquisition','qrng_response_validation','top_line_validation',
                            'top_line_validation_pass','assembly_pass'], 'Invalid Heaven and Earth event order')
    anchor = utc(m['request_anchor_utc'])
    timestamp = datetime.fromisoformat(record['timestamp'])
    require(timestamp.utcoffset() == timedelta(hours=8) and timestamp == anchor
            and m['timestamp_semantics'] == 'live_common_five_domain_anchor_not_qrng_receive_time'
            and anchor <= utc(m['preflight_completed_at_utc']) <= utc(m['qrng_request_time_utc']) <= utc(m['qrng_receive_time_utc']),
            'Invalid Heaven and Earth anchor or chronology')
    # Verify selected evidence consistency; the digest is not source authentication.
    evidence = m['domain_evidence']
    require(isinstance(evidence, list) and len(evidence) == 5, 'Invalid Heaven and Earth domain evidence')
    digest = hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
    require(digest == m['selected_evidence_sha256'], 'Heaven and Earth selected evidence digest mismatch')
    for i, (domain, e) in enumerate(zip(domains[:5], evidence)):
        source = WOOD_COMPOSITE_SOURCE if legacy and domain == 'Wood' else HEAVEN_EARTH_PROFILES[domain][0]
        require(e['domain'] == domain and e['source'] == source
                and e['status'] == 'candidate_resolved' and utc(e['anchor']) == anchor
                and type(e['line']) is int and e['line'] == lines[i], 'Heaven and Earth selected evidence mismatch')
        times = [utc(t) for t in e['endpoint_times']]
        require(len(times) == 3 and times[0] < times[1] < times[2] <= anchor, 'Heaven and Earth endpoint order')
        sha = e['input_sha256']
        require(isinstance(sha, str) and len(sha) == 64 and all(c in '0123456789abcdef' for c in sha),
                'Heaven and Earth evidence hash shape')
        if domain == 'Wood' and not legacy:
            require(e.get('wood_profile') == WOOD_DAILY_PROFILE and e.get('wood_attribution') == wood_daily.ATTRIBUTION
                    and [x['time'] for x in e['wood_endpoints']] == e['endpoint_times'], 'Wood daily record identity')
            require(replay_wood(e['wood_endpoints'], anchor)['line'] == e['line'], 'Wood daily record replay')
        if domain != 'Wood':
            cadence, cap = HEAVEN_EARTH_PROFILES[domain][2:4]
            require(times[1]-times[0] == times[2]-times[1] == timedelta(minutes=30), 'Heaven and Earth horizon mismatch')
            require(all(t.microsecond == 0 and int(t.timestamp()) % cadence == 0 for t in times),
                    'Heaven and Earth native grid mismatch')
            age = (anchor-times[-1]).total_seconds()
            require(age < cap if domain == 'Earth' else age <= cap, 'Heaven and Earth endpoint freshness')
        if domain == 'Earth':
            from trng_iching.astronomy import JPL_DE440S_SHA256
            require(sha == JPL_DE440S_SHA256, 'Heaven and Earth Earth kernel mismatch')
    if record['status'] == 'complete':
        require(record.get('calendar') is not None and record.get('solar_term') is not None
                and isinstance(record.get('ganzhi'), dict) and all(record['ganzhi'].get(k) for k in ('year','month','day','hour')),
                'Complete Heaven and Earth record lacks reference context')
    # Optional audit fields must agree with the compact record and trend calculation.
    if 'audit' in record:
        audit = record['audit']
        require(audit['cast']['lines_bottom_to_top'] == lines and audit['cast']['moving_lines'] == h['moving_lines']
                and audit['randomness']['raw_hex'] == raw and audit['randomness']['source'] == sample['source']
                and utc(audit['capture']['cast_time_utc']) == anchor
                and audit['capture']['cast_time_source'] == m['timestamp_semantics']
                and utc(audit['randomness']['request_time_utc']) == utc(m['qrng_request_time_utc'])
                and utc(audit['randomness']['receive_time_utc']) == utc(m['qrng_receive_time_utc'])
                and audit['randomness']['source_endpoint'] == QRNG_ENDPOINTS[sample['source']]
                and audit['randomness']['source_transport'] in ('windows_powershell_system_proxy', 'python_urllib')
                and audit['randomness']['timestamp_semantics'] == 'client request and reception, not TRNG hardware generation',
                'Heaven and Earth audit mismatch')
        for k in ('primary','relating'):
            require(audit['cast'][k]['number'] == expected[k]['number']
                    and audit['cast'][k]['display_name'] == expected[k]['display_name'], 'Heaven and Earth audit hexagram mismatch')
        ae = audit['heaven_earth']['domain_evidence']
        require(len(ae) == 5, 'Heaven and Earth audit domain count')
        for e, a in zip(evidence, ae):
            require(all(a[k] == e[k] for k in e), 'Heaven and Earth audit selected evidence mismatch')
            trend = line_from_trend(a['values'])
            require(trend['line'] == a['line'] and trend['deltas'] == a['deltas']
                    and list(trend['signs']) == list(a['signs']), 'Heaven and Earth audit trend mismatch')
        components = audit['heaven_earth']['wood_components']
        endpoints = audit['heaven_earth']['wood_endpoints']
        schedule, specs = requests(anchor)
        require(len(components) == len(specs)
                and all(all(item.get(k) == v for k, v in spec.items())
                        and anchor <= utc(item['requested_at']) <= utc(item['received_at'])
                        <= utc(m['preflight_completed_at_utc'])
                        for spec, item in zip(specs, components)), 'Wood component audit')
        digest = hashlib.sha256(json.dumps(components, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        require(digest == evidence[wood_index]['input_sha256']
                and [e['time'] for e in endpoints] == evidence[wood_index]['endpoint_times'],
                'Wood endpoint audit')
        if not legacy:
            require(endpoints == evidence[wood_index]['wood_endpoints'], 'Wood daily audit mismatch')
        trend = replay_wood(endpoints, anchor)
        require(all(json.dumps(trend[k]) == json.dumps(ae[wood_index][k])
                    for k in ('line', 'values', 'deltas', 'signs')), 'Wood composite replay')
        require(audit['heaven_earth']['entropy'] == entropy
                and audit['cast']['method'] == method, 'Heaven and Earth audit entropy or method mismatch')


def validate_myriad_record(record):
    """Replay the reported block means and shared assembly; no network I/O."""
    from trng_iching.method_profiles import MYRIAD_ORDER, MYRIAD_PROFILE, MYRIAD_PRODUCTS, MYRIAD_MIN_COVERAGE_PERCENT
    from trng_iching.observations.myriad import myriad_window, valid_block_coverage

    if record.get('schema_version') != '0.4.0' or record.get('mode') != MYRIAD_MODE or 'randomness' in record:
        raise ValueError('Invalid Myriad Phenomena profile')
    p = record['myriad_phenomena']
    if (p.get('profile') != MYRIAD_PROFILE
            or p.get('experimental') is not True
            or p.get('min_block_coverage_percent') != MYRIAD_MIN_COVERAGE_PERCENT
            or p.get('domains_bottom_to_top') != list(MYRIAD_ORDER)):
        raise ValueError('Invalid Myriad Phenomena profile')
    anchor = parse_iso(p['request_anchor_utc'])
    start, end = myriad_window(anchor)
    if (datetime.fromisoformat(record['timestamp']) != anchor
            or parse_iso(p['window_start_utc']) != start
            or parse_iso(p['window_end_utc']) != end
            or p.get('block_seconds') != 1800 or p.get('fixed_lag_seconds') != 1800):
        raise ValueError('Invalid Myriad Phenomena window')
    evidence = p['domain_evidence']
    if [item['domain'] for item in evidence] != list(MYRIAD_ORDER):
        raise ValueError('Invalid Myriad Phenomena domain order')
    lines = []
    for item in evidence:
        source, unit, step = MYRIAD_PRODUCTS[item['domain']]
        trend = line_from_trend(item['values'])
        if (item.get('source') != source or item.get('unit') != unit
                or item.get('cadence_seconds') != step
                or not valid_block_coverage(item, step)
                or item.get('status') != 'candidate_resolved'
                or trend['line'] is None or trend['line'] != item['line']
                or trend['deltas'] != item['deltas'] or list(trend['signs']) != list(item['signs'])):
            raise ValueError('Invalid Myriad Phenomena domain evidence')
        lines.append(trend['line'])
    expected = cast_from_lines(lines)
    actual = record['hexagram']
    if (actual['lines_bottom_to_top'] != lines
            or actual['moving_lines'] != expected['moving_lines']
            or any(actual[k] != dict(number=expected[k]['number'], name=expected[k]['display_name'])
                   for k in ('primary', 'relating'))):
        raise ValueError('Inconsistent Myriad Phenomena hexagram')


def validate_web_myriad_record(record):
    """Read-only replay for the separate Oulu Web research record.

    Calendar context is optional presentation data; the embedded assembly is
    replayed exactly. No provider is contacted and no native profile is changed.
    """
    from trng_iching.observations.myriad import assemble_oulu_candidate

    if (record.get('schema_version') != 'myriad-web-research-record-v0.1'
            or record.get('mode') != 'web_myriad_phenomena_research'
            or 'randomness' in record or record.get('status') not in ('complete', 'partial')):
        raise ValueError('Invalid Web Myriad research record')
    assembly = record['myriad_web_research']
    anchor = parse_iso(assembly['request_anchor_utc'])
    replay = assemble_oulu_candidate(anchor, assembly['channel_evidence'])
    expected = json.loads(json.dumps(replay, default=str, allow_nan=False))
    if (expected != assembly or replay['hexagram_formed'] is not True
            or record['hexagram'] != replay['hexagram']
            or validate_record_timestamp(record['timestamp']) != anchor):
        raise ValueError('Inconsistent Web Myriad research assembly')
    validate_record_lunar(record.get('calendar'))
    pillars = record.get('ganzhi')
    # Day and hour need no ephemeris, so a Web research record always states them.
    if not isinstance(pillars, dict) or pillars.get('day') is None or pillars.get('hour') is None:
        raise ValueError('Invalid Web Myriad calendar context')
    validate_record_context(record)
    errors = record.get('errors', [])
    if not isinstance(errors, list) or any(not isinstance(e,dict) for e in errors):
        raise ValueError('Invalid Web Myriad context errors')
    term = record.get('solar_term')
    complete = bool(record.get('calendar') and term and all(pillars.values()) and not errors)
    if (record['status'] == 'complete') != complete:
        raise ValueError('Inconsistent Web Myriad context status')


def validate_quantum_record(record):
    h = record['hexagram']
    lines = h['lines_bottom_to_top']
    sample = record["randomness"]
    if (record.get("schema_version") != "0.5.0" or sample.get("line_method") != YARROW_METHOD
            or record.get("mode") not in ("live_trng_cast", "manual_reference_cast")):
        raise ValueError("Invalid Quantum record schema or line method")
    # Optional transport metadata for a Web LfD sample. Legacy direct
    # records remain valid; this is provenance, not entropy authentication.
    if "transport" in sample:
        if (record["mode"] != "live_trng_cast" or sample.get("source") != "lfdr.de"
                or sample["transport"] != {
                    "method": "cloudflare_worker_relay_v1",
                    "url": "https://trng-iching-relay.chiacheng-tsao.workers.dev/qrng/lfd",
                }):
            raise ValueError("Invalid Quantum relay transport")
    method = YARROW_METHOD
    expected = cast_from_hex(sample["raw_hex"], method=method)
    if "audit" in record:
        audit = record["audit"]
        if (audit["cast"] != cast_from_hex(sample["raw_hex"], method=method, audit=True)
                or audit["randomness"]["raw_hex"] != sample["raw_hex"]
                or audit["randomness"]["source"] != sample["source"]):
            raise ValueError("Inconsistent Quantum audit")
    if (lines != expected["lines_bottom_to_top"]
            or h["moving_lines"] != expected["moving_lines"]
            or any(h[k] != {"number": expected[k]["number"],
                            "name": expected[k]["display_name"]}
                   for k in ("primary", "relating"))):
        raise ValueError("Inconsistent cast record")

def validate_no_hexagram(outcome):
    if (not isinstance(outcome, dict)
            or outcome.get('schema_version') != 'cast-outcome-v1'
            or outcome.get('hexagram_formed') is not False
            or outcome.get('status') not in ('unresolved', 'error')
            or 'hexagram' in outcome
            or not isinstance(outcome.get('reasons'), list)
            or not outcome['reasons']):
        raise ValueError('Invalid no-hexagram outcome')
    if outcome.get('method') not in {'heaven-earth', 'mph', 'quantum'}:
        raise ValueError('Unknown outcome method')


# ---------------------------------------------------------------------------
# Fields every reader of a saved cast record must check (used by Human View)
# ---------------------------------------------------------------------------

def validate_cast_schema(record):
    """Recognize existing cast records and the separate Web research record."""
    if not isinstance(record, dict) or record.get("schema_version") not in ("0.4.0", "0.5.0", "myriad-web-research-record-v0.1", "heaven-earth-web-fixture-record-v0.1"):
        raise ValueError("Unsupported Human View cast record schema")
    if ((record.get("schema_version") == "myriad-web-research-record-v0.1")
            != (record.get("mode") == "web_myriad_phenomena_research")):
        raise ValueError("Web Myriad research schema/mode mismatch")
    if ((record.get("schema_version") == "heaven-earth-web-fixture-record-v0.1")
            != (record.get("mode") == "web_heaven_earth_fixture")):
        raise ValueError("Web Heaven and Earth fixture schema/mode mismatch")


def validate_record_timestamp(stamp):
    """Return the cast instant, or None; it must be ISO 8601 at the UTC+08:00 reference offset."""
    if stamp is None:
        return None
    if not isinstance(stamp, str):
        raise ValueError("Invalid cast timestamp: expected an ISO 8601 string")
    instant = parse_iso(stamp)
    if instant.utcoffset() != timedelta(hours=8):
        raise ValueError("Cast timestamp must use the UTC+08:00 reference offset")
    return instant


def validate_record_lunar(calendar):
    """Return the lunar date object, or None; every field must be in range."""
    if calendar is None:
        return None
    if not isinstance(calendar, dict) or not isinstance(calendar.get("lunar"), dict):
        raise ValueError("Invalid calendar: expected a lunar object")
    lunar = calendar["lunar"]
    for key, low, high in (("year", 1900, 2100), ("month", 1, 12), ("day", 1, 30)):
        value = lunar.get(key)
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"Invalid lunar {key}: expected integer in {low}..{high}")
    if type(lunar.get("is_leap_month")) is not bool:
        raise ValueError("Invalid lunar leap-month flag: expected boolean")
    return lunar


# ---------------------------------------------------------------------------
# Calendar context (solar term and four pillars) checked against the instant
# ---------------------------------------------------------------------------

SOLAR_TERM_NAMES = (
    "春分", "清明", "穀雨", "立夏", "小滿", "芒種", "夏至", "小暑", "大暑", "立秋", "處暑", "白露",
    "秋分", "寒露", "霜降", "立冬", "小雪", "大雪", "冬至", "小寒", "大寒", "立春", "雨水", "驚蟄",
)  # Skyfield almanac_east_asia.SOLAR_TERMS_ZHT order; index = floor(sun longitude / 15)
_SEXAGENARY = frozenset(STEMS[i % 10] + BRANCHES[i % 12] for i in range(60))
_SOLAR_TABLE_PATH = Path(__file__).resolve().parents[1] / "web" / "solar_terms.json"
_SOLAR_TABLE_SHA256 = "d0a9042959d843ffbe4216843b6d97afb0e4437527b8116a8cf2fb128f92487e"
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_solar_table = None


def _solar_table_index():
    """Load the pinned Web solar-term table once; any mismatch fails closed."""
    global _solar_table
    if _solar_table is None:
        raw = _SOLAR_TABLE_PATH.read_bytes()
        if hashlib.sha256(raw).hexdigest() != _SOLAR_TABLE_SHA256:
            raise ValueError("Solar-term table digest mismatch")
        table = json.loads(raw)
        if table.get("schema") != "trng-iching-web-solar-terms-v1":
            raise ValueError("Unsupported solar-term table schema")
        lo, hi = (int((parse_iso(s) - _EPOCH) // timedelta(milliseconds=1)) for s in table["range_utc"])
        bounds = table["boundaries"]
        _solar_table = (lo, hi, [b[0] for b in bounds], bounds, table["initial"])
    return _solar_table


def _solar_buckets(ms):
    """(term index, rounded-longitude bucket) at epoch ms, or None outside the table.

    Mirrors lookup() in web/solar_terms_build.py and the Web page.
    """
    lo, hi, starts, bounds, initial = _solar_table_index()
    if not lo <= ms < hi:
        return None
    i = bisect_right(starts, ms) - 1
    term = bounds[i][1] if i >= 0 else initial["term_index"]
    pillar = bounds[i][1] if i >= 0 else initial["pillar_bucket"]
    if i + 1 < len(bounds) and bounds[i + 1][0] - bounds[i + 1][2] <= ms:
        pillar = bounds[i + 1][1]
    return term, pillar


def validate_record_context(record):
    """Check the stored lunar date, solar term and pillars against the timestamp; offline.

    A null calendar, pillar or term is not a claim and is accepted. The lunar
    date must equal the local HKO reference for the UTC+08:00 civil date; a
    reference that cannot resolve that date fails closed. Day and hour are
    recomputed directly. Year, month and solar term use the pinned 1900-2101
    table; outside it they cannot be checked offline and are left unverified.
    """
    lunar = validate_record_lunar(record.get("calendar"))
    if lunar is not None:
        instant = validate_record_timestamp(record.get("timestamp"))
        if instant is None:
            raise ValueError("Calendar context without a cast timestamp")
        expected = lookup_hko_date(day=instant.date())["lunar"]
        if any(lunar[k] != expected[k] for k in ("year", "month", "day", "is_leap_month")):
            raise ValueError("Lunar date does not match the cast timestamp")
    pillars, term = record.get("ganzhi"), record.get("solar_term")
    if pillars is not None and (not isinstance(pillars, dict)
                                or set(pillars) != {"year", "month", "day", "hour"}):
        raise ValueError("Invalid four pillars: expected year, month, day and hour")
    claimed = {k: v for k, v in (pillars or {}).items() if v is not None}
    if any(not isinstance(v, str) or v not in _SEXAGENARY for v in claimed.values()):
        raise ValueError("Invalid four pillars: expected sexagenary pairs")
    if term is not None and term not in SOLAR_TERM_NAMES:
        raise ValueError("Invalid solar term")
    if not claimed and term is None:
        return
    instant = validate_record_timestamp(record.get("timestamp"))
    if instant is None:
        raise ValueError("Calendar context without a cast timestamp")
    base = calculate_four_pillars(cast_time_utc=instant, sun_longitude_degrees=None)
    hours = {base["hour"]}
    if record.get("schema_version") in ("0.4.0", "0.5.0") and instant.hour == 23:
        # Records saved under the documented ..._v1 convention took the late-Zi
        # hour stem from the current day rather than the next.
        hours.add(STEMS[2 * (STEMS.index(base["day"][0]) % 5) % 10] + BRANCHES[0])
    if claimed.get("day", base["day"]) != base["day"] or claimed.get("hour", base["hour"]) not in hours:
        raise ValueError("Four pillars do not match the cast timestamp")
    if term is None and "year" not in claimed and "month" not in claimed:
        return
    us = (instant - _EPOCH) // timedelta(microseconds=1)
    found = [_solar_buckets(us // 1000), _solar_buckets(-(-us // 1000))]
    if None in found:
        return
    # The table resolves milliseconds. Within the millisecond holding a crossing, a
    # microsecond instant may be on either side, and the rounded-longitude (pillar)
    # crossing can fall up to ~0.1 ms before the term crossing, so the term and
    # pillar buckets are taken independently from the two neighbouring milliseconds.
    for term_index, bucket in {(t, b) for t, _ in found for _, b in found}:
        # Only the 15-degree bucket of the rounded longitude enters the pillars.
        solar = calculate_four_pillars(cast_time_utc=instant, sun_longitude_degrees=bucket * 15 + 7.5)
        if (term in (None, SOLAR_TERM_NAMES[term_index])
                and claimed.get("year", solar["year"]) == solar["year"]
                and claimed.get("month", solar["month"]) == solar["month"]):
            return
    raise ValueError("Solar term or year/month pillars do not match the cast timestamp")
