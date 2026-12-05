"""ISO 8601 helpers and a scoped network-referenced live-casting clock."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
import time


def parse_iso(value: str) -> datetime:
    """Parse an ISO 8601 timestamp, accepting a trailing ``Z`` on every Python version."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def iso_utc(value: datetime) -> str:
    """Format as UTC with microseconds and a ``Z`` suffix."""
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


# One UTC estimate per live CLI transaction. No device-clock timestamp or offset
# is retained. Non-casting tools (including the scheduled collector) keep their
# existing OS clock; deterministic/manual operations do not contact NTP.
NTP_HOST = "time.stdtime.gov.tw"
_NTP_UNIX = 2208988800
_NTP_ERA = 1 << 32
_CLOCK = ContextVar("casting_clock", default=None)


def _ntp_seconds(raw):
    import struct
    seconds, fraction = struct.unpack("!II", raw)
    # Unwrap to the era containing 2020–2100, without trusting the device date.
    if seconds < 3786825600:  # 2020-01-01 in NTP seconds
        seconds += _NTP_ERA
    return seconds - _NTP_UNIX + fraction / _NTP_ERA


def query_sntp():
    """One bounded UDP query; return estimated Unix UTC and monotonic receipt."""
    import socket
    import struct

    request = bytearray(48)
    request[0] = 0x23  # LI=0, VN=4, mode=3
    # Required client transmit timestamp, used only to match the reply.
    # Its wall-clock value is not used to derive UTC or saved in any record.
    sent = time.time() + _NTP_UNIX
    whole = int(sent)
    request[40:48] = struct.pack("!II", whole % _NTP_ERA,
                                 int((sent - whole) * _NTP_ERA) % _NTP_ERA)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(3.0)
        sock.connect((NTP_HOST, 123))
        start = time.monotonic()
        sock.send(request)
        reply = sock.recv(512)
        received = time.monotonic()
    if len(reply) < 48 or reply[24:32] != request[40:48]:
        raise ValueError("NTP response identity")
    li, version, mode = reply[0] >> 6, (reply[0] >> 3) & 7, reply[0] & 7
    if li == 3 or version not in (3, 4) or mode != 4 or not 1 <= reply[1] <= 15:
        raise ValueError("NTP server not synchronized")
    if reply[32:40] == bytes(8) or reply[40:48] == bytes(8):
        raise ValueError("NTP missing timestamp")
    t2, t3 = _ntp_seconds(reply[32:40]), _ntp_seconds(reply[40:48])
    rtt = received - start
    network = rtt - (t3 - t2)
    if not (0 <= t3 - t2 <= 3 and 0 <= rtt <= 3 and network >= -0.01):
        raise ValueError("NTP invalid timing")
    estimate = t3 + max(0.0, network) / 2
    if not 2020 <= datetime.fromtimestamp(estimate, timezone.utc).year <= 2100:
        raise ValueError("NTP time outside supported era")
    return estimate, received


@contextmanager
def use_cast_clock(reference):
    token = _CLOCK.set(reference)
    try:
        yield
    finally:
        _CLOCK.reset(token)


def current_utc():
    reference = _CLOCK.get()
    if reference is None:
        return datetime.now(timezone.utc)
    epoch, monotonic_at_receipt = reference
    return datetime.fromtimestamp(epoch + time.monotonic() - monotonic_at_receipt,
                                  timezone.utc)


def attach_time_reference(record):
    """Add source identity only to a newly formed, network-timed CLI record."""
    if _CLOCK.get() is not None:
        record["time_reference"] = {"method": "sntp", "source": NTP_HOST}
    return record
