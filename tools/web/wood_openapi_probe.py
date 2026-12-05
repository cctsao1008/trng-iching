"""One-shot official Wood OpenAPI coverage probe (#21/#27), not a cast.

Run from the repository root: python -m tools.web.wood_openapi_probe
No market prices are written to disk or printed. No QRNG, retries, fallback,
legacy report endpoints, live record writer, or source-contract migration.
"""
import argparse
import csv
import io
import json
import re
import ssl
import sys
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from urllib.request import HTTPSHandler, HTTPRedirectHandler, Request, build_opener

from trng_iching.observations.market import wood_schedule

CSV_URL = "https://www.taifex.com.tw/data_gov/taifex_open_data.asp?data_name=DailyMarketReportFut"
ORIGIN = "https://cctsao1008.github.io"
LIMIT = 16 * 1024 * 1024
ENDPOINTS = {
    "TWSE": "https://openapi.twse.com.tw/v1/indicesReport/MFI94U",
    "TAIFEX": "https://openapi.taifex.com.tw/v1/DailyMarketReportFut",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url, twse_compat_tls=False):
    if url not in ENDPOINTS.values():
        raise ValueError("unexpected endpoint")
    ctx = ssl.create_default_context()
    if url == ENDPOINTS["TWSE"] and twse_compat_tls:
        # Explicit diagnostic only: relax strict RFC 5280 checks, not CA or
        # hostname validation. Never use this as a production TLS policy.
        ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT
        print("TLS: TWSE diagnostic compatibility (X509_STRICT off; CA/hostname verification on)")
    if ctx.verify_mode != ssl.CERT_REQUIRED or not ctx.check_hostname:
        raise ValueError("TLS verification must remain enabled")
    req = Request(url, headers={"Accept": "application/json",
                                "Origin": ORIGIN,
                                "Cache-Control": "no-cache"})
    with build_opener(NoRedirect(), HTTPSHandler(context=ctx)).open(req, timeout=30) as res:
        if res.status != 200 or res.geturl() != url:
            raise ValueError("unexpected response identity")
        print("HTTP:", res.status, "Content-Type:", res.headers.get("Content-Type"))
        print("Access-Control-Allow-Origin:", res.headers.get("Access-Control-Allow-Origin", "(absent)"))
        mime = res.headers.get_content_type()
        if mime != "application/json" and not (
                url == ENDPOINTS["TAIFEX"] and mime == "application/octet-stream"):
            raise ValueError("unexpected content type")
        if mime == "application/octet-stream":
            print("MIME: binary-labeled response; validating UTF-8 JSON body")
        body = res.read(LIMIT + 1)
    if not 0 < len(body) <= LIMIT:
        raise ValueError("invalid response size")
    rows = json.loads(body.decode("utf-8-sig"), parse_float=Decimal)
    if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) for r in rows):
        raise ValueError("expected nonempty JSON row array")
    print("Rows:", len(rows), "Bytes:", len(body), "Fields:", sorted(set().union(*(r.keys() for r in rows))))
    return rows


def fetch_taifex_csv():
    """Probe the designated OGDL dataset 11319 CSV, not the legacy download."""
    req = Request(CSV_URL, headers={"Accept": "text/csv, application/octet-stream",
                                   "Origin": ORIGIN, "Cache-Control": "no-cache"})
    with build_opener(NoRedirect(), HTTPSHandler(context=ssl.create_default_context())).open(req, timeout=30) as res:
        if res.status != 200 or res.geturl() != CSV_URL:
            raise ValueError("unexpected CSV response identity")
        print("HTTP:", res.status, "Content-Type:", res.headers.get("Content-Type"))
        print("Access-Control-Allow-Origin:", res.headers.get("Access-Control-Allow-Origin", "(absent)"))
        body = res.read(LIMIT + 1)
    if not 0 < len(body) <= LIMIT:
        raise ValueError("invalid CSV response size")
    try:
        text = body.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = body.decode("cp950")
    reader = csv.reader(io.StringIO(text), strict=True)
    header = [v.strip() for v in next(reader, [])]
    print("CSV fields:", header, "Bytes:", len(body))
    # The portal documents these Chinese labels. Permit the explicit legacy
    # date/header spelling, but do not infer columns from their position.
    aliases = {
        "Date": ("日期", "交易日期", "Date"),
        "Contract": ("契約代號", "Contract"),
        "ContractMonth(Week)": ("到期月份(週別)", "ContractMonth(Week)"),
        "TradingSession": ("交易時段", "TradingSession"),
        "Last": ("最後成交價", "收盤價", "Last"),
        "Volume": ("合計成交量", "成交量", "Volume"),
    }
    positions = {}
    for field, names in aliases.items():
        matches = [i for i, name in enumerate(header) if name in names]
        if len(matches) != 1:
            raise ValueError("CSV field mapping needs review: " + field)
        positions[field] = matches[0]
    rows = []
    for raw in reader:
        if not raw or not any(v.strip() for v in raw):
            continue
        if len(raw) != len(header):
            raise ValueError("CSV row length mismatch")
        rows.append({field: raw[i].strip() for field, i in positions.items()})
    if not rows:
        raise ValueError("empty CSV")
    print("Rows:", len(rows))
    return rows


def day_label(value):
    s = str(value).strip()
    if re.fullmatch(r"\d{7,8}", s):
        y, m, d = int(s[:-4]), int(s[-4:-2]), int(s[-2:])
    else:
        mobj = re.fullmatch(r"(\d{2,4})[-/](\d{1,2})[-/](\d{1,2})", s)
        if not mobj:
            raise ValueError("unrecognized date label")
        y, m, d = map(int, mobj.groups())
    if y < 1911:
        y += 1911
    return date(y, m, d).isoformat()


def positive(value):
    try:
        v = Decimal(str(value).replace(",", "").strip())
        return v.is_finite() and v > 0
    except (InvalidOperation, ValueError):
        return False


def cash_coverage(rows, needed):
    # Candidate mapping from published OpenAPI inventory; not a source migration.
    fields = {"Date", "TAIEXTotalReturnIndex"}
    if any(not fields <= r.keys() for r in rows):
        raise ValueError("TWSE candidate field mapping needs review")
    days = [day_label(r["Date"]) for r in rows]
    counts = Counter(days)
    valid = {d for d, r in zip(days, rows) if positive(r["TAIEXTotalReturnIndex"])}
    print("TWSE Dates:", len(counts), "Range:", min(counts), max(counts))
    for d in sorted(needed):
        print("CASH", d, "unique positive row" if counts[d] == 1 and d in valid else "missing/duplicate/invalid")
    return all(counts[d] == 1 and d in valid for d in needed)


def futures_coverage(rows, needed):
    fields = {"Date", "Contract", "ContractMonth(Week)", "TradingSession", "Last", "Volume"}
    if any(not fields <= r.keys() for r in rows):
        raise ValueError("TAIFEX candidate field mapping needs review")
    selected = [r for r in rows if str(r["Contract"]).strip() == "TX"
                and re.fullmatch(r"\d{6}", str(r["ContractMonth(Week)"]).strip())]
    if not selected:
        raise ValueError("no monthly TX contracts")
    keys = [(day_label(r["Date"]), str(r["ContractMonth(Week)"]).strip(),
             str(r["TradingSession"]).strip()) for r in selected]
    counts = Counter(keys)
    valid = {k for k, r in zip(keys, selected)
             if positive(r["Last"]) and positive(r["Volume"])}
    print("TX monthly trading dates:", sorted({k[0] for k in keys}))
    print("TX session labels:", sorted({k[2] for k in keys}))
    for k in sorted(needed):
        print("TX", *k, "unique positive row" if counts[k] == 1 and k in valid else "missing/duplicate/invalid")
    return all(counts[k] == 1 and k in valid for k in needed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--twse-compat-tls", action="store_true",
                        help="TWSE diagnostic only: relax X509_STRICT while retaining CA and hostname verification")
    parser.add_argument("--taifex-csv-only", action="store_true",
                        help="Probe only the designated dataset 11319 CSV; no OpenAPI calls")
    args = parser.parse_args()
    print("Python:", sys.version.split()[0], "TLS:", ssl.OPENSSL_VERSION)
    anchor = datetime.now(timezone.utc)
    schedule = wood_schedule(anchor)
    cash = {s["day"] for s in schedule}
    futures = set()
    for s in schedule:
        if s["kind"] == "night":
            futures.add((s["day"], s["contract"], "一般"))
            futures.add((s["trade_date"], s["contract"], "盤後"))
    print("Anchor UTC:", anchor.isoformat())
    print("Native schedule:", json.dumps(schedule, ensure_ascii=False))
    results = {}
    sources = {"TAIFEX_CSV": CSV_URL} if args.taifex_csv_only else ENDPOINTS
    for source, url in sources.items():
        print("\n[" + source + "]", url)
        try:
            rows = (fetch_taifex_csv() if source == "TAIFEX_CSV"
                    else fetch(url, twse_compat_tls=args.twse_compat_tls))
            results[source] = (cash_coverage(rows, cash) if source == "TWSE"
                               else futures_coverage(rows, futures))
        except Exception as exc:
            print("UNCONFIRMED:", type(exc).__name__, str(exc))
            results[source] = False
    print("\n[SUMMARY]", json.dumps(results))
    print("Coverage only; price equivalence, publication finality, browser CORS and source migration remain unverified.")
    print("No cast or market data file created.")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
