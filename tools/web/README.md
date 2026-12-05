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
| `check_lifecycle.py` | Browser check of the Worker lifecycle (cancel, restart, time limits, recast) against a fake Worker. Needs Playwright. `python -m tools.web.check_lifecycle --channel msedge` `--pyodide-init DIR` instead initializes the production Worker in real Pyodide from DIR (snapshot, then the Myriad and Heaven and Earth runtimes up to "ready"); only Pyodide/PyPI hosts and the local server are reachable, nothing is cast. CI runs it on the built site (#29). |
| `measure_cold_start.py` | Measures the scientific runtime's cold start and its start from the warm HTTP cache: time to "ready" and MiB transferred by asset kind. It contacts the page, jsDelivr and PyPI only; there are no observation or QRNG requests and no cast. `python -m tools.web.measure_cold_start --channel msedge` |

## Removed Heaven and Earth fixture Worker

The archived fixture/diagnostic Worker (`heaven-earth-fixture-worker.js`), its `heaven-earth-transaction.js` controller and `measure_cold_start --he` were removed in #28 (owner decision 2026-12-06): their flat-layout module paths no longer exist. They remain in Git history; the last revision containing them is `d4d4e16`. The production Heaven and Earth path (`web/astronomy-worker.js`, `trng_iching/heaven_earth_fixture.py`, `trng_iching/heaven_earth_record.py`) is unchanged.

## Wood data publication

The Pages workflow collects MFI94U at 14:37/17:37 Taipei time on weekdays, on manual runs, and once on code push if the archive is absent. It commits only changed validated snapshots to `data/twse_mfi94u_snapshots.json`, then deploys the exact resulting revision in the same workflow. GitHub Actions bot pushes do not require a second workflow. No Cloudflare account, KV or secret is required. The archive retains at most 60 days/128 snapshots in the current file; Git history is not erased. GitHub scheduling and Pages publication can lag. Source times are actual collection times, not inferred publication times. Missing expected sessions cause no hexagram. See #21.

## Heaven and Earth release acceptance

The real deployed Pages transaction and UI JSON export passed in Actions run [47541639631](https://github.com/cctsao1008/trng-iching/actions/runs/47541639631), Dec 6 2026 00:23:36 Taipei. Five domains validated; one actual quantum request; browser export accepted by native validators and Human View. The exported record had partial calendar context at download, which is supported. Public HE is an experimental method, not production certification. Use `--live-he` only deliberately for a one-shot live acceptance, never routine CI. The standard fake Worker suite includes public HE selection and failure/cancellation behavior.

## Depth-aware JSON export

Both `brief` and `detail` downloads preserve the original casting record and its schema, including evidence required by native validators. An additive `web_presentation` object (`web-presentation-v1`) stores the chosen depth, display language, selected classical passages and source citations, and observation summary. Detail adds the same deterministic bianzhan, meihua and najia derivations used in the page; it includes precise astronomy only if already loaded. It is presentation data, not additional audit evidence or a new cast. Native Human View validates the core record and derives its own output; it does not trust the exported presentation as validation evidence. Filenames end in `-brief.json` or `-detail.json`. Offline lifecycle checks download both modes from one fixed-input Quantum cast and validate the unchanged core with Native Human View.

## Myriad v0.3 coverage

Native and Oulu Web share `trng_iching/observations/myriad.py`: each fixed 30-minute block must have at least 90% eligible labels. The profile and block counts are validated on readback. Missing/invalid samples are excluded without interpolation; source mismatch, duplicates and off-grid labels still fail. Old Myriad profiles require their original Git revision. The Heaven and Earth observation rules are unchanged. `check_worker.py` exercises synthetic partial-coverage cases and the real embedded NOAA processing path without network I/O.
