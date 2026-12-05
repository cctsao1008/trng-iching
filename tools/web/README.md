# tools/web

Web-only diagnostics and archived tooling. Nothing here is loaded by the public page (`web/index.html`).

| File | Purpose |
| --- | --- |
| `wood_openapi_probe.py` | Probes the TWSE/TAIFEX OpenAPI coverage needed by Wood (#21). It is not a cast. Run with `python -m tools.web.wood_openapi_probe`. |
| `heaven-earth-fixture-worker.js` | Archived Heaven and Earth fixture and diagnostic Worker (#27). See below. |
| `heaven-earth-transaction.js` | Heaven and Earth transaction controller. The archived Worker imports it. |

## Heaven and Earth fixture Worker

The production Worker no longer carries the Heaven and Earth operations; they were removed in the commit that added this file. Owner decision reported 2026-12-05: move them out of `web/`. This file is a copy of `web/astronomy-worker.js` at `35aacea`, with module paths adjusted for `/tools/web/`. Nothing keeps it in sync with the production Worker. Before reusing it, compare it with the current production Worker.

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
