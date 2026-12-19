---
name: content-gap
description: >-
  Find missing content opportunities from keyword gaps, AI search coverage gaps,
  and competitor topics the site does not cover. Plans a content batch and queues
  it for creation. Use when the user asks what content to publish next, what topics
  are missing, what competitors rank for but the site does not, AI search coverage
  gaps, what ChatGPT or Perplexity does not mention the brand for, or wants a
  content plan from keyword or visibility data.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/content-gap/SKILL.md
---

# Content Gap Analysis

Find the content the site should publish next: topics competitors cover, queries the site does not rank for, and prompts where AI platforms do not mention the brand. Output is a report (saved to `seo/content-gap.md` when you work in the site's repository) with a prioritized batch of 5 content pieces ready for creation.

Do not write articles here. Surface the gap, build the plan, get approval, then chain `content-calendar` to execute.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Inputs

```
SITE URL:    production domain (or pick site with list_sites if Keytomic is connected)
GOAL:        organic traffic growth | AI citation share | lead generation | ecommerce revenue
COMPETITORS: competitor domains (optional; pull from brand profile if Keytomic is connected)
```

## Step 0: Get site context

Call `list_sites` and pick the site. Call `get_project` with `sections: ["profile"]` to read:
- Brand niche, audience, and offer
- Competitor domains already in the brand profile
- The setup checklist (is brand profile review complete?)

Call `get_project` with `sections: ["keywordSearches"]` to check keyword search credits before running `search_keywords`. Before the searches, tell the user how many `search_keywords` calls the plan needs (1 per seed keyword) and how many searches remain, and get a yes.

## Step 1: Snapshot existing content

**Keytomic is connected:**
Call `list_calendar_topics` without dates to see all planned and published topics. Page with `startRow` until `nextStartRow` is empty. Note the primary keywords and scheduled days. This is the baseline — do not propose content that already exists or is planned.

**Manual:**
Ask the user to list their existing content topics, or point to their sitemap.

## Step 2: Find keyword gaps

Call `search_keywords` for each seed topic the user cares about (or extract 3–5 seeds from the brand profile). Filter out:
- Keywords the site already ranks in positions 1–5 (use `get_search_insight` with `kind: top_rankings`)
- Keywords already covered by planned calendar topics

Pick the highest-priority gaps: difficulty ≤ 50, search volume ≥ 100, rising or stable trend. `searchTrend` is the monthly trend series, not a label: call a keyword rising, stable or declining from that series (for example, the last 3 months against the 3 before), and say that the label is derived.

## Step 3: Find AI visibility gaps

**Keytomic is connected and AI Visibility is set up:**
Call `get_visibility` with `sections: ["overview", "prompts"]` to list the tracked prompts. It has no mention data. Call `get_visibility_report` for the last 30 days, and identify the prompts where the brand has no mention or low visibility. These are the buyer questions the brand needs content for.

In the same report, see which competitor is cited most on each prompt. The content to write should answer those prompts better than the competitor.

**AI Visibility not set up:**
Suggest setting it up with `start_visibility_setup`. Skip this step until it is ready.

## Step 4: Cluster and canonicalize

Group gaps from Steps 2 and 3 by shared search intent. One cluster = one piece of content.

For each gap cluster, decide:

```
Action
├── new      → no existing page covers this intent; write a new article
├── rewrite  → an existing page covers it weakly; update the content in place
└── merge    → two weak pages overlap; consolidate into one authoritative URL
```

Avoid near-duplicates. Prefer rewrite or merge over new content when a gap is close to an existing topic.

Cap this batch at **5 items**. Queue the rest for the next batch.

## Step 5: Approval checkpoint

Present the gap analysis and **wait**. Do not start creating content yet.

Include the full snapshot:

```markdown
# Content Gap Plan
Site: <domain> | Generated: <date>
Keyword searches used: <n> | Remaining: <n>
AI prompts with low/no brand visibility: <n> of <n tracked>

| Cluster | Intent | Action | Suggested title | Priority | Source |
| --- | --- | --- | --- | --- | --- |
| "how to X" | informational | new | How to X in 2026 | high | keyword gap, vol 800 diff 25 |
| "best X for Y" | commercial | new | Best X for Y: Top 10 | high | AI visibility gap |
| "X vs Z" | commercial | rewrite | X vs Z: Full Comparison | medium | keyword gap, vol 400 diff 40 |
```

Note cannibalization risks (two clusters with near-identical intent). List any independent editorial listicles the brand is missing from (from AI visibility sources) — flag them for outreach after the content is live.

Write content only after the user approves the table.

## Step 6: Queue to content calendar

After approval, for each `new` item:
1. Use the `searchVolume`, `difficulty`, and `searchTrend` values that `search_keywords` returned for the cluster keyword in Step 2. Do not search again: each `search_keywords` call uses 1 monthly keyword search, and `add_keywords_to_calendar` uses none.
2. Only for a cluster keyword with no values yet: call `get_project` with `sections: ["keywordSearches"]` to confirm searches remain, tell the user that each search uses 1 monthly keyword search and how many remain, get a yes, then call `search_keywords` for it.
3. Call `add_keywords_to_calendar` with those values to queue the topic. If a collision is returned, nothing was added — show the collision to the user and ask if they want to proceed with `allowCannibalization: true`.

For each `rewrite` item, do not change its calendar topic or start a new article: a topic that has an article returns `topic_has_article`. Chain `content-optimizer` to rewrite the existing article with `get_draft` and `update_draft`.

For each `merge` item, pick the stronger URL. Chain `content-optimizer` to fold the weaker page's useful content into it, and tell the user to 301 the weaker URL to it in their CMS or server; no tool here makes a redirect.

After queuing, chain `content-calendar` to generate the articles for the `new` items.

## Save the gap report

Give the report (saved to `seo/content-gap.md` when you work in the site's repository):

```markdown
# Content Gap Report
Site: <domain> | Date: <ISO date>
Keywords researched: <n> | AI prompts reviewed: <n>

## Approved batch
| # | Cluster | Action | Keyword | Volume | Difficulty | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | how to X | new | "how to x step by step" | 800 | 25 | queued |
| 2 | best X for Y | new | "best x for y use case" | 1200 | 38 | queued |

## Next batch (backlog)
...

## AI visibility gaps (content targets)
| Prompt | Current leader | Brand visibility | Action |
| --- | --- | --- | --- |
```

Update the status column (`planned → queued → in progress → published`) as work proceeds.

## Do not

- Write articles before the user approves the gap table
- Fabricate search volume, difficulty, or AI visibility data
- Call `search_keywords` without telling the user it uses a monthly credit
- Call `add_keywords_to_calendar` before the user approves the table
- Call `start_content_calendar` from this skill — that is the content-calendar skill's job
- Propose more than 5 items per batch

## Related

- `keyword-research` — deeper keyword expansion for a specific seed
- `content-calendar` — write, edit, and publish the articles once the gap plan is approved
- `ai-visibility` — track how AI platforms cite the brand on the target prompts
- `site-performance` — find which existing pages are losing ground and need a refresh instead of new content
