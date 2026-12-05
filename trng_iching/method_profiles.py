"""Method identities and frozen line-order/source-product profiles.

Serialized identifier strings are the contracts current records write; some keep
earlier names (mph-, physical-). Python names follow current method names.
"""

HEAVEN_EARTH_MODE = 'live_heaven_earth_cast'
MYRIAD_MODE = 'live_myriad_phenomena_cast'

# Heaven and Earth symbolic line mapping, independent of observation acquisition order.
HEAVEN_EARTH_LINE_ORDER_VERSION = 'mph-line-order-v2'
HEAVEN_EARTH_LINE_ORDER = ('Water', 'Earth', 'Wood', 'Fire', 'Metal', 'Quantum')
# Fixed acquisition (and debug-log) order of the five observed domains.
HEAVEN_EARTH_ACQUISITION_ORDER = ('Metal', 'Wood', 'Water', 'Fire', 'Earth')


# Experimental Myriad Phenomena profile: fixed native-label means, not calibrated support.
MYRIAD_PROFILE = 'physical-rtrend-label-mean-v0.3'
MYRIAD_MIN_COVERAGE_PERCENT = 90
MYRIAD_ORDER = ('D12', 'M01', 'D06', 'D26-NEST', 'D02', 'D03')
MYRIAD_PRODUCTS = {
    'D12': ('9414290:MLLW', 'mm', 360),
    'M01': ('M01:SF:DE440s', 'microGal', 360),
    'D06': ('INTERMAGNET:BOU:BOUF', 'nT', 60),
    'D26-NEST': ('NMDB:OULU:original:MCORR_E', 'counts/s', 60),
    'D02': ('D02:SOLAR1', 'nPa', 60),
    'D03': ('D03:SOLAR1', 'nT', 60),
}

# Heaven and Earth source-evidence contract written by current records.
LEGACY_HEAVEN_EARTH_CONTRACT_VERSION = 'mph-data-contract-candidate-v0.3'
HEAVEN_EARTH_CONTRACT_VERSION = 'mph-data-contract-candidate-v0.4'

EARTH_KERNEL_SHA256 = 'c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2'

WOOD_COMPOSITE_SOURCE = 'TWSE:MFI94U+TAIFEX:TX'
WOOD_COMPOSITE_PROFILE = 'mph-wood-twse-taifex-v0.2'  # historical replay
WOOD_DAILY_PROFILE = 'mph-wood-twse-return-daily-v0.3'
WOOD_DAILY_SOURCE = 'TWSE:MFI94U'

HEAVEN_EARTH_PROFILES = {
 'Metal': ('D03:SOLAR1','nT',60,900,'active SOLAR1; numeric Bt>0; zero overall/max flags candidate'),
 'Fire': ('D02:SOLAR1','nPa',60,900,'active SOLAR1; density and temperature positive; zero overall/max flags candidate'),
 'Water': ('9414290:MLLW','mm',360,900,'preliminary p; F/R/L zero; O retained; exact mm'),
 'Earth': ('M01:SF:DE440s','microGal',360,360,'pinned kernel/site/model; exact six-minute grid'),
 'Wood': (WOOD_DAILY_SOURCE,'index points',None,None,'TWSE total-return index; three completed cash closes; snapshot as-of anchor; finality unverified')}

# Live sources are not approved for production use; every formed live record says so.
SOURCE_POLICY_REVIEW = 'DEFERRED_TO_P3_NOT_APPROVED'
