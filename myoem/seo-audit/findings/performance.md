# Performance Findings — myoem.de

**Lab Core Web Vitals measured** via Playwright/Chromium with Lighthouse-equivalent mobile emulation (Pixel 6 viewport, Slow 4G: 1.6 Mbps / 150 ms RTT, 4× CPU throttling). Desktop runs are unthrottled at 1366×900.

> **Field data (CrUX) is still unavailable** — the CrUX API returned HTTP 403 (`Method doesn't allow unregistered callers`) and PageSpeed Insights returned HTTP 429 (quota exceeded for unauthenticated callers). No Google API key is configured. Lab data approximates but does not replace real-user measurement, and **INP cannot be measured in a lab** — TBT is reported below as its standard proxy.

---

## Core Web Vitals — measured

| Page | Device | LCP | CLS | TBT | TTFB | FCP |
|---|---|---|---|---|---|---|
| Homepage | mobile | **2,436 ms** ⚠️ | **0.104** ❌ | **567 ms** ❌ | 430 ms | 756 ms |
| Homepage | desktop | 648 ms ✅ | 0.091 ⚠️ | 0 ms ✅ | 399 ms | 568 ms |
| `/62-microsoft-office` | mobile | 1,828 ms ✅ | 0.004 ✅ | **595 ms** ❌ | 1,564 ms ⚠️ | 1,668 ms |
| `/62-microsoft-office` | desktop | 1,892 ms ✅ | **0.151** ❌ | 0 ms ✅ | 1,614 ms ⚠️ | 1,668 ms |
| `/windows-10/35-…enterprise.html` | mobile | 1,176 ms ✅ | 0.004 ✅ | **615 ms** ❌ | 867 ms | 1,168 ms |
| `/windows-10/35-…enterprise.html` | desktop | 1,116 ms ✅ | 0.068 ✅ | 0 ms ✅ | 866 ms | 1,048 ms |

Thresholds: LCP good ≤ 2,500 ms · CLS good ≤ 0.1 · TBT good ≤ 200 ms

---

## Verdict by vital

### CLS — FAILING (highest priority)

- **Homepage mobile: 0.104** — over the 0.1 threshold
- **Category desktop: 0.151** — 50% over threshold
- Homepage desktop: 0.091 — borderline, no headroom

This confirms the image-dimension finding: **28.5% of `<img>` tags (1,358 of 4,760 sampled) have no `width`/`height` attributes**, so the browser cannot reserve space and content jumps as images load.

→ Highest-value performance fix. Add intrinsic `width`/`height` (or `aspect-ratio` CSS) to all product and banner images. This is a template change in `themes/v1_electron_1child/`, not a per-product edit.

### TBT / INP risk — FAILING on mobile

- 567–615 ms TBT across all three page types on throttled mobile, with **13–19 long tasks** per page
- Desktop registers 0 ms — the problem is entirely CPU-bound and only appears on real mobile hardware

TBT above ~600 ms is a strong predictor of INP failure. Root cause is script volume: the homepage issues **48 script requests totalling 176 KB** across 34 external scripts and 18 inline blocks.

→ Defer the Smartsupp chat widget until user interaction, audit the tvcms* module scripts for unused bundles, and consolidate inline blocks.

### LCP — passing, but no headroom on the homepage

- **Homepage mobile 2,436 ms sits 64 ms under the 2,500 ms threshold.** Any regression pushes it into "needs improvement".
- LCP element is the mobile hero banner:
  `modules/…rbanner/views/img/mobile_Bundle-Angebote_20260513181524.webp`
- Category and product pages are comfortable (1.1–1.9 s)

→ Preload the mobile hero banner and ensure it is not lazy-loaded. It is already WebP, which helps.

### TTFB — the category-page weak spot

Category pages take **1.56–1.61 s** server time, versus 430 ms for the homepage. TTFB alone consumes most of the category LCP budget.

---

## Server response time across the full 500-page crawl

| Percentile | TTFB |
|---|---|
| p50 | 0.74 s |
| p75 | 0.80 s |
| p95 | 1.15 s |
| max | 20.09 s |

### Slowest pages

| TTFB | URL |
|---|---|
| 20.09 s | `/id-angebote/1478-microsoft-excel-2019-multi-esd.html` |
| 1.65 s | `/62-microsoft-office` |
| 1.65 s | `/82-windows-server` |
| 1.63 s | `/63-office-pakete` |
| 1.62 s | `/12-betriebssysteme` |
| 1.61 s | `/81-server` |
| 1.60 s | `/61-windows-betriebssysteme` |
| 1.54 s | `/99-antivirus` |

The 20 s outlier warrants direct investigation — it suggests a stock, combination or pricing lookup timing out rather than general slowness.

---

## Page weight

### Measured transfer (homepage, mobile emulation)

| Resource type | Requests | Transfer |
|---|---|---|
| Images | 33 | 420 KB |
| Scripts | 48 | 176 KB |
| Link (preload/fonts) | 5 | 145 KB |
| CSS | 2 | 57 KB |
| XHR | 7 | 9 KB |
| **Total** | **97** | **806 KB** |

Desktop pulls even more — 119 requests, 1,346 KB — because full-size images load.

### HTML document size across the crawl

| Percentile | Size |
|---|---|
| p50 | 203 KB |
| p95 | 264 KB |
| max | 642 KB |

**495 of 500 pages exceed 150 KB of HTML.** Heaviest:

| Size | URL |
|---|---|
| 642 KB | `/63-office-pakete` |
| 641 KB | `/62-microsoft-office` |
| 613 KB | `/81-server` |
| 613 KB | `/verkaufshits` |
| 612 KB | `/82-windows-server` |
| 600 KB | `/61-windows-betriebssysteme` |

A 203 KB median HTML document is roughly 3–4× a healthy e-commerce page. Category pages render **240 `<img>` tags in a single document**.

→ Paginate or lazy-render category listings.

---

## Homepage resource profile (static analysis)

| Metric | Value |
|---|---|
| Stylesheets | 6 |
| External scripts | 34 |
| Scripts in `<head>` | **0** ✅ |
| Inline `<script>` blocks | 18 |
| Inline `<style>` blocks | 7 |
| preload / preconnect / dns-prefetch hints | 11 |

**What works.** No render-blocking scripts in `<head>` — everything is body-loaded, and 11 resource hints are already in place. Better than most PrestaShop deployments, and it is why FCP is a healthy 756 ms on throttled mobile.

---

## Third-party origins

| Host | Purpose |
|---|---|
| `cdn.consentmanager.net` | Consent management |
| `delivery.consentmanager.net` | Consent management |
| `bootstrap.smartsuppchat.com` | Live chat |
| `www.smartsuppchat.com` | Live chat |
| `widget-v3.smartsuppcdn.com` | Live chat |
| `analytics.ahrefs.com` | Analytics |

Smartsupp spans **three hosts** — three DNS lookups and TLS handshakes, and a significant share of the 567 ms mobile TBT. Deferring it until user interaction or first scroll removes it from the critical path with no functional loss.

Consent management must load early by design; that cost is unavoidable.

---

## Caching

- Every HTML response: `Cache-Control: no-store, no-cache, must-revalidate`
- `cf-cache-status: DYNAMIC` on every request

Cloudflare edge-caches **no HTML at all** — every page view reaches the PrestaShop origin. This is PrestaShop's default for session-bearing pages, but it means the CDN provides zero HTML acceleration and explains the 1.5 s category TTFB.

→ Cloudflare Cache Rules that edge-cache anonymous category and product HTML, with cache-bypass on cart/checkout/account cookies, is the single largest available TTFB win.

---

## Priority order

1. **Add `width`/`height` to images** — fixes failing CLS on homepage and category pages (template change)
2. **Defer the Smartsupp chat widget** — largest single lever on the 567–615 ms mobile TBT
3. **Edge-cache category/product HTML at Cloudflare** — addresses 1.5 s category TTFB
4. **Preload the mobile hero banner** — protects the 2,436 ms homepage LCP
5. **Paginate category listings** — reduces the 642 KB HTML documents
6. **Investigate the 20 s product page** — isolated but severe

---

## To obtain field data

```bash
# configure a Google API key, then:
claude-seo run pagespeed_check.py https://myoem.de --strategy mobile
claude-seo run crux_history.py https://myoem.de
```

The site claims 80,000+ customers, so an origin-level CrUX record very likely exists. Field CLS and INP are the numbers to validate the lab findings above against.
