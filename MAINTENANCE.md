# Maintenance reference

## Boundaries

`main.py` coordinates one-shot casts and record construction. `transport.py` owns HTTP
mechanics, one-shot HTTP/QRNG acquisition and response validation. `observations/`
separates common evidence helpers, native NOAA parsing, the market adapter, and
Myriad Phenomena source selection. `sources.py` owns Heaven and Earth normalization
and same-run observation checks, and re-exports historical source APIs.
`method_profiles.py` owns frozen line-order, evidence contracts and product profiles. `iching.py` owns deterministic line/hexagram operations (including a historical
synthetic research helper). `records.py` checks record consistency without requesting
fresh observations, and `human_view.py` delegates validation and renders the record.
Astronomy and lunar-calendar context remain separate. The existing historical research
imports are compatibility aliases, not current method names.

## Naming and serialized contracts

| Method | CLI | Current internal names | Current mode / key | Historical serialized identities |
| --- | --- | --- | --- | --- |
| Quantum | `quantum` | `cast_from_hex` | `live_trng_cast` / `randomness` | `three_coins_18bit_msb_first` |
| Heaven and Earth | `heaven-earth` | `_heaven_earth_*`, `HEAVEN_EARTH_*` | `live_heaven_earth_cast` / `heaven_earth` | `live_mph_cast`, `mph_private_live_evaluation`, `mph` key, `mph-line-order-v1/v2`, `mph-data-contract-candidate-v0.2/v0.3` |
| Myriad Phenomena | `mph` | `_myriad_run`, `MYRIAD_*`, `myriad_*` | `live_myriad_phenomena_cast` / `myriad_phenomena` | `live_physical_cast`, `physical` key, `physical-rtrend-label-mean-v0.1/v0.2` |

The CLI string `mph` now denotes Myriad Phenomena; historical identifiers with
`mph-` refer to Heaven and Earth. Do not rename persisted identifiers or change
their semantics merely to align internal names. Keep old record validators and
research import aliases. The provider transport IDs `water`, `fire`, `metal`,
`wood-demo` are frozen evidence identifiers, not proof of physical–symbolic
equivalence. Myriad Phenomena selects native product IDs D12/D02/D03 directly.

## Record schemas

| Identifier | Purpose |
| --- | --- |
| `0.3.0` | Internal detailed casting/context representation constructed before public projection |
| `0.4.0` | Public formed record, with optional audit |
| `heaven-earth-assembly-only-v0.1` | Recovery when Heaven and Earth forms but later presentation fails |
| `myriad-phenomena-assembly-only-v0.1` | Recovery when Myriad Phenomena forms but later presentation fails |
| `cast-outcome-v1` | Unresolved/error record when no hexagram is formed |

The assembly-only recovery and no-hexagram records are distinct from a normal
formed record. The astronomy/calendar reference schemas and research artifacts
have separate versioning. Schema, method, source contract, and line-order
versions are independent; do not infer a change to one from another.

## Maintenance rules

Preserve one-shot acquisition, no redraw, no fallback entropy, line ordering,
source/QC policies, record formats and failure semantics. Do not remove legacy
read support solely because historical comparison research has stopped.
The historical VTI Wood adapter and synthetic candidate encoder remain available
for research and compatibility. The unused private CLI synthetic wrapper was removed
following a reference scan of all 37 tracked research Python scripts. Legacy public
source imports are supported; dependency injection/patching of implementation globals
belongs in the owning module (transport, observations.market or observations.myriad). No research history or
individual cast records are archived by this maintenance change.

`pandas` is declared directly because the application imports it; its version
remains subject to the existing pinned exchange-calendars dependency constraints.
