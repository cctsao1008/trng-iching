"""Six native observation channels and frozen Myriad Phenomena line selection."""
from __future__ import annotations

import hashlib
import logging
import re
from datetime import timedelta, timezone
from decimal import Decimal
from urllib.parse import urlencode

from trng_iching.iching import line_from_trend, cast_from_lines
from trng_iching.method_profiles import MYRIAD_PRODUCTS, MYRIAD_MIN_COVERAGE_PERCENT
from trng_iching.observations.common import aware, grid_floor, number, utc_label
from trng_iching.timeutil import parse_iso, iso_utc
from trng_iching.observations.noaa import parse_solar_product, parse_water
from trng_iching.transport import (MAX_BYTES, TIMEOUT, TransportError, _decode_response,
                       acquire_observation, default_fetch, iso, utcnow, windows_fetch, urllib_fetch)

_LOG = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Myriad Phenomena source acquisition, native-label selection and R-Trend mapping
# ---------------------------------------------------------------------------

NATIVE_RESEARCH_SOURCE_IDS = ('D06', 'D26-NEST')


def _native_bounds(start, end):
    """Use bounded, half-open UTC intervals; never infer a casting window."""
    if not aware(start) or not aware(end):
        raise ValueError('physical source bounds require timezones')
    start, end = start.astimezone(timezone.utc), end.astimezone(timezone.utc)
    if any(t.second or t.microsecond for t in (start, end)):
        raise ValueError('physical source bounds must be minute aligned')
    if not timedelta(0) < end-start <= timedelta(days=1):
        raise ValueError('physical source interval must be within 24 hours')
    return start, end


def native_source_url(source, start, end):
    """Build an explicit native-product request, without source fallback."""
    start, end = _native_bounds(start, end)
    if source == 'D06':
        fmt = '%Y-%m-%dT%H:%M:%SZ'
        return 'https://geomag.usgs.gov/ws/data/?' + urlencode(dict(
            id='BOU', elements='F', sampling_period=1, type='R0', format='json',
            starttime=start.strftime(fmt),
            endtime=(end-timedelta(seconds=1)).strftime(fmt)))
    if source == 'D26-NEST':
        # NEST documents 0 as best available resolution, not guaranteed 1 min.
        params = {'wget': 1, 'stations[]': 'OULU', 'output': 'ascii',
                  'tabchoice': 'ori', 'dtype': 'corr_for_efficiency',
                  'date_choice': 'bydate', 'tresolution': 0, 'yunits': 0}
        for prefix, t in (('start', start), ('end', end)):
            for name, attr in (('year', 'year'), ('month', 'month'), ('day', 'day'),
                               ('hour', 'hour'), ('min', 'minute')):
                params[prefix+'_'+name] = getattr(t, attr)
        return 'https://www.nmdb.eu/nest/draw_graph.php?' + urlencode(params)
    raise ValueError('unknown physical source')


def parse_usgs_geomag(doc):
    """Candidate USGS JSON shape; retain native F, never derive it from XYZ."""
    imo = doc['metadata']['intermagnet']['imo']
    if imo['iaga_code'] != 'BOU':
        raise ValueError('unexpected geomagnetic observatory')
    channels = doc['values']
    if not isinstance(channels, list) or len(channels) != 1:
        raise ValueError('expected one geomagnetic channel')
    channel = channels[0]
    if channel['metadata']['element'] != 'F':
        raise ValueError('expected native F channel')
    times, values = doc['times'], channel['values']
    if not isinstance(times, list) or not isinstance(values, list) or len(times) != len(values):
        raise ValueError('geomagnetic array mismatch')
    return [(utc_label(t), number(v)) for t, v in zip(times, values)], {
        'station': 'BOU', 'channel': 'F', 'unit_requested': 'nT',
        'channel_metadata': channel['metadata'], 'generated': doc['metadata'].get('generated')}


def parse_nmdb_nest(text):
    """Parse the observed NEST wget ASCII product, not arbitrary HTML."""
    if not isinstance(text, str) or text.lstrip().startswith('<'):
        raise ValueError('expected direct NEST ASCII text')
    required = {
        'STATION': 'OULU', 'NMDB TABLE': 'original',
        'DATA TYPE': 'corr_for_efficiency(MCORR_E)',
        'AVERAGING': 'No', 'ORIGINAL RES': '1 min',
    }
    fields, headers, rows = {}, [], []
    column_seen = interval_start = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith('#'):
            if column_seen:
                raise ValueError('unexpected NEST header after data column')
            headers.append(line)
            if line == '# Timestamps always correspond to the beginning of the time interval':
                interval_start = True
            match = re.fullmatch(r'#\s*(STATION|START TIME|END TIME|NMDB TABLE|DATA TYPE|AVERAGING|ORIGINAL RES):\s*(.+)', line)
            if match:
                key, value = match.groups()
                if key in fields:
                    raise ValueError('duplicate NEST metadata: ' + key)
                fields[key] = value
            continue
        if re.fullmatch(r'start_date_time\s+MCORR_E', line):
            if column_seen or not interval_start or any(fields.get(k) != v for k, v in required.items()):
                raise ValueError('NEST product metadata mismatch')
            if not all(k in fields for k in ('START TIME', 'END TIME')):
                raise ValueError('NEST query bounds missing')
            column_seen = True
            continue
        if not column_seen:
            raise ValueError('NEST data column not verified')
        match = re.fullmatch(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s*;\s*([^;]*)', line)
        if not match:
            raise ValueError('unrecognized NEST ASCII row')
        stamp, raw = match.groups()
        missing = raw.strip().lower() in ('', 'null', 'nan')
        value = None if missing else number(raw.strip())
        if value is None and not missing:
            raise ValueError('unrecognized NEST numeric field')
        rows.append((utc_label(stamp), value))
    if not column_seen:
        raise ValueError('NEST data column not verified')
    bounds = []
    for key in ('START TIME', 'END TIME'):
        raw = fields[key]
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} UTC', raw):
            raise ValueError('invalid NEST UTC query bound')
        bounds.append(utc_label(raw[:-4]))
    if bounds[0] >= bounds[1]:
        raise ValueError('invalid NEST query interval')
    return rows, dict(station='OULU', column='MCORR_E', table=fields['NMDB TABLE'],
                      data_type=fields['DATA TYPE'], averaging=fields['AVERAGING'],
                      reported_original_resolution_seconds=60,
                      query_start_utc=iso(bounds[0]), query_end_utc=iso(bounds[1]),
                      unit_requested='counts/s', headers=headers)


def inspect_native_rows(source, rows, start, end):
    """Preserve missing/duplicate labels; report native cadence as a candidate."""
    start, end = _native_bounds(start, end)
    if source not in NATIVE_RESEARCH_SOURCE_IDS:
        raise ValueError('unknown physical source')
    step = 1 if source == 'D06' else 60
    indexed = {}
    off_grid = outside = 0
    for stamp, value in rows:
        if not aware(stamp):
            raise ValueError('naive physical observation label')
        stamp = stamp.astimezone(timezone.utc)
        if not start <= stamp < end:
            outside += 1
            continue
        if grid_floor(stamp, step) != stamp:
            off_grid += 1
            continue
        indexed.setdefault(stamp, []).append(value)
    expected = int((end-start).total_seconds()) // step
    unique = sorted(indexed)
    valid = sum(len(v) == 1 and v[0] is not None and v[0] > 0
                for v in indexed.values())
    return dict(expected_labels=expected, distinct_labels=len(unique),
                unique_positive_labels=valid, missing_labels=expected-len(unique),
                duplicate_epochs=sum(len(v) > 1 for v in indexed.values()),
                off_grid_rows=off_grid, outside_rows=outside,
                candidate_cadence_seconds=step,
                observed_step_seconds=sorted({int((b-a).total_seconds())
                                              for a,b in zip(unique, unique[1:])}),
                earliest_label_utc=iso(unique[0]) if unique else None,
                latest_label_utc=iso(unique[-1]) if unique else None)


def acquire_native_observation(source, *, start, end, research_acknowledged=False,
                                 fetch=None, clock=utcnow):
    """One bounded research request; no live casting qualification implied.

    The caller must review provider terms before explicitly acknowledging
    research use. No automatic saving, retry, fallback or QRNG invocation.
    """
    if research_acknowledged is not True:
        raise ValueError('explicit physical research-use acknowledgement required')
    start, end = _native_bounds(start, end)
    url = native_source_url(source, start, end)
    requested = clock()
    if not aware(requested) or end > requested:
        raise ValueError('physical interval must be completed before request')
    fetch = fetch or default_fetch()
    timeout = 60 if source == 'D06' else TIMEOUT
    _LOG.debug("physical source=%s research request started timeout_seconds=%s", source, timeout)
    # Preserve the existing one-argument injected fetch interface.
    meta, body = (fetch(url, timeout=timeout) if fetch in (windows_fetch, urllib_fetch)
                  else fetch(url))
    received = clock()
    if not aware(received) or received < requested:
        raise TransportError('physical request chronology')
    if type(meta.get('status')) is not int or meta['status'] != 200 or meta.get('url') != url:
        raise TransportError('physical response identity mismatch')
    if not isinstance(body, bytes) or not 0 < len(body) <= MAX_BYTES:
        raise TransportError('empty or oversized physical response')
    if source == 'D06':
        rows, native = parse_usgs_geomag(_decode_response(url, meta, body, parse_float=Decimal))
    else:
        media = str(meta.get('content_type', '')).lower()
        if not ('text/plain' in media or 'text/html' in media):
            raise TransportError('expected NEST ASCII response')
        rows, native = parse_nmdb_nest(body.decode('utf-8-sig'))
        if (native['query_start_utc'], native['query_end_utc']) != (iso(start), iso(end)):
            raise ValueError('NEST response query bounds mismatch')
    coverage = inspect_native_rows(source, rows, start, end)
    evidence = dict(source=source, status='candidate_parsed', request_url=url,
                    start_utc=iso(start), end_exclusive_utc=iso(end),
                    requested_at=iso(requested), received_at=iso(received),
                    http_status=meta['status'], content_type=meta.get('content_type'),
                    entity_sha256=hashlib.sha256(body).hexdigest(),
                    entity_bytes=len(body), native_metadata=native, coverage=coverage,
                    timestamp_semantics=('measurement_interval_start' if source == 'D26-NEST'
                                         else 'native_sample_label_support_unverified'),
                    native_resolution_verified=False, source_qc_validated=False,
                    historical_as_of_verified=False, publication_time_utc=None,
                    actual_source_use_approved=False, ready_for_cast=False)
    _LOG.debug("physical source=%s candidate parsed rows=%s", source, len(rows))
    return evidence, rows

# Frozen Myriad Phenomena profile lives in method_profiles.py.


def myriad_window(anchor):
    """Three fixed 30-minute UTC bins, with a fixed 30-minute availability lag."""
    if not aware(anchor):
        raise ValueError('Myriad Phenomena anchor requires a timezone')
    end = grid_floor(anchor - timedelta(minutes=30), 1800)
    return end - timedelta(minutes=90), end


# Station-direct Oulu is a research candidate, not part of MYRIAD_ORDER or
# MYRIAD_PRODUCTS. Keep its actual units and product identity in evidence.
OULU_CANDIDATE_ID = 'D26-OULU'
OULU_CANDIDATE_PRODUCT = ('OULU:station:corrected', 'counts/min', 60)


def oulu_station_url(start, end):
    """One explicit station-direct 1-minute JSON query, no fallback."""
    start, end = _native_bounds(start, end)
    params = {'station': 'OULU'}
    for prefix, t in (('start', start), ('end', end)):
        params.update({prefix+'day': t.strftime('%d'),
                       prefix+'month': t.strftime('%m'),
                       prefix+'year': t.strftime('%Y'),
                       prefix+'time': t.strftime('%H:%M')})
    params.update(resolution=1, outputmode='json')
    return 'https://cosmicrays.oulu.fi/webform/onlinequery.cgi?' + urlencode(params)


def parse_oulu_station(doc, start, end):
    """Parse station-native corrected counts/min; do not correct or rescale."""
    start, end = _native_bounds(start, end)
    if not isinstance(doc, dict) or doc.get('station') != 'OULU NEUTRON MONITOR':
        raise ValueError('Oulu station identity mismatch')
    def label(value):
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', value.strip()):
            raise ValueError('invalid Oulu UTC time label')
        return utc_label(value.strip())
    if label(doc.get('start')) != start or label(doc.get('end')) != end:
        raise ValueError('Oulu response query bounds mismatch')
    info = doc.get('info')
    if not isinstance(info, list) or not all(isinstance(x, str) for x in info):
        raise ValueError('missing Oulu product description')
    description = ' '.join(info).lower()
    if 'pressure and efficiency' not in description or '[counts/min]' not in description:
        raise ValueError('Oulu corrected product or units unverified')
    for key in ('effectivenessCorrections', 'pressureCorrections'):
        if not isinstance(doc.get(key), list) or not doc[key]:
            raise ValueError('missing Oulu correction metadata')
    data = doc.get('data')
    if not isinstance(data, list):
        raise ValueError('expected Oulu data array')
    rows = []
    for row in data:
        if not isinstance(row, dict) or not {'time:', 'corr:'} <= row.keys():
            raise ValueError('unexpected Oulu row shape')
        stamp = label(row['time:'])
        value = number(row['corr:'])
        rows.append(dict(time=stamp, source=OULU_CANDIDATE_PRODUCT[0],
                         value=value, eligible=value is not None and value > 0))
    metadata = dict(station=doc['station'], corrected_field='corr:',
                    unit='counts/min', query_start_utc=iso(start), query_end_utc=iso(end),
                    info=info, effectivenessCorrections=doc['effectivenessCorrections'],
                    pressureCorrections=doc['pressureCorrections'],
                    returned_rows=len(rows), interval_label_semantics_verified=False,
                    nmdb_equivalence_verified=False)
    return rows, metadata


def oulu_candidate_trend(rows, start, end):
    """Use the same frozen block rule on a separately identified candidate."""
    return _myriad_product_trend(OULU_CANDIDATE_ID, OULU_CANDIDATE_PRODUCT, rows, start, end)


# Separate Web research contract: native CLI still uses MYRIAD_ORDER and
# MYRIAD_PROFILE. This is not a v0.4.0 native cast record.
OULU_ASSEMBLY_PROFILE = 'physical-rtrend-label-mean-oulu-v0.3'
OULU_ASSEMBLY_OPERATIONS = (
    ('D12', 'live-noaa:mph:water'),
    ('M01', 'mph:earth'),
    ('D06', 'live-research:mph:geomagnetic'),
    (OULU_CANDIDATE_ID, 'live-research:mph:cosmic-oulu'),
    ('D02', 'live-noaa:mph:fire'),
    ('D03', 'live-noaa:mph:metal'),
)


def assemble_oulu_candidate(anchor, entries):
    """Validate common-anchor channel evidence, then form exactly one candidate.

    The caller supplies internally acquired channel envelopes; this is replay
    validation of evidence, not independent authentication of a provider.
    Never return a hexagram when a channel failed or is unresolved.
    """
    if not aware(anchor) or anchor.utcoffset() != timedelta(0):
        raise ValueError('UTC anchor required')
    start, end = myriad_window(anchor)
    if not isinstance(entries, list) or len(entries) != len(OULU_ASSEMBLY_OPERATIONS):
        raise ValueError('six ordered channel entries required')
    out = dict(
        schema_version='myriad-web-research-assembly-v0.1',
        mode='web_myriad_phenomena_research', profile=OULU_ASSEMBLY_PROFILE,
        status='unresolved', hexagram_formed=False, experimental=True,
        research_only=True, ready_for_cast=False, ready_for_production=False,
        actual_source_use_approved=False, publication_finality_verified=False,
        source_qc_validated=False, historical_as_of_verified=False,
        qrng_requests=0, timestamp=iso_utc(anchor),
        request_anchor_utc=iso_utc(anchor), window_start_utc=iso_utc(start),
        window_end_utc=iso_utc(end), block_seconds=1800, fixed_lag_seconds=1800,
        min_block_coverage_percent=MYRIAD_MIN_COVERAGE_PERCENT,
        time_semantics='native_label_means_not_continuous_measurement_support',
        uncertainty_semantics='reported_value_trends_no_calibrated_error_bound',
        domains_bottom_to_top=[d for d, _ in OULU_ASSEMBLY_OPERATIONS],
        channel_evidence=entries, reasons=[],
        attribution=[
            'NOAA CO-OPS water level and NOAA SWPC real-time solar wind; derived quantities are not official NOAA products.',
            'JPL DE440s and Skyfield; modeled differential acceleration, not a measured channel.',
            'INTERMAGNET, USGS Boulder magnetic observatory and BGS GIN; noncommercial research.',
            'Oulu neutron monitor data website and Sodankyla Geophysical Observatory, University of Oulu; noncommercial research.',
        ],
        terms=['https://intermagnet.org/data_conditions.html',
               'https://cosmicrays.oulu.fi/readme.html'],
    )
    lines = []
    for (domain, operation), entry in zip(OULU_ASSEMBLY_OPERATIONS, entries):
        try:
            if entry['operation'] != operation or type(entry['ok']) is not bool:
                raise ValueError('operation identity')
            if not entry['ok']:
                out['reasons'].append(dict(domain=domain, code='channel_error',
                                           stage=entry.get('stage','unknown')))
                continue
            envelope = entry['result']
            if (envelope['operation'] != operation or envelope['profile'] != 'mph'
                    or parse_iso(envelope['anchor_utc']) != anchor
                    or parse_iso(envelope['window_start_utc']) != start
                    or parse_iso(envelope['window_end_utc']) != end
                    or envelope['ready_for_cast'] is not False
                    or envelope['actual_source_use_approved'] is not False):
                raise ValueError('envelope identity')
            item = envelope['result']
            product = OULU_CANDIDATE_PRODUCT if domain == OULU_CANDIDATE_ID else MYRIAD_PRODUCTS[domain]
            source, unit, step = product
            if (item['domain'] != domain or item['source'] != source
                    or item['unit'] != unit or item['cadence_seconds'] != step
                    or not re.fullmatch(r'[0-9a-f]{64}', item['input_sha256'])):
                raise ValueError('product identity')
            if domain == 'M01':
                if item['evidence_kind'] != 'modeled_point_samples' or item['received_at'] is not None:
                    raise ValueError('model evidence identity')
            else:
                t = envelope['transport']
                http = t.get('http_status', t.get('status'))
                if (http != 200 or t['entity_sha256'] != item['input_sha256']
                        or item['evidence_kind'] != 'native_observation_labels'
                        or not anchor <= parse_iso(t['requested_at']) <= parse_iso(t['received_at'])
                        or parse_iso(item['received_at']) != parse_iso(t['received_at'])):
                    raise ValueError('transport evidence identity')
            if item['line'] is None and item['status'] == 'unresolved':
                reason = dict(domain=domain, code=item['reason'])
                if 'block_coverage' in item:
                    reason['block_coverage'] = item['block_coverage']
                out['reasons'].append(reason)
                continue
            trend = line_from_trend(item['values'])
            if (item['status'] != 'candidate_resolved' or item['reason'] != 'ok'
                    or not valid_block_coverage(item, step)
                    or type(item['line']) is not int or trend['line'] is None
                    or item['line'] != trend['line'] or item['deltas'] != trend['deltas']
                    or list(item['signs']) != list(trend['signs'])):
                raise ValueError('invalid trend evidence')
            lines.append(trend['line'])
        except (KeyError, TypeError, ValueError, AttributeError):
            out['reasons'].append(dict(domain=domain, code='invalid_channel_evidence'))
    if not out['reasons']:
        cast = cast_from_lines(lines)
        out.update(status='candidate_formed', hexagram_formed=True,
                   hexagram=dict(lines_bottom_to_top=cast['lines_bottom_to_top'],
                                 moving_lines=cast['moving_lines'],
                                 **{k:dict(number=cast[k]['number'], name=cast[k]['display_name'])
                                    for k in ('primary','relating')}))
    return out


def myriad_block_trend(domain, rows, start, end):
    """Average eligible native labels with per-block coverage; never fill gaps."""
    return _myriad_product_trend(domain, MYRIAD_PRODUCTS[domain], rows, start, end)


def valid_block_coverage(item, step):
    """Check serialized v0.3 coverage counts, not provider authenticity."""
    count = 1800 // step
    blocks = item.get('block_coverage')
    if not isinstance(blocks, list) or len(blocks) != 3:
        return False
    if item.get('min_block_coverage_percent') != MYRIAD_MIN_COVERAGE_PERCENT:
        return False
    for b in blocks:
        if (not isinstance(b, dict) or set(b) != {'expected', 'observed', 'valid'}
                or any(type(b[k]) is not int for k in b)
                or b['expected'] != count
                or not 0 <= b['valid'] <= b['observed'] <= count
                or b['valid'] * 100 < count * MYRIAD_MIN_COVERAGE_PERCENT):
            return False
    return (type(item.get('expected_labels')) is int
            and type(item.get('observed_labels')) is int
            and type(item.get('valid_labels')) is int
            and item['expected_labels'] == count * 3
            and item['observed_labels'] == sum(b['observed'] for b in blocks)
            and item['valid_labels'] == sum(b['valid'] for b in blocks))


def _myriad_product_trend(domain, product, rows, start, end):
    """Shared block reduction; the calling profile fixes the product identity."""
    start, end = _native_bounds(start, end)
    if end - start != timedelta(minutes=90) or grid_floor(start, 1800) != start:
        raise ValueError('invalid Myriad Phenomena block window')
    source, unit, step = product
    result = dict(domain=domain, source=source, unit=unit,
                  cadence_seconds=step, line=None, status='unresolved')
    expected = 5400 // step
    indexed = {}
    for row in rows:
        stamp = row['time']
        if not aware(stamp):
            raise ValueError('naive observation label')
        if not start <= stamp < end:
            continue
        if grid_floor(stamp, step) != stamp:
            return dict(result, reason='off_grid')
        if stamp in indexed:
            return dict(result, reason='duplicate_epoch')
        indexed[stamp] = row
    result.update(expected_labels=expected, observed_labels=len(indexed),
                  min_block_coverage_percent=MYRIAD_MIN_COVERAGE_PERCENT)
    values, coverage = [], []
    count = 1800 // step
    for i in range(3):
        block, observed = [], 0
        for j in range(count):
            row = indexed.get(start + timedelta(seconds=(i*count+j)*step))
            if row is None:
                continue
            observed += 1
            if row.get('source') != source:
                return dict(result, reason='source_mismatch')
            v = number(row.get('value'))
            if row.get('eligible') is True and v is not None:
                block.append(v)
        coverage.append(dict(expected=count, observed=observed, valid=len(block)))
        if block:
            values.append(sum(block, Decimal(0)) / Decimal(len(block)))
    result.update(block_coverage=coverage, valid_labels=sum(b['valid'] for b in coverage))
    if not valid_block_coverage(result, step):
        return dict(result, reason='insufficient_block_coverage')
    trend = line_from_trend(values)
    result.update(trend)
    result['status'] = 'candidate_resolved' if trend['line'] is not None else 'unresolved'
    return result


def parse_intermagnet_iaga(text):
    """Read the native BOUF minute column in INTERMAGNET IAGA-2002 text."""
    headers = {}
    columns = None
    rows = []
    for raw in text.splitlines():
        line = raw.strip().rstrip('|').strip()
        if not line or line.startswith('#'):
            continue
        fields = line.split()
        if columns is None:
            if fields[0] == 'DATE':
                columns = fields
                if columns[:3] != ['DATE', 'TIME', 'DOY'] or columns.count('BOUF') != 1:
                    raise ValueError('missing native BOUF column')
                if (headers.get('Format') != 'IAGA-2002'
                        or headers.get('IAGA Code') != 'BOU'
                        or headers.get('Data Interval Type') != '1-minute'):
                    raise ValueError('unexpected INTERMAGNET product')
                continue
            for key in ('Format', 'IAGA Code', 'Data Interval Type', 'Data Type',
                        'Source of Data', 'Publication Date'):
                if line.startswith(key + ' '):
                    headers[key] = line[len(key):].strip()
                    break
            continue
        if len(fields) != len(columns):
            raise ValueError('invalid IAGA data row')
        stamp = utc_label(fields[0] + 'T' + fields[1])
        value = number(fields[columns.index('BOUF')])
        if value is None or value <= 0 or value in (Decimal('99999'), Decimal('88888')):
            value = None
        rows.append((stamp, value))
    if columns is None or not rows:
        raise ValueError('missing IAGA data')
    return rows, headers


def acquire_intermagnet(start, end):
    """One BGS request covering the UTC dates of the fixed window."""
    start, end = _native_bounds(start, end)
    days = ((end - timedelta(minutes=1)).date() - start.date()).days + 1
    url = 'https://imag-data.bgs.ac.uk/GIN_V1/GINServices?' + urlencode(dict(
        Request='GetData', format='iaga2002', observatoryIagaCode='BOU',
        samplesPerDay=1440, dataStartDate=start.date().isoformat(),
        dataDuration=days, publicationState='best-avail', orientation='Native'))
    fetch = default_fetch()
    requested = utcnow()
    if end > requested:
        raise ValueError('physical interval must be completed before request')
    _LOG.debug('physical source=D06 INTERMAGNET request started days=%s', days)
    meta, body = fetch(url, timeout=60)
    received = utcnow()
    if received < requested or meta.get('status') != 200 or meta.get('url') != url:
        raise TransportError('INTERMAGNET response identity or chronology mismatch')
    if not isinstance(body, bytes) or not 0 < len(body) <= MAX_BYTES:
        raise TransportError('empty or oversized INTERMAGNET response')
    native, headers = parse_intermagnet_iaga(body.decode('utf-8-sig'))
    _LOG.debug('physical source=D06 INTERMAGNET parsed rows=%s', len(native))
    return native, dict(input_sha256=hashlib.sha256(body).hexdigest(),
                        evidence_kind='native_observation_labels',
                        received_at=iso(received), native_metadata=headers)


def observe_myriad_domain(domain, *, start, end, session, anchor):
    """One selected source per domain, with no fallback or automatic retry."""
    source = MYRIAD_PRODUCTS[domain][0]
    if domain == 'M01':
        stamps = [start + timedelta(seconds=360*i) for i in range(15)]
        rows, sha = session.earth_samples(stamps)
        evidence = dict(input_sha256=sha, evidence_kind='modeled_point_samples',
                        received_at=None)
    elif domain == 'D06':
        native, evidence = acquire_intermagnet(start, end)
        rows = [dict(time=t, source=source, value=v, eligible=v is not None)
                for t, v in native]
    elif domain == 'D26-NEST':
        meta, native = acquire_native_observation(domain, start=start, end=end,
                                                     research_acknowledged=True)
        rows = [dict(time=t, source=source, value=v, eligible=v is not None and v > 0)
                for t, v in native]
        evidence = dict(input_sha256=meta['entity_sha256'],
                        evidence_kind='native_observation_labels',
                        received_at=meta['received_at'])
    else:
        # Frozen transport identifiers are retained in evidence; select by native product.
        provider = {'D12': 'water', 'D02': 'fire', 'D03': 'metal'}[domain]
        meta, body = acquire_observation(provider, anchor=end if domain == 'D12' else anchor)
        doc = _decode_response(meta['endpoint'],
                               dict(status=meta['http_status'], url=meta['endpoint'],
                                    content_type=meta['content_type']), body,
                               parse_float=Decimal)
        rows = parse_water(doc) if domain == 'D12' else parse_solar_product(domain, doc)
        evidence = dict(input_sha256=meta['entity_sha256'],
                        evidence_kind='native_observation_labels',
                        received_at=meta['received_at'])
    result = myriad_block_trend(domain, rows, start, end) | evidence
    _LOG.debug("physical domain=%s status=%s reason=%s expected_labels=%s observed_labels=%s valid_labels=%s block_coverage=%s",
               domain, result['status'], result['reason'], result.get('expected_labels'),
               result.get('observed_labels'), result.get('valid_labels'), result.get('block_coverage'))
    return result
