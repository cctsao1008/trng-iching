# Maintenance reference

## Boundaries

`main.py` is the command-line interface: parsing, dispatch, all stdout/stderr output, `--json-out`
and exit codes. `casting.py` owns the shared casting core (reference context, public JSON
projection, the process-local formation guard, no-hexagram outcomes, Quantum and manual
reference casts); `heaven_earth_cast.py` and `myriad_cast.py` own their method transactions. None of
these three writes to stdout, and a formed cast is always returned to the CLI for display. `transport.py` owns HTTP
mechanics, one-shot HTTP/QRNG acquisition and response validation. `observations/`
holds the observation side: `common` (evidence helpers), `noaa` (NOAA native parsing),
`market` (Wood adapter), `myriad` (Myriad Phenomena source selection) and `heaven_earth`
(Heaven and Earth normalization and the same-run evidence checks run before the QRNG request).
`method_profiles.py` owns frozen line-order, evidence contracts and product profiles. `iching.py` owns deterministic line/hexagram operations (including a historical
synthetic research helper). `records.py` checks record consistency without requesting
fresh observations, including the timestamp and calendar fields every reader of a saved
record must check; `human_view.py` delegates validation and renders the record.
`traditions.py` derives what each tradition selects from the published reference datasets
only, as plain data keyed by dataset identifiers plus the evidence behind each field; it never
alters records or selects a 用神. `traditions_view.py` renders that data as the optional
`--traditions` section and its reader citations. `display_text.py` holds the terminal
text helpers both views share, and `timeutil.py` the shared ISO 8601 parsing and UTC
formatting; `transport.utcnow` remains the single clock and `transport.transport_label()` /
`default_fetch()` the single platform transport choice.
Astronomy and lunar-calendar context remain separate. Modules expose current names only;
historical serialized identifiers (modes, keys, profile IDs) are unchanged.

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
| `0.3.0` | Internal detailed casting/context representation constructed before public projection; cast method explicitly identified |
| `0.4.0` | Historical three-coin Quantum/Heaven and Earth records; current Myriad Phenomena record |
| `0.5.0` | Current Quantum/Heaven and Earth formed records; explicit `randomness.line_method` |
| `heaven-earth-assembly-only-v0.1` | Historical recovery record |
| `heaven-earth-assembly-only-v0.2` | Current Heaven and Earth recovery, with explicit line method |
| `myriad-phenomena-assembly-only-v0.1` | Recovery when Myriad Phenomena forms but later presentation fails |
| `cast-outcome-v1` | Unresolved/error record when no hexagram is formed |

The assembly-only recovery and no-hexagram records are distinct from a normal
formed record. The astronomy/calendar reference schemas and research artifacts
have separate versioning. Schema, method, source contract, and line-order
versions are independent; do not infer a change to one from another.

## Quantum encoding revision

- `yarrow_probabilities_24bit_msb_first_v1`: six consecutive MSB-first nibbles, bottom-to-top.
- `heaven_earth_rtrend_yarrow_top_xor_v1`: XOR all six nibbles for the quantum top line; the other five lines remain R-Trend.
- Shared nibble mapping: 0 → 6; 1–5 → 7; 6–12 → 8; 13–15 → 9.
- New records identify the encoder in the compact randomness object and audit cast. For Heaven and Earth the recorded top-line bits are the folded four bits, with all six original nibbles and positions in audit.
- Historical 0.4.0 records without a line method replay with the old three-coin encoding (Quantum: first 18 bits; Heaven and Earth: bits 15–17). No automatic inference from the hexagram and no reinterpretation of an old saved record. The Python decoder accepts the legacy method explicitly; manual `--hex` now uses the new Quantum encoding. Use `view --input` for saved historical records. Raw hex alone is not sufficient to replay a Heaven and Earth record or original live provenance. Python callers must pass `method` explicitly to `lines_from_hex()`, `cast_from_hex()` and `top_line_entropy()`; there is no default encoding.
- Myriad Phenomena, provider requests, one-shot semantics, R-Trend, observation contracts and line order do not change. The 4-bit encoding represents the requested theoretical probabilities, not a physical yarrow-stalk simulation. Those probabilities follow Zhu Xi's Song-dynasty reconstruction of the 大衍 procedure, not a rule stated in the received classic; see README.

## Maintenance rules

Preserve one-shot acquisition, no redraw, no fallback entropy, line ordering,
source/QC policies, record formats and failure semantics. Do not remove legacy
read support solely because historical comparison research has stopped.
The historical VTI Wood adapter and synthetic candidate encoder remain available
for research and compatibility. The unused private CLI synthetic wrapper was removed
following a reference scan of all 37 tracked research Python scripts. Legacy Python import
aliases (the former `sources.py` facade and the compatibility names in `iching` and
`human_view`) were removed on owner decision (2026-12-02); research scripts that pin
historical file blobs run against their pinned commit. Dependency injection/patching of
implementation globals belongs in the owning module (transport, observations.market,
observations.myriad or observations.heaven_earth). No research history or individual cast
records are archived by this maintenance change.

`pandas` is declared directly because the application imports it; its version
remains subject to the existing pinned exchange-calendars dependency constraints.

## Collaboration and issue history

Shared collaboration guidelines are in [AGENTS.md](AGENTS.md). The original bodies of the
standing issues #2, #3, #8 and #10 are archived verbatim in [archive/issues/](archive/issues/),
with a SHA-256 [manifest](archive/issues/manifest.json); they are historical evidence, not
active instructions.
