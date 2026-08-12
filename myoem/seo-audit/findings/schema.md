# Schema / Structured Data Findings — myoem.de

## Coverage across 500 pages

| Type | Pages |
|---|---|
| Organization | 500 |
| WebPage | 461 |
| Product | 438 |
| ItemList | 57 |
| WebSite (+ SearchAction) | 2 |
| BreadcrumbList | 498 — **all invalid** |
| AggregateRating | 0 |

- Pages with zero JSON-LD: **0**
- Pages with at least one JSON-LD parse error: **498 / 500**

---

## CRITICAL — BreadcrumbList JSON-LD invalid on 498 pages

Every page except two emits a BreadcrumbList block that fails JSON parsing with the identical error:

```
Invalid control character at: line 8 column 28 (char 217)
```

### Actual emitted markup

```json
{
      "@context": "https://schema.org",
      "@type": "BreadcrumbList",
      "itemListElement": [
                      {
              "@type": "ListItem",
              "position": 1,
              "name": "Home
",
              "item": "https://myoem.de/"
              },                        {
```

The `Home` label contains a trailing newline, emitted raw inside a JSON string literal. Literal control characters are illegal inside JSON strings, so the entire block is discarded by every parser — including Google's. **No breadcrumb rich result can render anywhere on the site.**

Only breadcrumb position 1 is affected. Positions 2+ are clean:

```
'Home\n'            <-- broken
'Betriebssysteme'
'Windows Betriebssysteme'
'Windows 10'
'Microsoft Windows 10 Enterprise'
```

### Source

`themes/v1_electron_1child/templates/_partials/microdata/head-jsonld.tpl:81`

```smarty
"name": "{$path.title}",
"item": "{$path.url}"
```

The value is interpolated with no escaping. The same unescaped pattern exists upstream in `themes/classic/templates/_partials/microdata/head-jsonld.tpl:85` and `themes/v1_electron_1/templates/_partials/microdata/head-jsonld.tpl:81` — a PrestaShop template weakness that only myOEM's translation data currently triggers.

### Fix

**1. Root cause** — Back Office → International → Translations → `Shop.Theme.Global` → `Home`: remove the trailing newline.

**2. Defensive** — escape the interpolated values:

```smarty
"name": "{$path.title|strip|escape:'javascript':'UTF-8'}",
"item": "{$path.url|escape:'javascript':'UTF-8'}"
```

`escape:'javascript'` converts newlines to `\n` and escapes quotes/backslashes, producing valid JSON regardless of the input data.

**3. Verify**

```bash
make cc
curl -s https://myoem.de/windows-10/35-windows-10-enterprise.html \
  | python3 -c "import sys,re,json; [json.loads(b.strip()) for b in re.findall(r'application/ld\+json[^>]*>(.*?)</script>', sys.stdin.read(), re.S)]; print('all JSON-LD valid')"
```

---

## What works — Product schema is excellent

All 438 product pages carry a complete, valid Product node. Sample from `/windows-10/35-windows-10-enterprise.html`:

```json
{
  "@context": "https://schema.org/",
  "@type": "Product",
  "name": "Microsoft Windows 10 Enterprise",
  "description": "Upgrade auf Windows 10 Enterprise für erweiterte Sicherheit …",
  "category": "Windows 10",
  "image": "https://myoem.de/53-home_default/windows-10-enterprise.jpg",
  "sku": "40004",
  "mpn": "40004",
  "brand": { "@type": "Brand", "name": "Microsoft" },
  "offers": {
    "@type": "Offer",
    "priceCurrency": "EUR",
    "price": "19.95",
    "priceValidUntil": "2026-08-15",
    "availability": "https://schema.org/InStock",
    "shippingDetails": { "…": "zero-cost, 0-day handling and transit — correct for digital delivery" },
    "hasMerchantReturnPolicy": { "…": "27 EU countries, 14-day window, ReturnByMail" }
  }
}
```

This satisfies Google's merchant listing requirements including the shipping and return-policy fields many shops omit.

---

## HIGH-VALUE GAP — no AggregateRating anywhere

Product pages visibly render review counts. From `/id-angebote/1240-windows-10-home.html`:

```
Microsoft Windows 10 Home 32/64-Bit Vollversion - 11 Bewertungen
```

Yet **zero** products carry `aggregateRating` or `review` in structured data. Review stars are among the highest-CTR rich results in e-commerce and the underlying data already exists in the shop.

```json
"aggregateRating": {
  "@type": "AggregateRating",
  "ratingValue": "4.7",
  "reviewCount": "11",
  "bestRating": "5"
}
```

Emit only where genuine reviews exist — never hardcode, and never mark up ratings not visible on the page.

---

## Organization schema is minimal

Current, on all 500 pages:

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "myOEM",
  "url": "https://myoem.de/",
  "logo": { "@type": "ImageObject", "url": "https://myoem.de/img/logo-1777282610.jpg" }
}
```

Missing: `sameAs`, `contactPoint`, `address`, `vatID`. For a software licence reseller — a category where buyers actively scrutinise legitimacy — verifiable company identity is a disproportionately strong trust signal, and it feeds knowledge-panel eligibility.

---

## HTML entities inside JSON-LD string values (Low)

The WebPage node emits:

```json
"name": "Software Günstig Online Kaufen | Lizenzschlüssel &amp; Mehr"
```

`&amp;` should be a literal `&` — JSON-LD is not HTML and does not decode entities. The escaped form can surface directly in rich results. Same root cause class as the breadcrumb bug: HTML-oriented output applied to a JSON context.

---

## WebSite / SearchAction (works)

```json
{
  "@type": "WebSite",
  "url": "https://myoem.de/",
  "potentialAction": {
    "@type": "SearchAction",
    "target": "https://myoem.de/suche?search_query={search_term_string}",
    "query-input": "required name=search_term_string"
  }
}
```

Correctly formed for the sitelinks searchbox.
