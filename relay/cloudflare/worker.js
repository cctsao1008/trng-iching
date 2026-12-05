import { collectWood, readWood } from "./wood.js";
// LfD-only QRNG relay candidate. Disabled unless explicitly configured.
const ORIGIN = "https://cctsao1008.github.io";
const UPSTREAM = "https://lfdr.de/qrng_api/qrng?length=3&format=HEX";
const VERSION = "lfd-relay-v0.5";
const MAX_BYTES = 4096;

function reply(body, status, origin) {
  const headers = {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store, max-age=0",
    "Vary": "Origin",
    "X-Content-Type-Options": "nosniff"
  };
  if (origin === ORIGIN) headers["Access-Control-Allow-Origin"] = ORIGIN;
  return new Response(body, { status, headers });
}
function error(code, status, origin) {
  return reply(JSON.stringify({ error: code }), status, origin);
}

export default {
  async scheduled(controller, env) { await collectWood(env); },
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin");
    if (request.method !== "GET") return error("method_not_allowed", 405, origin);
    if (url.search) return error("unexpected_query", 400, origin);
    if (url.pathname === "/wood/twse") return readWood(env,origin,ORIGIN,reply,error);
    if (url.pathname === "/health") {
      return reply(JSON.stringify({
        service: "trng-iching-relay",
        version: VERSION,
        lfd_enabled: env.LFD_RELAY_ENABLED === "true",
        rate_limit_configured: typeof env.LFD_RATE_LIMIT?.limit === "function"
      }), 200, origin);
    }
    // Exercise the real binding with a separate key while live relay is off.
    // No path from this diagnostic to the upstream fetch.
    if (url.pathname === "/diagnostics/rate-limit") {
      if (origin !== ORIGIN) return error("origin_not_allowed", 403, origin);
      if (env.LFD_RELAY_ENABLED === "true") return error("diagnostic_disabled", 503, origin);
      if (typeof env.LFD_RATE_LIMIT?.limit !== "function") {
        return error("rate_limit_unconfigured", 503, origin);
      }
      try {
        const limit = await env.LFD_RATE_LIMIT.limit({ key: "lfd-diagnostic" });
        if (limit.success !== true) return error("rate_limited", 429, origin);
        return reply(JSON.stringify({ diagnostic: "rate-limit", allowed: true, upstream_requests: 0 }), 200, origin);
      } catch {
        return error("rate_limit_unavailable", 503, origin);
      }
    }
    // Private operator smoke test, using the same upstream implementation.
    // No browser access, no public enablement, no credentials forwarded.
    const smoke = url.pathname === "/diagnostics/live-lfd";
    if (smoke) {
      if (origin !== null) return error("origin_not_allowed", 403, null);
      if (env.LFD_RELAY_ENABLED === "true") return error("diagnostic_disabled", 503, null);
      const token = env.LFD_SMOKE_TOKEN;
      if (typeof token !== "string" || !/^[0-9a-f]{64}$/.test(token)) {
        return error("not_found", 404, null);
      }
      const presented = request.headers.get("Authorization") || "";
      if (presented.length !== 71 || !presented.startsWith("Bearer ")) {
        return error("unauthorized", 401, null);
      }
      let diff = 0;
      for (let i = 0; i < token.length; i++) diff |= token.charCodeAt(i) ^ presented.charCodeAt(i + 7);
      if (diff !== 0) return error("unauthorized", 401, null);
    } else {
      if (url.pathname !== "/qrng/lfd") return error("not_found", 404, origin);
      if (origin !== ORIGIN) return error("origin_not_allowed", 403, origin);
      // Enable only after source-use review. CORS is not authentication.
      if (env.LFD_RELAY_ENABLED !== "true") return error("relay_disabled", 503, origin);
    }
    if (typeof env.LFD_RATE_LIMIT?.limit !== "function") {
      return error("rate_limit_unconfigured", 503, origin);
    }
    try {
      // One shared key per location; no client IP collected by application code.
      const limit = await env.LFD_RATE_LIMIT.limit({ key: "lfd" });
      if (limit.success !== true) return error("rate_limited", 429, origin);
    } catch {
      return error("rate_limit_unavailable", 503, origin);
    }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10000);
    let stage = "fetch";
    const fail = (code, status, detail = {}) => smoke
      ? reply(JSON.stringify({ error: code, stage, ...detail }), status, null)
      : error(code, status, origin);
    try {
      const res = await fetch(UPSTREAM, {
        method: "GET",
        // Workers redirect:error needs a newer compatibility date or flag.
        // Manual returns 3xx without following; reject non-200 below.
        redirect: "manual",
        cache: "no-store",
        headers: { Accept: "application/json", "Cache-Control": "no-cache, no-store" },
        signal: controller.signal
      });
      stage = "response_headers";
      if (res.status >= 300 && res.status < 400) {
        const location = res.headers.get("location");
        // Report status and presence only; never follow or expose redirect URLs.
        await res.body?.cancel();
        return fail("upstream_redirect_rejected", 502, {
          upstream_status: res.status, location_present: !!location
        });
      }
      if (res.status !== 200 || res.url !== UPSTREAM ||
          !/^application\/json(?:\s*;|$)/i.test(res.headers.get("content-type") || "") ||
          !res.body) {
        await res.body?.cancel();
        return fail("invalid_upstream_response", 502, { upstream_status: res.status, url_matches: res.url === UPSTREAM, json_content_type: /^application\/json(?:\s*;|$)/i.test(res.headers.get("content-type") || ""), body_present: !!res.body });
      }
      stage = "response_body";
      const reader = res.body.getReader();
      const chunks = [];
      let size = 0;
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > MAX_BYTES) {
          await reader.cancel();
          return fail("upstream_body_too_large", 502);
        }
        chunks.push(value);
      }
      const bytes = new Uint8Array(size);
      let offset = 0;
      for (const chunk of chunks) {
        bytes.set(chunk, offset);
        offset += chunk.byteLength;
      }
      stage = "utf8_decode";
      const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
      stage = "json_parse";
      const data = JSON.parse(text);
      stage = "payload_validate";
      if (!data || typeof data !== "object" || Array.isArray(data) ||
          Object.keys(data).length !== 2 || data.length !== 3 ||
          typeof data.qrn !== "string" || !/^[0-9a-fA-F]{6}$/.test(data.qrn)) {
        return fail("invalid_upstream_payload", 502);
      }
      // Preserve the validated original response bytes; no synthesis or retry.
      stage = "response_build";
      return reply(bytes, 200, origin);
    } catch (e) {
      // Do not expose arbitrary exception messages, credentials or QRNG bytes.
      const message = String(e?.message || "");
      const cause = /cache.*(?:not implemented|unsupported|not supported)|unsupported cache mode/i.test(message) ? "cache_option_unsupported"
        : /redirect/i.test(message) ? "redirect_error"
        : /tls|ssl|certificate/i.test(message) ? "tls_error"
        : /dns|resolve host/i.test(message) ? "dns_error"
        : /network|connect|fetch failed/i.test(message) ? "network_error"
        : "unclassified";
      return fail(controller.signal.aborted ? "upstream_timeout" : "upstream_failed",
                  controller.signal.aborted ? 504 : 502, { cause });
    } finally {
      clearTimeout(timer);
    }
  }
};
