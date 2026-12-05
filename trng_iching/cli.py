"""Command-line interface: argument parsing, method dispatch and all terminal output.

Casting itself lives in casting.py (shared core, Quantum/manual), heaven_earth_cast.py and
myriad_cast.py; this module owns stdout/stderr, --json-out and exit codes.
Optional astronomy/calendar failures never trigger a redraw or erase a valid cast.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import date
from pathlib import Path

from trng_iching import heaven_earth_cast
from trng_iching import myriad_cast
from trng_iching.astronomy import PinnedEphemeris, calculate_reference
from trng_iching.casting import (
    _CastingTimeAlreadyFormed, QuantumAcquisitionError, debug_failure, failure_reason,
    live_cast, manual_reference_cast, no_hexagram, present_cast_result, utc_timestamp,
)
from trng_iching.human_view import TRADITIONS, render_human, render_no_hexagram
from trng_iching.lunisolar import lookup_hko_date, sync_hko_years
from trng_iching.method_profiles import HEAVEN_EARTH_MODE, SOURCE_POLICY_REVIEW
from trng_iching.records import validate_heaven_earth_record
from trng_iching.transport import QRNG_ENDPOINTS
from trng_iching.timeutil import query_sntp, use_cast_clock, attach_time_reference

ROOT = Path(__file__).resolve().parents[1]

_LOG = logging.getLogger("trng_iching.__main__")


# ---------------------------------------------------------------------------
# Opt-in project diagnostics (never enable third-party HTTP debug logging)
# ---------------------------------------------------------------------------

def _configure_debug(enabled: bool) -> None:
    """Keep project diagnostics on stderr and independent of record output."""
    logger = logging.getLogger("trng_iching")
    logger.propagate = False
    logger.handlers.clear()
    logger.setLevel(logging.DEBUG if enabled else logging.CRITICAL + 1)
    if enabled:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("[%(levelname)s][%(name)s] %(message)s"))
        logger.addHandler(handler)


# ---------------------------------------------------------------------------
# Terminal output
# ---------------------------------------------------------------------------

def _write_human(value: str) -> None:
    # Windows console uses Python's Unicode console writer; redirected streams
    # may have a legacy encoding. Emit UTF-8 when necessary.
    try:
        sys.stdout.write(value)
    except UnicodeEncodeError:
        if not hasattr(sys.stdout, "buffer"):
            raise
        sys.stdout.flush()
        sys.stdout.buffer.write(value.encode("utf-8"))
        sys.stdout.buffer.flush()


def _report_formed_failure(method, phase, exc):
    """A step after formation failed: the record is already on stdout and nothing is
    acquired again. Same stderr line for every method; exit status 1 follows."""
    print(f"ERROR [{type(exc).__name__}]: {method} cast formed; {phase} failed: {exc}", file=sys.stderr)


def _emit_no_hexagram(args, outcome):
    """Show the outcome without creating a cast record or reading classical text."""
    try:
        if args.view == 'human':
            _write_human(render_no_hexagram(outcome))
        else:
            sys.stdout.write(json.dumps(outcome, ensure_ascii=True, indent=2) + '\n')
        if args.json_out is not None:
            # --json-out is reserved for formed casting records.
            print("No cast record saved; no hexagram formed.", file=sys.stderr)
    except Exception as exc:
        debug_failure("outcome_output", exc)
        print("ERROR [OutcomeOutputFailed]: No hexagram was formed.", file=sys.stderr)
        return 1
    return 3 if outcome['status'] == 'unresolved' else 1


# ---------------------------------------------------------------------------
# Heaven and Earth: run the transaction, then save, display and recover
# ---------------------------------------------------------------------------

def _heaven_earth_run(args):
    """Single Heaven and Earth transaction using the common JSON and Human View contract.

    Diagnostics are opt-in on success and emitted on failure. Never
    automatically save, retry or redraw.
    """
    summary = dict(mode=HEAVEN_EARTH_MODE, status='aborted', source=args.source or 'trng.info',
                   hexagram_assembled=False, five_domain_http_attempts=0, qrng_logical_attempts=0,
                   actual_source_use_approved=False, ready_for_production=False,
                   source_policy_review=SOURCE_POLICY_REVIEW)
    formed = record = human = payload = failure = None
    output_attempted = False
    phase = 'preflight'
    try:
        # Fail before loading the kernel or requesting any source.
        heaven_earth_cast.check_dependencies()
        with PinnedEphemeris(args.ephemeris) as session:
            summary, formed = heaven_earth_cast.observe_and_cast(source=summary['source'],
                                                                 session=session, audit=args.audit)
            summary['mode'] = HEAVEN_EARTH_MODE
            if formed is not None:
                phase = 'projection'
                record = heaven_earth_cast.project(formed, summary, ephemeris=args.ephemeris,
                                                  reference=args.reference, audit=args.audit,
                                                  session=session)
                validate_heaven_earth_record(record)
                attach_time_reference(record)
                payload = json.dumps(record, ensure_ascii=True, indent=2, allow_nan=False) + '\n'
                summary['reference_context'] = ('COMPLETE' if record['status'] == 'complete' else 'PARTIAL')
                summary['events'].append('projection_pass')
            else:
                summary['reference_context'] = 'NOT_RUN'
        if formed is not None:
            # Saved records describe assembly/context, not success of the output channel.
            summary['classical_text'] = 'NOT_REQUESTED'
            if args.text:
                summary['classical_text'] = 'PENDING'
            if args.json_out is not None:
                phase = 'save'
                with args.json_out.open('x', encoding='utf-8', newline='\n') as out:
                    out.write(payload)
                summary['save'] = 'PASS'
            if args.view == 'human':
                phase = 'human_view'
                # Display-only: already validated inputs, not added to the saved record.
                human = render_human(record, classical=args.text, observations=formed['records'],
                                     source_details=args.source_details,
                                     traditions=args.traditions)
                summary['events'].append('human_view_pass')
                if args.text:
                    summary['classical_text'] = 'PASS'
            phase = 'output'
            if args.view == 'human':
                if args.audit and args.json_out is None:
                    output_attempted = True
                    sys.stdout.write(payload + '\n')
                output_attempted = True
                _write_human(human)
            elif args.view == 'json':
                output_attempted = True
                sys.stdout.write(payload)
            summary['presentation'] = ('NOT_REQUESTED' if args.view == 'summary' else 'PASS')
            if summary['reference_context'] != 'COMPLETE':
                summary['status'] = 'LIVE_HEAVEN_EARTH_CONTEXT_PARTIAL'
            elif args.view == 'summary':
                summary['status'] = 'LIVE_HEAVEN_EARTH_SUMMARY_PASS'
            else:
                summary['status'] = 'LIVE_HEAVEN_EARTH_END_TO_END_PASS'
    except Exception as exc:
        debug_failure(phase, exc)
        summary.update(status='LIVE_HEAVEN_EARTH_PRESENTATION_PARTIAL' if formed is not None else 'aborted',
                       failure_phase=phase, error_type=type(exc).__name__, presentation='FAILED')
        if args.text and summary.get('classical_text') == 'PENDING':
            summary['classical_text'] = 'FAILED' if phase == 'human_view' else 'NOT_RUN'
        if formed is not None:
            failure = (phase, exc)
            summary['hexagram_assembled'] = True
            # Recover the formed record if projection fails, except in summary view.
            if args.view != 'summary' and not output_attempted:
                recovery = payload or json.dumps(attach_time_reference(heaven_earth_cast.assembly_only_record(formed)), ensure_ascii=True, indent=2) + '\n'
                sys.stdout.write(recovery)
    # Keep diagnostics separate from the normal JSON or Human View output.
    summary['disclosure'] = 'Redacted diagnostic summary; no raw entropy, observed values, lines or hexagram'
    ok = summary['status'] in ('LIVE_HEAVEN_EARTH_SUMMARY_PASS', 'LIVE_HEAVEN_EARTH_END_TO_END_PASS')
    _LOG.debug("Heaven and Earth finished status=%s qrng_attempts=%s assembled=%s",
               summary['status'], summary['qrng_logical_attempts'],
               summary['hexagram_assembled'])
    if formed is None:
        outcome = heaven_earth_cast.no_hexagram_outcome(summary)
        if args.view == 'summary':
            outcome['diagnostics'] = summary
        elif args.audit or args.debug:
            sys.stderr.write(json.dumps(summary, ensure_ascii=True, indent=2, allow_nan=False) + '\n')
        return _emit_no_hexagram(args, outcome)
    if args.view == 'summary' or args.audit or not ok:
        stream = sys.stdout if args.view == 'summary' else sys.stderr
        stream.write(json.dumps(summary, ensure_ascii=True, indent=2, allow_nan=False) + '\n')
    if failure is not None:
        _report_formed_failure('Heaven and Earth', *failure)
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# Myriad Phenomena: run the transaction, then save, display and recover
# ---------------------------------------------------------------------------

def _myriad_run(args: argparse.Namespace) -> int:
    """Experimental live cast using six fixed natural sources, without QRNG."""
    attempt = myriad_cast.begin()
    phase = 'projection'  # failures before formation leave attempt.cast unset
    try:
        myriad_cast.observe_and_cast(attempt, ephemeris=args.ephemeris, reference=args.reference,
                                     audit=args.audit)
        if attempt.reasons:
            return _emit_no_hexagram(args, myriad_cast.unresolved_outcome(attempt))
        record = attach_time_reference(attempt.record)
        payload = json.dumps(record, ensure_ascii=True, indent=2, allow_nan=False) + '\n'
        if args.json_out is not None:
            phase = 'save'
            with args.json_out.open('x', encoding='utf-8', newline='\n') as output:
                output.write(payload)
        if args.view == 'human':
            phase = 'human_view'
            human = render_human(record, classical=args.text, traditions=args.traditions,
                                 source_details=args.source_details)
            phase = 'output'
            if args.audit and args.json_out is None:
                sys.stdout.write(payload + '\n')
            _write_human(human)
        else:
            phase = 'output'
            sys.stdout.write(payload)
        return 0
    except Exception as exc:
        debug_failure('physical_execution', exc)
        if attempt.cast is not None:
            recovery = attempt.record if attempt.record is not None else myriad_cast.assembly_only_record(attempt)
            sys.stdout.write(json.dumps(attach_time_reference(recovery), ensure_ascii=True, indent=2) + '\n')
            _report_formed_failure('Myriad Phenomena', phase, exc)
            return 1
        code = ('casting_time_already_formed' if isinstance(exc, _CastingTimeAlreadyFormed)
                else 'execution_failed')
        return _emit_no_hexagram(args, no_hexagram('mph', 'error',
                                                  [dict(domain=None, code=code)]))


# ---------------------------------------------------------------------------
# Command-line interface and dispatch
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    """Define the shared casting, reference and read-only view commands."""
    # Abbreviated options are rejected: a new option must never change what an
    # existing abbreviation means (or turn a typo into a live cast).
    parser = argparse.ArgumentParser(description="TRNG I Ching deterministic research CLI",
                                     allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)

    astronomy = commands.add_parser(
        "astronomy", allow_abbrev=False, help="Compute astronomical reference data without acquiring TRNG"
    )
    astronomy.add_argument(
        "--at", required=True,
        help="UTC or offset-aware ISO 8601 timestamp, e.g. 2026-11-23T05:01:47Z",
    )
    astronomy.add_argument(
        "--start", required=True, help="UTC search start (YYYY-MM-DD)"
    )
    astronomy.add_argument(
        "--days", type=int, default=45, help="Search days (1 to 400)"
    )
    astronomy.add_argument(
        "--ephemeris", type=Path, default=ROOT / "data" / "de440s.bsp",
        help="Pinned local JPL kernel",
    )

    sync = commands.add_parser(
        "calendar-sync", allow_abbrev=False, help="Explicitly sync HKO year tables to a compact local reference"
    )
    sync.add_argument("--years", type=int, nargs="+", required=True)
    sync.add_argument("--reference", type=Path, default=ROOT / "data" / "calendar_reference.json")

    lookup = commands.add_parser(
        "calendar", allow_abbrev=False, help="Lookup an official Chinese lunar date without HTTP or astronomy"
    )
    lookup.add_argument("--date", required=True, help="Gregorian date YYYY-MM-DD")
    lookup.add_argument("--reference", type=Path, default=ROOT / "data" / "calendar_reference.json")

    cast_parser = commands.add_parser(
        "cast", allow_abbrev=False, help="Casting methods and local calendar/JPL context",
        epilog="Exit status: 0 completed; 1 error (a formed cast's JSON is still printed); "
               "2 invalid command line, nothing acquired; 3 unresolved, no hexagram. "
               "Options must be spelled in full.",
    )
    cast_parser.add_argument(
        "--method", choices=("quantum", "heaven-earth", "mph"), default="quantum",
        help="quantum: Quantum; heaven-earth: five-phase observations and quantum; mph: six natural observations",
    )
    cast_input = cast_parser.add_mutually_exclusive_group()
    cast_input.add_argument(
        "--source", choices=tuple(QRNG_ENDPOINTS),
        help="Quantum randomness provider (default: trng.info)",
    )
    cast_input.add_argument(
        "--hex", dest="reference_hex",
        help="Manual fixed six-hex-digit verification; never calls TRNG",
    )
    cast_parser.add_argument(
        "--at",
        help="Reference time for --hex only; enables integrated offline context",
    )
    cast_parser.add_argument(
        "--ephemeris", type=Path, default=ROOT / "data" / "de440s.bsp",
        help="Pinned local JPL kernel",
    )
    cast_parser.add_argument(
        "--reference", type=Path, default=ROOT / "data" / "calendar_reference.json",
        help="Offline official HKO month-start index",
    )

    cast_parser.add_argument(
        "--audit", action="store_true",
        help="Include full provenance, bit groups and conversion conventions",
    )

    cast_parser.add_argument("--view", choices=("summary", "json", "human"),
                             help="Default JSON; summary is a redacted Heaven and Earth diagnostic")
    cast_parser.add_argument("--json-out", type=Path,
                             help="Optionally save the same cast JSON to a new file")
    view = commands.add_parser("view", allow_abbrev=False, help="Render a saved cast without TRNG")
    view.add_argument("--input", type=Path, required=True)
    for command in (astronomy, sync, lookup, cast_parser, view):
        command.add_argument("--debug", action="store_true",
                             help="Emit redacted execution diagnostics to stderr")
    for command in (cast_parser, view):
        command.add_argument("--text", action="store_true", help="Show local classical text in Human View")
        command.add_argument("--traditions", nargs="*", choices=TRADITIONS, metavar="NAME",
                             help="Show Interpretation References in Human View (source lookups, no"
                                  " judgment): bianzhan, meihua, najia; no name shows all three")
        command.add_argument("--source-details", action="store_true",
                             help="With --traditions: cite the work, chapter and page behind each reference")

    return parser


def _validate_cast_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Reject incompatible options before any acquisition or file write."""
    if args.command in ("cast", "view"):
        traditions = args.traditions is not None
        if args.source_details and not traditions:
            parser.error("--source-details requires --traditions")
    if args.command == "cast":
        if args.view is None:
            args.view = "json"
        if args.method == "mph":
            # Physical observations cannot be replaced by quantum or manual input.
            if args.source is not None or args.reference_hex is not None or args.at is not None:
                parser.error("Myriad Phenomena does not accept --source, --hex or --at")
            if args.view == "summary":
                parser.error("Summary view is Heaven and Earth only")
        elif args.method == "heaven-earth":
            if args.reference_hex is not None or args.at is not None:
                parser.error("Heaven and Earth does not accept --hex or --at")
            if args.view == "summary" and (args.audit or args.json_out is not None):
                parser.error("Heaven and Earth summary view cannot be combined with audit or saving")
        else:
            if args.view == "summary":
                parser.error("Summary view is Heaven and Earth only")
            if args.at is not None and args.reference_hex is None:
                parser.error("--at requires --hex; live casts use actual TRNG receive time")
        for flag, used in (("--text", args.text), ("--traditions", traditions),
                           ("--source-details", args.source_details)):
            if used and args.view != "human":
                parser.error(f"{flag} requires --view human")
        if args.json_out is not None and args.json_out.exists():
            parser.error("--json-out must be a new file; existing records are not overwritten")


def main(argv: list[str] | None = None) -> int:
    """Dispatch one command and return its process exit status."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    _configure_debug(args.debug)
    _LOG.debug("command=%s method=%s", args.command, getattr(args, "method", None))
    _validate_cast_args(parser, args)
    if args.command == "cast" and args.reference_hex is None:
        try:
            reference = query_sntp()
        except (OSError, ValueError):
            return _emit_no_hexagram(args, no_hexagram(
                args.method, 'error', [dict(domain=None, code='time_reference_unavailable')]))
        with use_cast_clock(reference):
            return _dispatch(args)
    return _dispatch(args)


def _dispatch(args) -> int:
    if args.command == "cast" and args.method == "mph":
        return _myriad_run(args)
    if args.command == "cast" and args.method == "heaven-earth":
        return _heaven_earth_run(args)
    try:
        if args.command == "view":
            result = json.loads(args.input.read_text(encoding="utf-8-sig"))
            _write_human(render_human(result, classical=args.text, traditions=args.traditions,
                                      source_details=args.source_details))
            return 0
        if args.command == "astronomy":
            if not 1 <= args.days <= 400:
                raise ValueError("--days must be between 1 and 400")
            result = calculate_reference(
                cast_time_utc=utc_timestamp(args.at),
                start_date=date.fromisoformat(args.start),
                days=args.days,
                ephemeris_path=args.ephemeris,
            )
        elif args.command == "calendar-sync":
            result = sync_hko_years(years=args.years, path=args.reference)
        elif args.command == "calendar":
            result = lookup_hko_date(
                day=date.fromisoformat(args.date), path=args.reference
            )
        elif args.command == "cast":
            if args.reference_hex is not None:
                result = manual_reference_cast(reference_hex=args.reference_hex, at=args.at,
                                               ephemeris=args.ephemeris, reference=args.reference,
                                               audit=args.audit)
            else:
                if args.at is not None:
                    raise ValueError(
                        "--at requires --hex; live casts use actual TRNG receive time"
                    )
                result = live_cast(source=args.source, ephemeris=args.ephemeris,
                                   reference=args.reference, audit=args.audit)
        else:
            raise ValueError(f"Unsupported command: {args.command}")
    except _CastingTimeAlreadyFormed:
        return _emit_no_hexagram(
            args, no_hexagram('quantum', 'error',
                               [dict(domain=None, code='casting_time_already_formed')]))
    except QuantumAcquisitionError as exc:
        outcome = no_hexagram('quantum', 'error',
                               [dict(domain='Quantum', **failure_reason(exc.__cause__))])
        outcome['error_type'] = str(exc)
        return _emit_no_hexagram(args, outcome)
    except Exception as exc:
        debug_failure("command_execution", exc)
        print(f"ERROR [{type(exc).__name__}]: {exc}", file=sys.stderr)
        return 1

    if args.command == "cast":
        result = attach_time_reference(present_cast_result(result, audit=args.audit))

    # Keep the canonical JSON ASCII-safe for existing consumers.
    payload = json.dumps(result, ensure_ascii=True, indent=2) + "\n"
    phase = "output"
    try:
        if args.command == "cast" and args.json_out is not None:
            phase = "save"
            try:
                with args.json_out.open("x", encoding="utf-8", newline="\n") as output:
                    output.write(payload)
            except OSError:
                # Preserve the already acquired record even if file saving fails.
                sys.stdout.write(payload)
                raise
        if args.command == "cast" and args.view == "human":
            json_emitted = args.audit and args.json_out is None
            phase = "output"
            if json_emitted:
                sys.stdout.write(payload + "\n")
                sys.stdout.flush()
            phase = "human_view"
            try:
                human = render_human(result, classical=args.text, traditions=args.traditions,
                                     source_details=args.source_details)
            except Exception:
                # The cast is already formed. Expose it even if optional
                # presentation fails, without saving or requesting entropy again.
                if not json_emitted:
                    sys.stdout.write(payload)
                    sys.stdout.flush()
                raise
            phase = "output"
            _write_human(human)
        else:
            phase = "output"
            sys.stdout.write(payload)
    except Exception as exc:
        debug_failure("output", exc)
        if args.command == "cast":
            _report_formed_failure("Manual reference" if args.reference_hex is not None else "Quantum",
                                   phase, exc)
        else:
            print(f"ERROR [{type(exc).__name__}]: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
