# tools/web

Web-only diagnostics and archived tooling. Nothing here is loaded by the public page (`web/index.html`).

Run the three `check_*` scripts after changing `web/` or the data they mirror. None of them makes network requests.

| File | Purpose |
| --- | --- |
| `collect_wood.py` | Production collector for TWSE open dataset 11871; one verified HTTPS GET and bounded archive merge. Used by Pages workflow, not a diagnostic. `python -m tools.web.collect_wood` |
| `wood_openapi_probe.py` | Historical v0.2 composite coverage probe (#21), retained as evidence; not the current TWSE-only archive. It is not a cast. Run with `python -m tools.web.wood_openapi_probe`. |
| `build_page_data.py` | Generates the page's embedded `corpus` and `traditions-data` blocks from `data/*.json`, the single source. Run it after editing `zhouyi`, `bianzhan`, `meihua`, `najia` or their `*_sources.json`, then commit `web/index.html`. `--check` only reports whether the blocks are stale; `check_parity` checks the same. `python -m tools.web.build_page_data` |
| `check_parity.py` | Offline Web/native parity of logic duplicated in the page: line assembly, the hex mapping, 變占/梅花/納甲, day/hour pillars, the solar-term table. Needs Node.js. `python -m tools.web.check_parity` |
| `check_worker.py` | Offline check of the Python embedded in the Worker: pyflakes (if installed), every entry point the JavaScript calls exists, native execution of all Myriad channel plans, Earth and the snapshot. `python -m tools.web.check_worker` |
| `check_lifecycle.py` | Browser check of the Worker lifecycle (cancel, restart, time limits, recast) against a fake Worker. Needs Playwright. `python -m tools.web.check_lifecycle --channel msedge` |
| `measure_cold_start.py` | Measures the scientific runtime's cold start and its start from the warm HTTP cache: time to "ready" and MiB transferred by asset kind. It contacts the page, jsDelivr and PyPI only; there are no observation or QRNG requests and no cast. `python -m tools.web.measure_cold_start --channel msedge` |
| `heaven-earth-fixture-worker.js` | Archived Heaven and Earth fixture and diagnostic Worker (#27). See below. |
| `heaven-earth-transaction.js` | Heaven and Earth transaction controller. The archived Worker imports it. |

## Heaven and Earth fixture Worker

The production Worker no longer carries the Heaven and Earth operations; they were removed in the commit that added this file. Owner decision reported 2026-12-05: move them out of `web/`. This file is a copy of `web/astronomy-worker.js` at `35aacea`, with module paths adjusted for `/tools/web/`. Nothing keeps it in sync with the production Worker or current v0.4 observation contract; use its historical commit for old diagnostic runs. Before reusing it, compare it with the current production Worker.

It supports these fixture-only operations, each requiring `fixture_acknowledged: true`:
- `heaven-earth:wood-plan`
- `heaven-earth:fixture-assemble`
- `heaven-earth:fixture-transaction`

It also supports the research diagnostic `heaven-earth:four-domain-probe`, which requires `research_acknowledged: true` and makes real NOAA requests.

A harness can load it from a page on the same origin:

```js
const w = new Worker("/trng-iching/tools/web/heaven-earth-fixture-worker.js", {type: "module"});
w.postMessage({id: 1, timestamp, operation: "heaven-earth:fixture-assemble",
               fixture_acknowledged: true, payload});
```

The Web page projection that turned a fixture result into a `heaven-earth-web-fixture-record-v0.1` export (`runHeavenEarthFixture`) was removed from `web/index.html`; it is in git history at `35aacea`. The native reader still validates existing fixture records (`heaven_earth_fixture.py`).

Fixture output is never a live cast. Keep exports in a clearly named fixture location.

## Wood data publication

The Pages workflow collects MFI94U at 14:37/17:37 Taipei time on weekdays, on manual runs, and once on code push if the archive is absent. It commits only changed validated snapshots to `data/twse_mfi94u_snapshots.json`, then deploys the exact resulting revision in the same workflow. GitHub Actions bot pushes do not require a second workflow. No Cloudflare account, KV or secret is required. The archive retains at most 60 days/128 snapshots in the current file; Git history is not erased. GitHub scheduling and Pages publication can lag. Source times are actual collection times, not inferred publication times. Missing expected sessions cause no hexagram. See #21.

## Heaven and Earth release acceptance

The real deployed Pages transaction and UI JSON export passed in Actions run [47541639631](https://github.com/cctsao1008/trng-iching/actions/runs/47541639631), Dec 6 2026 00:23:36 Taipei. Five domains validated; one actual quantum request; browser export accepted by native validators and Human View. The exported record had partial calendar context at download, which is supported. Public HE is an experimental method, not production certification. Use `--live-he` only deliberately for a one-shot live acceptance, never routine CI. The standard fake Worker suite includes public HE selection and failure/cancellation behavior.

## Depth-aware JSON export

Both `brief` and `detail` downloads preserve the original casting record and its schema, including evidence required by native validators. An additive `web_presentation` object (`web-presentation-v1`) stores the chosen depth, display language, selected classical passages and source citations, and observation summary. Detail adds the same deterministic bianzhan, meihua and najia derivations used in the page; it includes precise astronomy only if already loaded. It is presentation data, not additional audit evidence or a new cast. Native Human View validates the core record and derives its own output; it does not trust the exported presentation as validation evidence. Filenames end in `-brief.json` or `-detail.json`. Offline lifecycle checks download both modes from one fixed-input Quantum cast and validate the unchanged core with Native Human View.

## Myriad v0.3 coverage

Native and Oulu Web share `trng_iching/observations/myriad.py`: each fixed 30-minute block must have at least 90% eligible labels. The profile and block counts are validated on readback. Missing/invalid samples are excluded without interpolation; source mismatch, duplicates and off-grid labels still fail. Old Myriad profiles require their original Git revision. The Heaven and Earth observation rules are unchanged. `check_worker.py` exercises synthetic partial-coverage cases and the real embedded NOAA processing path without network I/O.
