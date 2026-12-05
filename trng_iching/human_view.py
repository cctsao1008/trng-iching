"""Render saved cast and no-hexagram outcomes; delegate integrity checks to records."""
import json
import logging
from datetime import timezone
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from statistics import mean

from trng_iching.iching import MOVING, YANG, line_from_trend
from trng_iching.lunisolar import BRANCHES, STEMS
from trng_iching.display_text import DATA, display_width, indented, line_name, readable_url, variant_rows
from trng_iching.method_profiles import HEAVEN_EARTH_MODE, HEAVEN_EARTH_PROFILES, MYRIAD_MODE
from trng_iching.traditions_view import reference_rows
from trng_iching.traditions import TRADITIONS
from trng_iching.records import (
    heaven_earth_record_domains, validate_cast_schema, validate_heaven_earth_record,
    validate_myriad_record, validate_web_myriad_record, validate_no_hexagram, validate_quantum_record,
    validate_record_context, validate_record_lunar, validate_record_timestamp,
)

_LOG = logging.getLogger(__name__)



# ---------------------------------------------------------------------------
# Local classical text and calendar presentation
# ---------------------------------------------------------------------------

def _classical_rows(h):
    corpus = json.loads((DATA / "zhouyi.json").read_text(encoding="utf-8"))
    sources = json.loads((DATA / "zhouyi_sources.json").read_text(encoding="utf-8"))
    if corpus["schema_version"] != "0.1.0":
        raise ValueError("Unsupported classical text schema")
    records = corpus["hexagrams"]
    pages = sources["pages"]
    if len(records) != 64 or len(pages) != 64:
        raise ValueError("Incomplete classical text corpus")
    def lookup(number):
        record, source = records[number-1], pages[number-1]
        if record["number"] != number or source["number"] != number or record["name"] != source["name"]:
            raise ValueError("Classical text identity mismatch")
        return record, source

    primary, primary_source = lookup(h["primary"]["number"])
    relating, relating_source = lookup(h["relating"]["number"])
    # Each passage is followed by its own commentary: 彖 and 大象 after a judgment,
    # 小象 after a line (including 用九/用六).
    def judgment(prefix, entry):
        return [*indented(prefix, entry['judgment']),
                *indented("    彖：", entry['tuan']), *indented("    象：", entry['image'])]

    rows = ["", "Classical Text / 周易",
            *judgment(f"本卦 {primary['number']:02d} {primary['name']}：", primary)]
    for position in h["moving_lines"]:
        line = primary["lines"][position-1]
        if line["position"] != position:
            raise ValueError("Classical line position mismatch")
        rows.extend(indented(f"{line['label']}：", line['text']))
        rows.extend(variant_rows(line))
        rows.extend(indented("    象：", primary['line_images'][position-1]))
    if len(h["moving_lines"]) == 6 and primary["special_line"] is not None:
        special = primary["special_line"]
        rows.extend(indented(f"{special['label']}：", special['text']))
        rows.extend(variant_rows(special))
        rows.extend(indented("    象：", special['image']))
    if relating["number"] != primary["number"]:
        rows.extend(judgment(f"之卦 {relating['number']:02d} {relating['name']}：", relating))
    rows.append("出處：維基文庫《周易》")
    shown = [(primary, primary_source)]
    if relating["number"] != primary["number"]:
        shown.append((relating, relating_source))
    width = max(display_width(entry["name"]) for entry, _ in shown)
    for entry, source in shown:
        pad = " " * (width - display_width(entry["name"]))
        rows.append(f"  {entry['name']}{pad} {readable_url(source['url'])}")
    return rows


def _calendar_rows(record: dict) -> list[str]:
    """Present the civil and lunar dates without changing the cast record."""
    rows = []
    instant = validate_record_timestamp(record.get("timestamp"))
    if instant is not None:
        weekday = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")[instant.weekday()]
        rows.append(f"Gregorian    : {instant:%Y-%m-%d} ({weekday})")
    lunar = validate_record_lunar(record.get("calendar"))
    if lunar is not None:
        # Lunar year follows the lunar new year, not the solar Li Chun boundary.
        year_index = lunar["year"] - 1984
        year = STEMS[year_index % 10] + BRANCHES[year_index % 12]
        month = ("正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二")[lunar["month"] - 1]
        day = (
            "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
            "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
            "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十",
        )[lunar["day"] - 1]
        leap = "閏" if lunar["is_leap_month"] else ""
        rows.append(f"Lunar        : {year}年{leap}{month}月{day}")
    if instant is not None:
        utc = instant.astimezone(timezone.utc)
        rows.append(f"UTC Time     : {utc:%Y-%m-%d %H:%M:%S} (UTC+00:00)")
        rows.append(f"Local Time   : {instant:%Y-%m-%d %H:%M:%S} (UTC+08:00)")
    else:
        rows.append("UTC Time     : not provided")
        rows.append("Local Time   : not provided")
    if record.get("solar_term"):
        rows.append(f"Solar term   : {record['solar_term']}")
    pillars = record.get("ganzhi")
    if pillars:
        rows.append("Four pillars : " + " ".join(
            pillars.get(key) or "-"
            for key in ("year", "month", "day", "hour")
        ))
    return rows


_HEAVEN_EARTH_LABELS = {'Metal': '金', 'Wood': '木', 'Water': '水', 'Fire': '火', 'Earth': '土', 'Quantum': '量子'}


# ---------------------------------------------------------------------------
# Shared ASCII hexagram rendering
# ---------------------------------------------------------------------------

# No-hexagram outcomes never enter the classical-text or line renderer.
_OUTCOME_REASONS = {
    'no_observation': 'No observations available',
    'stale': 'Observations are too old',
    'missing_endpoint': 'Required observations are missing',
    'duplicate_epoch': 'Ambiguous observation timestamps',
    'source_mismatch': 'Observation source does not match the required source',
    'off_grid': 'Observation timestamps do not match the required grid',
    'ineligible_endpoint': 'Required observations did not pass quality checks',
    'insufficient_block_coverage': 'At least one 30-minute block has less than 90% valid observations',
    'invalid_value': 'Invalid observation values',
    'nonfinite': 'Invalid observation values',
    'zero_change': 'Observation changes do not determine a line',
    'missing_expected_session': 'Required market observations are missing',
    'duplicate_date': 'Ambiguous market observation dates',
    'invalid_expected_row': 'Invalid market observation values',
    'acquisition_or_adapter_failed': 'Observation acquisition or processing failed',
    'http_error': 'Provider returned an HTTP error',
    'request_timeout': 'Provider request timed out',
    'connection_failed': 'Provider connection failed',
    'invalid_response': 'Provider response could not be validated',
    'execution_failed': 'Execution or validation failed',
    'time_reference_unavailable': 'Network time unavailable; no live acquisition was attempted',
    'casting_time_already_formed': 'A hexagram already formed at this casting time in this process',
    'model_not_ready': 'Myriad Phenomena model is not ready; no observations acquired',
}


_TITLES = {
    'quantum': 'Quantum Hexagram / 量子卦',
    'manual': 'Manual Reference Hexagram / 手動參照卦',
    'heaven-earth': 'Heaven and Earth Hexagram / 天地卦',
    'mph': 'Myriad Phenomena Hexagram / 萬象卦',
}


def render_no_hexagram(outcome: dict) -> str:
    """Present an explicit outcome, without a fabricated hexagram or omen."""
    validate_no_hexagram(outcome)
    unresolved = outcome['status'] == 'unresolved'
    rows = [_TITLES[outcome['method']], '',
            'Status: Unresolved (無卦)' if unresolved else 'Status: Error (異常)',
            '', 'Reason:']
    for reason in outcome['reasons']:
        code = reason['code']
        domain = reason.get('domain')
        label = _OUTCOME_REASONS.get(code, 'Observation or execution validation failed')
        provider = reason.get('provider')
        if provider in ('TWSE', 'TAIFEX'):
            label = provider + ': ' + label
        status = reason.get('http_status')
        if type(status) is int and 100 <= status <= 599:
            label += ' (HTTP ' + str(status) + ')'
        rows.append('  ' + (domain + ': ' if domain else '') + label + ' [' + code + ']')
    rows.extend(['', 'No hexagram was formed. / 本次未能成卦。'])
    if unresolved:
        rows.extend(['Insufficient or indeterminate observations under the current model.',
                     '無卦不代表吉凶。 / No implication of good or bad fortune.'])
    else:
        rows.append('Execution did not complete successfully. / 本次執行未成功完成。')
    return '\n'.join(rows) + '\n'


_MYRIAD_LABELS = ('Ocean water level (海洋水位)', 'Tidal gravity (日月差分引力)',
                    'Geomagnetic field (地磁)', 'Cosmic rays (宇宙射線)',
                    'Solar-wind thermal pressure (太陽風熱壓力)', 'Solar-wind magnetic field (太陽風磁場)')


# ---------------------------------------------------------------------------
# Domain observation summaries (display only; records are unchanged)
# ---------------------------------------------------------------------------

_TREND_LEGEND = "Trend: signs of the two successive changes, from the exact inputs"


def _number(value, digits):
    """Compact display of a Decimal, with explicit half-even rounding."""
    if value == 0:
        return "0"
    exponent = value.adjusted()
    with localcontext() as ctx:
        ctx.rounding = ROUND_HALF_EVEN
        scientific = format(value, f".{digits-1}E")
    if exponent >= 6 or exponent < -3:
        mantissa, power = scientific.split("E")
        if "." in mantissa:
            mantissa = mantissa.rstrip("0").rstrip(".")
        return f"{mantissa}E{power}"
    text = format(Decimal(scientific), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def _observation_block(position, label, values, signs, unit):
    """Min/Avg/Max of the three ordered R-Trend inputs; signs come from exact inputs."""
    a, b, c = (Decimal(str(v)) for v in values)
    inputs = (a, b, c)
    for digits in range(6, 35):
        # Compare numeric values, not strings, across notation boundaries.
        if len({Decimal(_number(x, digits)) for x in inputs}) == len(set(inputs)):
            show = lambda x: _number(x, digits)
            break
    else:
        # Preserve distinct inputs even beyond the adaptive display precision cap.
        digits = 34
        show = str
    # statistics.mean sums Decimal inputs exactly before rounding the result.
    with localcontext() as ctx:
        ctx.prec = digits
        ctx.rounding = ROUND_HALF_EVEN
        avg = mean(inputs)
    return [f"{position}  {label}",
            f"   Values      : {show(a)} -> {show(b)} -> {show(c)} {unit}",
            f"   Min/Avg/Max : {show(min(a, b, c))} / {_number(avg, digits)} / {show(max(a, b, c))} {unit}",
            "   Trend       : " + " ".join("+" if s > 0 else "-" for s in signs)]


def _checked_inputs(item, line):
    """Re-derive the line from the exact inputs before displaying them."""
    trend = line_from_trend(item['values'])
    if trend['line'] != line or list(trend['signs']) != list(item['signs']):
        raise ValueError("Observation inputs do not reproduce the displayed line")
    return item['values'], trend['signs']


def _observation_rows(record, lines, *, myriad, domains=None, observations=None):
    if myriad:
        web = record['mode'] == 'web_myriad_phenomena_research'
        p = record['myriad_web_research'] if web else record['myriad_phenomena']
        evidence = [e['result']['result'] for e in p['channel_evidence']] if web else p['domain_evidence']
        rows = ["", "Domain Observations / 萬象觀測",
                "Statistics of three 30-minute means", _TREND_LEGEND]
        for i in range(5, -1, -1):
            item = evidence[i]
            values, signs = _checked_inputs(item, lines[i])
            rows += [""] + _observation_block(i + 1, _MYRIAD_LABELS[i], values, signs, item['unit'])
            rows.append('   Valid labels (A/B/C): ' + ' / '.join(
                f"{b['valid']}/{b['expected']}" for b in item['block_coverage']))
            if web:
                rows.append('   Source: ' + item['source'])
        return rows
    evidence = None
    if 'audit' in record:
        evidence = record['audit']['heaven_earth']['domain_evidence']
    elif observations is not None:
        evidence = [item for item in observations if item.get('domain') != 'Quantum']
    if evidence is not None and [e['domain'] for e in evidence] != list(domains[:5]):
        raise ValueError("Observation inputs do not match the Heaven and Earth line order")
    rows = ["", "Domain Observations / 天地觀測",
            "Statistics of three selected observation points (Wood: market data)",
            _TREND_LEGEND]
    for i in range(5, -1, -1):
        domain = domains[i]
        label = f"{domain} ({_HEAVEN_EARTH_LABELS[domain]})"
        rows.append("")
        if domain == 'Quantum':
            rows += [f"{i + 1}  {label}", "   Quantum line; no observation statistics"]
        elif evidence is None:
            rows += [f"{i + 1}  {label}", "   Numeric inputs not retained in this record"]
        else:
            values, signs = _checked_inputs(evidence[i], lines[i])
            rows += _observation_block(i + 1, label, values, signs, HEAVEN_EARTH_PROFILES[domain][1])
    return rows


def render_human(record: dict, *, classical: bool = False, observations=None,
                 traditions=None, source_details: bool = False) -> str:
    """Render a validated record; ``observations`` may carry live Heaven and Earth
    inputs transiently for display. They are checked, never saved.

    ``traditions``: None/False for none, True or an empty list for all, or a list
    of names from TRADITIONS. ``source_details`` adds detailed literary provenance.
    """
    _LOG.debug("Human View validation started classical=%s", classical)
    if isinstance(record, dict) and record.get('schema_version') == 'cast-outcome-v1':
        return render_no_hexagram(record)
    validate_cast_schema(record)
    h = record["hexagram"]
    lines = h["lines_bottom_to_top"]
    mode = record.get('mode')
    if mode not in (HEAVEN_EARTH_MODE, MYRIAD_MODE, 'live_trng_cast', 'manual_reference_cast', 'web_myriad_phenomena_research', 'web_heaven_earth_fixture'):
        raise ValueError("Unsupported cast record mode")
    web_heaven_earth_fixture = mode == "web_heaven_earth_fixture"
    heaven_earth = mode == HEAVEN_EARTH_MODE or web_heaven_earth_fixture
    web_myriad = mode == 'web_myriad_phenomena_research'
    myriad = mode == MYRIAD_MODE or web_myriad
    if web_myriad:
        validate_web_myriad_record(record)
    elif myriad:
        validate_myriad_record(record)
    elif web_heaven_earth_fixture:
        from trng_iching.heaven_earth_fixture import validate_fixture_record
        fixture = validate_fixture_record(record)
        heaven_earth_domains = heaven_earth_record_domains(fixture)
        observations = fixture["domain_evidence"]
    elif heaven_earth:
        validate_heaven_earth_record(record)
        heaven_earth_domains = heaven_earth_record_domains(record['heaven_earth'])
    else:
        validate_quantum_record(record)
    if not (web_myriad or web_heaven_earth_fixture):  # the separate replay validators already check it
        validate_record_context(record)
    def stroke(yang):
        return "---------" if yang else "---- ----"

    manual = record.get('mode') == 'manual_reference_cast'
    if myriad:
        title = _TITLES['mph']
        method = "萬象卦（Oulu Web 非商業研究版）" if web_myriad else "萬象卦（六個自然觀測領域，見觀測資料）"
        formation = "R-Trend（實驗性）"
    elif web_heaven_earth_fixture:
        title = 'Heaven and Earth Fixture / 天地卦測試重播（非即時起卦）'
        method = f"天地卦測試重播（固定輸入 {fixture['fixture_raw_hex']}，非即時觀測或取樣）"
        formation = '一至五爻 R-Trend（實驗性）；上爻 固定樣本 XOR 摺疊與蓍草法機率'
    elif heaven_earth:
        title = _TITLES['heaven-earth']
        source = record['randomness']['source']
        if 'transport' in record['randomness']:
            source += " via Cloudflare Worker Relay"
        method = (f"天地卦（一至五爻：五行觀測，見觀測資料；"
                  f"上爻：量子亂數 {source}，樣本 {record['randomness']['raw_hex']}）")
        formation = "一至五爻 R-Trend（實驗性）；上爻 蓍草法機率"
    else:
        title = _TITLES['manual' if manual else 'quantum']
        if manual:
            method = f"手動參照（固定輸入 {record['randomness']['raw_hex']}，非即時起卦）"
        else:
            sample = record["randomness"]
            source = sample["source"]
            if "transport" in sample:
                source += " via Cloudflare Worker Relay"
            method = f"量子卦（亂數來源 {source}，樣本 {sample['raw_hex']}）"
        formation = "蓍草法機率"

    rows = [title, ""]
    moving = h["moving_lines"]
    primary_label = "Primary " if moving else "Primary"
    rows.append(f"{primary_label} {h['primary']['number']:02d}: {h['primary']['name']}")
    if moving:
        rows.append(f"Relating {h['relating']['number']:02d}: {h['relating']['name']}")
    rows.extend(["", "   PRIMARY            RELATING" if moving else "   HEXAGRAM"])
    for i in range(5, -1, -1):
        n = lines[i]
        primary_stroke = stroke(n in YANG)
        if moving:
            mark = "*" if n in MOVING else " "
            rows.append(f"{i+1}  {primary_stroke}  {mark}       {stroke(n in (6, 7))}")
        else:
            rows.append(f"{i+1}  {primary_stroke}")
    rows.append("")
    if not moving:
        rows.append("無動爻")
    else:
        for i in moving:
            change = "老陰變陽" if lines[i-1] == 6 else "老陽變陰"
            rows.append(f"* {line_name(i, lines[i-1] == 9)} 動：{change}")

    if myriad or heaven_earth:
        rows.extend(_observation_rows(record, lines, myriad=myriad,
                                      domains=None if myriad else heaven_earth_domains,
                                      observations=observations))

    rows.extend(["", "Calendar / 天地曆象"])
    rows.extend(_calendar_rows(record))
    reference = record.get("time_reference")
    if isinstance(reference, dict) and reference.get("method") in ("sntp", "http_date"):
        rows.append(f"Time source  : {reference['method']} / {reference.get('source', '')}")
    if myriad:
        p = record['myriad_web_research'] if web_myriad else record['myriad_phenomena']
        rows.append(f"{'Observation':<13}: {p['window_start_utc']} to {p['window_end_utc']} (UTC labels)")

    if classical:
        rows.extend(_classical_rows(h))
    source_rows = []
    if traditions is not None and traditions is not False:
        include = set(TRADITIONS) if traditions is True or not traditions else set(traditions)
        reference_part, source_rows = reference_rows(record, text_shown=classical, include=include,
                                                     details=source_details)
        rows.extend(reference_part)

    rows.extend(["", "Casting Record / 起卦紀錄", f"方式：{method}", f"成爻：{formation}"])
    if web_myriad:
        rows.extend(["Profile: " + p["profile"], "Experimental / noncommercial research; source use and finality not approved or verified.", *p["attribution"], *p["terms"]])
    if web_heaven_earth_fixture:
        rows.append("Fixture only; observation requests: 0; QRNG requests: 0; not approved for production.")
    if record["status"] == "partial":
        rows.append("曆象：部分資料無法取得")
    rows.extend(source_rows)
    return "\n".join(rows) + "\n"
