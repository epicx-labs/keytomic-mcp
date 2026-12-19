---
name: seo-roast
description: >-
  Run a revenue-first SEO teardown of a site: surface fatal blockers, rank issues
  by money impact, and ship a prioritized fix roadmap. Use when the user says
  "roast my SEO", "why don't I rank", "full SEO review", "why is traffic flat",
  "SEO teardown", wants a comprehensive audit that ends in a fix plan, or asks
  for the most important SEO problems to fix.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/seo-roast/SKILL.md
---

# SEO Roast: Revenue-First Teardown

Most audits ship a 50-page report of minor warnings. The site keeps losing money because the 3 issues that actually matter are buried on page 31. A roast does the opposite: find what blocks revenue, say it bluntly, and order everything else by money.

**Open with a one-line verdict** ("Your robots.txt blocks Bing and every AI search crawler"). Then run the procedure. Never open with a score.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Issue tiers

```
Issue
├── FATAL: blocks crawling, indexing, or rendering of a revenue page
│   → Fix this before anything else
├── REVENUE: page indexes but cannot rank or convert efficiently
│   → Fix if under 1 hour of work; else top of roadmap
├── COMPOUNDING: authority, links, AI visibility gaps
│   → Roadmap with owner and first action
└── FLUFF: alt text, minor schema warnings, minor meta length
    → One line at the bottom; never the main focus
```

An alt tag on a page Bing cannot crawl earns nothing. Teams that fix fluff while a fatal stays live waste a quarter.

## Step 1: Intake (2 minutes)

Ask the user for:
1. Domain and 1–3 money pages
2. The main conversion (signup, demo, purchase, contact)

If Keytomic is connected, call `list_sites` and `get_project` with `sections: ["profile", "integrations"]` to read the brand, the connected tools, and integration status.

## Step 2: Pull data from every available source

Run all data pulls in parallel — do not wait for one before starting another.

**Technical audit (Keytomic):**
Call `start_audit` after getting a yes, or read the latest with `get_audit`. Use the `website-audit` skill if the user wants to go deeper on any category.

**Search performance (Keytomic):**
Call `get_search_performance` for the last 28 days. Call `get_search_insight` for `declining`, `low_hanging_fruits`, `cannibalization`, and `zombie_pages`.

**AI visibility (Keytomic):**
Call `get_visibility` to see if AI Visibility is set up. Read the mention rates from `get_visibility_report` in Step 3, point 6.

**Backlinks (Keytomic):**
Call `get_backlinks` to check domain authority, broken links, and gap data.

**Manual checks (always run):** with a shell, run the commands below. Without one, fetch the same URLs with the client's web tool, or ask the user to check them; never say a check ran when it did not.

```bash
# Check robots.txt for default-deny or AI crawler blocks
curl -s https://example.com/robots.txt

# Check canonical and noindex: the headers, then the meta robots tag and rel=canonical in the HTML
curl -sI https://example.com/money-page
curl -s https://example.com/money-page | grep -i -E '<meta[^>]+robots|rel="canonical"'

# Check sitemap resolves to XML
curl -s https://example.com/sitemap.xml | head -5
```

## Step 3: The 6-point roast

Work through each point. Surface only real findings — no fabricated issues.

### 1. Crawl and indexability

```
Checks
├── robots.txt: does it block Bingbot, OAI-SearchBot, PerplexityBot, or Googlebot?
│   → FATAL if any revenue page is blocked
├── noindex on money pages: check the X-Robots-Tag header, the meta robots tag and the canonical in the HTML
│   → FATAL
├── Sitemap: does it resolve to valid XML with the right URLs?
│   → REVENUE if missing or stale
├── Redirect chains: multi-hop (3+) redirects on revenue pages
│   → REVENUE
└── Locale sprawl: 8+ locale trees with machine-translated strings
    → REVENUE (crawl budget and duplicate content)
```

### 2. Rendering and core web vitals

```
Checks
├── Core content (H1, body text, tables) in initial server HTML — not JS-only
│   → FATAL if money page content is not in SSR HTML
├── CLS, LCP, INP from the audit PageSpeed results
│   → REVENUE if Core Web Vitals fail on mobile for money pages
└── Nav links: rendered as <a href> in SSR (not onClick handlers)
    → REVENUE
```

### 3. On-page gaps on money pages

For each money page the user named:
- Does the `<title>` include the primary keyword in positions 1–3?
- Is there exactly one `<h1>` matching the title?
- Does the first 100 words answer the query directly?
- Is there at least one HTML `<table>` for specs, pricing, or comparisons?
- Are `<h2>`s question-aligned or vague (`Overview`, `Details`)?

REVENUE tier for any no on a money page.

### 4. Internal link equity

- Do the top 20 traffic pages link to money pages in the body (not just footer)?
- Are any money pages orphaned (< 3 contextual inbound links)?

COMPOUNDING tier. Use the `internal-linking` skill to fix.

### 5. Authority and links

From `get_backlinks`:
- The authority of the referring domains and the link counts (`get_backlinks` has no site score and no competitor scores: compare with competitors only from another source, and say which)
- Broken inbound links (links returning 404 or redirecting to wrong pages)
- Competitor gap pages (sites linking to competitors but not to this site)

COMPOUNDING tier for gaps, REVENUE for broken inbound links on money pages.

### 6. AI visibility

From `get_visibility`:
- Is AI Visibility set up?

From `get_visibility_report`, for an explicit date range:
- Brand mention rate on tracked prompts
- Competitor share of voice

COMPOUNDING if the brand has 0 mentions on commercial prompts. Use `content-gap` to build the missing content.

## Step 4: Build the roadmap

Give the roadmap (and, when you work in the site's repository, write it to `seo/roast-roadmap.md`) ordered by tier, then by number of affected revenue pages:

```markdown
# SEO Roast Roadmap
Site: <domain> | Date: <ISO date>

One-line verdict: <blunt summary>

## FATAL
| Issue | Affected page(s) | Fix | Owner |
| --- | --- | --- | --- |

## REVENUE
| Issue | Affected page(s) | Fix | Effort | Owner |
| --- | --- | --- | --- | --- |

## COMPOUNDING
| Issue | First action | Owner |
| --- | --- | --- |

## FLUFF (do last)
- ...
```

## Do not

- Open with a score out of 100
- Fabricate technical findings, impressions, or authority scores
- List fluff items alongside fatals — they dilute the signal
- Start the audit without getting a yes for `start_audit`
- Merge overlapping pages or add redirects without the user's explicit yes

## Related

- `website-audit` — go deeper on the technical audit findings
- `site-performance` — dive into the full 6-workflow GSC analysis
- `content-optimizer` — apply structural fixes to each money page
- `internal-linking` — fix orphaned money pages
- `content-gap` — plan content for the AI visibility and keyword gaps
- `ai-visibility` — set up and track AI visibility if not already running
