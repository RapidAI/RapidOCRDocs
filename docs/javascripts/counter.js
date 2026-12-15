/**
 * RapidOCR Docs 计数器前端
 * vid 存 localStorage（365 天随机 UUID），服务端只收 SHA-256 摘要
 * 站点计数填入 #busuanzi_value_site_pv / #busuanzi_value_site_uv
 * 单页阅读数填入 #page-view-count（不存在该元素时跳过）
 */
(function () {
  "use strict";

  var API = "https://rapidocr-docs-counter.swhl.workers.dev/api";
  var VISITOR_KEY = "rapidocr_docs_counter_vid";
  var MAX_AGE = 365 * 24 * 60 * 60 * 1000;

  function uuid() {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, function (c) {
      var r = (Math.random() * 16) | 0;
      return (c === "x" ? r : (r & 0x3) | 0x8).toString(16);
    });
  }

  function getVisitorId() {
    try {
      var raw = localStorage.getItem(VISITOR_KEY);
      if (raw) {
        var data = JSON.parse(raw);
        if (data.vid && Date.now() - data.ts < MAX_AGE) return data.vid;
      }
      var vid = uuid();
      localStorage.setItem(VISITOR_KEY, JSON.stringify({ vid: vid, ts: Date.now() }));
      return vid;
    } catch (e) {
      return uuid();
    }
  }

  function setText(id, value) {
    var el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function renderSite(data) {
    if (typeof data.pv === "number") setText("busuanzi_value_site_pv", data.pv);
    if (typeof data.uv === "number") setText("busuanzi_value_site_uv", data.uv);
    if (data.page && typeof data.page.pv === "number") {
      setText("page-view-count", data.page.pv);
    }
  }

  async function run() {
    if (!document.getElementById("busuanzi_value_site_pv")) return;

    var payload = { vid: getVisitorId(), view: uuid(), path: location.pathname };

    try {
      var res = await fetch(API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        keepalive: true,
      });
      if (!res.ok) throw new Error("HTTP " + res.status);
      renderSite(await res.json());
    } catch (e) {
      try {
        var r = await fetch(API, { method: "GET", cache: "no-store" });
        if (r.ok) {
          renderSite(await r.json());
          var pathRes = await fetch(
            API + "/page?path=" + encodeURIComponent(location.pathname),
            { cache: "no-store" }
          );
          if (pathRes.ok) {
            var p = await pathRes.json();
            setText("page-view-count", p.pv);
          }
          return;
        }
      } catch (_) {}
      setText("busuanzi_value_site_pv", "-");
      setText("busuanzi_value_site_uv", "-");
      setText("page-view-count", "-");
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else {
    run();
  }
})();
