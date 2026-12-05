"""Explicit offline Heaven and Earth evidence replay, not a live cast writer."""
import json
from datetime import timedelta

from trng_iching.iching import top_line_entropy, cast_from_lines, YARROW_TOP_METHOD
from trng_iching.method_profiles import HEAVEN_EARTH_ACQUISITION_ORDER, HEAVEN_EARTH_LINE_ORDER, HEAVEN_EARTH_LINE_ORDER_VERSION
from trng_iching.observations.heaven_earth import validate_selected_observation
from trng_iching.timeutil import parse_iso, iso_utc

SCHEMA = "heaven-earth-web-fixture-record-v0.1"
MODE = "web_heaven_earth_fixture"

def preflight_observations(stamp, completed_stamp, records):
    """Validate the complete five-domain evidence before requesting entropy."""
    anchor, completed = parse_iso(stamp), parse_iso(completed_stamp)
    if anchor.utcoffset() != timedelta(0) or completed.utcoffset() != timedelta(0) or completed < anchor:
        raise ValueError("fixture chronology")
    order = HEAVEN_EARTH_ACQUISITION_ORDER
    if (not isinstance(records, list) or len(records) != len(order)
            or any(not isinstance(r, dict) or r.get("domain") != domain
                   for r, domain in zip(records, order))):
        raise ValueError("fixture acquisition order")
    # The native validator checks identity, receipt, selected endpoints, QC,
    # Wood schedule/component digests and replays the trend before entropy.
    if len({r.get('contract') for r in records}) != 1:
        raise ValueError('mixed fixture observation contracts')
    lines = {domain: validate_selected_observation(r, domain, anchor, completed, allow_legacy=True)
             for domain, r in zip(order, records)}
    return [lines[d] for d in HEAVEN_EARTH_LINE_ORDER[:-1]]


def assemble_validated_lines(five, raw):
    """Pure top-line fold and six-line assembly; no observation or entropy I/O."""
    if (not isinstance(five, list) or len(five) != 5
            or any(type(v) is not int or v not in (6, 7, 8, 9) for v in five)):
        raise ValueError("invalid preflight lines")
    entropy = top_line_entropy(raw, method=YARROW_TOP_METHOD)
    cast = cast_from_lines(five + [entropy["top_line_value"]])
    h = dict(lines_bottom_to_top=cast["lines_bottom_to_top"], moving_lines=cast["moving_lines"])
    for key in ("primary", "relating"):
        h[key] = dict(number=cast[key]["number"], name=cast[key]["display_name"])
    return dict(hexagram=h, top_line_bits=entropy["top_line_bits"])

def assemble_fixture(stamp, payload):
    # Offline evidence replay only. This is neither an acquisition transaction
    # nor a canonical live casting record. No fabricated provider provenance.
    anchor = parse_iso(stamp)
    doc = json.loads(payload)
    if (not isinstance(doc, dict) or set(doc) != {"fixture_only", "completed_at_utc", "records", "raw_hex"}
            or doc["fixture_only"] is not True):
        raise ValueError("explicit Heaven and Earth fixture required")
    completed = parse_iso(doc["completed_at_utc"])
    records = doc["records"]
    five = preflight_observations(stamp, doc["completed_at_utc"], records)
    by_domain = dict(zip(HEAVEN_EARTH_ACQUISITION_ORDER, records))
    raw = doc["raw_hex"]
    result = assemble_validated_lines(five, raw)
    return dict(schema_version="heaven-earth-web-fixture-result-v0.1",
        status="fixture_assembled", fixture_only=True, anchor_utc=iso_utc(anchor),
        completed_at_utc=iso_utc(completed), line_order_version=HEAVEN_EARTH_LINE_ORDER_VERSION,
        domains_bottom_to_top=list(HEAVEN_EARTH_LINE_ORDER),
        fixture_raw_hex=raw.lower(), line_method=YARROW_TOP_METHOD,
        top_line_bits=result["top_line_bits"], hexagram=result["hexagram"],
        observation_requests=0, qrng_requests=0, ready_for_production=False,
        actual_source_use_approved=False,
        domain_evidence=[{k: by_domain[d][k] for k in ("domain", "source", "unit", "values", "signs", "endpoint_times", "line")}
                         for d in HEAVEN_EARTH_LINE_ORDER[:-1]], fixture_input_json=payload)


def validate_fixture_record(record):
    """Recompute the exported fixture from the original JSON text, offline."""
    from trng_iching.records import validate_record_context, validate_record_timestamp

    if (record.get("schema_version") != SCHEMA or record.get("mode") != MODE
            or record.get("fixture_only") is not True
            or set(record) - {"schema_version", "mode", "status", "fixture_only", "timestamp",
                              "hexagram", "calendar", "solar_term", "ganzhi", "errors", "heaven_earth_fixture"}
            or record.get("status") not in ("partial", "complete")):
        raise ValueError("Invalid Heaven and Earth fixture record")
    result = record["heaven_earth_fixture"]
    if (result.get("fixture_only") is not True or result.get("ready_for_production") is not False
            or result.get("actual_source_use_approved") is not False
            or type(result.get("observation_requests")) is not int or result["observation_requests"] != 0
            or type(result.get("qrng_requests")) is not int or result["qrng_requests"] != 0):
        raise ValueError("Invalid Heaven and Earth fixture boundary")
    replay = json.loads(json.dumps(assemble_fixture(result["anchor_utc"], result["fixture_input_json"]),
                                   ensure_ascii=False, allow_nan=False))
    if (replay != result or record["hexagram"] != replay["hexagram"]
            or validate_record_timestamp(record["timestamp"]) != parse_iso(replay["anchor_utc"])):
        raise ValueError("Inconsistent Heaven and Earth fixture record")
    validate_record_context(record)
    pillars = record.get("ganzhi")
    errors = record.get("errors", [])
    if (not isinstance(pillars, dict) or not pillars.get("day") or not pillars.get("hour")
            or not isinstance(errors, list) or any(not isinstance(e, dict) for e in errors)):
        raise ValueError("Invalid Heaven and Earth fixture context")
    complete = bool(record.get("calendar") and record.get("solar_term") and all(pillars.values()) and not errors)
    if (record["status"] == "complete") != complete:
        raise ValueError("Inconsistent Heaven and Earth fixture context status")
    return replay
