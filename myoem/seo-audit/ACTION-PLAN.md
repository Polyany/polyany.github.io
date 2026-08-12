# Action Plan — myoem.de

Prioritised by impact-per-effort. Health score today: **61/100**.

---

## Phase 1 — Critical Fixes (Week 1)

### 1.1 Fix broken BreadcrumbList JSON-LD — sitewide
**Severity:** High · **Effort:** 15 min · **Impact:** restores breadcrumb rich results on 498 pages

The "Home" breadcrumb label has a trailing newline that is emitted raw inside a JSON string, invalidating the entire block.

**Step 1 — remove the root cause.**
Back Office → International → Translations → Modify translations → `Shop.Theme.Global` → find `Home`, delete the trailing newline, save.

**Step 2 — make it defensive.**
`themes/v1_electron_1child/templates/_partials/microdata/head-jsonld.tpl:81-82`

```smarty
- "name": "{$path.title}",
- "item": "{$path.url}"
+ "name": "{$path.title|strip|escape:'javascript':'UTF-8'}",
+ "item": "{$path.url|escape:'javascript':'UTF-8'}"
```

**Step 3 — verify.**
```bash
make cc
curl -s https://myoem.de/windows-10/35-windows-10-enterprise.html \
  | python3 -c "import sys,re,json; [json.loads(b.strip()) for b in re.findall(r'application/ld\+json[^>]*>(.*?)</script>', sys.stdin.read(), re.S)]; print('all JSON-LD valid')"
```
Then re-test in Google Rich Results Test.

---

### 1.2 Remove AI-generation scaffolding from live content
**Severity:** High · **Effort:** 1–2 h · **Impact:** removes broken titles from SERPs, restores trust signals

14 pages have `# Meta-Titel` in `<title>`; 38 have literal newlines; 13 of 120 sampled product pages have it in visible body text.

Fix these product meta titles in Back Office → Catalog → Products → [product] → SEO:

| ID | Path |
|---|---|
| 1187 | `/antivirus-tools/1187-bitdefender-internet-security.html` |
| 1189 | `/antivirus-tools/1189-bitdefender-antivirus-plus.html` |
| 1190 | `/antivirus-tools/1190-norton-360-premium.html` |
| 1191 | `/startseite/1191-norton-360-deluxe.html` |
| 1216 | `/office-programme/1216-word-2019.html` |
| 1217 | `/office-programme/1217-excel-2019.html` |
| 1218 | `/office-programme/1218-powerpoint-2019.html` |
| 1267 | `/server-2022/1267-windows-server-2022-essentials.html` |
| 1296 | `/microsoft-office/1296-publisher-2019.html` |
| 1240, 1249, 1280, 1235, 1236, 1237, 1242, 1243 | under `/id-angebote/` (currently noindex) |

Full list: `findings/content.md`. Then run a DB sweep for the same markers across all products:

```sql
SELECT id_product, meta_title
FROM ps_product_lang
WHERE meta_title REGEXP '#|Meta-Titel|Zeichenanzahl|Hier ist'
   OR meta_title LIKE '%\n%';
```
Repeat for `meta_description` and `description`. Back up before any bulk update.

---

### 1.3 Add security headers
**Severity:** High · **Effort:** 20 min · **Impact:** closes security gap, lifts Lighthouse Best Practices

No code deploy needed — Cloudflare → Rules → Transform Rules → Modify Response Header:

```
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
X-Frame-Options: SAMEORIGIN
Permissions-Policy: geolocation=(), microphone=(), camera=()
Strict-Transport-Security: max-age=31536000; includeSubDomains
```

Add HSTS last, and only after confirming every subdomain serves valid HTTPS — it is hard to reverse.

---

### 1.4 Decide the AI crawler policy
**Severity:** High · **Effort:** 15 min once decided · **Impact:** unlocks AI-referral visibility

Cloudflare currently returns **403** to `ChatGPT-User`, `Claude-User` and `PerplexityBot` — these are user-initiated fetchers, not training crawlers. They fire when a real customer asks an assistant about your products.

**Recommended:** Cloudflare → Security → Bots → allow `ChatGPT-User`, `Claude-User`, `PerplexityBot`; keep `GPTBot`, `ClaudeBot`, `CCBot`, `Google-Extended` blocked. This keeps the anti-training stance while restoring citability.

Verify:
```bash
for b in ChatGPT-User PerplexityBot Claude-User GPTBot ClaudeBot; do
  printf "%-16s " "$b"; curl -s -o /dev/null -A "$b" -w "%{http_code}\n" https://myoem.de/
done
# expect: first three 200, last two 403
```

If blocking everything is the intended business decision, document it and treat the AI Readiness score as intentional.

---

### 1.5 Add `width`/`height` to images — fixes failing CLS
**Severity:** High · **Effort:** 2 h · **Impact:** fixes the only failing Core Web Vital

Measured CLS: **0.104 homepage mobile** and **0.151 category desktop** — both over the 0.1 threshold. Cause: **28.5% of images (1,358 of 4,760 sampled) have no `width`/`height`**, so the browser reserves no space and content jumps as images load.

This is a template change in `themes/v1_electron_1child/`, not a per-product edit. Either emit intrinsic dimensions on the `<img>` tag, or set `aspect-ratio` in CSS on the product-image and banner containers.

Verify after deploying:
```bash
PLAYWRIGHT_BROWSERS_PATH="$HOME/Library/Application Support/claude-seo/ms-playwright" \
  "$HOME/Library/Application Support/claude-seo/.venv/bin/python" cwv.py
# target: CLS < 0.1 on homepage mobile and category desktop
```

---

## Phase 2 — High-Impact Improvements (Weeks 2–3)

### 2.1 Clean up the sitemap
**Severity:** High · **Effort:** 1 h

- Exclude `noindex` products from the generator — currently **212 of 500 URLs (42%)** are `noindex, nofollow`
- Remove `https://myoem.de/?controller=cms`
- Schedule regeneration via cron (`lastmod` is currently 2026-06-01, two months stale)
- Resubmit in Search Console

### 2.2 Resolve the `/id-angebote/` duplicate product tree
**Severity:** High · **Effort:** 4–8 h

177 products under `/id-angebote/` plus 32 under `/gh-angebote/` are noindexed duplicates of products that already exist under proper category paths. They also account for nearly all 119 duplicate meta descriptions.

Decide per product: either 301-redirect the `/id-angebote/` URL to the canonical category URL, or delete it. Keeping them as `noindex, nofollow` wastes crawl budget and blocks internal link equity.

### 2.3 Add AggregateRating to Product schema
**Severity:** High-value · **Effort:** 1–2 h

Product pages already display review counts ("11 Bewertungen") but no product carries `aggregateRating`. Review stars are among the highest-CTR rich results in e-commerce and the data already exists.

```json
"aggregateRating": {
  "@type": "AggregateRating",
  "ratingValue": "4.7",
  "reviewCount": "11",
  "bestRating": "5"
}
```
Only emit where real reviews exist — never hardcode.

### 2.4 Cut mobile TBT — defer the chat widget
**Severity:** High · **Effort:** 2 h

Measured TBT is **567–615 ms across all mobile page types** (13–19 long tasks), a strong INP-failure predictor. Desktop registers 0 ms, so this is purely CPU-bound and only appears on real mobile hardware.

The homepage issues **48 script requests / 176 KB** across 34 external scripts and 18 inline blocks. Smartsupp alone spans three hosts (`bootstrap.smartsuppchat.com`, `www.smartsuppchat.com`, `widget-v3.smartsuppcdn.com`).

Load Smartsupp on first user interaction or scroll rather than at page load. Then audit the `tvcms*` module scripts for unused bundles.

### 2.5 Reduce category page weight and TTFB
**Severity:** High · **Effort:** 4–8 h

Category pages ship 600–642 KB of HTML with 240 `<img>` tags each, and TTFB is 1.56–1.61 s — consuming most of the LCP budget before rendering starts. Paginate or lazy-render listings, and reduce server-rendered products per page.

Pair this with Cloudflare Cache Rules to edge-cache anonymous category and product HTML (bypass on cart/checkout/account cookies). Currently every page returns `Cache-Control: no-store` with `cf-cache-status: DYNAMIC`, so the CDN accelerates nothing — this is the single largest available TTFB win.

Also profile `/id-angebote/1478-microsoft-excel-2019-multi-esd.html`, which took **20.09 s** — likely a stock or combination lookup timing out.

### 2.6 Preload the mobile hero banner
**Severity:** Medium · **Effort:** 30 min

Homepage mobile LCP is **2,436 ms against a 2,500 ms threshold** — only 64 ms of headroom. The LCP element is `modules/…rbanner/views/img/mobile_Bundle-Angebote_20260513181524.webp`. Preload it and ensure it is never lazy-loaded.

### 2.7 Trim 87 over-long meta descriptions
**Severity:** Medium · **Effort:** 2–3 h

87 indexable pages exceed 160 characters and are truncated in the SERP. Trim to ~155.

---

## Phase 3 — Content & Authority (Month 2)

### 3.1 Strengthen Organization schema and E-E-A-T
**Severity:** Medium · **Effort:** 2 h

Extend beyond `name`/`url`/`logo`:
```json
"sameAs": ["https://…"],
"contactPoint": {"@type":"ContactPoint","telephone":"+49…","contactType":"customer service","areaServed":"DE","availableLanguage":"German"},
"address": {"@type":"PostalAddress","addressCountry":"DE", "…": "…"},
"vatID": "DE…"
```
For a software licence reseller, verifiable company identity is a disproportionately strong trust signal.

### 3.2 Expand 27 thin pages
**Severity:** Low · **Effort:** 4–6 h

27 pages sit under 500 words against a 738-word median. Bring them to parity with system requirements, activation/delivery details and licence-type explanations.

### 3.3 Fix 14 under-length titles
**Severity:** Low · **Effort:** 1 h

E.g. `Office 2019 Home and Student` → `Office 2019 Home and Student kaufen | Sofort-Download | myOEM`.

### 3.4 Fix mobile above-the-fold
**Severity:** High (conversion) · **Effort:** 3–4 h

At 412 px the entire first screen is chrome: a trust bar wrapping to two lines, the header row, and the search bar. The `<h1>` is far below the fold and **no price, product or category entry point is visible on first paint**. For a price-led proposition this works against the site's own positioning.

- Collapse the trust bar to a single line on mobile
- Reduce header vertical padding
- Raise the hero so its price and CTA are fully visible
- Move the H1 above or into the hero region

### 3.5 Raise base font size
**Severity:** Medium · **Effort:** 1 h

Base font is **14 px**, below the 16 px mobile readability baseline, and it triggers Lighthouse's legible-font-size flag. With a 738-word median page this raises reading effort on exactly the pages meant to sell.

### 3.6 Image alt pass
**Severity:** Medium · **Effort:** 3–4 h

20.8% of images have no `alt` — mostly theme chrome (cart icons, payment badges), not product imagery. Add `alt=""` for genuinely decorative images and real text for meaningful ones (payment logos should name the method). Normalise the theme's `alt = "…"` spacing to `alt="…"`.

*(The `width`/`height` fix moved to Phase 1.5 — it fixes a failing Core Web Vital.)*

### 3.7 Tidy robots.txt
**Severity:** Low · **Effort:** 30 min

- Merge the two `User-agent: *` groups into one
- Delete ~60 dead `Disallow: /*de/…` and `/*en/…` rules — both prefixes return 404

---

## Phase 4 — Monitoring & Iteration (Ongoing)

### 4.1 Close the measurement gaps
This audit could not measure Core Web Vitals, Lighthouse, backlinks or Search Console data.

```bash
claude-seo setup     # dependency install failed this session — rerun
```
Then configure a Google API key (PSI + CrUX) and, if available, Search Console and GA4 access. Re-run the audit for real field CWV data.

### 4.2 Capture an SEO drift baseline
```bash
claude-seo run drift_baseline.py https://myoem.de
```
Run after Phase 1 lands, then before each deploy to catch regressions like the breadcrumb bug automatically.

### 4.3 Add a pre-publish content guard
The scaffolding leak indicates AI-drafted copy is pasted into the back office without review. Add a validation step — a DB trigger, a BO override, or a checklist — rejecting `#`, `Meta-Titel`, `Zeichenanzahl`, `Hier ist`, `**` and newlines in `meta_title` and `meta_description`.

### 4.4 Track after Phase 1
- Breadcrumb rich results in Search Console → Enhancements
- Impressions/CTR on the 9 pages with previously broken titles
- Sitemap indexed/submitted ratio after the noindex cleanup
- Referral traffic from ChatGPT/Perplexity if crawler access is opened

---

## Expected Score Movement

| Phase | Actions | Projected |
|---|---|---|
| Today | — | **61** |
| After Phase 1 | Breadcrumbs, scaffolding, headers, AI policy, CLS | **~73** |
| After Phase 2 | Sitemap, duplicates, ratings, page weight | **~81** |
| After Phase 3 | E-E-A-T, content, images | **~87** |

Projections assume the AI crawler policy is relaxed for user-initiated fetchers. If AI blocking is retained by choice, subtract roughly 6 points from each figure — with no loss of Google or Bing visibility.
