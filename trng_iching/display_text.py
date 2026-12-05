"""Terminal text helpers shared by Human View and Interpretation References."""
import unicodedata
from pathlib import Path
from urllib.parse import unquote

DATA = Path(__file__).resolve().parents[1] / "data"

_POSITION = ("初", "二", "三", "四", "五", "上")


def display_width(text):
    """Terminal columns, counting East Asian wide characters as two."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def indented(prefix, text):
    """Keep corpus line breaks; indent continuation rows under the first row's text."""
    parts = text.split("\n")
    pad = " " * display_width(prefix)
    return [prefix + parts[0]] + [pad + part for part in parts[1:]]


def variant_rows(entry):
    """Show the source page's variant-reading annotation without altering the base text."""
    annotated = entry.get("text_with_variants")
    if annotated is None or annotated == entry.get("text"):
        return []
    if not isinstance(annotated, str):
        raise ValueError("Invalid classical variant annotation")
    return indented("  Variants / 異文: ", annotated)


def readable_url(url):
    """Decode percent-encoded characters so the page title is readable; still a valid link."""
    return unquote(url)


def line_name(position, yang):
    """Traditional line name, e.g. 初九, 六二, 上六."""
    number = "九" if yang else "六"
    if position in (1, 6):
        return _POSITION[position - 1] + number
    return number + _POSITION[position - 1]
