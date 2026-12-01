"""Render saved cast and no-hexagram outcomes; delegate integrity checks to records."""
import json
import logging
import unicodedata
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from pathlib import Path
from statistics import mean

from iching import line_from_trend
from method_profiles import (
    HEAVEN_EARTH_CONTRACT_VERSION, HEAVEN_EARTH_LINE_ORDERS, HEAVEN_EARTH_MODE, HEAVEN_EARTH_PROFILES,
    HEAVEN_EARTH_PREVIOUS_MODE, HEAVEN_EARTH_LEGACY_MODE,
    MYRIAD_MODE, MYRIAD_PREVIOUS_MODE,
)
from records import (
    heaven_earth_record_domains, validate_heaven_earth_record,
    validate_myriad_record, validate_quantum_record, validate_no_hexagram,
)

# Compatibility for callers of the original validation entry points.
validate_mph_record = validate_heaven_earth_record
validate_physical_record = validate_myriad_record

_LOG = logging.getLogger("trng_iching."+__name__)

DATA = Path(__file__).resolve().parent / "data"
TRADITIONS = ("bianzhan", "meihua", "najia")  # Interpretation References sections, in display order


# ---------------------------------------------------------------------------
# Local classical text and calendar presentation
# ---------------------------------------------------------------------------

def _width(text):
    """Terminal columns, counting East Asian wide characters as two."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def _block(prefix, text):
    """Keep corpus line breaks; indent continuation rows under the first row's text."""
    parts = text.split("\n")
    pad = " " * _width(prefix)
    return [prefix + parts[0]] + [pad + part for part in parts[1:]]


def _variant_rows(entry):
    """Show the source page's variant-reading annotation without altering the base text."""
    annotated = entry.get("text_with_variants")
    if annotated is None or annotated == entry.get("text"):
        return []
    if not isinstance(annotated, str):
        raise ValueError("Invalid classical variant annotation")
    return _block("  Variants / 異文: ", annotated)


def _classical_rows(h, details=False):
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
        return [*_block(prefix, entry['judgment']),
                *_block("    彖：", entry['tuan']), *_block("    象：", entry['image'])]

    rows = ["", "Classical Text / 周易",
            *judgment(f"本卦 {primary['number']:02d} {primary['name']}：", primary)]
    for position in h["moving_lines"]:
        line = primary["lines"][position-1]
        if line["position"] != position:
            raise ValueError("Classical line position mismatch")
        rows.extend(_block(f"{line['label']}：", line['text']))
        rows.extend(_variant_rows(line))
        rows.extend(_block("    象：", primary['line_images'][position-1]))
    if len(h["moving_lines"]) == 6 and primary["special_line"] is not None:
        special = primary["special_line"]
        rows.extend(_block(f"{special['label']}：", special['text']))
        rows.extend(_variant_rows(special))
        rows.extend(_block("    象：", special['image']))
    if relating["number"] != primary["number"]:
        rows.extend(judgment(f"之卦 {relating['number']:02d} {relating['name']}：", relating))
    rows.append("Source: Chinese Wikisource / 周易")
    shown = [(primary, primary_source)]
    if relating["number"] != primary["number"]:
        shown.append((relating, relating_source))
    for entry, source in shown:
        rows.append(f"  {entry['name']}: {source['url']}")
        if details:
            rows.append(f"    revision {source['revision']} · HTML SHA-256 {source['html_sha256']}")
    return rows


def _calendar_rows(record: dict) -> list[str]:
    """Present the civil and lunar dates without changing the cast record."""
    rows = []
    stamp = record.get("timestamp")
    instant = None
    if stamp is not None:
        if not isinstance(stamp, str):
            raise ValueError("Invalid cast timestamp: expected an ISO 8601 string")
        instant = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if instant.utcoffset() != timedelta(hours=8):
            raise ValueError("Cast timestamp must use the UTC+08:00 reference offset")
    if instant is not None:
        weekday = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")[instant.weekday()]
        rows.append(f"Gregorian    : {instant:%Y-%m-%d} ({weekday})")
    calendar = record.get("calendar")
    if calendar is not None:
        if not isinstance(calendar, dict) or not isinstance(calendar.get("lunar"), dict):
            raise ValueError("Invalid calendar: expected a lunar object")
        lunar = calendar["lunar"]
        for key, low, high in (("year", 1900, 2100), ("month", 1, 12), ("day", 1, 30)):
            value = lunar.get(key)
            if type(value) is not int or not low <= value <= high:
                raise ValueError(f"Invalid lunar {key}: expected integer in {low}..{high}")
        if type(lunar.get("is_leap_month")) is not bool:
            raise ValueError("Invalid lunar leap-month flag: expected boolean")
        # Lunar year follows the lunar new year, not the solar Li Chun boundary.
        year_index = lunar["year"] - 1984
        year = "甲乙丙丁戊己庚辛壬癸"[year_index % 10] + "子丑寅卯辰巳午未申酉戌亥"[year_index % 12]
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


# ---------------------------------------------------------------------------
# Read-only Heaven and Earth record integrity and legacy compatibility
# ---------------------------------------------------------------------------

_HEAVEN_EARTH_LABELS = dict(zip(HEAVEN_EARTH_LINE_ORDERS['mph-line-order-v1'], ('金', '木', '水', '火', '土', '量子')))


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
    'casting_time_already_formed': 'A hexagram already formed at this casting time in this process',
    'model_not_ready': 'Myriad Phenomena model is not ready; no observations acquired',
}


_TITLES = {
    'quantum': 'Quantum Hexagram / 量子卦',
    'manual': 'Manual Reference Hexagram / 手動參照卦',
    'heaven-earth': 'Heaven and Earth Hexagram / 天地卦',
    'mph': 'Myriad Phenomena Hexagram / 萬象卦',
}


def _field(label, value):
    """One aligned Casting Record row."""
    return _block(f"{label:<15}: ", value)


def render_no_hexagram(outcome: dict) -> str:
    """Present an explicit outcome, without a fabricated hexagram or omen."""
    validate_no_hexagram(outcome)
    methods = {'heaven-earth': _TITLES['heaven-earth'], 'mph': _TITLES['mph'],
               'physical': _TITLES['mph'], 'quantum': _TITLES['quantum']}
    unresolved = outcome['status'] == 'unresolved'
    rows = [methods[outcome['method']], '',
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

_LEGACY_WOOD_UNIT = 'USD (VTI adjusted close)'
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
        p = record['myriad_phenomena' if record['mode'] == MYRIAD_MODE else 'physical']
        rows = ["", "Domain Observations / 萬象觀測",
                "Statistics of three 30-minute means", _TREND_LEGEND]
        for i in range(5, -1, -1):
            item = p['domain_evidence'][i]
            values, signs = _checked_inputs(item, lines[i])
            rows += [""] + _observation_block(i + 1, _MYRIAD_LABELS[i], values, signs, item['unit'])
        return rows
    key = 'heaven_earth' if record['mode'] == HEAVEN_EARTH_MODE else 'mph'
    evidence = None
    if 'audit' in record:
        evidence = record['audit'][key]['domain_evidence']
    elif observations is not None:
        evidence = [item for item in observations if item.get('domain') != 'Quantum']
    if evidence is not None and [e['domain'] for e in evidence] != list(domains[:5]):
        raise ValueError("Observation inputs do not match the Heaven and Earth line order")
    legacy_wood = record[key]['upstream_contract_version'] != HEAVEN_EARTH_CONTRACT_VERSION
    rows = ["", "Domain Observations / 天地觀測",
            ("Statistics of three selected observation points (Wood: VTI adjusted close)"
             if legacy_wood else "Statistics of three selected observation points (Wood: market composite)"),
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
            unit = _LEGACY_WOOD_UNIT if domain == 'Wood' and legacy_wood else HEAVEN_EARTH_PROFILES[domain][1]
            rows += _observation_block(i + 1, label, values, signs, unit)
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
    if not isinstance(record, dict) or record.get("schema_version") not in ("0.4.0", "0.5.0"):
        raise ValueError("Human View requires a v0.4.0 or v0.5.0 cast record")
    h = record["hexagram"]
    lines = h["lines_bottom_to_top"]
    heaven_earth = record.get('mode') in (HEAVEN_EARTH_MODE, HEAVEN_EARTH_PREVIOUS_MODE, HEAVEN_EARTH_LEGACY_MODE)
    myriad = record.get('mode') in (MYRIAD_MODE, MYRIAD_PREVIOUS_MODE)
    if myriad:
        validate_myriad_record(record)
    elif heaven_earth:
        validate_heaven_earth_record(record)
        heaven_earth_domains = heaven_earth_record_domains(record['heaven_earth' if record['mode'] == HEAVEN_EARTH_MODE else 'mph'])
    else:
        validate_quantum_record(record)
    def stroke(yang):
        return "---------" if yang else "---- ----"

    yarrow = record["schema_version"] == "0.5.0"
    manual = record.get('mode') == 'manual_reference_cast'
    if myriad:
        title = _TITLES['mph']
        source = "six natural physical domains"
        formation = "R-Trend (experimental)"
        reference = "Myriad Phenomena request anchor"
    elif heaven_earth:
        title = _TITLES['heaven-earth']
        source = f"{record['randomness']['source']} / {record['randomness']['raw_hex']} (line 6) + five-phase observations"
        formation = ("lines 1-5 R-Trend (experimental)\nline 6 "
                     + ("yarrow-stalk probabilities (24-bit, folded)" if yarrow else "quantum (legacy grouping)"))
        reference = "live common five-domain anchor\n(not QRNG receive time)"
    else:
        title = _TITLES['manual' if manual else 'quantum']
        source = f"{record['randomness']['source']} / {record['randomness']['raw_hex']}"
        formation = "yarrow-stalk probabilities (24-bit)" if yarrow else "three coins (18-bit, legacy record)"
        if manual:
            reference = "user-supplied --at time" if record.get("timestamp") else "not provided"
        else:
            reference = "QRNG reception time (client side)"

    rows = [title, ""]
    moving = h["moving_lines"]
    primary_label = "Primary " if moving else "Primary"
    rows.append(f"{primary_label} {h['primary']['number']:02d}: {h['primary']['name']}")
    if moving:
        rows.append(f"Relating {h['relating']['number']:02d}: {h['relating']['name']}")
    rows.extend(["", "   PRIMARY            RELATING" if moving else "   HEXAGRAM"])
    for i in range(5, -1, -1):
        n = lines[i]
        primary_stroke = stroke(n in (7, 9))
        if moving:
            mark = "*" if n in (6, 9) else " "
            rows.append(f"{i+1}  {primary_stroke}  {mark}       {stroke(n in (6, 7))}")
        else:
            rows.append(f"{i+1}  {primary_stroke}")
    rows.append("")
    if not moving:
        rows.append("Moving lines: none")
    else:
        for i in moving:
            change = "Old Yin -> Yang" if lines[i-1] == 6 else "Old Yang -> Yin"
            rows.append(f"* Line {i}: {change}")

    if myriad or heaven_earth:
        rows.extend(_observation_rows(record, lines, myriad=myriad,
                                      domains=None if myriad else heaven_earth_domains,
                                      observations=observations))

    rows.extend(["", "Calendar / 天地曆象"])
    rows.extend(_calendar_rows(record))
    if myriad:
        p = record['myriad_phenomena' if record['mode'] == MYRIAD_MODE else 'physical']
        rows.append(f"{'Observation':<13}: {p['window_start_utc']} to {p['window_end_utc']} (UTC labels)")

    if classical:
        rows.extend(_classical_rows(h, details=source_details))
    source_rows = []
    if traditions is not None and traditions is not False:
        from reference_view import reference_rows
        include = set(TRADITIONS) if traditions is True or not traditions else set(traditions)
        reference_part, source_rows = reference_rows(record, text_shown=classical, include=include,
                                                     details=source_details)
        rows.extend(reference_part)

    if record.get("timestamp"):
        reference = "UTC Time above = " + reference.replace("\n", "\n" + " " * len("UTC Time above = "))
    rows.extend(["", "Casting Record / 起卦紀錄"])
    for label, value in (("Source", source), ("Line formation", formation), ("Mode", record['mode']),
                         ("Status", record['status']), ("Reference time", reference)):
        rows.extend(_field(label, value))
    if heaven_earth and record["status"] in ("partial", "private_context_partial"):
        rows.append("Reference context partially unavailable (see JSON).")
    rows.extend(source_rows)
    return "\n".join(rows) + "\n"
