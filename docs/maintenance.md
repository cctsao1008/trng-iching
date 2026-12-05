# Maintenance reference

## Boundaries

Python modules live in the `trng_iching/` package; the root `main.py` only starts
`trng_iching/cli.py`. `cli.py` is the command-line interface: parsing, dispatch, all stdout/stderr output, `--json-out`
and exit codes. `casting.py` owns the shared casting core (reference context, public JSON
projection, the process-local formation guard, no-hexagram outcomes, Quantum and manual
reference casts); `heaven_earth_cast.py` and `myriad_cast.py` own their method transactions. None of
these three writes to stdout, and a formed cast is always returned to the CLI for display. `transport.py` owns HTTP
mechanics, one-shot HTTP/QRNG acquisition and response validation. `observations/`
holds the observation side: `common` (evidence helpers), `noaa` (NOAA native parsing),
`market` (Wood adapter), `myriad` (Myriad Phenomena source selection) and `heaven_earth`
(Heaven and Earth normalization and the same-run evidence checks run before the QRNG request).
`method_profiles.py` owns frozen line-order, evidence contracts and product profiles. `iching.py` owns deterministic line/hexagram operations. `records.py` checks record consistency without requesting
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
the serialized identifiers current records write (modes, keys, profile IDs) are unchanged.

## Naming and serialized contracts

| Method | CLI | Current internal names | Current mode / key | Serialized identifiers with earlier names |
| --- | --- | --- | --- | --- |
| Quantum | `quantum` | `cast_from_hex` | `live_trng_cast`, `manual_reference_cast` / `randomness` | — |
| Heaven and Earth | `heaven-earth` | `_heaven_earth_*`, `HEAVEN_EARTH_*` | `live_heaven_earth_cast` / `heaven_earth` | `mph-line-order-v2`, `mph-data-contract-candidate-v0.3`, `mph-wood-twse-taifex-v0.2` |
| Myriad Phenomena | `mph` | `_myriad_run`, `MYRIAD_*`, `myriad_*` | `live_myriad_phenomena_cast` / `myriad_phenomena` | `physical-rtrend-label-mean-v0.3` |

The CLI string `mph` denotes Myriad Phenomena; serialized identifiers with `mph-` refer
to Heaven and Earth. They are what current records write, so do not rename them or change
their semantics merely to align internal names. The provider transport IDs `water`, `fire`
and `metal` are evidence identifiers, not proof of physical–symbolic equivalence. Myriad
Phenomena selects native product IDs D12/D02/D03 directly.

Readers accept only the formats that current code writes. Records from earlier development
formats (three-coin 0.4.0 Quantum/Heaven and Earth, `live_mph_cast`,
`mph_private_live_evaluation`, `live_physical_cast`, `mph-line-order-v1`, contract v0.2, the
VTI Wood source, Myriad profiles prior to v0.3 and the `physical` outcome method) are rejected; read
them with a commit before the removal (`8c2eb04`). Owner decision reported 2026-12-02:
no backward compatibility is kept during development.

## Record schemas

| Identifier | Purpose |
| --- | --- |
| `0.3.0` | Internal detailed casting/context representation constructed before public projection; cast method explicitly identified |
| `0.4.0` | Current Myriad Phenomena formed record |
| `0.5.0` | Current Quantum/Heaven and Earth formed records; explicit `randomness.line_method` |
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
- Records identify the encoder in the compact randomness object and audit cast. For Heaven and Earth the recorded top-line bits are the folded four bits, with all six original nibbles and positions in audit.
- The earlier three-coin encoding is no longer decoded; a record without `randomness.line_method` is rejected. Raw hex alone is not sufficient to replay a Heaven and Earth record or original live provenance. Python callers pass the recorded `method` to `lines_from_hex()`, `cast_from_hex()` and `top_line_entropy()`; there is no default encoding.
- Myriad Phenomena, provider requests, one-shot semantics, R-Trend, observation contracts and line order do not change. The 4-bit encoding represents the requested theoretical probabilities, not a physical yarrow-stalk simulation. Those probabilities follow Zhu Xi's Song-dynasty reconstruction of the 大衍 procedure, not a rule stated in the received classic; see README.

## Maintenance rules

Preserve one-shot acquisition, no redraw, no fallback entropy, line ordering,
source/QC policies, record formats and failure semantics. During development, no
backward-compatibility code is kept (owner decision reported 2026-12-02): the earlier
record readers, the VTI Wood adapter (`wood-demo`), the synthetic candidate encoder and
the former import aliases were removed. No tracked research Python script imports them;
research scripts that pin file blobs run against their pinned commit. Dependency injection/patching of
implementation globals belongs in the owning module (transport, observations.market,
observations.myriad or observations.heaven_earth). No research history or individual cast
records are archived by this maintenance change.

`pandas` is declared directly because the application imports it; its version
remains subject to the existing pinned exchange-calendars dependency constraints.

## Collaboration and issue history

Shared collaboration guidelines are in [AGENTS.md](../AGENTS.md). Main holds only maintained
code, data and documentation; earlier implementations and copies stay in Git history, not in
archive directories. The verbatim copies of the original #2, #3, #8 and #10 issue bodies and
the retired research tools were removed from main; read them at `49a90e5`, the last commit
that contains `archive/issues/` and `research/archive/`.
