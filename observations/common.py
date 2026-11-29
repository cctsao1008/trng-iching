"""Shared observation helpers and Heaven and Earth evidence envelope."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from method_profiles import HEAVEN_EARTH_CONTRACT_VERSION, HEAVEN_EARTH_PROFILES


def epoch(x):
    return datetime.fromisoformat(x.replace('Z','+00:00'))

def aware(t):
    return isinstance(t,datetime) and t.utcoffset() is not None


def number(v):
    try:
        x=Decimal(str(v))
        return x if x.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def grid_floor(t, seconds):
    return datetime.fromtimestamp(int(t.timestamp())//seconds*seconds,timezone.utc)


def base(domain, anchor, evidence, sha, receipt=None):
    """Create the common evidence envelope without claiming source finality."""
    source,unit,cadence,cap,qc=HEAVEN_EARTH_PROFILES[domain]
    return dict(contract=HEAVEN_EARTH_CONTRACT_VERSION,domain=domain,source=source,unit=unit,anchor=anchor.isoformat(),
                evidence_kind=evidence,input_sha256=sha,received_at=receipt, historical_as_of_verified=False,
                native_cadence_seconds=cadence,horizon={'kind':'session','count':1} if domain=='Wood' else {'kind':'elapsed','seconds':1800},
                max_age_seconds=cap,qc_policy=qc,quality_status='provisional',status='incomplete',line=None,reason='not_evaluated')


def utc_label(s):
    t=datetime.fromisoformat(s.replace('Z','+00:00'))
    # Source-native naive labels are UTC per the endpoint convention.
    return t.replace(tzinfo=timezone.utc) if t.utcoffset() is None else t.astimezone(timezone.utc)
