"""Source-native NOAA parsers, independent of symbolic line ordering."""
import logging
from decimal import Decimal
from observations.common import number, utc_label

_LOG = logging.getLogger("trng_iching."+__name__)

SOLAR_PRODUCT_FLAGS={
 'D03': ('overall_quality','max_telemetry_flag','max_data_flag'),
 'D02': ('overall_quality','max_convergence_flag','max_data_flag','max_error_count_flag','max_processing_flag','max_range_flag','max_sample_count_flag','max_telemetry_flag')}

# Legacy five-phase adapter names are used only for Heaven and Earth QC.
FLAGS = {'Metal': SOLAR_PRODUCT_FLAGS['D03'], 'Fire': SOLAR_PRODUCT_FLAGS['D02']}


def parse_solar_product(product, doc, *, log_domain=None):
    """Preserve active solar rows and translate native quality flags."""
    # D02 = SWPC plasma/thermal pressure; D03 = SWPC magnetic magnitude.
    rows=[]
    for n in doc:
        if n.get('active') is not True:
            continue
        flags={k:n.get(k) for k in SOLAR_PRODUCT_FLAGS[product]}
        qc={'source':n.get('source'),'active':n.get('active'),'flags':flags}
        if product=='D03':
            v=number(n.get('bt'))
            good=v is not None and v>0
        else:
            d=number(n.get('proton_density'))
            T=number(n.get('proton_temperature'))
            good=d is not None and T is not None and d>0 and T>0
            # Convert proton density (cm^-3) and temperature (K) to pressure (nPa).
            v=d*T*Decimal('1.380649e-8') if good else None
            qc.update(density=str(d),temperature=str(T))
        rows.append(dict(
            time=utc_label(n['time_tag']),
            source=product + ':' + str(n.get('source')),
            value=v,
            eligible=bool(
                good and n.get('source') == 'SOLAR1'
                and all(type(x) is int and x == 0 for x in flags.values())
            ),
            qc=qc,
        ))
    _LOG.debug("domain=%s provider_rows=%s active_rows=%s excluded_inactive_rows=%s",
               product if log_domain is None else log_domain, len(doc), len(rows), len(doc)-len(rows))
    return rows


def parse_solar(domain, doc):
    """Compatibility adapter for Heaven and Earth and historical research."""
    return parse_solar_product({'Metal': 'D03', 'Fire': 'D02'}[domain], doc, log_domain=domain)


def parse_water(doc):
    """Convert eligible preliminary water levels to exact millimetres."""
    if str(doc['metadata']['id'])!='9414290':
        raise ValueError('station mismatch')
    rows=[]
    for n in doc['data']:
        v=number(n.get('v'))
        f=n['f'].split(',')
        good=v is not None and v*1000==(v*1000).to_integral_value()
        flags_ok=len(f)==4 and f[0].isascii() and f[0].isdigit() and f[1:]==['0','0','0']
        rows.append(dict(
            time=utc_label(n['t']),
            source='9414290:MLLW',
            value=v * 1000 if good else None,
            eligible=bool(good and n.get('q') == 'p' and flags_ok),
            qc=dict(q=n.get('q'), flags=f, sigma=n.get('s')),
        ))
    return rows
