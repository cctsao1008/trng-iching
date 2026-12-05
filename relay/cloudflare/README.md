# LfD QRNG relay candidate

> **Status, 2026-12-05.** Owner decision, reported by Claude: lfdr.de is removed from the Web app. The Web page no longer calls this relay. This Worker, its configuration and deployment are unchanged; disabling or deleting the deployed Worker is an owner action in Cloudflare. The Native CLI still reaches LfD directly, and the native reader still accepts existing records that carry `randomness.transport`. Statements below about the Web adapter are historical.

The Web app is hosted on GitHub Pages. LfD's direct API responded with HTTP 200 and valid QRNG JSON, but its Access-Control-Allow-Origin was https://lfdr.de rather than the Pages origin. The relay is an optional transport adapter, not a random number generator.

## Status and release boundary

- Owner-created Worker and deployed health endpoint: verified by owner.
- Production binding LFD_RATE_LIMIT: namespace 1001, 10 requests per 60 seconds, shared key per Cloudflare location. Runtime binding presence verified by owner; actual enforcement has not yet been measured.
- LFD_RELAY_ENABLED remains false (or absent). Web transport adapter is wired but cannot acquire LfD samples until the operator enables live relay. Public-use permission remains unresolved.
- LfD describes a public HTTP API and open-access QRNG research, but the reviewed documentation does not explicitly address third-party public relaying or quotas. Seek provider confirmation before live activation. Prefer direct CORS support if offered.
- No claim of independently authenticated quantum entropy: the relay adds a trusted transport intermediary.

## Configuration

worker.js and wrangler.toml are the tracked deployment baseline. The Dashboard was configured manually; the tracked config defaults to disabled. Review the deployed Worker and settings before any redeployment. Never put Cloudflare credentials in this repository or browser code.

## Disabled-state acceptance

Run the following in PowerShell. These checks do not require or request live QRNG data.

```powershell
$base = "https://trng-iching-relay.chiacheng-tsao.workers.dev"
curl.exe -sS --max-time 15 -i "$base/health"
curl.exe -sS --max-time 15 -i -H "Origin: https://cctsao1008.github.io" "$base/qrng/lfd"
curl.exe -sS --max-time 15 -i -H "Origin: https://example.com" "$base/qrng/lfd"
```

Expected: HTTP 200 with lfd_enabled=false and rate_limit_configured=true; HTTP 503 relay_disabled with Access-Control-Allow-Origin matching the Pages origin; HTTP 403 origin_not_allowed without an allowed-origin header. All responses must be no-store.

## Runtime rate-limit acceptance (v0.2)

With live relay disabled, GET /diagnostics/rate-limit with the Pages Origin uses the real LFD_RATE_LIMIT binding with a separate fixed key lfd-diagnostic. It never calls LfD or returns random bytes. Make at most 15 sequential requests in one short window and inspect 200/429 and Cloudflare location; the limit is approximate and per location. Diagnostic is disabled when live relay is enabled. No need to load-test the upstream.

## Web and Native compatibility

The Web LfD selection now uses the fixed /qrng/lfd URL, and reports 503/429 without automatic fallback or retry. Existing trng.info and Native CLI direct sources remain unchanged. New LfD Web exports keep schema 0.5.0 and randomness.source=lfdr.de, adding optional randomness.transport with method cloudflare_worker_relay_v1 and the fixed relay URL. Native reader validates this optional metadata and displays the relay. Old records without transport continue to work. Transport metadata is a reported path, not upstream entropy authentication.

## Private operator smoke test (v0.3)

A separate GET /diagnostics/live-lfd is available only with the public relay disabled, no Origin header and a valid Bearer token matching the Cloudflare Secret LFD_SMOKE_TOKEN (64 lowercase hexadecimal characters from a cryptographic generator). It uses the same live upstream implementation and production limiter key as /qrng/lfd. Missing secret/authentication fails closed. The secret is not forwarded to LfD or included in the response; never commit it, add it to frontend code, or log it. The route is not single-use enforced: the operator should issue one bounded request, then remove the Secret. This is a private transport smoke test, not public-use clearance. If applicable provider terms prohibit relaying, do not run it.

Keep LFD_RELAY_ENABLED=false. The result may be replayed locally by a browser test harness as an explicitly labeled fixture, not represented as a new live cast. A replay is not proof of end-to-end public live Web acquisition.

## Live release gates

1. Resolve provider permission, acceptable traffic and attribution. Do not infer permission from HTTP accessibility or CORS alone.
2. Review the relay abuse boundary. CORS is not authentication. The per-location rate limiter is not a strict global request quota.
3. After explicit approval, conduct bounded live tests for one fixed upstream request, byte-preserving JSON, no caching, timeouts and failure behavior. Do not deliberately flood the university endpoint to exercise rate limiting.
4. The LfD Web transport is integrated; keep live enablement separate from implementation. Preserve the source identity lfdr.de, explicitly distinguish relay transport in UI/export, preserve existing line mapping and Native compatibility. No provider fallback, no retries, no caller-controlled upstream URL.
5. Verify actual Web selection, failure states, export and Native validation. Retain direct trng.info and Native LfD paths unchanged.

## References

- LfD API: https://www.lfdr.de/QRNG/
- LfD research group: https://www.lfdr.de/Research/SARG/
- Official contact: https://www.lfdr.de/contact.html
- Cloudflare binding: https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/
- Development and acceptance: https://github.com/cctsao1008/trng-iching/issues/27

## TWSE-only Wood archive (staged)

`wood.js` retains source-native JSON for designated open dataset [11871](https://data.gov.tw/dataset/11871) ([OGDL v1.0](https://data.gov.tw/license)), including actual retrieval timestamps and original SHA-256. `GET /wood/twse` reads KV only; it never collects in response to a cast. No TAIFEX fallback. Retention: 60 days, at most 128 snapshots; later revisions retained. Current baseline disabled. No KV or cron is provisioned. Operator must bind `WOOD_ARCHIVE` KV, retain rate-limit binding, set weekday Cron Trigger (candidate `30 6,9 * * 1-5` UTC, publication timing unverified), then explicitly enable `WOOD_ENABLED`. Keep LfD disabled. The initial collection and actual service acceptance have not been performed. Browser and Native will share the archive decoder; missing scheduled closes fail closed.

Native and internal Web Heaven and Earth now use this archive (Wood v0.3; overall observation contract v0.4). Native HE intentionally fails closed until the archive is deployed and populated. The previous live composite is retired. Public Web HE is disabled; saved composite records retain historical replay. A first successful snapshot mid-month may already contain three completed cash sessions. No artificial backfill or invented publication time is allowed.
