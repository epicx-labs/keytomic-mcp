---
name: on-page-seo
description: >-
  Run a fast technical and on-page SEO check on a page and ship structural fixes:
  indexability, title, H1, direct lead, query-aligned H2s, HTML table, and AI
  citation readiness. Use when the user asks for /on-page, an on-page check,
  on-page audit, page optimization, why a page does not rank, title tag review,
  meta description review, or a combined technical and on-page audit.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/on-page-seo/SKILL.md
---

# On-Page SEO

Audit one page for technical and on-page SEO, then ship the structural fixes. The short rule: **`Indexable → Title → H1 → Direct Lead → Q&A H2s → HTML table`**.

Structural upgrades win; cosmetic tweaks deliver nothing. Query-aligned H2s, a real HTML `<table>`, and Q&A blocks are the layout pattern cited across Google AI Overviews, ChatGPT, and Perplexity.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Inputs

```
PAGE URL:     the page to audit
KEYWORD:      the primary query the page should rank for (or pull from GSC / Keytomic)
```

## Step 0: Get query data

If Keytomic is connected, call `list_sites` and pick the site. Use `search_analytics_query` with the query dimension and a filter on this page's URL to pull its real queries with impressions, CTR and average position before rewriting anything. `get_search_insight` with `kind: underperforming` tells whether the page gets fewer clicks than its position should give. Do not guess what the page already ranks for.

If the page is a Keytomic-managed article, call `get_draft` to read the article title, SEO title, SEO description, and Markdown text before making any changes.

## 1. Technical gate (fix first)

Nothing on-page counts if search engines cannot render or index the page cleanly:

- **Indexability:** The page returns `200`, has a self-referencing canonical, no accidental `noindex`, and no multi-hop redirect chains.
- **Rendered content:** Core copy, `<h1>`, `<h2>`s, and tables must appear in the initial server HTML — not hidden behind JavaScript or lazy loading.
- **Bot access:** Public pages must allow `Googlebot`, `Bingbot`, `OAI-SearchBot`, and `PerplexityBot` in `robots.txt`. Check for WAF rules that block known bot user agents.
- **Mobile:** No horizontal overflow at 375px. Mobile triggers more AI Overviews than desktop.
- **Crawl hygiene:** Thin pages, off-topic stubs, and `?param` spider traps dilute site focus. List them for the user; recommend `noindex` or `410` only for pages the user confirms have no links or value.

## 2. On-page checklist (`Title → H1 → Lead → H2s → Table`)

Check each item against the primary query:

- **`<title>` (40–55 chars):** Primary query near the front + a concrete modifier (year, price, count, or benefit). Unique per URL.
- **`<h1>` (exactly one):** Matches the primary query and `<title>`. Never duplicate the H1 in body headings.
- **Lead (first 80–120 words):** Answer the query directly in plain language before backstory or marketing copy.
- **`<h2>`s (query-aligned and Q&A):** Replace vague headings (`Overview`, `Details`, `Summary`) with real buyer questions and sub-intents: `What is X?`, `How much does X cost?`, `X vs Y`, `How to do Z`. Promote buried `<h3>` sections to `<h2>` when they cover a core sub-intent.
- **HTML `<table>`:** At least one semantic `<table>` (with `<thead>` and `<th>`) for specs, pricing, feature comparisons, or rule sets. This is the single highest-ROI structural change for AI citation.
- **Visible Q&A:** 3–5 concise answers to top buyer questions. Factual, grounded in product data.
- **Internal links:** Link to related hub and comparison pages with descriptive 3–7 word anchors. At least 1 money-page link in the upper 50% of the body.

## 3. Workflow

1. **Inspect first.** Read the page source or the article text. Pull real query data from Keytomic or GSC before rewriting. Do not guess what already exists.
2. **Score.** Produce a tight PASS/FIX scorecard (max 8 rows).
3. **Skip cosmetic churn.** If the page already passes every structural check, say so and stop. No fewer-than-30-word wording tweaks just to touch the page.
4. **Ship the fix.** Apply structural upgrades: title, H1, lead, H2s, `<table>`, visible Q&A. Never fabricate stats or prices.
5. **Apply.** For Keytomic articles, show the user the exact edits, get a yes, then use `update_draft` with `contentEdits` for targeted changes (read the article with `get_draft` first so the `find` text is exact). Tell the user that an edit to a published article does not change the live page until the article is published again (use the `publishing` skill). For pages outside Keytomic, edit the source file when you work in the site's repository; otherwise give the user the exact changes to make in their CMS.

## Output format

```markdown
| Check | Status | Action |
| --- | --- | --- |
| Indexability (200, canonical, noindex) | PASS / FIX | ... |
| Title (40–55 chars, keyword near front) | PASS / FIX | ... |
| Single H1 matching title | PASS / FIX | ... |
| Direct lead (80–120 words) | PASS / FIX | ... |
| Query-aligned / Q&A H2s | PASS / FIX | ... |
| Semantic HTML table | PASS / FIX | ... |
| Internal links to money pages | PASS / FIX | ... |
| Bot access and mobile | PASS / FIX | ... |
```

Give the report with the page URL, the date, and the before/after for each FIX row. When you work in the site's repository, also save it to `seo/on-page-report.md`.

## Do not

- Rewrite content without first reading the actual page source or article text
- Fabricate rankings, impressions, or query data
- Make fewer-than-30-word cosmetic edits to pass a check
- Use `update_draft` for a full rewrite unless the user asked for one; use `contentEdits` for targeted fixes
- Tell the user to add `FAQPage` JSON-LD on every page — visible Q&A blocks help AI extraction without schema overhead
- Apply changes to a Keytomic article without first confirming `canEdit` is true in `get_draft`

## Related

- `keyword-research` — find the right primary keyword for the page
- `site-performance` — find which pages to audit next (underperforming, low-hanging fruits)
- `website-audit` — full site crawl for technical issues across all pages
- `content-calendar` — write or rewrite the article text for Keytomic-managed articles
