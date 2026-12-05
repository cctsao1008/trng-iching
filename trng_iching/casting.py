"""Shared casting core: reference context, public JSON projection, formation guard
and no-hexagram outcomes, plus Quantum and manual reference casts.

Optional astronomy/calendar failures never trigger a redraw or erase a valid cast.
Nothing here writes to stdout; the CLI in ``main.py`` owns output.
"""

from __future__ import annotations

import logging
import traceback
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from trng_iching.astronomy import PinnedEphemeris, UTC_PLUS_8
from trng_iching.iching import cast_from_hex, YARROW_METHOD
from trng_iching.lunisolar import calculate_four_pillars, lookup_hko_date
from trng_iching.timeutil import iso_utc, parse_iso
from trng_iching.transport import QRNG_ENDPOINTS, TransportError, acquire_trng_bytes

_LOG = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Redacted diagnostics (exception text never reaches records or output)
# ---------------------------------------------------------------------------

def debug_failure(phase: str, exc: Exception) -> None:
    """Log exception type and frame locations, never exception text or locals."""
    if _LOG.isEnabledFor(logging.DEBUG):
        frames = " -> ".join(
            f"{frame.f_code.co_name}:{lineno}"
            for frame, lineno in traceback.walk_tb(exc.__traceback__)
        )
        _LOG.debug("phase=%s error_type=%s stack=%s", phase, type(exc).__name__, frames)


def failure_reason(exc):
    """Public diagnostic fields only; never expose provider response text."""
    if not isinstance(exc, TransportError):
        return dict(code='acquisition_or_adapter_failed')
    reason = dict(code=exc.code)
    if exc.http_status is not None:
        reason['http_status'] = exc.http_status
    if getattr(exc, 'provider', None) in ('TWSE', 'TAIFEX'):
        reason['provider'] = exc.provider
    return reason


def context_error(component: str, exc: Exception) -> dict:
    """Fixed component/code pair for an optional reference failure.

    Exception text can embed local paths or caller-supplied arguments, so only
    the exception class selects the code; the text never reaches the record.
    """
    code = ('reference_file_missing' if isinstance(exc, FileNotFoundError)
            else 'reference_invalid' if isinstance(exc, ValueError)
            else 'reference_unavailable')
    return {"component": component, "error": code}


def _public_calendar(raw: dict) -> dict:
    """Audit view of a calendar lookup without the local cache directory."""
    provenance = dict(raw.get("provenance", {}))
    if "cache_file" in provenance:
        provenance["cache_file"] = Path(provenance["cache_file"]).name
    return {**raw, "provenance": provenance}


# ---------------------------------------------------------------------------
# Time conversion
# ---------------------------------------------------------------------------

def utc_timestamp(value: str) -> datetime:
    parsed = parse_iso(value)
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("--at requires an explicit timezone (Z or +HH:MM)")
    return parsed.astimezone(timezone.utc)


# ---------------------------------------------------------------------------
# Shared reference context (calendar, astronomy, and four pillars)
# ---------------------------------------------------------------------------

def cast_context(
    *, sample: dict | None, cast: dict, cast_time: datetime | None,
    ephemeris_path: Path, reference_file: Path, audit: bool,
    ephemeris_session: PinnedEphemeris | None = None,
) -> dict:
    """One immutable cast, plus independent optional reference components."""
    physical = sample is None
    is_live = not physical and sample.get("source") in QRNG_ENDPOINTS
    result = {
        "schema_version": "0.3.0",
        "mode": "live_myriad_phenomena_cast" if physical else "live_trng_cast" if is_live else "manual_reference_cast",
        "status": "cast_only" if cast_time is None else "pending",
        "capture": {
            "cast_time_utc": iso_utc(cast_time) if cast_time else None,
            "cast_time_utc_plus_8": (
                cast_time.astimezone(UTC_PLUS_8).isoformat(timespec="microseconds")
                if cast_time else None
            ),
            "cast_time_source": (
                "physical_request_anchor" if physical else
                "trng_client_receive_time" if is_live else
                "manual_reference_time" if cast_time else "not_provided"
            ),
        },
        "randomness": None if physical else sample if audit else {
            "source": sample["source"],
            "raw_hex": sample["raw_hex"],
            "request_time_utc": sample.get("request_time_utc"),
            "receive_time_utc": sample.get("receive_time_utc"),
            "is_live_trng": is_live,
        },
        "cast": cast,
        "context": {
            "calendar": {"status": "not_requested"},
            "astronomy": {"status": "not_requested"},
            "ganzhi": {"status": "not_requested"},
        },
    }
    if physical:
        result.pop("randomness")
    _LOG.debug("reference context requested=%s", cast_time is not None)
    if cast_time is None:
        return result

    context = result["context"]
    errors = []
    try:
        raw_calendar = lookup_hko_date(
            day=cast_time.astimezone(UTC_PLUS_8).date(),
            path=reference_file,
        )
        context["calendar"] = _public_calendar(raw_calendar) if audit else {
            "status": raw_calendar["status"],
            "gregorian_date": raw_calendar["gregorian_date"],
            "lunar": raw_calendar["lunar"],
            "source": "Hong Kong Observatory",
        }
    except Exception as exc:
        debug_failure("calendar", exc)
        context["calendar"] = {"status": "unavailable"}
        errors.append(context_error("calendar", exc))

    solar_longitude = None
    try:
        if ephemeris_session is not None:
            raw_astronomy = ephemeris_session.snapshot(cast_time)
        else:
            with PinnedEphemeris(ephemeris_path) as ephemeris:
                raw_astronomy = ephemeris.snapshot(cast_time)
        solar_longitude = raw_astronomy["sun_apparent_ecliptic_longitude_degrees"]
        context["astronomy"] = raw_astronomy if audit else {
            "status": raw_astronomy["status"],
            "reference_instant_utc": raw_astronomy["reference_instant_utc"],
            "sun_apparent_ecliptic_longitude_degrees":
                raw_astronomy["sun_apparent_ecliptic_longitude_degrees"],
            "moon_apparent_ecliptic_longitude_degrees":
                raw_astronomy["moon_apparent_ecliptic_longitude_degrees"],
            "moon_sun_ecliptic_difference_degrees":
                raw_astronomy["moon_sun_ecliptic_difference_degrees"],
            "current_solar_term": {
                "index": raw_astronomy["current_solar_term"]["index"],
                "name_zh_tw": raw_astronomy["current_solar_term"]["name_zh_tw"],
            },
            "source": "JPL DE440s / Skyfield",
        }
    except Exception as exc:
        debug_failure("astronomy", exc)
        context["astronomy"] = {"status": "unavailable"}
        errors.append(context_error("astronomy", exc))

    try:
        pillars = calculate_four_pillars(
            cast_time_utc=cast_time,
            sun_longitude_degrees=solar_longitude,
        )
        context["ganzhi"] = pillars if audit else {
            key: pillars[key]
            for key in ("status", "convention", "year", "month", "day", "hour")
        }
    except Exception as exc:
        debug_failure("ganzhi", exc)
        context["ganzhi"] = {"status": "unavailable"}
        errors.append(context_error("ganzhi", exc))

    result["status"] = (
        "complete" if not errors and all(
            entry.get("status") not in ("partial", "unavailable")
            for entry in context.values()
        ) else "partial"
    )
    _LOG.debug("reference context status=%s", result["status"])
    if errors:
        result["errors"] = errors
    return result


# ---------------------------------------------------------------------------
# Quantum casting and offline reference replay
# ---------------------------------------------------------------------------

def manual_reference_cast(*, reference_hex: str, at: str | None, ephemeris: Path, reference: Path,
                          audit: bool) -> dict:
    """Validate hex and supplied timestamp before optional context."""
    _LOG.debug("manual reference conversion; no QRNG request")
    cast = cast_from_hex(reference_hex, audit=audit, method=YARROW_METHOD)
    cast_time = utc_timestamp(at) if at is not None else None
    sample = {
        "source": "user_provided_reference",
        "raw_hex": reference_hex.lower(),
        "request_time_utc": None,
        "receive_time_utc": None,
        "is_live_trng": False,
    }
    return cast_context(
        sample=sample, cast=cast, cast_time=cast_time,
        ephemeris_path=ephemeris, reference_file=reference,
        audit=audit,
    )


class QuantumAcquisitionError(RuntimeError):
    """A live quantum sample could not be acquired or converted into a cast."""


def live_cast(*, source: str | None, ephemeris: Path, reference: Path, audit: bool) -> dict:
    """Exactly one TRNG request, regardless of optional JPL/HKO availability."""
    _LOG.debug("Quantum acquisition started provider=%s", source or "trng.info")
    try:
        sample = acquire_trng_bytes(source or "trng.info")
        cast_time = utc_timestamp(sample["receive_time_utc"])
        cast = form_once(cast_time, lambda: cast_from_hex(sample["raw_hex"], audit=audit, method=YARROW_METHOD))
    except _CastingTimeAlreadyFormed:
        raise
    except Exception as exc:
        debug_failure("quantum_acquisition_or_conversion", exc)
        raise QuantumAcquisitionError(type(exc).__name__) from exc
    return cast_context(
        sample=sample, cast=cast, cast_time=cast_time,
        ephemeris_path=ephemeris, reference_file=reference,
        audit=audit,
    )


# ---------------------------------------------------------------------------
# Shared JSON projection
# ---------------------------------------------------------------------------

def present_cast_result(result: dict, *, audit: bool) -> dict:
    """Project existing cast data into the versioned public JSON interface.

    Internal cast calculations and provenance stay unchanged. Presentation only
    runs after all calculations; an incomplete context never triggers a redraw.
    """
    cast = result["cast"]
    context = result["context"]
    calendar = context["calendar"]
    astronomy = context["astronomy"]
    ganzhi = context["ganzhi"]

    compact = {
        "schema_version": "0.5.0" if "randomness" in result else "0.4.0",
        "mode": result["mode"],
        "status": result["status"],
        "timestamp": result["capture"]["cast_time_utc_plus_8"],
        **({"randomness": {"source": result["randomness"]["source"],
                           "raw_hex": result["randomness"]["raw_hex"],
                           "line_method": cast["method"]}}
           if "randomness" in result else {}),
        "hexagram": {
            "lines_bottom_to_top": cast["lines_bottom_to_top"],
            "moving_lines": cast["moving_lines"],
            "primary": {
                "number": cast["primary"]["number"],
                "name": cast["primary"]["display_name"],
            },
            "relating": {
                "number": cast["relating"]["number"],
                "name": cast["relating"]["display_name"],
            },
        },
        "calendar": (
            {
                "lunar": {
                    key: calendar["lunar"][key]
                    for key in ("year", "month", "day", "is_leap_month")
                }
            }
            if calendar.get("status") == "official_reference_lookup"
            else None
        ),
        "solar_term": (
            astronomy["current_solar_term"]["name_zh_tw"]
            if astronomy.get("status") == "calculated"
            else None
        ),
        "ganzhi": (
            {key: ganzhi.get(key) for key in ("year", "month", "day", "hour")}
            if ganzhi.get("status") in ("calculated", "partial")
            else None
        ),
    }
    if result.get("errors"):
        compact["errors"] = result["errors"]
    if audit:
        compact["audit"] = {
            "capture": result["capture"],
            **({"randomness": result["randomness"]} if "randomness" in result else {}),
            "cast": result["cast"],
            "context": result["context"],
        }
    return compact


# ---------------------------------------------------------------------------
# Process-local casting-time guard
# ---------------------------------------------------------------------------

# One process-local casting-time guard for Quantum, Heaven and Earth, and Myriad Phenomena.
# Reference replay and rendering are not new live formations.
class _CastingTimeAlreadyFormed(ValueError):
    """Another live or candidate cast already formed at this process-local instant."""


_FORMED_TIMES = set()
_FORMED_LOCK = Lock()


def _casting_instant(casting_time):
    if not isinstance(casting_time, datetime) or casting_time.utcoffset() is None:
        raise ValueError('casting time must be timezone-aware')
    return casting_time.astimezone(timezone.utc)


def _require_unformed(instant):
    if instant in _FORMED_TIMES:
        raise _CastingTimeAlreadyFormed('casting time already formed in this process')


def check_casting_time(casting_time):
    """Early check when the anchor is known before acquisition; no reservation."""
    instant = _casting_instant(casting_time)
    with _FORMED_LOCK:
        _require_unformed(instant)
    return instant


def form_once(casting_time, assemble, *, is_formed=None):
    """Serialize formation, not observation acquisition; remember successful instants only."""
    instant = _casting_instant(casting_time)
    with _FORMED_LOCK:
        _require_unformed(instant)
        result = assemble()
        if is_formed is None or is_formed(result):
            _FORMED_TIMES.add(instant)
        return result


# ---------------------------------------------------------------------------
# No-hexagram outcome (not a formed casting record)
# ---------------------------------------------------------------------------

def no_hexagram(method, status, reasons):
    return dict(schema_version='cast-outcome-v1', method=method, status=status,
                hexagram_formed=False, reasons=reasons)
