"""Market observation adapter and historical VTI research compatibility."""
from __future__ import annotations

import hashlib
import json
import logging
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from iching import line_from_trend
from method_profiles import WOOD_COMPOSITE_SOURCE, WOOD_COMPOSITE_PROFILE
from observations.common import base, epoch, number
from transport import (MAX_BYTES, TransportError, _decode_response, iso, utcnow,
                       windows_fetch, urllib_fetch)

_LOG = logging.getLogger("trng_iching.sources")

# ---------------------------------------------------------------------------
# Historical VTI Wood adapter (retained for research and record compatibility)
# ---------------------------------------------------------------------------

LEGACY_WOOD_PROFILE = 'mph-wood-vti-adjusted-candidate-v0.1'

LEGACY_WOOD_SOURCE = 'EODHD:VTI.US'

LEGACY_WOOD_PRICE_FIELD = 'adjusted_close'


def reject(reason, **meta):
    return dict(status='incomplete', line=None, reason=reason, **meta)


def evaluate_wood(rows, anchor, *, source, received_at=None):
    """Select exactly the last three completed sessions, then apply R-Trend."""
    import exchange_calendars as xc
    import pandas as pd

    meta = dict(profile=LEGACY_WOOD_PROFILE, source=source, field=LEGACY_WOOD_PRICE_FIELD,
                calendar='XNYS proxy for NYSE Arca regular session', calendar_version=xc.__version__,
                anchor=anchor.isoformat(), received_at=received_at.isoformat() if received_at else None,
                historical_as_of_verified=False)
    if anchor.tzinfo is None or anchor.utcoffset() is None:
        return reject('naive_anchor', **meta)
    if received_at is not None and (received_at.tzinfo is None or received_at.utcoffset() is None or received_at < anchor):
        return reject('invalid_receipt', **meta)
    if source != LEGACY_WOOD_SOURCE:
        return reject('source_mismatch', **meta)
    # Calendar derived independently of returned observations; no older-triple search.
    local = anchor.astimezone(ZoneInfo('America/New_York')).date()
    try:
        cal = xc.get_calendar(
            'XNYS',
            start=str(local-timedelta(days=60)),
            end=str(local+timedelta(days=7)),
        )
        completed = [s for s in cal.sessions if cal.session_close(s) <= pd.Timestamp(anchor)]
        if len(completed)<3:
            return reject('calendar_insufficient', **meta)
        sessions = completed[-3:]
        dates = [s.date().isoformat() for s in sessions]
        meta.update(endpoint_dates=dates, endpoint_close_utc=[cal.session_close(s).isoformat() for s in sessions])
    except Exception as e:
        return reject('calendar_error', detail=type(e).__name__, **meta)
    if not isinstance(rows,list):
        return reject('invalid_payload', **meta)
    indexed={}
    for row in rows:
        if not isinstance(row,dict):
            return reject('invalid_row', **meta)
        d=row.get('date')
        try:
            if date.fromisoformat(d).isoformat()!=d:
                raise ValueError()
        except (TypeError,ValueError):
            return reject('invalid_date', **meta)
        # Exclude not-yet-completed/future rows, even when returned by provider.
        if d>dates[-1]:
            continue
        if d in indexed:
            return reject('duplicate_date', **meta)
        indexed[d]=row
    if any(d not in indexed for d in dates):
        return reject('missing_expected_session', missing=[d for d in dates if d not in indexed], **meta)
    vals=[]
    raw=[]
    for d in dates:
        r=indexed[d]
        try:
            prices={k:Decimal(str(r[k])) for k in ('open','high','low','close',LEGACY_WOOD_PRICE_FIELD)}
            vol=Decimal(str(r['volume']))
            if not all(x.is_finite() and x>0 for x in prices.values()) or not vol.is_finite() or vol<=0 or vol!=vol.to_integral_value():
                raise ValueError()
            if not prices['low']<=min(prices['open'],prices['close'])<=max(prices['open'],prices['close'])<=prices['high']:
                raise ValueError()
        except (InvalidOperation,TypeError,KeyError,ValueError):
            return reject('invalid_expected_row', bad_date=d, **meta)
        vals.append(prices[LEGACY_WOOD_PRICE_FIELD])
        raw.append(dict(date=d,**{k:str(v) for k,v in prices.items()},volume=str(vol)))
    result=line_from_trend(vals)
    return dict(
        status='candidate_resolved' if result['line'] is not None else 'incomplete',
        **result,
        **meta,
        endpoints=raw,
    )


TWSE_INDEX = 'https://www.twse.com.tw/indicesReport/MFI94U?'
TAIFEX_TX = 'https://www.taifex.com.tw/cht/3/futDataDown'


def wood_schedule(anchor):
    """Select the three scheduled completed cash/night observations before reading prices."""
    import exchange_calendars as xc

    tz = ZoneInfo('Asia/Taipei')
    local = anchor.astimezone(tz).date()
    cal = xc.get_calendar('XTAI', start=str(local-timedelta(days=60)),
                          end=str(local+timedelta(days=40)))
    sessions = [x.date() for x in cal.sessions]
    schedule = []
    for d, next_day in zip(sessions, sessions[1:]):
        close = cal.session_close(d.isoformat()).to_pydatetime()
        night = datetime.combine(d+timedelta(days=1), datetime.min.time(), tzinfo=tz)
        night = (night+timedelta(hours=5)).astimezone(timezone.utc)
        if close <= anchor:
            schedule.append(dict(kind='cash', day=d.isoformat(), time=iso(close)))
        if night <= anchor:
            # Select the nearest monthly contract that has not expired at cash close.
            month = d.replace(day=1)
            third_wed = month+timedelta(days=(2-month.weekday()) % 7+14)
            expiry = next(x for x in sessions if x >= third_wed)
            if d >= expiry:
                month = (month+timedelta(days=32)).replace(day=1)
            schedule.append(dict(kind='night', day=d.isoformat(), time=iso(night),
                                 trade_date=next_day.isoformat(), contract=month.strftime('%Y%m')))
    if len(schedule) < 3:
        raise ValueError('insufficient XTAI calendar history')
    return schedule[-3:]


def wood_requests(anchor):
    schedule = wood_schedule(anchor)
    months = sorted({x['day'][:7].replace('-', '')+'01' for x in schedule})
    specs = [dict(source='TWSE', url=TWSE_INDEX+urlencode(dict(response='json', date=m)),
                  form=None) for m in months]
    nights = [x for x in schedule if x['kind'] == 'night']
    if nights:
        start = min(x['day'] for x in nights).replace('-', '/')
        end = max(x['trade_date'] for x in nights).replace('-', '/')
        specs.append(dict(source='TAIFEX', url=TAIFEX_TX,
                          form=dict(down_type='1', commodity_id='TX', commodity_id2='',
                                    queryStartDate=start, queryEndDate=end)))
    return schedule, specs


def parse_twse_index(doc):
    if (doc.get('stat') != 'OK' or doc.get('fields') != ['日　期', '發行量加權股價報酬指數']
            or not isinstance(doc.get('data'), list)):
        raise ValueError('unexpected TWSE index response')
    rows = {}
    for label, raw in doc['data']:
        y, m, d = map(int, label.split('/'))
        day = date(y+1911, m, d).isoformat()
        val = number(raw.replace(',', ''))
        if day in rows or val is None or val <= 0:
            raise ValueError('invalid TWSE index row')
        rows[day] = val
    return rows


# Every TAIFEX CSV column read below, by zero-based index, with the accepted
# header names. Names follow the official download (futDataDown form ->
# dlFutDataDown, down_type=1): 交易日期, 契約, 到期月份(週別), 收盤價, 成交量,
# 交易時段. '最後成交價' for index 6 is kept from the previous check and was not
# seen in the official CSV header; it is an unverified alias.
_TAIFEX_TX_COLUMNS = {
    0: ('交易日期',),
    1: ('契約',),
    2: ('到期月份(週別)',),
    6: ('收盤價', '最後成交價'),
    9: ('成交量',),
    17: ('交易時段',),
}


def _check_taifex_tx_header(header):
    """Fail closed unless every column used by the parser has its expected name."""
    import unicodedata

    # NFKC folds full-width punctuation such as （週別） to the ASCII form.
    names = [unicodedata.normalize('NFKC', x).strip() for x in header]
    if len(names) <= max(_TAIFEX_TX_COLUMNS) or any(
            names[i] not in accepted for i, accepted in _TAIFEX_TX_COLUMNS.items()):
        raise ValueError('unexpected TAIFEX CSV header')


def parse_taifex_tx(body):
    import csv
    import io

    try:
        text = body.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = body.decode('cp950')
    reader = csv.reader(io.StringIO(text))
    header = next(reader, None)
    if header is None:
        raise ValueError('unexpected TAIFEX CSV header')
    _check_taifex_tx_header(header)
    rows = {}
    for raw in reader:
        if not raw or not any(x.strip() for x in raw):
            continue
        if len(raw) < 18:
            raise ValueError('invalid TAIFEX row')
        d, product, contract = (x.strip() for x in raw[:3])
        if product != 'TX' or not re.fullmatch(r'[0-9]{6}', contract):
            continue
        day = date.fromisoformat(d.replace('/', '-')).isoformat()
        session = raw[17].strip()
        if session not in ('一般', '盤後'):
            raise ValueError('unexpected TAIFEX session')
        key = (day, contract, session)
        if key in rows:
            raise ValueError('duplicate TAIFEX contract/session')
        price, volume = number(raw[6].strip()), number(raw[9].strip())
        rows[key] = price if price is not None and price > 0 and volume is not None and volume > 0 else None
    return rows


def replay_wood_composite(endpoints, anchor):
    schedule = wood_schedule(anchor)
    if len(endpoints) != 3:
        raise ValueError('Wood endpoint count')
    values = []
    for spec, e in zip(schedule, endpoints):
        if any(e.get(k) != v for k, v in spec.items()):
            raise ValueError('Wood schedule mismatch')
        cash = number(e['cash'])
        if cash is None or cash <= 0:
            raise ValueError('invalid cash index')
        value = cash
        if spec['kind'] == 'night':
            regular, night = number(e['regular']), number(e['night'])
            if regular is None or night is None or min(regular, night) <= 0:
                raise ValueError('invalid futures prices')
            value = cash*night/regular
        values.append(value)
    return line_from_trend(values)


def observe_wood_composite(anchor):
    schedule, specs = wood_requests(anchor)
    fetch = windows_fetch if sys.platform == 'win32' else urllib_fetch
    cash, futures, evidence = {}, {}, []
    for spec in specs:
        requested = utcnow()
        _LOG.debug('Wood source=%s request started timeout_seconds=30', spec['source'])
        started = time.monotonic()
        try:
            meta, body = fetch(spec['url'], timeout=30, form=spec['form'])
        except TransportError as exc:
            exc.provider = spec['source']
            raise
        received = utcnow()
        _LOG.debug('Wood source=%s HTTP status=%s elapsed_seconds=%.6f response_bytes=%s',
                   spec['source'], meta.get('status'), time.monotonic()-started, len(body))
        if (meta.get('status') != 200 or meta.get('url') != spec['url']
                or not isinstance(body, bytes) or not 0 < len(body) <= MAX_BYTES):
            raise TransportError('invalid Wood response')
        if spec['source'] == 'TWSE':
            rows = parse_twse_index(_decode_response(spec['url'], meta, body, parse_float=Decimal))
            if set(cash) & set(rows):
                raise ValueError('duplicate TWSE date')
            cash.update(rows)
        else:
            rows = parse_taifex_tx(body)
            futures.update(rows)
        evidence.append(dict(**spec, requested_at=iso(requested), received_at=iso(received),
                             sha256=hashlib.sha256(body).hexdigest(), rows=len(rows)))
        _LOG.debug('Wood source=%s rows=%s', spec['source'], len(rows))
    digest = hashlib.sha256(json.dumps(evidence, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    out = base('Wood', anchor, 'request_anchored_composite', digest, evidence[-1]['received_at'])
    out.update(profile=WOOD_COMPOSITE_PROFILE, horizon={'kind':'completed_cash_or_night','count':1},
               component_requests=evidence, endpoint_times=[x['time'] for x in schedule])
    out['age_seconds'] = (anchor-epoch(schedule[-1]['time'])).total_seconds()
    endpoints = []
    for spec in schedule:
        value = cash.get(spec['day'])
        if value is None:
            _LOG.debug('Wood missing TWSE cash date=%s', spec['day'])
            return out | dict(reason='missing_expected_session')
        e = dict(**spec, cash=str(value))
        if spec['kind'] == 'night':
            regular = futures.get((spec['day'], spec['contract'], '一般'))
            night = futures.get((spec['trade_date'], spec['contract'], '盤後'))
            if regular is None or night is None:
                _LOG.debug('Wood missing TX contract=%s regular_date=%s night_trade_date=%s regular_present=%s night_present=%s',
                           spec['contract'], spec['day'], spec['trade_date'], regular is not None, night is not None)
                return out | dict(reason='missing_expected_session')
            e.update(regular=str(regular), night=str(night))
        endpoints.append(e)
    trend = replay_wood_composite(endpoints, anchor)
    _LOG.debug('Wood composite endpoints=%s values=%s', schedule, trend['values'])
    return out | trend | dict(endpoints=endpoints,
                              status='candidate_resolved' if trend['line'] is not None else 'incomplete')
