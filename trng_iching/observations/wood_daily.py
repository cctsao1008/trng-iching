"""TWSE-only Wood observation and snapshot archive contract (#21).

Shared by the CLI and browser. Select exactly three completed cash closes.
Use actual snapshot retrieval time, never infer official publication time.
"""
import hashlib
import json
import re
from datetime import date, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from trng_iching.iching import line_from_trend
from trng_iching.observations.common import base, epoch, number
from trng_iching.transport import _decode_response, default_fetch, iso, utcnow

from trng_iching.method_profiles import WOOD_DAILY_PROFILE as PROFILE, WOOD_DAILY_SOURCE as SOURCE
SOURCE_URL = "https://openapi.twse.com.tw/v1/indicesReport/MFI94U"
ARCHIVE_URL = "https://cctsao1008.github.io/trng-iching/data/twse_mfi94u_snapshots.json"
ARCHIVE_SCHEMA = "twse-mfi94u-snapshots-v1"
MAX_BYTES = 2 * 1024 * 1024
RETENTION_DAYS = 60
ATTRIBUTION = dict(provider="Taiwan Stock Exchange", dataset="11871: 發行量加權股價報酬指數",
                   dataset_url="https://data.gov.tw/dataset/11871",
                   license="Government Open Data License, version 1.0",
                   license_url="https://data.gov.tw/license")


def utc(value):
    t = epoch(value)
    if t.utcoffset() != timedelta(0):
        raise ValueError("Wood evidence must use UTC")
    return t


def is_sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def schedule(anchor):
    import exchange_calendars as xc
    if anchor.utcoffset() != timedelta(0):
        raise ValueError("Wood anchor must use UTC")
    local = anchor.astimezone(ZoneInfo("Asia/Taipei")).date()
    cal = xc.get_calendar("XTAI", start=str(local - timedelta(days=60)),
                          end=str(local + timedelta(days=40)))
    points = []
    for session in cal.sessions:
        close = cal.session_close(session).to_pydatetime()
        if close <= anchor:
            points.append(dict(kind="cash", day=session.date().isoformat(), time=iso(close)))
    if len(points) < 3:
        raise ValueError("insufficient XTAI calendar history")
    return points[-3:]


def requests(anchor):
    return schedule(anchor), [dict(source="TWSE", url=ARCHIVE_URL, form=None)]


def day_label(value):
    if not isinstance(value, str):
        raise ValueError("invalid TWSE date")
    m = re.fullmatch(r"(\d{3,4})(\d{2})(\d{2})", value.strip())
    if not m:
        m = re.fullmatch(r"(\d{3,4})[-/](\d{1,2})[-/](\d{1,2})", value.strip())
    if not m:
        raise ValueError("unexpected TWSE date format")
    y, mth, d = map(int, m.groups())
    return date(y + (1911 if len(m.group(1)) == 3 else 0), mth, d).isoformat()


def parse_rows(raw):
    rows = _decode_response(SOURCE_URL, dict(status=200, url=SOURCE_URL,
                            content_type="application/json"), raw,
                            max_bytes=65536, parse_float=Decimal)
    if not isinstance(rows, list) or not 0 < len(rows) <= 31:
        raise ValueError("invalid TWSE row array")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not {"Date", "TAIEXTotalReturnIndex"} <= row.keys():
            raise ValueError("unexpected TWSE fields")
        day = day_label(row["Date"])
        v = row["TAIEXTotalReturnIndex"]
        if isinstance(v, bool) or not isinstance(v, (str, int, Decimal)):
            raise ValueError("invalid TWSE index")
        value = number(str(v).replace(",", ""))
        if day in result or value is None or value <= 0:
            raise ValueError("duplicate or invalid TWSE row")
        result[day] = value
    return result


def replay(endpoints, anchor):
    points = schedule(anchor)
    if not isinstance(endpoints, list) or len(endpoints) != 3:
        raise ValueError("Wood endpoint count")
    values = []
    for spec, item in zip(points, endpoints):
        if (set(item) != set(spec) | {"cash", "source_sha256", "source_requested_at_utc", "retrieved_at_utc"}
                or any(item.get(k) != v for k, v in spec.items())
                or not is_sha(item["source_sha256"])):
            raise ValueError("Wood endpoint identity")
        start, end = utc(item["source_requested_at_utc"]), utc(item["retrieved_at_utc"])
        if not (start <= end <= anchor and utc(spec["time"]) <= end
                and end >= anchor - timedelta(days=RETENTION_DAYS)):
            raise ValueError("Wood snapshot chronology")
        value = number(item["cash"])
        if not isinstance(item["cash"], str) or value is None or value <= 0:
            raise ValueError("invalid Wood index")
        values.append(value)
    return line_from_trend(values)


def validate_archive(doc, cutoff):
    """Validate stored source bytes, hashes, dates and chronology without acquisition."""
    if (not isinstance(doc, dict) or set(doc) != {"schema", "dataset", "source_endpoint", "snapshots"}
            or doc["schema"] != ARCHIVE_SCHEMA or doc["dataset"] != 11871
            or doc["source_endpoint"] != SOURCE_URL or not isinstance(doc["snapshots"], list)
            or len(doc["snapshots"]) > 128):
        raise ValueError("Wood archive identity")
    validated = []
    previous = None
    for snapshot in doc["snapshots"]:
        if (not isinstance(snapshot, dict) or set(snapshot) !=
                {"requested_at_utc", "retrieved_at_utc", "sha256", "body_utf8"}):
            raise ValueError("Wood snapshot shape")
        requested, received = utc(snapshot["requested_at_utc"]), utc(snapshot["retrieved_at_utc"])
        if not requested <= received <= cutoff or (previous is not None and received <= previous):
            raise ValueError("Wood archive chronology")
        previous = received
        raw = snapshot["body_utf8"].encode("utf-8")
        if not is_sha(snapshot["sha256"]) or hashlib.sha256(raw).hexdigest() != snapshot["sha256"]:
            raise ValueError("Wood snapshot digest")
        rows = parse_rows(raw)
        if any(d > received.astimezone(ZoneInfo("Asia/Taipei")).date().isoformat() for d in rows):
            raise ValueError("Wood snapshot contains future date")
        validated.append((snapshot, rows, requested, received))
    return validated


def from_archive(anchor, meta, body):
    points, specs = requests(anchor)
    start, end = utc(meta["requested_at"]), utc(meta["received_at"])
    if not anchor <= start <= end:
        raise ValueError("Wood archive receipt chronology")
    doc = _decode_response(ARCHIVE_URL, meta, body, max_bytes=MAX_BYTES)
    selected = {}
    for snapshot, rows, requested, received in validate_archive(doc, end):
        if not anchor - timedelta(days=RETENTION_DAYS) <= received <= anchor:
            continue
        for spec in points:
            if spec["day"] in rows and utc(spec["time"]) <= received:
                selected[spec["day"]] = dict(**spec, cash=str(rows[spec["day"]]),
                    source_sha256=snapshot["sha256"], source_requested_at_utc=iso(requested),
                    retrieved_at_utc=iso(received))
    components = [dict(**specs[0], requested_at=iso(start), received_at=iso(end),
                       sha256=hashlib.sha256(body).hexdigest(), rows=len(doc["snapshots"]))]
    digest = hashlib.sha256(json.dumps(components, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    out = base("Wood", anchor, "request_anchored_snapshot", digest, iso(end))
    out.update(profile=PROFILE, source=SOURCE, horizon=dict(kind="completed_cash_close", count=2),
               component_requests=components, endpoint_times=[s["time"] for s in points],
               age_seconds=(anchor-utc(points[-1]["time"])).total_seconds())
    if any(s["day"] not in selected for s in points):
        return out | dict(reason="missing_expected_session")
    endpoints = [selected[s["day"]] for s in points]
    trend = replay(endpoints, anchor)
    return out | trend | dict(endpoints=endpoints,
                              status="candidate_resolved" if trend["line"] is not None else "incomplete")


def observe(anchor):
    requested = utcnow()
    meta, body = default_fetch()(ARCHIVE_URL, timeout=30, max_bytes=MAX_BYTES)
    return from_archive(anchor, dict(meta, requested_at=iso(requested),
                                    received_at=iso(utcnow())), body)
