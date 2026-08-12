# AI Search Readiness (GEO) Findings — myoem.de

This is the lowest-scoring category (35/100), but the score largely reflects a **deliberate configuration choice** rather than a defect. It is presented here as a trade-off requiring a decision, not a bug to fix.

---

## Live crawler access tests

Each user-agent was issued a real request against `https://myoem.de/`:

| Crawler | Live response | robots.txt group | Purpose |
|---|---|---|---|
| Googlebot | **200** | falls to `*` (allowed) | Google Search index |
| bingbot | **200** | falls to `*` (allowed) | Bing index |
| Applebot | **200** | falls to `*` (allowed) | Apple search |
| OAI-SearchBot | **200** | falls to `*` (allowed) | OpenAI **search** index |
| GPTBot | **403** | explicit `Disallow: /` | OpenAI **training** |
| ClaudeBot | **403** | explicit `Disallow: /` | Anthropic **training** |
| Google-Extended | 200 | explicit `Disallow: /` | Gemini / Vertex grounding |
| **ChatGPT-User** | **403** | no group — blocked at edge | **User-initiated fetch** |
| **Claude-User** | **403** | no group — blocked at edge | **User-initiated fetch** |
| **PerplexityBot** | **403** | no group — blocked at edge | **User-initiated fetch** |

---

## What works

- **Traditional search is completely unaffected.** Googlebot and bingbot receive full access, and the Googlebot response is byte-identical to a browser's (155,046 bytes, matching title) — no cloaking, no degradation.
- **Google AI Overviews still work.** AI Overviews are generated from the standard Google Search index via Googlebot, not Google-Extended. Blocking Google-Extended affects Gemini app grounding and training, **not** AI Overviews eligibility.
- `OAI-SearchBot` — OpenAI's *search* crawler as distinct from its training crawler — is allowed through.
- Content signals are declared explicitly and correctly in robots.txt:
  ```
  Content-Signal: search=yes, ai-train=no, use=reference
  ```
- **Content is inherently citable** — 738-word median depth, complete Product schema with prices and availability, clear German product copy. The raw material for AI citation is strong; only fetchability is the constraint.

---

## HIGH — Cloudflare returns 403 to user-initiated AI fetchers

### The distinction that matters

There are two categories of AI crawler, and they carry very different trade-offs:

**Training crawlers** — `GPTBot`, `ClaudeBot`, `CCBot`, `Google-Extended`, `Bytespider`, `Applebot-Extended`, `meta-externalagent`, `Amazonbot`.
These ingest content to train models. Blocking them is a defensible IP-protection stance and costs **nothing** in search or referral visibility. All are currently blocked — reasonable.

**User-initiated fetchers** — `ChatGPT-User`, `Claude-User`, `PerplexityBot`.
These fire **when a real person asks an assistant a question right now**. They are the AI equivalent of a user clicking through from a SERP. All three are currently blocked with HTTP 403.

### Business consequence

With `ChatGPT-User`, `Claude-User` and `PerplexityBot` blocked:

- A customer asking ChatGPT *"wo kann ich günstig Windows 11 Pro kaufen?"* cannot have myoem.de fetched, quoted or linked
- Perplexity cannot surface myoem.de in software-price comparisons
- Competitors who allow these agents capture that referral traffic instead
- The blocking is invisible in analytics — there is no failed-request signal to notice

### Where it is configured

Critically, **these three are blocked at the Cloudflare edge, not by robots.txt** — there is no robots.txt group for `ChatGPT-User`, `Claude-User` or `PerplexityBot`; they fall through to `User-agent: *` which says `Allow: /`. The 403 comes from Cloudflare's managed AI-bot blocking (Security → Bots), which overrides the stated robots.txt policy.

This means the site's robots.txt and its actual behaviour disagree.

### Recommendation

Keep the anti-training position; restore the referral path.

In **Cloudflare → Security → Bots**, remove `ChatGPT-User`, `Claude-User` and `PerplexityBot` from the block list. Leave `GPTBot`, `ClaudeBot`, `CCBot` and `Google-Extended` blocked.

This preserves the `ai-train=no` stance at zero cost to AI-referral visibility.

Verify afterwards:

```bash
for b in ChatGPT-User Claude-User PerplexityBot GPTBot ClaudeBot; do
  printf "%-16s " "$b"
  curl -s -o /dev/null -A "$b" -w "%{http_code}\n" https://myoem.de/
done
# expected: first three 200, last two 403
```

If blocking every AI agent is a considered business decision, that is entirely legitimate — but it should be explicit, documented, and this category's score read as *intentional* rather than *broken*.

---

## MEDIUM — robots.txt and edge behaviour disagree

Two separate `User-agent: *` groups exist (Cloudflare-managed, then PrestaShop-generated), and the Cloudflare WAF blocks agents that robots.txt permits. Crawler operators reading robots.txt will conclude they are allowed, then receive 403s.

→ Align the two: if an agent should be blocked, give it an explicit robots.txt group as well as the WAF rule.

---

## LOW — no `llms.txt`

`https://myoem.de/llms.txt` returns 404.

This is an optional, non-standard convention **ignored by Google Search**. It is only worth adding if the fetcher policy above is relaxed — publishing a content guide for agents that are hard-blocked at the edge accomplishes nothing.

If access is opened, a minimal `llms.txt` pointing at the main category pages and the shipping/returns/licensing policies would help agents summarise the offering accurately.

---

## Citability assessment

If fetch access were restored, the content would perform reasonably:

| Signal | Status |
|---|---|
| Content depth (738-word median) | ✅ Strong |
| Product schema with price + availability | ✅ Strong |
| Clear H1 and heading hierarchy | ✅ Strong (499/500 single H1) |
| Passage-level answerability | ⚠️ Moderate — product copy is descriptive rather than Q&A-shaped |
| Author / expertise signals | ❌ Absent — no `sameAs`, `contactPoint` or credentials |
| FAQ / HowTo schema | ❌ Absent — no FAQ markup for activation/licensing questions |

**Two content additions would materially raise citability** (worth doing regardless of crawler policy, since they also help Google):

1. **FAQPage schema** on product and category pages covering the questions this category actually generates — licence legality, activation, delivery time, transferability, single-PC vs volume.
2. **Direct-answer paragraphs** — a 40–60 word plain-language summary near the top of each product page stating what the licence is, what it costs, how it is delivered and what it works with. This is the passage format AI systems extract most readily.
