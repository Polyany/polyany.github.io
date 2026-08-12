# Full SEO Audit — myoem.de

**Audit date:** 2026-07-31
**Pages crawled:** 500 (from `1_de_0_sitemap.xml`, which declares 535 URLs)
**Business type:** E-commerce — digital software licences (Microsoft Windows / Office / Server, antivirus), German market, single language (`de`)
**Platform:** PrestaShop 9.0.3, theme `v1_electron_1child`, behind Cloudflare

---

## SEO Health Score: 61 / 100

| Category | Weight | Score | Weighted |
|---|---|---|---|
| Technical SEO | 22% | 68 | 14.96 |
| Content Quality | 23% | 58 | 13.34 |
| On-Page SEO | 20% | 72 | 14.40 |
| Schema / Structured Data | 10% | 55 | 5.50 |
| Performance (CWV) | 10% | 55 | 5.50 |
| AI Search Readiness | 10% | 35 | 3.50 |
| Images | 5% | 68 | 3.40 |
| **Total** | **100%** | | **60.6** |

The site's fundamentals are sound — clean redirect chain, no broken pages in the sitemap, unique titles on indexable pages, rich Product schema. The score is held down by four concrete defects, all fixable, plus one deliberate policy choice (AI crawler blocking).

---

## Top 5 Critical / High Issues

1. **BreadcrumbList JSON-LD is invalid on 498 of 500 pages** — an unescaped newline in the "Home" label breaks the JSON. Every breadcrumb rich result on the site is lost. *(High, one-line fix)*
2. **42% of sitemap URLs are `noindex, nofollow`** — 212 of 500 crawled URLs, all products under `/id-angebote/` and `/gh-angebote/`. Submitting noindex URLs wastes crawl budget and sends contradictory signals. *(High)*
3. **AI-generation scaffolding is live on product pages** — literal `# Meta-Titel`, `Zeichenanzahl:` and `Hier ist` text in `<title>` tags and visible body copy. 14 pages have it in the title (9 of them indexable); ~11% of sampled product pages show it in body text. *(High — visible in SERPs)*
4. **No security headers at all** — no HSTS, CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy or Permissions-Policy on any response. *(High)*
5. **Cloudflare hard-blocks AI answer engines with HTTP 403** — including `ChatGPT-User` and `PerplexityBot`, which are *user-initiated* fetchers. The site cannot be cited when a user asks ChatGPT or Perplexity about these products. *(High — but a policy decision, see AI section)*

## Top 5 Quick Wins

1. Fix the breadcrumb newline — one Smarty filter + one translation string (~15 min, restores breadcrumb rich results sitewide).
2. Strip the 14 polluted `<title>` tags and the body-copy scaffolding on the affected product pages (~1 hour).
3. Exclude `noindex` products from the sitemap generator, and drop the junk `https://myoem.de/?controller=cms` entry (~30 min).
4. Add security headers via Cloudflare Transform Rules — no code deploy needed (~20 min).
5. Add `AggregateRating` to Product schema — product pages already display "11 Bewertungen" but never mark it up, so review stars are being left on the table (~1 hour).

---

## Technical SEO — 68/100

### What works
- **Redirects are clean and canonical.** `http://myoem.de/` → `https://myoem.de/` (301), `https://www.myoem.de/` → `https://myoem.de/` (301), `https://myoem.de/index.php` → `https://myoem.de/` (301). Single hop each.
- **Zero broken URLs in the sitemap.** All 500 crawled URLs returned HTTP 200 — no 404s, no redirect chains, no server errors.
- **404 handling is correct** — unknown paths return a real HTTP 404, not a soft 200.
- **Canonicals are present on 100% of pages** and self-reference correctly. Only one mismatch, on the junk URL `?controller=cms`.
- **Faceted navigation is handled properly.** `?order=product.price.asc` and `#/hersteller-microsoft` both canonicalise back to the clean category URL; `?page=2` self-canonicalises, which is current best practice.
- **No cloaking.** Googlebot receives a byte-identical response to a normal browser (155,046 bytes, identical title).
- **Consistent `lang="de"`** across all 500 pages, matching the single-language setup.

### Findings

**Sitemap contains 212 `noindex` URLs (High).**
All 212 are products under `/id-angebote/` (177), `/gh-angebote/` (32), `/angebote-preisvergleiche/` (2) and `/windows-11/` (1), each serving `<meta name="robots" content="noindex, nofollow">`. Google is being asked to crawl URLs it is then told not to index. The `nofollow` half is worse — it blocks internal link equity from flowing through those pages.
→ Exclude noindex products from the PrestaShop sitemap generator. Then decide whether these `/id-angebote/` duplicates should exist at all — they appear to be a parallel "offers" category duplicating products that already live under proper category paths.

**No security headers (High).**
`curl -I https://myoem.de/` returns none of: `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`. For a shop handling payment flows this is both a security gap and a Lighthouse "Best Practices" penalty.
→ Add via Cloudflare Transform Rules → Modify Response Header. Start with `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: SAMEORIGIN`, then `Strict-Transport-Security: max-age=31536000; includeSubDomains` once HTTPS is confirmed everywhere.

**Sitemap is stale and partially malformed (Medium).**
`lastmod` on the only sub-sitemap is `2026-06-01` — two months old. It also contains `https://myoem.de/?controller=cms`, a parameterised junk URL that canonicalises to the homepage.
→ Schedule regeneration (PrestaShop cron), and filter query-string URLs out of the generator.

**robots.txt has two conflicting `User-agent: *` groups (Medium).**
A Cloudflare-managed block (`Content-Signal`, `Allow: /`) is followed by the PrestaShop-generated block with the real `Disallow` rules. Google merges same-agent groups per RFC 9309 so this currently works, but not every crawler does, and the file is fragile to regeneration.
→ Merge into a single `User-agent: *` group.

**robots.txt contains ~60 dead rules (Low).**
Every `Disallow: /*de/...` and `Disallow: /*en/...` rule targets a path prefix that does not exist — `https://myoem.de/de/` and `https://myoem.de/en/` both return 404. The shop serves German at the root. These are leftovers from a multi-store or multi-language configuration.
→ Remove; they add noise and risk masking real rules.

**HTML is never cacheable at the edge (Medium).**
Every page returns `Cache-Control: no-store, no-cache, must-revalidate` and `cf-cache-status: DYNAMIC`. Cloudflare is passing every HTML request through to origin. This is PrestaShop's default for session-bearing pages, but it means the CDN provides no HTML acceleration at all.
→ Consider Cloudflare Cache Rules with cache-bypass on cart/checkout/account cookies, so anonymous category and product HTML can be edge-cached.

**No `llms.txt` (Low, optional).**
Not used by Google Search. Only relevant if the AI-crawler policy below is reversed.

---

## Content Quality — 58/100

### What works
- **Content depth is genuinely good.** Median 738 words per page; only 4 of 500 pages fall under 300 words and only 1 under 200. This is well above typical e-commerce.
- **Every page has a meta description** — 0 missing across 500 pages.
- **German copy is substantive and product-specific**, not spun boilerplate.

### Findings

**AI-generation scaffolding is live on the site (High).**
Raw prompt/response artefacts were shipped into production fields:

| Page | `<title>` content |
|---|---|
| `/antivirus-tools/1189-bitdefender-antivirus-plus.html` | `# Meta-Titel (58 Zeichen):\n\nBitdefender Antivirus Plus 2025 \| Bester S…` |
| `/office-programme/1218-powerpoint-2019.html` | `# Meta-Titel\n\nMicrosoft PowerPoint 2019 Retail\n\nZeich…` |
| `/id-angebote/1280-windows-server-2019-datacenter.html` | `# Meta-Titel\n\nWindows Server 2019 Datacenter\n\nZeichenanzahl: 3…` |
| `/office-programme/1216-word-2019.html` | `# Meta-Titel für Microsoft Word 2019\n\nMicrosoft Word 2019 - Pr…` |

Measured scope:
- 14 pages carry `# Meta-Titel` inside `<title>` — **9 of them are indexable** and can appear in Google results exactly as shown
- 38 pages have literal newlines inside `<title>`
- 29 pages have markdown heading syntax in `<title>`
- Of 120 product pages scanned for *visible body* text, 13 (10.8%) contain `Meta-Titel`, and 2 also contain `Hier ist` (the opening of a German AI response)

This is the single most damaging content issue: it is user-visible, appears in SERPs, and directly undercuts the trust signals a licence reseller depends on.
→ Audit all product meta fields and descriptions in the back office for `#`, `Meta-Titel`, `Zeichenanzahl`, `Hier ist`, `**`. See `findings/content.md` for the full page list.

**Duplicate meta descriptions on 119 pages (Medium).**
36 description strings are reused across 119 pages — e.g. one Windows 10 Pro description on 12 pages, one Windows 10 Home description on 7. **The concentration is in the noindex `/id-angebote/` set**: among the 288 indexable pages, only 2 pages share a description. Fixing the sitemap/noindex duplication largely resolves this.

**Thin content on 27 pages (Low).**
27 pages fall below 500 words. Given the median is 738, these are outliers rather than a pattern.

**Weak E-E-A-T signals (Medium).**
No `sameAs` links, no `ContactPoint`, no postal address, and no author or company credentials in structured data. For a software licence reseller — a category where buyers actively worry about legitimacy — trust markup is disproportionately valuable.
→ Extend the Organization schema (see Schema section) and surface Impressum/company details as marked-up data.

---

## On-Page SEO — 72/100

### What works
- **100% title coverage** and **100% meta description coverage** across 500 pages.
- **499 of 500 pages have exactly one `<h1>`** — no multi-H1 pages anywhere. Only one page is missing an H1.
- **Titles on indexable pages are near-unique** — only 4 pages across 2 strings are duplicated.
- **Internal linking is healthy** — median 34 internal links per page, and **zero orphan pages** in the crawled set.
- **Title length is mostly well-tuned** — 240 of 288 indexable pages sit in the ideal 30–60 character band.

### Findings

**87 indexable pages have meta descriptions over 160 characters (Medium).**
These will be truncated in the SERP. Given the descriptions are otherwise well-written, trimming to ~155 characters is a mechanical improvement to CTR.

**38 titles contain literal newline characters (High — same root cause as the content finding).**
Beyond the 14 `# Meta-Titel` cases, newlines in titles cause unpredictable rendering and indicate the same paste-from-markdown workflow.

**14 indexable titles under 30 characters (Low).**
E.g. `Office 2019 Home and Student`, `Windows Server 2022 Essentials`. These leave SERP real estate unused — adding a qualifier and brand (`… | Sofort-Download | myOEM`) would help.

**4 titles exceed 70 characters (Low)** and will be truncated.

---

## Schema & Structured Data — 55/100

### What works
This is the strongest technical area of the site — and the reason the broken breadcrumb is so costly.

- **Product schema on all 438 product pages**, and it is unusually complete: `sku`, `mpn`, `brand`, `category`, `image`, plus a full `offers` node with `price`, `priceCurrency`, `priceValidUntil`, `availability`, `shippingDetails` (zero-cost, zero-day handling and transit — correct for digital delivery) and `hasMerchantReturnPolicy` covering 27 EU countries with a 14-day window. This satisfies Google's merchant listing requirements.
- **Organization, WebPage and WebSite** schema on all 500 pages, including a `SearchAction` sitelinks searchbox target.
- **ItemList** on 57 category pages.
- **Zero pages without JSON-LD.**

### Findings

**BreadcrumbList JSON-LD is invalid on 498 of 500 pages (High).**

Root cause — the "Home" breadcrumb label carries a trailing newline, which is emitted raw inside a JSON string literal:

```json
{
  "@type": "ListItem",
  "position": 1,
  "name": "Home
",
  "item": "https://myoem.de/"
}
```

A literal newline inside a JSON string is invalid JSON. Every parser — including Google's — rejects the whole block. Confirmed on 498/500 pages with the identical error (`Invalid control character at: line 8 column 28`). Only the first breadcrumb entry is affected; the remaining labels are clean.

Emitted from `themes/v1_electron_1child/templates/_partials/microdata/head-jsonld.tpl:81`:

```smarty
"name": "{$path.title}",
```

Two-part fix:

1. **Root cause** — in Back Office → International → Translations → `Shop.Theme.Global`, edit the `Home` string and remove the trailing newline.
2. **Defensive** — escape the value so this class of bug cannot recur:

```smarty
"name": "{$path.title|strip|escape:'javascript':'UTF-8'}",
"item": "{$path.url|escape:'javascript':'UTF-8'}"
```

Note the same unescaped pattern exists upstream in `themes/classic/…/head-jsonld.tpl:85` and `themes/v1_electron_1/…/head-jsonld.tpl:81` — it is a PrestaShop template weakness, but only myOEM's data triggers it.

**No `AggregateRating` anywhere (High-value gap).**
Product pages visibly display review counts (`- 11 Bewertungen` on `/id-angebote/1240-windows-10-home.html`), but no product carries `aggregateRating` or `review` in its schema. Review stars are one of the highest-CTR rich results in e-commerce and the underlying data already exists.
→ Add `aggregateRating` (with `ratingValue`, `reviewCount`) to the Product node, sourced from the existing review module.

**Organization schema is minimal (Medium).**
Currently only `name`, `url` and `logo`. Missing `sameAs` (social/trust profiles), `contactPoint`, `address`, and `vatID`. For a German shop, `address` and `vatID` are strong legitimacy signals.

**HTML entities inside JSON-LD string values (Low).**
The WebPage `name` is `"Software Günstig Online Kaufen | Lizenzschlüssel &amp; Mehr"` — `&amp;` should be a literal `&` in JSON-LD. Cosmetic, but it surfaces in rich results.

---

## Performance — 55/100

**Lab Core Web Vitals were measured** via Playwright/Chromium with Lighthouse-equivalent mobile emulation (Pixel 6, Slow 4G at 1.6 Mbps / 150 ms RTT, 4× CPU throttling).

> **Field data (CrUX) remains unavailable** — the CrUX API returned HTTP 403 for unregistered callers and PageSpeed Insights returned HTTP 429. No Google API key is configured. **INP cannot be measured in a lab**; TBT is reported as its standard proxy.

### Core Web Vitals

| Page | Device | LCP | CLS | TBT |
|---|---|---|---|---|
| Homepage | mobile | **2,436 ms** ⚠️ | **0.104** ❌ | **567 ms** ❌ |
| Homepage | desktop | 648 ms ✅ | 0.091 ⚠️ | 0 ms ✅ |
| `/62-microsoft-office` | mobile | 1,828 ms ✅ | 0.004 ✅ | **595 ms** ❌ |
| `/62-microsoft-office` | desktop | 1,892 ms ✅ | **0.151** ❌ | 0 ms ✅ |
| Product page | mobile | 1,176 ms ✅ | 0.004 ✅ | **615 ms** ❌ |
| Product page | desktop | 1,116 ms ✅ | 0.068 ✅ | 0 ms ✅ |

*Thresholds: LCP ≤ 2,500 ms · CLS ≤ 0.1 · TBT ≤ 200 ms*

**CLS is failing** on the homepage (mobile) and category pages (desktop) — a direct consequence of the 28.5% of images lacking `width`/`height`. **TBT is failing across all mobile page types** (567–615 ms, 13–19 long tasks), which is a strong INP-failure predictor; desktop registers 0 ms, so the problem is purely CPU-bound and only surfaces on real mobile hardware. **LCP passes everywhere**, but the homepage sits just 64 ms under threshold with no headroom.

### Also measured

| Metric | Value |
|---|---|
| TTFB p50 | 0.74 s |
| TTFB p75 | 0.80 s |
| TTFB p95 | 1.15 s |
| TTFB max | 20.09 s (`/id-angebote/1478-microsoft-excel-2019-multi-esd.html`) |
| HTML size p50 | 203 KB |
| HTML size p95 | 264 KB |
| HTML size max | 642 KB (`/63-office-pakete`) |
| Pages > 150 KB HTML | 495 / 500 |

### Findings

**HTML payloads are very heavy (High).**
A 203 KB median HTML document is roughly 3–4× a healthy e-commerce page, and category pages reach 642 KB *before* images, CSS or JS. Category pages render 240 `<img>` tags in a single document. This directly delays LCP on mobile.
→ Paginate or lazy-render category listings; reduce the number of products rendered server-side per page.

**TTFB is mediocre and one page is pathological (High).**
A 0.74 s median TTFB leaves little headroom under Google's 2.5 s LCP threshold. Category pages are consistently the slowest (1.5–1.65 s). One product page took **20.09 s** — worth investigating directly as it suggests an unindexed query or a stock/pricing lookup timing out.
→ Profile `/62-microsoft-office` and `/id-angebote/1478-…`; PrestaShop category queries with many combinations are the usual culprit.

**34 external scripts and 6 stylesheets on the homepage (Medium).**
Plus 18 inline `<script>` blocks and 7 inline `<style>` blocks. Notably, **no scripts are in `<head>`** — all are body-loaded, which is good and avoids render-blocking. 11 preload/preconnect hints are present.

**Third-party load (Medium).**
Six third-party hosts: `cdn.consentmanager.net`, `delivery.consentmanager.net`, `bootstrap.smartsuppchat.com`, `www.smartsuppchat.com`, `widget-v3.smartsuppcdn.com`, `analytics.ahrefs.com`. The Smartsupp chat widget spans three hosts — deferring it until user interaction would remove it from the critical path entirely.

**28.5% of images lack `width`/`height` (Medium — CLS risk).**
Measured across a 100-page random sample: 1,358 of 4,760 `<img>` tags have no intrinsic dimensions, forcing layout shift as images load.

**No edge caching of HTML** — see Technical section.

---

## Images — 68/100

Measured across a 100-page random sample (4,760 `<img>` tags).

### What works
- **Product images are properly described.** Product thumbnails consistently carry meaningful German alt text (`alt = "Office 2021 Professional Plus Retail Download"`).
- **Lazy loading is in use** — `loading="lazy"` and a `custom-lazy` class with `data-src`.
- **WebP is in use** for slider assets.

### Findings

**20.8% of images have no `alt` attribute (Medium).**
990 of 4,760 sampled tags. The gap is concentrated in **theme chrome, not product imagery** — cart icons, PayPal/payment badges and other decorative assets from `themes/v1_electron_1/assets/img/`. Because these repeat on every page, the percentage looks worse than the editorial reality.
→ Add `alt=""` to genuinely decorative images (correct for accessibility) and real alt text to meaningful ones (payment method logos should name the method).

**12.6% of images use empty `alt=""` (Info).**
Appropriate for decorative images — no action needed where intentional.

**Attribute formatting is non-standard (Low).**
The theme emits `alt = "…"` with spaces around `=`. This is valid HTML5 and parsers handle it correctly — no SEO impact — but it breaks naive tooling and is worth normalising.

**Missing `width`/`height` on 28.5% of images** — covered under Performance (CLS).

---

## AI Search Readiness — 35/100

This is the lowest-scoring category, but it largely reflects a **deliberate configuration choice** rather than a defect. It is presented as a trade-off, not a bug.

### Measured crawler access

| Crawler | Live response | robots.txt |
|---|---|---|
| Googlebot | 200 | allowed |
| bingbot | 200 | allowed |
| Applebot | 200 | allowed |
| OAI-SearchBot | 200 | allowed (no explicit group) |
| GPTBot | **403** | explicit `Disallow: /` |
| ClaudeBot | **403** | explicit `Disallow: /` |
| Claude-User | **403** | no explicit group — blocked at edge |
| ChatGPT-User | **403** | no explicit group — blocked at edge |
| PerplexityBot | **403** | no explicit group — blocked at edge |
| Google-Extended | 200 | explicit `Disallow: /` |

### What works
- **Traditional search is completely unaffected.** Googlebot and bingbot get full, identical access — so Google AI Overviews, which are built from the standard Google index, still work.
- `OAI-SearchBot` (OpenAI's *search* crawler, as opposed to its training crawler) is allowed through.
- Content signals are declared explicitly: `Content-Signal: search=yes, ai-train=no, use=reference`.
- Content depth (738-word median) and complete Product schema make the pages inherently citable *if* they were fetchable.

### Findings

**Cloudflare returns 403 to user-initiated AI fetchers (High — decision required).**
The critical distinction: `GPTBot`, `ClaudeBot` and `Google-Extended` are **training** crawlers, and blocking them is a defensible IP-protection stance with no search cost. But `ChatGPT-User`, `Claude-User` and `PerplexityBot` are **user-initiated retrieval** agents — they fire when a real person asks about your products *right now*. Blocking them means:

- A user asking ChatGPT "wo kann ich günstig Windows 11 Pro kaufen?" cannot have myoem.de fetched or cited
- Perplexity cannot surface myoem.de in shopping comparisons
- Competitors who allow these agents capture that referral traffic

Note these three are blocked at the **Cloudflare edge (403)**, not by robots.txt — there is no robots.txt group for them. This is Cloudflare's managed AI-bot blocking, toggled in the dashboard.

→ **Recommendation:** keep training crawlers blocked, but allow the user-initiated fetchers. In Cloudflare → Security → Bots, move `ChatGPT-User`, `Claude-User` and `PerplexityBot` off the block list while leaving `GPTBot`, `ClaudeBot`, `CCBot` and `Google-Extended` blocked. This preserves the anti-training position at zero cost to AI-referral visibility. If blocking everything is a considered business decision, that is entirely valid — but it should be an explicit choice, and this category's score should then be read as "intentional" rather than "broken".

**Two `User-agent: *` groups weaken the robots.txt contract (Medium)** — see Technical section.

**No `llms.txt` (Low).** Only worth adding if the fetcher policy above is relaxed. It is ignored by Google Search.

---

## Visual & Above-the-Fold

Screenshots captured at four viewports (desktop 1920, laptop 1366, tablet 768, mobile 412) — see `screenshots/` and `findings/visual.md`.

### What works
- **No horizontal overflow at any viewport** — the responsive grid is sound
- Viewport meta correctly configured
- Product cards render cleanly at mobile width with legible pricing and clear CTAs
- Hero imagery is well-produced and already WebP

### Findings

**Nothing actionable is above the fold on mobile (High).**
At 412 px the entire first screen is chrome: a trust bar that wraps to two lines, the header row, and the search bar. The `<h1>` is far below the fold, and no price, product or category entry point is visible on first paint. For a price-led proposition ("günstig kaufen, sofort herunterladen") this works directly against the site's own positioning.
→ Collapse the trust bar to one line on mobile, reduce header padding, and raise the hero so its price and CTA are fully visible.

**Base font size is 14 px (Medium).**
Below the 16 px mobile readability baseline, and it triggers Lighthouse's legible-font-size flag. With a 738-word median page, this raises reading effort on exactly the pages meant to sell.

---

## Data & Coverage Notes

| Source | Status |
|---|---|
| Crawl (500 pages) | ✅ Complete |
| robots.txt / sitemap analysis | ✅ Complete |
| On-page, schema, content, internal-link analysis | ✅ Complete |
| Live AI-crawler access tests | ✅ Complete |
| Security headers, redirects, cloaking | ✅ Complete |
| Lab Core Web Vitals (LCP / CLS / TBT) | ✅ Measured — 3 page types × 2 devices |
| Screenshots / mobile rendering | ✅ Captured — 4 viewports |
| **INP** | ⚠️ Not directly measurable in lab — TBT used as proxy |
| **CrUX field data** | ❌ Not fetched — CrUX API returned 403, no API key |
| **PageSpeed Insights / Lighthouse scores** | ❌ Not fetched — PSI returned 429, no API key |
| **Backlink profile** | ❌ Not fetched — no Moz/Bing credentials |
| **GSC / GA4 data** | ❌ Not fetched — no credentials |

The `claude-seo` runtime initially failed to install; it was rebuilt with `PIP_ONLY_BINARY=:all: claude-seo setup`, which enabled the CWV and screenshot capture above. To close the remaining gaps, configure a Google API key for PSI/CrUX and, if available, Search Console and GA4 access.
