"""Myriad Phenomena transaction: six fixed natural sources, no QRNG (experimental).

Nothing here writes to stdout; ``main.py`` owns output, saving and recovery display.
Progress is kept on an ``Attempt`` so that a caller still holds the formed cast if a
later step (projection or validation) raises: a formed cast is never discarded.
"""

from __future__ import annotations

import logging
from datetime import datetime

from trng_iching.astronomy import PinnedEphemeris
from trng_iching.casting import (
    cast_context, check_casting_time, debug_failure, failure_reason, form_once, no_hexagram,
    present_cast_result,
)
from trng_iching.iching import cast_from_lines
from trng_iching.method_profiles import MYRIAD_ORDER, MYRIAD_PROFILE, MYRIAD_MIN_COVERAGE_PERCENT
from trng_iching.observations.myriad import myriad_window, observe_myriad_domain
from trng_iching.records import validate_myriad_record
from trng_iching.timeutil import iso_utc
from trng_iching.transport import utcnow

_LOG = logging.getLogger(__name__)


class Attempt:
    """One Myriad Phenomena attempt; fields fill in as the transaction proceeds."""

    __slots__ = ("anchor", "start", "end", "evidence", "reasons", "cast", "record")

    def __init__(self, anchor: datetime, start: datetime, end: datetime):
        self.anchor, self.start, self.end = anchor, start, end
        self.evidence: list = []
        self.reasons: list = []
        self.cast: dict | None = None
        self.record: dict | None = None


def begin() -> Attempt:
    """Freeze the request anchor and its fixed observation window."""
    anchor = utcnow()
    start, end = myriad_window(anchor)
    return Attempt(anchor, start, end)


def observe_and_cast(attempt: Attempt, *, ephemeris, reference, audit) -> None:
    """Acquire each domain once; form and project only if all six resolve.

    On return, ``attempt.reasons`` is non-empty for an unresolved attempt, otherwise
    ``attempt.record`` holds the validated record. ``attempt.cast`` and
    ``attempt.record`` are set as soon as they exist, before later steps can raise.
    """
    check_casting_time(attempt.anchor)
    with PinnedEphemeris(ephemeris) as session:
        for domain in MYRIAD_ORDER:
            try:
                item = observe_myriad_domain(domain, start=attempt.start, end=attempt.end,
                                             session=session, anchor=attempt.anchor)
                attempt.evidence.append(item)
                if item['line'] is None:
                    reason = dict(domain=domain, code=item['reason'])
                    if 'block_coverage' in item:
                        reason['block_coverage'] = item['block_coverage']
                    attempt.reasons.append(reason)
            except Exception as exc:
                debug_failure('physical_' + domain, exc)
                attempt.reasons.append(dict(domain=domain, **failure_reason(exc)))
        if attempt.reasons:
            return
        attempt.cast = form_once(attempt.anchor, lambda: cast_from_lines(
            [item['line'] for item in attempt.evidence], audit=audit))
        context = cast_context(sample=None, cast=attempt.cast, cast_time=attempt.anchor,
                               ephemeris_path=ephemeris, reference_file=reference,
                               audit=audit, ephemeris_session=session)
        record = attempt.record = present_cast_result(context, audit=audit)
        record['myriad_phenomena'] = dict(
            profile=MYRIAD_PROFILE, experimental=True, ready_for_production=False,
            domains_bottom_to_top=list(MYRIAD_ORDER),
            request_anchor_utc=iso_utc(attempt.anchor), window_start_utc=iso_utc(attempt.start),
            window_end_utc=iso_utc(attempt.end), block_seconds=1800, fixed_lag_seconds=1800,
            min_block_coverage_percent=MYRIAD_MIN_COVERAGE_PERCENT,
            time_semantics='native_label_means_not_continuous_measurement_support',
            uncertainty_semantics='reported_value_trends_no_calibrated_error_bound',
            domain_evidence=attempt.evidence)
        validate_myriad_record(record)


def unresolved_outcome(attempt: Attempt) -> dict:
    """cast-outcome-v1 for an attempt whose observations did not all resolve."""
    outcome = no_hexagram('mph', 'unresolved', attempt.reasons)
    outcome.update(anchor_utc=iso_utc(attempt.anchor),
                   window_start_utc=iso_utc(attempt.start), window_end_utc=iso_utc(attempt.end))
    return outcome


def assembly_only_record(attempt: Attempt) -> dict:
    """Recovery record when the cast formed but projection did not complete."""
    return dict(schema_version='myriad-phenomena-assembly-only-v0.1', mode='live_myriad_phenomena_cast',
                status='presentation_partial', timestamp=iso_utc(attempt.anchor), cast=attempt.cast,
                domain_evidence=attempt.evidence)
