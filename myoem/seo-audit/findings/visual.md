# Visual & Above-the-Fold Findings — myoem.de

Screenshots captured at four viewports (desktop 1920, laptop 1366, tablet 768, mobile 412) in `../screenshots/`.

---

## Automated checks

| Check | Result |
|---|---|
| Viewport meta tag | ✅ present (`width=device-width, initial-scale=1`) |
| Horizontal scroll on mobile | ✅ none — no layout overflow |
| H1 visible above the fold | ❌ **no** |
| Primary CTA visible above the fold | ❌ **no** |
| Base font size | ⚠️ **14 px** (below the 16 px readability threshold) |

---

## HIGH — nothing actionable is above the fold on mobile

The mobile screenshot (412 px viewport) shows the entire first screen consumed by chrome before any product or value proposition appears:

1. **Trust bar** — "Direkter Download / Gratis Installations Service / Top Preise" wraps across **two full lines**, consuming roughly 15% of the viewport
2. **Header row** — hamburger, support avatar, account, cart
3. **Search bar** — full-width
4. **Hero slider** — only the top of the Windows 11 banner is reachable

The `<h1>` ("myOEM Software") sits far below the fold. There is no add-to-cart, no category entry point, and no price visible on first paint.

**Consequence.** Mobile users see branding and navigation but no reason to continue scrolling. For a price-led category — where the pitch is "günstig kaufen, sofort herunterladen" — hiding both the value proposition and the price below the fold works directly against the site's own positioning. The hero banner does carry "Ab 14,95 €", but it is partially cut off at 412 px.

**Recommendation**
- Collapse the trust bar to a single line on mobile (shorten to icons + two words each, or make it a horizontal scroll strip)
- Reduce header vertical padding
- Raise the hero so the price and its CTA are fully visible on first paint
- Move the H1 above or into the hero region

---

## MEDIUM — base font size is 14 px

Below the 16 px baseline for comfortable mobile reading, and it triggers Lighthouse's "Document uses legible font sizes" flag. Given the product copy is substantial (738-word median), 14 px meaningfully raises reading effort on the pages meant to do the selling.

→ Raise the body base to 16 px and let component styles scale from it.

---

## Layout stability (cross-reference)

The measured CLS failures — **0.104 homepage mobile, 0.151 category desktop** — are visible in the capture sequence: banner and product images load without reserved space and push content down. See `performance.md` for the measurement and the fix (intrinsic `width`/`height` on 28.5% of images that lack them).

---

## What works

- **No horizontal overflow** at any viewport — the responsive grid is sound
- **Viewport meta correctly configured**
- **Hero imagery is well-produced** and already served as WebP
- **Product cards render cleanly** at mobile width with legible pricing and clear "SOFORT HERUNTERLADEN" CTAs
- **Sticky back-to-top control** present
- Tablet and laptop breakpoints show no layout defects

---

## Screenshots

| Viewport | File |
|---|---|
| Desktop (1920) | `../screenshots/myoem_de_desktop.png` |
| Laptop (1366) | `../screenshots/myoem_de_laptop.png` |
| Tablet (768) | `../screenshots/myoem_de_tablet.png` |
| Mobile (412) | `../screenshots/myoem_de_mobile.png` |
