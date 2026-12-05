# Casting and Technical Reference

[繁體中文](casting-reference.zh-TW.md) · [Back to README](../README.md)

This document retains the detailed usage, calculations, source requirements, model limitations and software architecture moved from the README. It is a lookup reference, not an I Ching tutorial. The documentation reorganization does not change the research or casting contracts.

| Term | Meaning |
| --- | --- |
| QRNG | Quantum random number generator |
| R-Trend | Line conversion from signs of two differences among three ordered observations |
| MPH | Myriad Phenomena (萬象卦); CLI method `mph` |
| Native label | Source- or model-assigned observation timestamp, not receipt or final publication time |
| IID | Independent and identically distributed; a theoretical benchmark assumption |

## 1. Quick start

Install Python dependencies:

```powershell
git clone https://github.com/cctsao1008/trng-iching.git
cd trng-iching
py -m pip install -r .\requirements.txt
```

Quantum is the default casting method. Choose a quantum source, or select Heaven and Earth (`--method heaven-earth`) or Myriad Phenomena (`--method mph`).

### Quantum command

**[TRNG.info](https://trng.info/) — default**

```powershell
py .\main.py cast --view human --text
```

**[LfD QRNG](https://lfdr.de/QRNG/) — alternative**

```powershell
py .\main.py cast --source lfdr.de --view human --text
```

### Heaven and Earth command

```powershell
py .\main.py cast --method heaven-earth --source lfdr.de --view human --text
```

### Myriad Phenomena command

```powershell
py .\main.py cast --method mph --view human --text
```

<a id="output-options"></a>

## 2. Output options

Choose one of the following live commands (Quantum by default; `--method heaven-earth` for mixed observations; `--method mph` for natural observations without QRNG):

| Command (after `py .\main.py`) | Display | Recommended use |
| --- | --- | --- |
| `cast` | JSON for AI or other software | Asking through the hexagram with ChatGPT or another AI assistant |
| `cast --audit` | Full JSON with source and calculation details | Reviewing randomness provenance and casting calculations |
| `cast --view human` | Hexagrams | Quickly viewing the primary and relating hexagrams |
| `cast --view human --text` | Hexagrams and classical passages | Personal reflection and traditional interpretation |
| `cast --audit --view human --text` | Full JSON followed by hexagrams and classical passages | In-depth AI-assisted interpretation with classical references and full provenance |
| `cast --view human --traditions` | Hexagrams and Interpretation References (see §9) | Consulting traditional selection rules and charts without automated judgment |
| `cast --view human --traditions bianzhan najia` | Only the named reference sections (`bianzhan`, `meihua`, `najia`) | Focusing on one tradition |
| `cast --view human --text --traditions --source-details` | Adds, for each reference, the work, chapter and printed page | Finding the passage in the original book |

Quantum and Heaven and Earth live commands accept `--source trng.info` or `--source lfdr.de`; the default is TRNG.info. Myriad Phenomena rejects `--source`.

Each live command attempts one cast; its hexagram need not differ from previous results. Confirm that the result is complete before using it; do not redraw to bypass a failure. `--view summary` is a Heaven and Earth–only diagnostic and cannot be combined with audit or file output.

File output is optional: add `--json-out <new-file>` if desired. Existing files are not overwritten. If Human View rendering fails after a cast is formed, the existing JSON is exposed on stdout and the error is reported on stderr; no new cast is made. An explicitly saved record can be displayed with `py .\main.py view --input cast.json --text` without casting again; `view` accepts the same `--text`, `--traditions [NAME ...]` and `--source-details` options.

**Command-line contract.**

- Options must be written in full; abbreviations such as `--trad` are rejected.
- `--traditions` takes its names from one occurrence: duplicate names in it are ignored, and if the option is given more than once, only the last occurrence applies.
- `--audit` (technical acquisition evidence in the cast JSON) and `--source-details` (literary provenance in Human View) are independent; neither implies the other.
- Invalid combinations are rejected before any acquisition or file write: `--at` without `--hex`, presentation options without `--view human`, and `--source-details` without `--traditions`.
- stdout carries one of:
  - the cast JSON;
  - Human View;
  - with `--audit --view human` and no `--json-out`, the JSON, a blank line, then Human View;
  - the Heaven and Earth `summary` diagnostic;
  - a no-hexagram outcome.
- stderr carries `--debug` logs, Heaven and Earth diagnostics (with `--audit` or on failure) and `ERROR` messages.
- If a step fails after a cast has formed (projection, save, Human View or output), the record is still on stdout, exactly once, and nothing is acquired again. Every method then ends stderr with one line, `ERROR [<type>]: <method> cast formed; <step> failed: <message>`, and exits with 1.
- `ERROR` lines may carry the class and message of local errors: a file path the user supplied, a fixed validation message, or a dataset identifier. They never carry provider response text, raw entropy or observation values; provider failures are reported as fixed codes in the no-hexagram outcome.
- `--json-out` writes formed records only, once, to a new file.

| Exit code | Meaning |
| --- | --- |
| 0 | Completed (hexagram formed and output) |
| 1 | Error, including a formed cast whose output failed (its JSON is still on stdout) |
| 2 | Invalid command line; nothing was acquired or written |
| 3 | Unresolved: no hexagram formed from the observations |

<a id="-asking-through-the-hexagram-依卦問事"></a>

## 3. Asking through the hexagram

Where applicable source-use terms permit sharing, provide JSON or Human View and the interpretation guide to a person or AI assistant; ask now or in a later turn, or request general reflection. The assistant can interpret the hexagram in the context of the question, the classical text and present circumstances. The optional human view provides the relevant classical passages for reference. See the [interpretation guide](interpretation-guide.md) for the reading workflow, example and optional AI prompt.

Interpretation takes place outside the application. No AI connection, fixed mapping between hexagrams and modern events, or automatic judgment is built into the casting tool.

For additional technical options, use `py .\main.py --help` or `py .\main.py cast --help`.

## 4. Casting methods

| Framework | Approach | Status |
| --- | --- | --- |
| **Quantum**<br>量子卦 | Quantum randomness with ideal yarrow-stalk (揲蓍) line probabilities. | Implemented |
| **Heaven and Earth**<br>天地卦 | Five-phase observations combined with a quantum line. | Experimental live casting |
| **Myriad Phenomena**<br>萬象卦 | Natural physical states, changes and relationships. | Experimental live casting; no QRNG |

Myriad Phenomena (萬象卦) observes six natural physical quantities using an experimental native-label trend profile. Heaven and Earth (天地卦) brings together Five Phase observations, human activity and quantum randomness: **天無定象，地有其形；人在其間，萬物相參。** The quantum top line symbolizes indeterminacy and possibility, not a scientific equivalence with the classical concept of Heaven. All three methods are executable in one casting application. The symbolic mappings do not establish predictive validity. See [Myriad Phenomena research #3](https://github.com/cctsao1008/trng-iching/issues/3), [Heaven and Earth research #4](https://github.com/cctsao1008/trng-iching/issues/4), [implementation #5](https://github.com/cctsao1008/trng-iching/issues/5), and [Myriad Phenomena integration #6](https://github.com/cctsao1008/trng-iching/issues/6).

Source IDs and native grids follow [method_profiles.py](../trng_iching/method_profiles.py); spacing is not a publication-finality or accuracy guarantee.

### Quantum

| Field | Specification |
| --- | --- |
| Inputs and sources | 24-bit quantum sample; TRNG.info or LfD QRNG |
| Line order and conversion | Six four-bit values mapped bottom to top |
| Time anchor | Client receipt of random sample |
| Flags and limits | Default or `--method quantum`; accepts `--source`, `--hex`, `--at`; no automatic retry or fallback |

**Quantum randomness.** [TRNG.info](https://trng.info/) (default) or [LfD QRNG](https://lfdr.de/QRNG/) supplies one physical random sample per live cast. Both providers describe their entropy source as quantum optical hardware. The user selects one provider before casting; their samples are never combined. Both quantum providers require no API key. A failed request stops the cast; the other provider is never selected automatically.

All 24 bits of the three-byte sample are split MSB-first into six four-bit values (0–15). Quantum maps these directly to bottom-to-top lines: 0 → 6, 1–5 → 7, 6–12 → 8, 13–15 → 9. 

The mapping matches ideal yarrow-stalk line probabilities, not the physical stalk procedure. No pseudorandom fallback or automatic retry is used.

### Heaven and Earth

| Field | Specification |
| --- | --- |
| Inputs and sources | Five observation domains and one 24-bit quantum sample |
| Line order and conversion | Water, Earth, Wood, Fire, Metal via R-Trend; XOR-folded quantum top line |
| Time anchor | Common observation request anchor |
| Flags and limits | `--method heaven-earth`, `--source`; rejects `--hex`, `--at`; exclusive `--view summary`; integrated; provider-use authorization and domain-specific public release conditions remain under review |

| Line | Domain | Source profile ID | Native grid |
| --- | --- | --- | --- |
| 1 | Water | 9414290:MLLW | 6 min |
| 2 | Earth | M01:SF:DE440s | 6 min |
| 3 | Wood | TWSE:MFI94U | three completed cash closes |
| 4 | Fire | D02:SOLAR1 | 1 min |
| 5 | Metal | D03:SOLAR1 | 1 min |
| 6 | Quantum | TRNG.info / lfdr.de | N/A |

**Mixed observations (Heaven and Earth).** The six lines, bottom to top, are Water (NOAA observed water level), Earth (JPL Sun/Moon radial differential acceleration at the fixed model site), Wood (TWSE total-return index), Fire (NOAA proton thermal pressure), Metal (NOAA solar-wind magnetic field magnitude), and Quantum. 

This `mph-line-order-v2` mapping groups Earth-side observations and human activity in the lower trigram, upstream solar-wind observations and quantum randomness in the upper trigram. It is a symbolic convention, not a causal or historical claim. Records explicitly identify `heaven_earth.line_order_version` and `heaven_earth.domains_bottom_to_top`. The internal mapping identifier `mph-line-order-v2` remains unchanged. 

The observation acquisition order and five observed-line encoders are unchanged. Each of the first five lines uses three exact observations on its native time grid or scheduled completed cash/night market observations, converted by the R-Trend rule in §5. A zero difference or invalid endpoint stops casting; no interpolation, alternative source or redraw is used. A single QRNG request follows successful five-domain validation.

Heaven and Earth XOR-folds all six values into one four-bit value for the top line, after the five observation domains pass validation, and uses the same mapping. Every input bit participates. Under uniform independent input bits, XOR produces a uniform nibble; this uses all input bits but does not retain 24 bits of entropy in one four-bit value.

Source labels, observation epochs and client receipt times do not establish publication finality or hardware generation time.

The JSON, Human View, classical text, audit and optional file-output interfaces are shared with Quantum (see §2). `--view summary` is a redacted acquisition diagnostic that makes a new cast; `--audit` with the desired view reports diagnostics on stderr.

Wood profile `mph-wood-twse-return-daily-v0.3` uses the three latest scheduled completed XTAI cash closes of the official TWSE TAIEX Total Return Index. GitHub Actions collects the designated [open dataset 11871](https://data.gov.tw/dataset/11871) into a 60-day snapshot archive published by GitHub Pages. Native and Web select only actual snapshots retrieved at or before the common anchor; missing closes remain unresolved. No TAIFEX or night-session extrapolation. Retrieval time is not official publication time; Actions and Pages may lag. Historical v0.2 composite records remain separate.

### Myriad Phenomena

| Field | Specification |
| --- | --- |
| Inputs and sources | Six physical observation domains; no QRNG |
| Line order and conversion | R-Trend on three 30-minute native-label means per domain |
| Time anchor | Observation request anchor; three fixed UTC bins end at least 30 minutes before request, on a half-hour boundary |
| Flags and limits | `--method mph`; rejects `--source`, `--hex`, `--at`, `--view summary`; experimental noncommercial research only |

| Line | Domain | Source profile ID | Native grid |
| --- | --- | --- | --- |
| 1 | Water level | 9414290:MLLW | 6 min |
| 2 | Modeled tidal gravity | M01:SF:DE440s | 6 min |
| 3 | Geomagnetic field | INTERMAGNET:BOU:BOUF | 1 min |
| 4 | Neutron rate | NMDB:OULU:original:MCORR_E | 1 min |
| 5 | Solar-wind thermal pressure | D02:SOLAR1 | 1 min |
| 6 | Solar-wind magnetic magnitude | D03:SOLAR1 | 1 min |

The current v0.3 profile requires at least 90% eligible native labels in **each** of the three fixed blocks: at least 27/30 at one-minute cadence, and all 5/5 at six-minute cadence. Missing or ineligible samples are excluded; each mean uses only eligible samples. Duplicates, off-grid labels, and source mismatches still fail closed. No interpolation, fallback, redraw, or separate maximum-gap rule. A deficient block or zero change returns no hexagram (exit 3). JSON records expected/observed/valid counts per block; earlier Myriad profiles are not replayed by the current reader. Use the corresponding Git revision. The Oulu Web research profile uses the same v0.3 reduction with its own source identity. Coverage tolerance is an experimental engineering choice, not calibrated scientific support; nonrandom gaps may bias means.

The geomagnetic input uses INTERMAGNET/BGS native BOUF, one-minute USGS observations. No fallback, redraw or calibrated uncertainty claim.


## 5. Yin, yang, line conversion and probabilities

| Line | Symbol |
| :--- | :---: |
| Yang 陽 | <img src="../assets/yang.svg" width="144" alt="Solid yang line"> |
| Yin 陰 | <img src="../assets/yin.svg" width="144" alt="Broken yin line"> |

Six lines, read from the bottom upward, form a hexagram. The lower and upper trigrams together express one of the sixty-four configurations of yin and yang.

Traditional casting distinguishes four kinds of lines:

| Line | Nature | Meaning in casting |
| --- | --- | --- |
| 6 — 老陰 | Old yin | Yin changes to yang |
| 7 — 少陽 | Young yang | Yang remains |
| 8 — 少陰 | Young yin | Yin remains |
| 9 — 老陽 | Old yang | Yang changes to yin |

The **primary hexagram (本卦)** presents the original configuration. Moving lines (動爻) mark its changing elements. Their transformation produces the **relating hexagram (之卦)**.

The relationship between the two hexagrams opens a space for contemplating change. It does not, by itself, prescribe a particular future.

### Lines from observed trends (R-Trend)

The six observed lines of Myriad Phenomena and the five observed lines of Heaven and Earth do not toss coins. Each domain supplies three ordered observations *a*, *b*, *c*, and the signs of the two changes give the line. If either change is exactly zero, that domain is unresolved and no hexagram forms.

| b − a | c − b | Shape | Line |
| --- | --- | --- | --- |
| rises | rises | continued rise | 7 — young yang |
| rises | falls | peak | 9 — old yang |
| falls | rises | trough | 6 — old yin |
| falls | falls | continued fall | 8 — young yin |

This distribution differs from the quantum yarrow-probability mapping by design; observed trends are not tuned to reproduce casting frequencies. The theoretical distribution below assumes independent, identically distributed (IID) continuous observations with no ties, so that all six orderings of *a*, *b*, *c* are equally likely. A peak or a trough each covers two of the six orderings; a continued rise or fall covers one.

The quantum column uses the line probabilities conventionally derived from the 大衍 yarrow-stalk procedure as reconstructed by Zhu Xi (《周易本義·筮儀》, 《易學啟蒙·明蓍策》). The 繫辭 passage on 大衍之數 does not specify every counting step; these rules are a Song-dynasty reconstruction, and the probabilities are a modern calculation from it. Other historical reconstructions are not assessed here. The 4-bit encoding reproduces these probabilities; it does not simulate stalk manipulation.

| Line | R-Trend (IID) | Quantum (yarrow probabilities) |
| --- | --- | --- |
| 6 — old yin | 1/3 ≈ 33.3% | 1/16 = 6.25% |
| 7 — young yang | 1/6 ≈ 16.7% | 5/16 = 31.25% |
| 8 — young yin | 1/6 ≈ 16.7% | 7/16 = 43.75% |
| 9 — old yang | 1/3 ≈ 33.3% | 3/16 = 18.75% |
| Moving (6 or 9) | 2/3 ≈ 66.7% | 1/4 = 25% |

With the six lines of a hexagram also assumed independent, the moving-line proportion per hexagram is:

| Method | Expected moving lines | Probability of no moving line |
| --- | --- | --- |
| Quantum (6 yarrow-probability lines) | 1.5 | (3/4)⁶ ≈ 17.8% |
| Heaven and Earth (5 R-Trend lines + 1 yarrow-probability quantum line) | 43/12 ≈ 3.58 | 1/324 ≈ 0.31% |
| Myriad Phenomena (6 R-Trend lines) | 4 | (1/3)⁶ = 1/729 ≈ 0.14% |

Under the ideal independent-input assumptions, all three primary hexagrams are uniform over the sixty-four (P(yang) = 1/2 per line). A quantum relating line is yang with probability 3/8 (6 or 7), whereas an R-Trend relating line is yang with probability 1/2. Thus Quantum and Heaven and Earth relating hexagrams are not uniform; Myriad Phenomena remains uniform under its IID benchmark. Moving-line probabilities and expected counts are unchanged from the former three-coin mapping.

**Limits of the IID assumption.** These figures are a benchmark for an idealized model, not measured frequencies of the live sources.

| Limitation | Effect | Consequence |
| --- | --- | --- |
| Dependence in time | Physical series may be smooth or autocorrelated; consecutive observations are not exchangeable in such a series | The theoretical table need not hold; changes in line shares depend on the series (see example below) |
| Block means | Myriad Phenomena's 30-minute block means can reduce short-term fluctuation within blocks | Averaging does not itself make neighbouring blocks correlated; correlation depends on the underlying series |
| Resolution and ties | Finite resolution (e.g., millimetres or counts per second) can yield ties, zero changes and unresolved domains | Formed hexagrams follow the distribution conditional on resolution, not the ideal tables |
| Dependence between domains | Solar-wind field and pressure, geomagnetic field and cosmic-ray flux are partly coupled physically | Lines may not be independent; moving-line counts and uniform hexagram frequencies need not hold |
| Predictive efficacy | Mapping observations to lines is symbolic | This does not establish predictive validity |

For example, if the signs of the two increments b − a and c − b are independent, each equally likely to be positive or negative, and never zero (as in an idealized symmetric random walk), each of the four lines has probability 1/4 and half of the lines move. Smooth, approximately monotonic segments over the span of the three observations more readily produce young yang (7) or young yin (8).

## 6. Casting time, astronomy and calendar

Each hexagram forms at a particular moment, which can provide context for reflection.

The project records the time of casting alongside the solar term (節氣), lunar date (農曆), and four pillars (干支). Quantum uses the client receipt time of its random sample; Heaven and Earth and Myriad Phenomena use their respective observation request anchors. Calendrical context and classical passages do not change the formed hexagram.

Live CLI casts obtain one SNTP reference from Taiwan's national time service (`time.stdtime.gov.tw`, UDP 123). Live Web casts obtain an approximate UTC reference from a fresh same-origin HTTPS HEAD response's Date header; cached responses with nonzero Age are rejected. Both advance the reference by monotonic elapsed time and retain only the resulting casting/evidence timestamps and the source identity (`time_reference`), not the uncorrected device clock. HTTP Date is second-resolution server time, not NTP; ordinary SNTP is not authenticated. If a usable time reference is unavailable, live casting stops before observation or quantum acquisition rather than silently substituting the device clock. Manual verification, saved-record viewing, astronomy/calendar commands and the scheduled Wood collector retain their existing behaviour.

Four pillars use UTC+08:00 civil time. The day pillar changes at 00:00. The hour pillar uses two-hour 時辰 bins, and the Zi hour (23:00–00:59) stays continuous: its late half (23:00–23:59) takes its hour stem from the next day's stem, exactly as the early half after midnight does. The convention identifier is `four_pillars_solar_jie_midnight_late_zi_next_day_stem_utc_plus_8_v2`, and audit output also reports `hour_stem_day`, the day pillar the hour stem was derived from. Records saved under the earlier `..._v1` identifier used the current day's stem for 23:00–23:59 and therefore show a different hour pillar in that window.

**Astronomy and calendrics.** [NASA JPL DE440s](https://ssd.jpl.nasa.gov/) and [Skyfield](https://rhodesmill.org/skyfield/) provide astronomical calculations. The [Hong Kong Observatory](https://www.hko.gov.hk/en/gts/time/conversion1_text.htm) provides the lunar calendar reference. 

The local month-start index contains all 200 official Gregorian year tables from 1901 through 2100, with 2,474 lunar month starts and 73 leap months. Offline lunar date lookup supports 1901-01-20 through 2100-12-31 inclusive (UTC+08 civil dates); 1901-01-01 through 1901-01-19 are not supported because the preceding lunar month start falls outside the index. 

The four pillars use Li Chun, the twelve solar Jie, and civil time UTC+08, with the day boundary at midnight and no true-solar-time adjustment. 

Quantum uses the client's receipt of the random sample, not the unreported hardware measurement time. Heaven and Earth uses its common observation anchor for the reference context, sharing the local pinned ephemeris session with the Earth observation calculation.

## 7. Records, replay and no-hexagram outcomes

**Transparent results.** JSON schema 0.5.0 for Quantum and Heaven and Earth (including `randomness.line_method`), and 0.4.0 for Myriad Phenomena, record six lines, hexagrams, time context, and random input where applicable. The optional audit output adds calculation and source details. The question is never sent to the randomness provider. Heaven and Earth adds selected-endpoint evidence and the top-line quantum scope. Local classical text and calendrical references do not determine the lines. Source-use review and release readiness remain separate from a successful cast; selected evidence does not authenticate original provider responses or full history.

A past casting record may preserve the lines and the time, but it cannot preserve the circumstances of that moment.

**Attend to the result of each cast and leave interpretation open.**

Choose the source before casting. Once the hexagram is formed, accept it as it is.

**Seek fidelity to the observed pattern, not a different hexagram.**

The same complete eligible input and fixed model produce the same lines, primary hexagram and relating hexagram. Different inputs may also map to the same hexagram. For Quantum and Heaven and Earth, the complete input includes the quantum bits used by the selected method; repeated physical observations alone do not imply identical Heaven and Earth casts.

All methods permit repeated observations and repeated hexagrams across independent casting processes. There is no cooldown, forced observation update, observation-epoch deduplication or automatic redraw. Required source quality, temporal support and freshness still apply. Within the same process, once a hexagram has formed, another must not form using the same casting time, even across methods. Unresolved attempts do not reserve a time; verification and rendering of existing or fixed reference inputs are not new live formations. The guard is process-local, not persistent.

Research windows may overlap; overlap must be disclosed and is not evidence of independent validation. Development/evaluation separation and frozen calibration requirements remain specific to each research protocol.

No casting record is stored unless the user explicitly requests it. There is no automatic archive, redraw, or selection of a preferred hexagram.

### Manual reference input (not a live cast)

The following synthetic reference input illustrates the current 24-bit encoder: 升之泰, with line 1 changing (「允升，大吉」). It requires no QRNG request. `--text` displays classical passages; add `--at` with an explicit reference time to include calendar and astronomical context.

```powershell
py .\main.py cast --hex 012678 --view human --text
```

```text
Manual Reference Hexagram / 手動參照卦

Primary  46: 地風升
Relating 11: 地天泰

   PRIMARY            RELATING
6  ---- ----          ---- ----
5  ---- ----          ---- ----
4  ---- ----          ---- ----
3  ---------          ---------
2  ---------          ---------
1  ---- ----  *       ---------

* 初六 動：老陰變陽

Calendar / 天地曆象
UTC Time     : not provided
Local Time   : not provided

Classical Text / 周易
本卦 46 升：元亨，用見大人，勿恤，南征吉。
    彖：柔以時升，巽而順，剛中而應，是以大亨。用見大人，勿恤；有慶也。南征吉，志行也。
    象：地中生木，升；君子以順德，積小以高大。
初六：允升，大吉。
    象：允升大吉，上合志也。
之卦 11 泰：小往大來，吉亨。
    彖：泰，小往大來，吉亨。則是天地交而萬物通也，上下交而其志同也。內陽而外陰，內健而外順，內君子而外小人，君子道長，小人道消也。
    象：天地交，泰；后以財成天地之道，輔相天地之宜，以左右民。
出處：維基文庫《周易》
  升 https://zh.wikisource.org/w/index.php?title=周易/升&oldid=10646879
  泰 https://zh.wikisource.org/w/index.php?title=周易/泰&oldid=2106138

Casting Record / 起卦紀錄
方式：手動參照（固定輸入 012678，非即時起卦）
成爻：蓍草法機率
```

**Replay compatibility.** `cast --hex` always uses the current Quantum encoder. It reproduces the six lines of a Quantum 0.5.0 record from its raw hex, but does not restore the original live acquisition provenance. `view --input` reads only current formats; Quantum and Heaven and Earth records from the earlier three-coin 0.4.0 format are rejected (see [Maintenance reference](maintenance.md)). A raw hex alone does not reproduce the five observed lines of Heaven and Earth.

When no lines change, the human view displays only the primary hexagram. When lines change, it displays the primary and relating hexagrams side by side, marking the changing lines. For Myriad Phenomena and Heaven and Earth, a `Domain Observations` section follows: for each line from 6 to 1, the domain, then three rows for the three R-Trend inputs: chronological values, minimum/average/maximum, and the two trend signs (MPH: three 30-minute means; Heaven and Earth: three selected observation points, Wood as three cash closes). These are not statistics of every raw sample. Values are shown at six significant digits or more when needed to avoid a false tie; records keep the exact values. The Heaven and Earth quantum line has no statistics; saved compact Heaven and Earth records without retained audit inputs list the domains without numbers. The human view shows the Gregorian date, traditional Chinese lunar date (including leap months), UTC and local date/time, solar term and four pillars when available. The JSON retains the original numeric calendar fields and full timestamp precision. With `--text`, the terminal displays each judgment followed by its 彖 and 大象 commentary, each moving line (and 用九/用六 when all six lines of 乾/坤 move) followed by its 小象, readable links to the Wikisource pages, and a `Variants / 異文` row when an applicable passage has an annotated variant. This fixed example illustrates the output format; live casts are never selected or redrawn for a favorable result.

For a separate historical three-coin reference reading in Traditional Chinese, English, or both languages, see [Reference Interpretation — Meng to Kun (蒙之坤)](https://github.com/cctsao1008/trng-iching/issues/1#issuecomment-7153460638). These readings are examples, not prescribed interpretations.

### No-hexagram outcomes

| Status | Exit code | Meaning |
| --- | --- | --- |
| `unresolved` | 3 | Insufficient or indeterminate Heaven and Earth / Myriad Phenomena observations |
| `error` | 1 | Execution, configuration, model readiness or random acquisition/conversion failure |

A question does not require a hexagram. Insufficient or indeterminate observations under the fixed Heaven and Earth or Myriad Phenomena models yield `unresolved` (exit 3); execution, configuration or model-readiness failures yield `error` (exit 1). 

Human View explains that no hexagram was formed and why. JSON and Heaven and Earth summary mode emit a separate `cast-outcome-v1` envelope with `hexagram_formed: false` and reason codes, never a fabricated formed cast. No cast file is written by `--json-out` and no classical text is shown for these outcomes. 

Detailed Heaven and Earth diagnostics remain available with `--debug` or `--audit`. 

Selection rules are unchanged; new records identify `live_heaven_earth_cast` / `heaven_earth` or `live_myriad_phenomena_cast` / `myriad_phenomena`. A live Quantum acquisition or conversion failure also reports `error`; invalid CLI arguments and post-assembly failures retain existing handling. A no-hexagram outcome does not imply good or bad fortune.

## 8. System architecture

One application combines observation, deterministic line conversion, shared hexagram assembly, reference context and presentation. Quantum and Heaven and Earth use the same engine.

```mermaid
---
config:
  htmlLabels: false
  flowchart:
    htmlLabels: false
    wrappingWidth: 240
---
flowchart TD
    N["Five-phase observations"] --> E["Heaven and Earth"]
    Q["Quantum randomness"] --> E
    Q --> M["Quantum"]
    P["Six natural physical observations"] --> F["Myriad Phenomena"]
    E --> H["Deterministic hexagram"]
    M --> H
    F --> H

    A["JPL · HKO calendar"] --> T["Time context"]

    H --> R["Casting record · JSON"]
    T --> R

    R --> V["Human View"]
    Z["Local Zhouyi classical text"] -->|"--text"| V

    R -. Manually share .-> I["Human / AI interpretation"]
    V -. Manually share .-> I

    S["Research and question context"] --> I

    I --> O["Reflection and personal choice"]

    classDef randomness fill:#e8f1fa,stroke:#4786c6,color:#173b60
    classDef science fill:#e5f3ed,stroke:#468e78,color:#194c3c
    classDef record fill:#f0f0f0,stroke:#888,color:#333
    classDef references fill:#faf1df,stroke:#b58b4b,color:#604414
    classDef reflection fill:#f0eaf8,stroke:#8c72b5,color:#49336e

    class Q randomness
    class N,P,A,T science
    class E,M,F,H,R,V record
    class Z,S references
    class I,O reflection
```

<p align="center">
  <img src="../assets/architecture-legend.svg" alt="Blue: Randomness; Green: Science; Gray: Record; Gold: References; Purple: Reflection" width="540">
</p>

### Design Principles

> Nature reveals patterns.  
> Quantum randomness offers possibilities.  
> Hexagrams express change.  
> Classical wisdom invites reflection.  
> Interpretation belongs to the reader.

In Quantum, astronomical and calendrical context describes the moment without influencing the hexagram. Heaven and Earth uses physical and market observations plus quantum randomness to form lines; its reference context remains separate. The casting record provides structured JSON; Human View renders that record and optionally retrieves passages from the local Zhouyi corpus. The reader may manually share either representation with an external AI assistant. Additional scholarly references and the question inform interpretation outside the casting application. The architecture supports reflection without asserting a predictive mechanism.

### Software Components

Modules live in the `trng_iching/` package; the root `main.py` only starts `trng_iching/cli.py`.

| Module | Responsibility |
| --- | --- |
| `cli.py` | CLI: argument parsing and validation, method dispatch, all terminal output, `--json-out` and exit codes |
| `casting.py` | Shared casting core: reference context, public JSON projection, formation guard, no-hexagram outcomes, Quantum and manual casts |
| `heaven_earth_cast.py` | Heaven and Earth transaction: five-domain acquisition, single QRNG request, assembly and record projection |
| `myriad_cast.py` | Myriad Phenomena transaction: six natural sources, assembly and record projection |
| `transport.py` | Strict HTTP transport, QRNG/observation acquisition, provider endpoints and payload validation |
| `observations/` | `common` evidence helpers, `noaa` NOAA parsing, `wood_daily` current Wood archive adapter, `market` historical composite replay, `myriad` Myriad Phenomena selection, `heaven_earth` Heaven and Earth normalization and preflight |
| `method_profiles.py` | Method identities, line orders and frozen source profiles |
| `iching.py` | Pure quantum/trend line conversion and common hexagram assembly |
| `astronomy.py` | Pinned JPL session, Earth observation model and astronomical context |
| `lunisolar.py` | Look up lunar dates and calculate the four pillars |
| `records.py` | Saved-record integrity checks for current formats, including the timestamp and calendar fields every reader checks |
| `human_view.py` | Hexagram display and optional classical passages; delegates validation |
| `traditions.py` | Interpretation References derivation: what each tradition selects, as plain data with its evidence |
| `traditions_view.py` | Renders `--traditions` Interpretation References and their reader citations |
| `display_text.py` | Terminal text helpers shared by the two views (display width, indentation, line names) |
| `timeutil.py` | Shared ISO 8601 parsing and UTC formatting |
| `data/` | Local ephemeris, lunar calendar and Zhouyi references |

For internal names, serialized identifiers and schema relationships, see [Maintenance reference](maintenance.md).

## 9. Classical text

The *Zhouyi* offers the words through which generations have contemplated the hexagrams and their changes.

The local reference includes:

- 卦辭 — hexagram judgments
- 爻辭 — the statements of the six lines, including 用九 and 用六
- 彖傳 — commentary on the judgments
- 象傳 — images of the hexagrams and their lines
- 文言傳 — commentary on Qian and Kun

With `--text`, the human-readable display presents the primary judgment, the moving-line statements, and the relating judgment when different, with the special passage for Qian or Kun when applicable. Each passage is followed by its own commentary: 彖 and 大象 after a judgment, 小象 after a line (including 用九/用六).

These passages are references, not compulsory rules for reading a hexagram. Different interpretive traditions, personal reflection, and AI-assisted study remain open to the reader.

`--traditions` (with `--view human`, on `cast` or `view`, combinable with `--text`) adds **Interpretation References / 解卦參考**, built only from the published reference data and its source files:

- 變占 (Zhu Xi's 考變占): one line naming the rule for the number of moving lines in Zhu Xi's terms, the passages it selects (the leading line first where he states one), and his own caveat 「經傳無文，以例推之」 for two and four moving lines. Selected passages not already in Classical Text are printed with their 彖/大象 or 小象; for 乾/坤 a link to 〈文言〉 is given instead of its text.
- 梅花易數: mutual trigrams for every cast; 體, 用, 體互/用互, the changed trigram and the source's 體用 phrase only when exactly one line moves.
- 京房八宮納甲: palace and generation, the day and month pillars with 旬空 and 月破, and a table by line name (六神, 六親, 干支, 世應, moving mark, changed line, 回頭生/剋, 旬空/月破), followed by any 伏神.
- After Casting Record: **Sources / 文獻來源**, the works cited. `--source-details` adds **Detailed provenance / 出處明細**: for each displayed field, the work, 卷, 〈篇〉 and page of the printed edition where one is available.

Conventions not repeated on screen: pillars are read as stored in the record (solar 節 months, day changes at 00:00). Before display, any stated lunar date, pillar or solar term is checked against the record timestamp, offline: the lunar date against the local HKO reference (`data/calendar_reference.json`) for the UTC+08:00 civil date, day and hour by direct calculation, year, month and solar term against the pinned `web/solar_terms.json` table (1900–2100; outside it they are left unverified). A record that disagrees is rejected. Records in schema 0.4.0 or 0.5.0 may also carry the earlier `..._v1` late-Zi hour pillar; late-Zi casts (23:00–23:59) are flagged because some practice counts them as the next day. 旬空 and 月破 mark branch membership only. Changed lines take their 六親 from the primary palace. 伏神 are structural candidates from the palace's head hexagram. Source IDs, revisions, transcription notes and verification status stay in `data/*_sources.json` and the datasets.

It is one convention per tradition, not a complete charting system: it does not choose a 用神, weigh strength or seasonal 旺衰, apply 六合 or general line interactions, or give a verdict. The cast record and JSON are unchanged.

The Chinese text is based on [Wikisource — Zhouyi](https://zh.wikisource.org/wiki/周易). Captured-source checks, variant-note separation and a bounded cross-edition comparison have been performed. There are 44 ordinary line statements with variant annotations. On 2026-11-30 the 剝 judgment punctuation and 19 other text strings were corrected. See [source revisions](../data/zhouyi_sources.json), [attribution and collation scope](../data/LICENSE.md), and [research corpus versions](interpretation-reference.md). This is not a comprehensive critical edition.

## 10. Troubleshooting

Use `--debug` with any subcommand to enable redacted project diagnostics on stderr. For example:

```powershell
py .\main.py cast --method heaven-earth --view human --debug
py .\main.py cast --method heaven-earth --view human --debug 2> debug.log
```

Debug logs show execution stages, transport timing/status, active observation counts, exact required/missing timestamp labels and sanitized exception frame locations. They do not include raw entropy, observed values, line values, API URLs or exception text. Debug does not alter normal result output, saved records or selection rules. Debug differs from `--audit` (cast provenance) and Heaven and Earth `--view summary` (redacted result summary); it does not enable retries or change observation eligibility.

Modern tools support the traditional practice without claiming to explain or validate its metaphysical meaning. The scientific tools describe randomness and time; they do not establish the predictive validity of divination.
