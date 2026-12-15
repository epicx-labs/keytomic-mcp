---
name: blog-refresher
description: >-
  Refresh and improve an existing blog post to recover rankings or outrank competitors,
  using a 6-phase content audit and SERP gap analysis. Use when the user wants to
  update or refresh an existing post, recover lost rankings, improve a post that is
  declining, asks why a post fell behind competitors, wants to make an old article
  rank again, or asks what is missing compared to top competitors.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/blog-refresher/SKILL.md
---

# Blog Refresher

Update an existing blog post to outrank the pages above it. The 6-phase framework: analyze the post, research top competitors, identify gaps, build an improvement plan, get approval, then write the refreshed version.

Do not start the refresh without real research. Use search data and competitor analysis before rewriting anything.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Inputs

```
POST URL or TOPIC: the article to refresh
KEYWORD:           the primary query it should rank for (pull from GSC or Keytomic if connected)
```

## Phase 1: Current state analysis

**Keytomic is connected:**
Call `list_sites`, find the topic in `list_calendar_topics` (page with `startRow` until `nextStartRow` is empty), then call `get_draft` to read the current article text, SEO fields, and word count. Call `search_analytics_query` with the query dimension and a filter on the post's URL to read its position, impressions, CTR and top queries. `get_search_insight` with `kind: declining` tells whether the page is losing traffic, and why.

**Manual:**
Read the current post. If you have GSC access, pull the page's impressions, clicks, average position, and top queries for the last 28 days.

Fill the analysis template:

```
EXISTING POST ANALYSIS
Title:
URL:
Primary keyword:
Word count:
Last updated:
Current position: (from GSC / Keytomic, or unknown)
Impressions / month: (or unknown)

STRENGTHS: what works, strong sections, unique angles to keep
WEAKNESSES: outdated data, missing topics, thin sections, poor structure
QUICK WINS: broken links, stale stats, missing table, weak lead
```

## Phase 2: Competitor research

Pull the top 5–10 pages ranking for the primary keyword. Prioritize pages ranked 1–3, recently updated, and those with more engagement.

For each competitor page, audit:

```
URL:
Approximate word count:
H2 structure (key sections):
Unique elements (data, visuals, tools, interactive features):
Last modified:
```

## Phase 3: Gap analysis

Build a comparison table:

| Element | Current post | Comp 1 | Comp 2 | Comp 3 | Priority |
| --- | --- | --- | --- | --- | --- |
| Word count | | | | | |
| Featured snippet format | | | | | |
| [Key section 1] | | | | | |
| [Key section 2] | | | | | |
| Statistics / data | | | | | |
| HTML table | | | | | |
| Q&A / FAQ section | | | | | |

Classify missing topics by coverage:
- **High priority** — covered by 3+ competitors
- **Medium** — covered by 1–2 competitors
- **Low / emerging** — unique angle none of them cover yet

## Phase 4: Refresh strategy

```
Immediate (this refresh)
├── Update outdated stats to the latest data
├── Fix broken links
├── Add missing high-priority sections
├── Add or improve the HTML <table>
├── Rewrite the lead for the primary query (first 80–120 words answer the query directly)
├── Rewrite H2s as Q&A headings aligned to real buyer questions
└── Update the title and SEO title for CTR (see seo-title-optimization)

Structural upgrades
├── Add a visible Q&A / FAQ block if top competitors have one
├── Move key data into a semantic <table> in the upper half of the page
└── Add or update internal links to money pages (see internal-linking)

Defer
└── Major technical rewrites, new interactive tools, visual redesigns
```

## Phase 5: Approval checkpoint

Present the analysis and **wait**. Do not rewrite the article yet.

Include:
- Current post assessment (strengths, weaknesses, quick wins)
- Gap table (Phase 3)
- Prioritized refresh actions
- Estimated word count change

Write the refresh only after the user approves.

## Phase 6: Write the refreshed version

**Keytomic-managed articles:**
Read the article with `get_draft` to get the exact current Markdown text. Use `update_draft` with `contentEdits` for targeted changes (find + replace pairs). For a full rewrite, use `update_draft` with `contentMarkdown` — read `get_draft` immediately before to avoid overwriting a newer save. Keep each `[[youtube:ID]]` token and each image URL that stays in the article: the save removes an image whose URL is no longer in the text.

Refresh rules:
- Keep the author's voice and existing strong sections
- Never fabricate stats, prices, or test results — update from verified sources only
- Update the `title`, SEO title (`seoTitle`), and meta description (`seoDescription`) if stale
- Change `updateDate` in frontmatter to today's date if the post uses it
- Add internal links to money pages in the upper 40% of the body

After the refresh, offer to republish the article with the `publishing` skill.

## Do not

- Rewrite the article before reading the current version and running competitor research
- Fabricate data, rankings, stats, or competitor content
- Remove strong unique sections just to match competitor length
- Send `contentMarkdown` and `contentEdits` in the same `update_draft` call
- Apply a Keytomic article edit without first confirming `canEdit` is true in `get_draft`
- Tell the user the refreshed post will immediately recover rankings

## Related

- `site-performance` — find which posts are declining and need a refresh
- `on-page-seo` — apply structural fixes after the content is refreshed
- `seo-title-optimization` — rewrite the title for CTR after the content is updated
- `publishing` — republish the refreshed article to the live site
- `internal-linking` — add contextual links to money pages while refreshing
