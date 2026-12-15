/**
 * RapidOCR Docs 计数器 — Cloudflare Worker + D1
 *
 * GET  /api               站点总 PV / UV
 * GET  /api/page?path=... 单页 PV / UV
 * POST /api               上报浏览，返回站点 + 当前页计数
 *
 * 隐私：访客 ID 由前端 localStorage 随机 UUID 生成，服务端只存 SHA-256 摘要；
 *       不记录 IP / User-Agent，不存访客 ID 原文。
 * 基数：站点显示值 = BASE_PV/BASE_UV + D1 实际计数（单页从 0 起算）。
 */

const ALLOWED_ORIGINS = [
  "https://rapidai.github.io",
  "http://127.0.0.1:8000",
  "http://localhost:8000",
];

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

// mike 多版本：/RapidOCRDocs/latest/x/ 与 /RapidOCRDocs/main/x/ 视为同一篇
function normalizePath(raw) {
  let p = String(raw || "/").split("?")[0].split("#")[0];
  p = p.replace(/^\/RapidOCRDocs\/(?:latest|main)(?=\/|$)/, "/RapidOCRDocs");
  p = p.replace(/^\/(?:latest|main)(?=\/|$)/, "");
  if (!p.startsWith("/")) p = "/" + p;
  if (p.length > 1 && p.endsWith("/")) p = p.slice(0, -1);
  return p.slice(0, 500) || "/";
}

function json(data, status = 200, headers = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-cache",
      ...headers,
    },
  });
}

async function sha256(text) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(buf))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

async function readStats(env) {
  const row = await env.DB.prepare("SELECT pv, uv FROM site_stats WHERE id = 1").first();
  return {
    pv: row.pv + Number(env.BASE_PV || 0),
    uv: row.uv + Number(env.BASE_UV || 0),
  };
}

async function readPageStats(env, path) {
  const row = await env.DB.prepare(
    "SELECT COUNT(*) AS pv, COUNT(DISTINCT vid) AS uv FROM views WHERE path = ?"
  )
    .bind(path)
    .first();
  return { pv: row.pv, uv: row.uv, path };
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const allowed = ALLOWED_ORIGINS.includes(origin);
    const cors = {
      "Access-Control-Allow-Origin": allowed ? origin : "null",
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      "Access-Control-Max-Age": "86400",
      Vary: "Origin",
    };

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: cors });
    }

    const url = new URL(request.url);
    if (url.pathname !== "/api" && url.pathname !== "/api/page") {
      return json({ error: "not found" }, 404, cors);
    }
    if (request.method === "POST" && !allowed) {
      return json({ error: "origin not allowed" }, 403, cors);
    }

    try {
      if (request.method === "GET") {
        if (url.pathname === "/api/page") {
          const path = normalizePath(url.searchParams.get("path"));
          return json(await readPageStats(env, path), 200, cors);
        }
        return json(await readStats(env), 200, cors);
      }

      if (request.method === "POST" && url.pathname === "/api") {
        const body = await request.json();
        const { vid, view, path } = body || {};
        if (!UUID_RE.test(vid) || !UUID_RE.test(view)) {
          return json({ error: "invalid vid or view" }, 400, cors);
        }

        const pagePath = normalizePath(path);
        const digest = await sha256(vid);

        // 访客去重：新访客才给 UV +1
        const uvRes = await env.DB.prepare(
          "INSERT OR IGNORE INTO visitors (vid) VALUES (?)"
        )
          .bind(digest)
          .run();
        const isNewVisitor = (uvRes.meta && uvRes.meta.changes) > 0;

        // 浏览去重：同一 view 重复提交不计数
        const pvRes = await env.DB.prepare(
          "INSERT OR IGNORE INTO views (view_id, vid, path) VALUES (?, ?, ?)"
        )
          .bind(view, digest, pagePath)
          .run();

        if ((pvRes.meta && pvRes.meta.changes) > 0) {
          await env.DB.prepare(
            "UPDATE site_stats SET pv = pv + 1, uv = uv + ? WHERE id = 1"
          )
            .bind(isNewVisitor ? 1 : 0)
            .run();
        }

        return json(
          {
            ...(await readStats(env)),
            page: await readPageStats(env, pagePath),
          },
          200,
          cors
        );
      }

      return json({ error: "method not allowed" }, 405, cors);
    } catch (err) {
      return json({ error: "internal error", detail: String(err) }, 500, cors);
    }
  },
};
