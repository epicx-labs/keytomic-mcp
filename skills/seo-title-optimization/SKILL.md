---
name: seo-title-optimization
description: >-
  Rewrite and audit SEO page titles for rankings and click-through rate: title tags,
  H1 alignment, meta descriptions, and bulk title improvements. Use when the user
  mentions titles, title tags, SERP titles, metadata titles, SEO titles, CTR,
  truncation, wants to improve titles across pages, asks why a page gets
  impressions but no clicks, or wants a bulk title audit.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/seo-title-optimization/SKILL.md
---

# SEO Title Optimization

Rewrite page titles for rankings and click-through rate. Treat the SERP as the brief: identify the target query, see what already ranks, then write the clearest title that matches the page and search intent.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Title formula

```
Primary keyword + modifier or benefit + brand (optional)
```

Examples:
- `Client Portal Software for Accountants`
- `Best AI Presentation Makers in 2026`
- `Emergency Plumber Dublin — 24/7 Same-Day Service`

## Title checklist

For each title:
- Primary query near the front
- 40–55 characters (ideal range; keep important words visible before truncation)
- Unique per URL
- Matches the page type (see patterns below)
- Aligns with the actual `<h1>` and URL slug
- Uses human clarity, not keyword stuffing
- Mirrors SERP patterns when useful: `best`, `top`, numbers, year, comparison terms
- Never: `Home`, `About`, `Products`, or vague category labels

## Title patterns by page type

| Page type | Pattern |
| --- | --- |
| Beginner guide | `Beginner's Guide to [Topic]` or `[Topic]: What It Is & How to Get Started` |
| Pillar / complete guide | `The Complete Guide to [Topic]` or `Everything You Need to Know About [Topic]` |
| Definition | `What Is [Term]?` or `What Is [Term] & How to Use It` |
| How-to | `How to [Task]` or `How to [Task] Without [Obstacle]` |
| Listicle | `10 [Things] to [Benefit]` or `[N] Best [Tools] for [Audience] in [Year]` |
| Comparison / vs. | `[A] vs [B]: Which Is Better in [Year]?` |
| Pricing | `[Product] Pricing: Plans & Costs in [Year]` |
| Troubleshooting | `How to Fix [Problem]` or `What Does [Error] Mean?` |
| Local service | `[Service] [City] — [Modifier]` |

Useful modifiers: `Best`, `Top`, `Complete`, `Free`, `[Year]`, numbers, `Essential`. Avoid hype (`Shocking`, `Unbelievable`, `Guaranteed`) unless the SERP supports them.

## Workflow

1. **Get real data first.** If Keytomic is connected, call `get_search_insight` with `kind: underperforming` to find pages with high impressions and low CTR. These are the highest-value rewrites. For articles managed in Keytomic, call `get_draft` to read the current title, SEO title, H1, and slug.

2. **Identify the primary keyword** from GSC query data or infer from the page, slug, H1, and content.

3. **Determine search intent:** informational, commercial, transactional, navigational, comparison, pricing, support, how-to, or listicle.

4. **Choose the matching pattern** from the table above.

5. **Draft 3–5 options.** Pick the one that is accurate, concise, and most likely to earn the click.

6. **Apply the change.** For Keytomic articles: show the user the old and new values, get a yes, then use `update_draft` with the `title` field for the visible H1 title and `seoTitle` for the SERP title. Tell the user that an edit to a published article does not change the live page until the article is published again (use the `publishing` skill). For pages outside Keytomic: edit the page's title tag and H1 when you work in the site's repository; otherwise give the user the new values to set in their CMS.

7. **For bulk work**: return a before/after table (see output format below) and explain the pattern used for each change.

## Common fixes

**Too vague:**
```
Home
→ AI Customer Support Chatbot for SaaS Teams
```

**Too long / bloated:**
```
The Ultimate Complete Guide to the Many Benefits of Digital Signage for Businesses
→ 8 Digital Signage Benefits for Business Growth
```

**Wrong intent:**
```
Plans for Growing Teams
→ Client Portal Pricing — Plans & Costs in 2026
```

**Missing primary query:**
```
Getting Started
→ How to Set Up Your DMARC Record (Step-by-Step)
```

## Bulk output format

```markdown
| Page | Current title | Suggested title | Why |
| --- | --- | --- | --- |
| /pricing | Plans for Teams | Client Portal Pricing — Plans & Costs | Adds query and year |
| /guide | Getting Started | How to Set Up Your DMARC Record | Adds how-to intent |
```

Keep explanations short — the table should let the user approve quickly.

## Meta descriptions (135–155 chars)

Write one when the page title is being updated. Formula: expand the title's promise + add a differentiator + implicit CTA. Never stuff keywords; Google rewrites stuffed descriptions anyway.

## Do not

- Change a slug just to match a year or keyword unless the user asks for it — slug changes break inbound links
- Fabricate GSC impressions or CTR data
- Reuse the same title across multiple pages
- Prioritize exact-match titles over human readability
- Apply title changes to Keytomic articles without checking `canEdit` in `get_draft`

## Related

- `site-performance` — `kind: underperforming` surfaces the highest-CTR-opportunity pages
- `on-page-seo` — align the H1, lead, and structure with the new title
- `blog-refresher` — update titles as part of a full content refresh
- `content-calendar` — set the SEO title and description when editing a Keytomic article
