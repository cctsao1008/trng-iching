"""Deterministic line generation and common I Ching hexagram assembly.

All line arrays run bottom-to-top. No randomness, clocks, I/O, or interpretation
is performed inside this module.
"""

from __future__ import annotations

import logging
import re
from decimal import Decimal, InvalidOperation

_LOG = logging.getLogger("trng_iching."+__name__)

# Compatibility imports for historical research scripts; live policy lives in method_profiles.
from method_profiles import (  # noqa: F401
    HEAVEN_EARTH_LINE_ORDERS as MPH_LINE_ORDERS,
    HEAVEN_EARTH_LINE_ORDER_VERSION as MPH_LINE_ORDER_VERSION,
)


# ---------------------------------------------------------------------------
# King Wen reference tables (bottom-to-top bit order)
# ---------------------------------------------------------------------------

# Trigrams in the conventional upper/lower 8x8 King Wen lookup order.
# Each triple is encoded bottom-to-top, yin=0, yang=1.
_TRIGRAMS = (
    ("乾", "111"), ("兌", "110"), ("離", "101"), ("震", "100"),
    ("巽", "011"), ("坎", "010"), ("艮", "001"), ("坤", "000"),
)

# Rows: lower trigram; columns: upper trigram; both use _TRIGRAMS order.
# Correspondence: https://en.wikipedia.org/wiki/Hexagram_(I_Ching)
_KING_WEN_MATRIX = (
    (1, 43, 14, 34, 9, 5, 26, 11),
    (10, 58, 38, 54, 61, 60, 41, 19),
    (13, 49, 30, 55, 37, 63, 22, 36),
    (25, 17, 21, 51, 42, 3, 27, 24),
    (44, 28, 50, 32, 57, 48, 18, 46),
    (6, 47, 64, 40, 59, 29, 4, 7),
    (33, 31, 56, 62, 53, 39, 52, 15),
    (12, 45, 35, 16, 20, 8, 23, 2),
)

# Traditional Chinese names in King Wen sequence (1..64).
_NAMES = (
    "乾", "坤", "屯", "蒙", "需", "訟", "師", "比",
    "小畜", "履", "泰", "否", "同人", "大有", "謙", "豫",
    "隨", "蠱", "臨", "觀", "噬嗑", "賁", "剝", "復",
    "無妄", "大畜", "頤", "大過", "坎", "離", "咸", "恆",
    "遯", "大壯", "晉", "明夷", "家人", "睽", "蹇", "解",
    "損", "益", "夬", "姤", "萃", "升", "困", "井",
    "革", "鼎", "震", "艮", "漸", "歸妹", "豐", "旅",
    "巽", "兌", "渙", "節", "中孚", "小過", "既濟", "未濟",
)
_HEX = re.compile(r"[0-9a-fA-F]{6}\Z")

if sorted(number for row in _KING_WEN_MATRIX for number in row) != list(range(1, 65)):
    raise RuntimeError("King Wen matrix must contain each number 1..64 exactly once")
if len(_NAMES) != 64:
    raise RuntimeError("King Wen name table must have 64 entries")

_TRIGRAM_INDEX = {bits: i for i, (_, bits) in enumerate(_TRIGRAMS)}


# ---------------------------------------------------------------------------
# Pure trigram lookup and line conversion
# ---------------------------------------------------------------------------

def _hexagram(bits_bottom_to_top: str) -> dict:
    if len(bits_bottom_to_top) != 6 or any(c not in "01" for c in bits_bottom_to_top):
        raise ValueError("A hexagram requires exactly six yin/yang bits")
    lower = _TRIGRAM_INDEX[bits_bottom_to_top[:3]]
    upper = _TRIGRAM_INDEX[bits_bottom_to_top[3:]]
    number = _KING_WEN_MATRIX[lower][upper]
    lower_name, upper_name = _TRIGRAMS[lower][0], _TRIGRAMS[upper][0]
    trigram_images = ("天", "澤", "火", "雷", "風", "水", "山", "地")
    display = (
        f"{upper_name}為{trigram_images[upper]}"
        if lower == upper
        else f"{trigram_images[upper]}{trigram_images[lower]}{_NAMES[number - 1]}"
    )
    return {
        "number": number,
        "name": _NAMES[number - 1],
        "display_name": display,
        "unicode": chr(0x4DC0 + number - 1),
        "bits_bottom_to_top": bits_bottom_to_top,
        "lower_trigram": lower_name,
        "upper_trigram": upper_name,
    }


def _coin_bits(raw_hex: str) -> str:
    """Validate one three-byte sample; all bits remain available for audit."""
    if not isinstance(raw_hex, str) or _HEX.fullmatch(raw_hex) is None:
        raise ValueError("Cast requires exactly 6 hexadecimal digits (3 bytes)")
    return f"{int(raw_hex, 16):024b}"


def _coin_groups(bits: str) -> list[str]:
    return [bits[i:i + 3] for i in range(0, 18, 3)]


LEGACY_COIN_METHOD = "three_coins_18bit_msb_first"
YARROW_METHOD = "yarrow_probabilities_24bit_msb_first_v1"
LEGACY_TOP_METHOD = "heaven_earth_rtrend_quantum_top_group"
YARROW_TOP_METHOD = "heaven_earth_rtrend_yarrow_top_xor_v1"

# Sixteen equiprobable nibble values reproduce ideal yarrow-stalk probabilities.
_YARROW_LINES = (6,) + (7,) * 5 + (8,) * 7 + (9,) * 3


def _nibbles(bits: str) -> list[str]:
    return [bits[i:i + 4] for i in range(0, 24, 4)]


def lines_from_hex(raw_hex: str, *, method: str) -> list[int]:
    """Decode one three-byte sample bottom-to-top; legacy method is explicit."""
    bits = _coin_bits(raw_hex)
    if method == YARROW_METHOD:
        return [_YARROW_LINES[int(group, 2)] for group in _nibbles(bits)]
    if method == LEGACY_COIN_METHOD:
        return [6 + group.count("1") for group in _coin_groups(bits)]
    raise ValueError("Unknown Quantum line method")


def top_line_entropy(raw_hex: str, *, method: str) -> dict:
    """Use all 24 bits for the one quantum line; preserve old record replay."""
    bits = _coin_bits(raw_hex)
    if method == LEGACY_TOP_METHOD:
        group = bits[15:18]
        return dict(top_line_bit_positions_zero_based=[15, 16, 17],
                    top_line_bits=group, top_line_value=6 + group.count("1"))
    if method != YARROW_TOP_METHOD:
        raise ValueError("Unknown Heaven and Earth line method")
    groups = _nibbles(bits)
    folded = 0
    for group in groups:
        folded ^= int(group, 2)
    return dict(top_line_bit_positions_zero_based=list(range(24)),
                nibbles_msb_first=groups,
                top_line_bits=f"{folded:04b}",
                top_line_value=_YARROW_LINES[folded])


def line_from_trend(values) -> dict:
    """Frozen R-Trend rule for three ordered observations; no I/O or selection."""
    mapping = {(-1, -1): 8, (-1, 1): 6, (1, -1): 9, (1, 1): 7}
    try:
        a, b, c = [Decimal(str(x)) for x in values]
        if not all(x.is_finite() for x in (a, b, c)):
            return dict(line=None, reason="nonfinite")
    except (InvalidOperation, TypeError, ValueError):
        return dict(line=None, reason="invalid_value")
    # Compare exact decimal values; a zero change deliberately has no mapped line.
    signs = ((b > a) - (b < a), (c > b) - (c < b))
    return dict(line=mapping.get(signs), reason="ok" if signs in mapping else "zero_change",
                signs=signs, values=[str(a), str(b), str(c)],
                deltas=[str(b - a), str(c - b)])


# ---------------------------------------------------------------------------
# Shared six-line assembly and versioned Quantum interface
# ---------------------------------------------------------------------------

# Line values: 6 old yin, 7 young yang, 8 young yin, 9 old yang.
YANG = (7, 9)            # yang in the primary hexagram
RELATING_YANG = (6, 7)   # yang in the relating hexagram: old yin turns yang, young yang stays
MOVING = (6, 9)          # old lines change


def line_bits(values, *, relating: bool = False) -> list[int]:
    """Yin/yang bits (1 = yang), bottom to top, of the primary or relating hexagram."""
    yang = RELATING_YANG if relating else YANG
    return [1 if v in yang else 0 for v in values]


def cast_from_lines(lines: list[int] | tuple[int, ...], *, audit: bool = False) -> dict:
    """Assemble six validated line values; callers own observation provenance."""
    if (not isinstance(lines, (list, tuple)) or len(lines) != 6
            or any(type(n) is not int or n not in (6, 7, 8, 9) for n in lines)):
        raise ValueError("Cast requires six integer line values in 6..9")
    _LOG.debug("six-line input validated; assembling primary and relating hexagrams")
    lines = list(lines)
    moving = [i for i, value in enumerate(lines, 1) if value in MOVING]
    # Old yin/yang flip; young lines keep their original polarity.
    original_bits = "".join(map(str, line_bits(lines)))
    changed_bits = "".join(map(str, line_bits(lines, relating=True)))
    primary = _hexagram(original_bits)
    relating = _hexagram(changed_bits)
    if not audit:
        primary.pop("bits_bottom_to_top")
        relating.pop("bits_bottom_to_top")
    return {
        "line_order": "bottom_to_top",
        "lines_bottom_to_top": lines,
        "moving_lines": moving,
        "primary": primary,
        "relating": relating,
    }


def cast_from_hex(raw_hex: str, *, audit: bool = False,
                  method: str) -> dict:
    """Assemble a Quantum cast with an explicit, replayable line method."""
    bits = _coin_bits(raw_hex)
    lines = lines_from_hex(raw_hex, method=method)
    cast = {"method": method, **cast_from_lines(lines, audit=audit)}
    if audit:
        if method == YARROW_METHOD:
            cast.update(bits_used=bits, bits_discarded="",
                        nibbles_bottom_to_top=_nibbles(bits))
        else:
            cast.update(bits_used=bits[:18], bits_discarded=bits[18:],
                        triples_bottom_to_top=_coin_groups(bits))
    return cast


# ---------------------------------------------------------------------------
# Physical candidate conversion (synthetic fixtures only; PH-P2)
# ---------------------------------------------------------------------------

_PHYSICAL_CANDIDATE_DOMAINS = frozenset(('D02', 'D03', 'D12', 'M01', 'D06', 'D26-NEST'))


def _physical_utc(value):
    from datetime import datetime, timezone

    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError('physical candidate time requires an explicit timezone')
    return value.astimezone(timezone.utc)


def physical_candidate_from_trends(observations, *, domain_order, casting_time,
                                   evidence_kind, audit=False):
    """Exercise one candidate encoder on preselected synthetic supports only.

    This is not the frozen Physical model. There is no default domain order,
    cadence, horizon, freshness rule, source QC or live selection here.
    Each input is a sequence of three (support_start, support_end, value)
    tuples. Equal start/end denotes a point. Intervals must be completed.
    """
    if evidence_kind != 'synthetic':
        raise ValueError('physical candidate requires synthetic fixtures')
    anchor = _physical_utc(casting_time)
    if (not isinstance(domain_order, (list, tuple)) or len(domain_order) != 6
            or any(type(d) is not str for d in domain_order)
            or set(domain_order) != _PHYSICAL_CANDIDATE_DOMAINS):
        raise ValueError('explicit permutation of six physical domains required')
    if not isinstance(observations, dict) or not set(observations) <= _PHYSICAL_CANDIDATE_DOMAINS:
        raise ValueError('invalid physical candidate domain evidence')
    order = list(domain_order)
    result = dict(profile='physical-synthetic-rtrend-v0.1', evidence_kind='synthetic',
                  casting_time_utc=anchor.isoformat(), domains_bottom_to_top=order,
                  ready_for_cast=False, status='unresolved', reasons=[])
    lines = []
    for domain in order:
        samples = observations.get(domain)
        if not isinstance(samples, (list, tuple)) or len(samples) != 3:
            result['reasons'].append(dict(domain=domain, code='missing_support'))
            continue
        supports, values = [], []
        for sample in samples:
            if not isinstance(sample, (list, tuple)) or len(sample) != 3:
                raise ValueError('invalid synthetic support shape')
            start, end, value = sample
            supports.append((_physical_utc(start), _physical_utc(end)))
            values.append(value)
        if (any(start > end or end > anchor for start, end in supports)
                or any(a[0] >= b[0] or a[1] >= b[1] or a[1] > b[0]
                       for a, b in zip(supports, supports[1:]))):
            result['reasons'].append(dict(domain=domain, code='invalid_temporal_support'))
            continue
        trend = line_from_trend(values)
        if trend['line'] is None:
            result['reasons'].append(dict(domain=domain, code=trend['reason']))
        else:
            lines.append(trend['line'])
    if not result['reasons']:
        result.update(status='candidate_resolved', cast=cast_from_lines(lines, audit=audit))
    return result
