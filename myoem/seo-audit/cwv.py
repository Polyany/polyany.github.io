#!/usr/bin/env python3
"""Lab Core Web Vitals via Playwright with mobile emulation + network throttling."""
import json, sys
from playwright.sync_api import sync_playwright

URLS = [
    "https://myoem.de/",
    "https://myoem.de/62-microsoft-office",
    "https://myoem.de/windows-10/35-windows-10-enterprise.html",
]

VITALS_JS = """
() => new Promise((resolve) => {
  const out = {lcp: null, cls: 0, fcp: null, lcpElement: null, longTasks: 0, tbt: 0};
  try {
    new PerformanceObserver((l) => {
      const es = l.getEntries();
      const last = es[es.length - 1];
      out.lcp = last.startTime;
      out.lcpElement = last.element ? (last.element.tagName + (last.element.src ? ' src=' + last.element.src.slice(-60) : '')) : null;
    }).observe({type: 'largest-contentful-paint', buffered: true});
  } catch (e) {}
  try {
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) if (!e.hadRecentInput) out.cls += e.value;
    }).observe({type: 'layout-shift', buffered: true});
  } catch (e) {}
  try {
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) {
        out.longTasks++;
        if (e.duration > 50) out.tbt += (e.duration - 50);
      }
    }).observe({type: 'longtask', buffered: true});
  } catch (e) {}
  setTimeout(() => {
    const fcp = performance.getEntriesByName('first-contentful-paint')[0];
    if (fcp) out.fcp = fcp.startTime;
    const nav = performance.getEntriesByType('navigation')[0];
    if (nav) { out.ttfb = nav.responseStart; out.domContentLoaded = nav.domContentLoadedEventEnd; out.load = nav.loadEventEnd; }
    const res = performance.getEntriesByType('resource');
    out.requestCount = res.length;
    out.transferBytes = res.reduce((a, r) => a + (r.transferSize || 0), 0);
    const byType = {};
    for (const r of res) {
      const t = r.initiatorType || 'other';
      byType[t] = byType[t] || {n: 0, bytes: 0};
      byType[t].n++; byType[t].bytes += (r.transferSize || 0);
    }
    out.byType = byType;
    resolve(out);
  }, 7000);
})
"""


def measure(pw, url, mobile=True):
    browser = pw.chromium.launch(args=["--no-sandbox"])
    ctx = browser.new_context(
        viewport={"width": 412, "height": 915} if mobile else {"width": 1366, "height": 900},
        device_scale_factor=2.625 if mobile else 1,
        is_mobile=mobile, has_touch=mobile,
        user_agent=("Mozilla/5.0 (Linux; Android 12; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Mobile Safari/537.36") if mobile else None,
    )
    page = ctx.new_page()
    if mobile:  # Slow 4G, per Lighthouse mobile defaults
        cdp = ctx.new_cdp_session(page)
        cdp.send("Network.emulateNetworkConditions", {
            "offline": False, "latency": 150,
            "downloadThroughput": 1.6 * 1024 * 1024 / 8,
            "uploadThroughput": 750 * 1024 / 8})
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    try:
        page.goto(url, wait_until="load", timeout=90000)
        page.wait_for_timeout(1000)
        page.mouse.wheel(0, 300)
        v = page.evaluate(VITALS_JS)
    except Exception as e:
        v = {"error": f"{type(e).__name__}: {e}"}
    browser.close()
    return v


with sync_playwright() as pw:
    results = {}
    for url in URLS:
        for label, mob in (("mobile", True), ("desktop", False)):
            key = f"{url} [{label}]"
            print(f"measuring {key} ...", file=sys.stderr)
            results[key] = measure(pw, url, mob)
    json.dump(results, open("cwv-results.json", "w"), indent=1)

for k, v in results.items():
    if v.get("error"):
        print(f"\n{k}\n  ERROR: {v['error']}")
        continue
    print(f"\n{k}")
    print(f"  TTFB  {v.get('ttfb', 0):8.0f} ms")
    print(f"  FCP   {(v.get('fcp') or 0):8.0f} ms")
    print(f"  LCP   {(v.get('lcp') or 0):8.0f} ms   <- {v.get('lcpElement')}")
    print(f"  CLS   {v.get('cls', 0):8.3f}")
    print(f"  TBT   {v.get('tbt', 0):8.0f} ms  ({v.get('longTasks', 0)} long tasks)")
    print(f"  Load  {v.get('load', 0):8.0f} ms")
    print(f"  Requests {v.get('requestCount', 0)}, transfer {v.get('transferBytes', 0)/1024:.0f} KB")
