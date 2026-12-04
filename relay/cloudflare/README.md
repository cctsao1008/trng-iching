# LfD QRNG relay candidate

The Web app is hosted on GitHub Pages. LfD's direct API responded with HTTP 200 and valid QRNG JSON, but its Access-Control-Allow-Origin was https://lfdr.de rather than the Pages origin. The relay is an optional transport adapter, not a random number generator.

## Status and release boundary

- Owner-created Worker and deployed health endpoint: verified by owner.
- Production binding LFD_RATE_LIMIT: namespace 1001, 10 requests per 60 seconds, shared key per Cloudflare location. Runtime binding presence verified by owner; actual enforcement has not yet been measured.
- LFD_RELAY_ENABLED remains false (or absent). No live relay, no frontend activation.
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

## Live release gates

1. Resolve provider permission, acceptable traffic and attribution. Do not infer permission from HTTP accessibility or CORS alone.
2. Review the relay abuse boundary. CORS is not authentication. The per-location rate limiter is not a strict global request quota.
3. After explicit approval, conduct bounded live tests for one fixed upstream request, byte-preserving JSON, no caching, timeouts and failure behavior. Do not deliberately flood the university endpoint to exercise rate limiting.
4. Integrate only the LfD transport into Web after acceptance. Preserve the source identity lfdr.de, explicitly distinguish relay transport in UI/export, preserve existing line mapping and Native compatibility. No provider fallback, no retries, no caller-controlled upstream URL.
5. Verify actual Web selection, failure states, export and Native validation. Retain direct trng.info and Native LfD paths unchanged.

## References

- LfD API: https://www.lfdr.de/QRNG/
- LfD research group: https://www.lfdr.de/Research/SARG/
- Official contact: https://www.lfdr.de/contact.html
- Cloudflare binding: https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/
- Development and acceptance: https://github.com/cctsao1008/trng-iching/issues/27
