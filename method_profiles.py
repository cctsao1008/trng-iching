"""Method identities and frozen line-order/source-product profiles.

Serialized values are historical contracts; Python names follow current method names.
"""

HEAVEN_EARTH_MODE = 'live_heaven_earth_cast'
HEAVEN_EARTH_PREVIOUS_MODE = 'live_mph_cast'
HEAVEN_EARTH_LEGACY_MODE = 'mph_private_live_evaluation'
MYRIAD_MODE = 'live_myriad_phenomena_cast'
MYRIAD_PREVIOUS_MODE = 'live_physical_cast'

# Heaven and Earth symbolic line mappings, independent of observation acquisition order.
HEAVEN_EARTH_LINE_ORDER_VERSION = 'mph-line-order-v2'
HEAVEN_EARTH_LINE_ORDERS = {
    'mph-line-order-v1': ('Metal', 'Wood', 'Water', 'Fire', 'Earth', 'Quantum'),
    HEAVEN_EARTH_LINE_ORDER_VERSION: ('Water', 'Earth', 'Wood', 'Fire', 'Metal', 'Quantum'),
}


# Experimental Myriad Phenomena profile: fixed native-label means, not calibrated support.
MYRIAD_PROFILE = 'physical-rtrend-label-mean-v0.2'
MYRIAD_ORDER = ('D12', 'M01', 'D06', 'D26-NEST', 'D02', 'D03')
MYRIAD_PRODUCTS = {
    'D12': ('9414290:MLLW', 'mm', 360),
    'M01': ('M01:SF:DE440s', 'microGal', 360),
    'D06': ('INTERMAGNET:BOU:BOUF', 'nT', 60),
    'D26-NEST': ('NMDB:OULU:original:MCORR_E', 'counts/s', 60),
    'D02': ('D02:SOLAR1', 'nPa', 60),
    'D03': ('D03:SOLAR1', 'nT', 60),
}

# Heaven and Earth source-evidence contract; historical values remain unchanged.
HEAVEN_EARTH_CONTRACT_VERSION = 'mph-data-contract-candidate-v0.3'

EARTH_KERNEL_SHA256 = 'c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2'

WOOD_COMPOSITE_SOURCE = 'TWSE:MFI94U+TAIFEX:TX'
WOOD_COMPOSITE_PROFILE = 'mph-wood-twse-taifex-v0.2'

HEAVEN_EARTH_PROFILES = {
 'Metal': ('D03:SOLAR1','nT',60,900,'active SOLAR1; numeric Bt>0; zero overall/max flags candidate'),
 'Fire': ('D02:SOLAR1','nPa',60,900,'active SOLAR1; density and temperature positive; zero overall/max flags candidate'),
 'Water': ('9414290:MLLW','mm',360,900,'preliminary p; F/R/L zero; O retained; exact mm'),
 'Earth': ('M01:SF:DE440s','microGal',360,360,'pinned kernel/site/model; exact six-minute grid'),
 'Wood': (WOOD_COMPOSITE_SOURCE,'index points',None,None,'TWSE cash and completed TX night; same contract; finality unverified')}

# Live sources are not approved for production use; every formed live record says so.
SOURCE_POLICY_REVIEW = 'DEFERRED_TO_P3_NOT_APPROVED'
