---
name: search-performance
description: >-
  Analyze a site's Google Search Console data to find clicks, impressions, rankings,
  quick-win opportunities, declining pages, CTR leaks, keyword cannibalization, and
  question queries. Use when the user asks about search performance, rankings, clicks,
  impressions, what pages gain or lose traffic, striking-distance keywords, quick wins,
  cannibalization, zombie pages, low CTR, breakout queries, or index status of URLs.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/search-performance/SKILL.md
---

# Search Performance

Pull first-party Google Search Console data to find revenue opportunities: striking-distance pushes, CTR leaks, breakout queries, and declining pages. Each workflow ends with a ranked action list.

## Setup

**Keytomic is connected:**
Call `list_sites`. If Search Console is not connected for the site, give the user the connect link from the tool result and stop. Never show a `projectId`.

**Keytomic is not connected:**
Ask the user to export Search Console data (last 28 days, query + page dimensions) or connect another GSC tool. All workflows below work from that export.

## Workflow 1: Striking-distance push (positions 5–20)

The highest ROI move in SEO: pages already indexed and seen, just not on page 1.

**Keytomic:** Call `get_search_insight` with `kind: low_hanging_fruits`. It returns pages or queries in the position band just below the top results, with a minimum of impressions, most impressions first. It does not leave out brand queries: skip them yourself.

**Manual / export:** Filter to positions 5–20 with impressions ≥ 100 (≥ 30 on small sites). Group by page, rank by impressions.

For each opportunity page, check:
1. **Title and H1 alignment:** does the `<title>` and `<h1>` exactly match the striking-distance query? If not, rewrite both. Use `on-page-seo`.
2. **Structural gaps:** does the page have a real HTML `<table>` and Q&A `<h2>`s aligned to the query? Add them if missing.
3. **Internal links:** does any high-traffic page link to this URL with a descriptive anchor? Use `internal-linking`.

Give the findings (saved to `seo/search-performance-report.md` when you work in the site's repository).

## Workflow 2: Declining pages

Pages that ranked and are slipping need to be diagnosed before they fall off page 1.

**Keytomic:** Call `get_search_insight` with `kind: declining`. Each result includes a `cause` field: `position_loss` (competitors pushed higher), `demand_loss` (search volume fell), `ctr_loss` (ranked but not clicked), or `unclear`. Rows with status `lost` (impressions before, none now) have no cause.

**Manual / export:** Pull two consecutive 28-day windows. Isolate pages where average position dropped > 2 or clicks dropped > 20% with stable impressions.

For each declining page, pick the fix by cause:

```
Cause
├── position_loss → check competitor content gaps, add missing sections, refresh date
├── demand_loss   → check if the keyword is truly seasonal or dead; redirect to a surviving cluster
├── ctr_loss      → rewrite <title> and meta description; check for SERP feature distortion above the result
├── unclear       → compare the page with the pages that now rank above it before you pick a fix
└── lost (no cause) → check the URL with inspect_urls first: removed, redirected, noindexed or not indexed
```

## Workflow 3: CTR leak audit (positions 1–8)

Pages that rank but fail to get clicked are losing traffic they already earned.

**Keytomic:** Call `get_search_insight` with `kind: underperforming`. It flags pages that are seen but not clicked.

**Manual:** Filter to position ≤ 8 and impressions ≥ 200. Flag non-brand CTR below these floors:
- Position 1.0–1.5: below 14%
- Position 1.6–2.5: below 7%
- Position 2.6–3.5: below 4.5%
- Position 3.6–5.5: below 2.5%
- Position 5.6–8.0: below 1.2%

Before rewriting a title: check if an AI Overview, featured snippet, or ads above the result distort the CTR. These are SERP-level issues, not page issues.

Rewrite titles (40–55 chars, primary query near front) and meta descriptions (135–155 chars). Use `on-page-seo` for the full structural check.

## Workflow 4: Cannibalization check

Two or more pages competing for the same query splits click equity.

**Keytomic:** Call `get_search_insight` with `kind: cannibalization`. It flags queries where multiple pages take significant impression share.

**Manual:** Pull 90-day data with query + page dimensions. For queries with ≥ 100 impressions, flag cases where 2+ pages each take ≥ 15% of impressions at average position ≥ 4.

Resolution paths:

```
Cannibalization type
├── Duplicate intent (same query, near-identical content) → 301 the weaker URL to the stronger
├── Competing angles (same query, different intent served) → retarget one page to a secondary keyword
├── Informational vs. money page overlap → merge informational into money page or rewrite the informational page to funnel to the money page
└── URL variants (/blog/x and /x) → canonical or 301 to the canonical version
```

## Workflow 5: Content coverage gaps

Pages in the sitemap with no search traffic are costing crawl budget.

**Keytomic:** Call `get_search_insight` with `kind: zombie_pages`. It returns sitemap pages with no Google impressions in a fixed recent period. A sitemap URL whose canonical URL is another one has no data of its own, so it also shows as a zombie, and pages with a recent sitemap lastmod are left out.

For each zombie page:

```
Decision
├── The topic has real search volume (check keyword-research) → rewrite, improve, or consolidate
├── The URL's canonical is another URL → fix the sitemap to list the canonical URL; do not noindex or 410 it
├── The topic has no search volume and the user confirms no backlinks or other value → noindex or 410 after the user's yes
└── The page is a utility (login, dashboard, API) → confirm it is excluded from sitemap; noindex if not
```

## Workflow 6: Question queries

**Keytomic:** Call `get_search_insight` with `kind: question_queries`. It returns question-phrased queries the site ranks for.

For each: check if the page has a visible Q&A `<h2>` that answers the question directly. If not, add it. This is the single most reliable way to get cited in AI Overviews and conversational AI answers.

## Raw data

For anything not covered by the insight kinds, use `search_analytics_query` with the dimensions and filters you need. For URL-level index status (not ranking data), use `inspect_urls` with up to 50 URLs per call.

## The report

Give the findings (saved to `seo/search-performance-report.md` when you work in the site's repository):

```markdown
# Search Performance Report
Site: <domain> | Period: <start> to <end> | Generated: <date>

## Quick wins (Workflow 1)
| Page | Query | Position | Impressions | Action |
| --- | --- | --- | --- | --- |

## Declining (Workflow 2)
| Page | Cause | Drop | Action |
| --- | --- | --- | --- |

## CTR leaks (Workflow 3)
| Page | Position | CTR | Floor | Action |
| --- | --- | --- | --- | --- |

## Cannibalization (Workflow 4)
| Query | Pages competing | Action |
| --- | --- | --- |

## Zombie pages (Workflow 5)
| Page | Action |
| --- | --- |
```

Name the period and comparison period. Say when data is not final for the latest days. Give each finding with its numbers. End with a prioritized action list: striking-distance fixes first, then CTR leaks, then decliners.

## Do not

- Quote search volume or position data not returned by the tool
- Run `search_analytics_query` before checking if the simpler insight kinds already answer the question
- Merge two pages without confirming the user's yes — a 301 is irreversible
- Rewrite a title without first running the CTR audit to confirm the floor is actually missed
- Recommend noindexing pages before checking if they have backlinks or traffic from other channels

## Related

- `on-page-seo` — apply structural fixes to striking-distance pages
- `keyword-research` — find new keywords for zombie or declining pages
- `website-audit` — diagnose technical issues that block rankings
- `internal-linking` — route equity from high-traffic informational pages to money pages
- `indexing` — submit fixed URLs to Google and Bing
