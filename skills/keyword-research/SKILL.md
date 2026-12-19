---
name: keyword-research
description: >-
  Research and prioritize keywords by search volume, difficulty, and demand trend.
  Maps seed topics to a prioritized target list and clusters them by intent.
  Use when the user asks for keyword ideas, what queries to target, search volume,
  keyword difficulty, competitor keywords, topic clusters, what to rank for,
  or wants to find untapped opportunities.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/keyword-research/SKILL.md
---

# Keyword Research

Map seed keywords to a prioritized target list with search volume, difficulty, demand trend, and intent. Output is a keyword map (saved to `seo/keyword-map.csv` when you work in the site's repository) plus a prioritized shortlist the user can act on immediately.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Inputs

```
SEED KEYWORDS: 1–5 topics the user cares about
SITE URL:      production domain, to filter already-ranking queries
GOAL:          traffic growth | lead capture | product signups | ecommerce revenue
```

## Step 0: Get site context

If Keytomic is connected, call `list_sites` and pick the site. Then call `get_project` with `sections: ["profile"]` to read the brand niche, audience, offer, and competitors. Use these to sharpen seed keywords and filter irrelevant terms.

If the brand profile has competitors, use their domains as the basis for gap analysis in Step 2.

Check `get_project` with `sections: ["keywordSearches"]` before running `search_keywords`. Each `search_keywords` call uses 1 monthly search, which all members of the site share. Before the searches, tell the user how many `search_keywords` calls the plan needs (1 per seed keyword) and how many searches remain, and get a yes.

## Step 1: Expand seed keywords

For each seed, generate 3 tiers of related terms:

```
Seed keyword
├── Exact match and close variants (singular/plural, synonyms)
├── Modifier combos (best, top, how to, what is, [year], vs, alternative, free, pricing, [city])
└── Long-tail questions (who, what, when, where, why, how + seed)
```

Cluster by search intent before pulling data:

- `informational` — how-to, what is, guide, tutorial, explained
- `commercial` — best, top, comparison, vs, review, alternative
- `transactional` — buy, pricing, free trial, sign up, download, get
- `navigational` — brand + feature, brand + use-case

## Step 2: Pull search data

**Keytomic is connected:**
Call `search_keywords` with the seed. The result includes `searchVolume`, `difficulty`, `searchTrend`, and CPC. Each call takes one seed keyword; do not join several terms into one seed. The related keywords in the result cover the close variants. `searchTrend` is the monthly trend series, not a label: call a keyword rising, stable or declining from that series (for example, the last 3 months against the 3 before), and say that the label is derived.

**Keytomic is not connected:**
Use web search, the user's analytics export, or any available keyword tool to estimate monthly search volume and difficulty. Flag all estimates as `~est`.

## Step 3: Score and filter

For each keyword, compute a quick priority score:

```
Score components
├── difficulty <= 30 (low): +3
├── difficulty 31–60 (medium): +1
├── difficulty > 60 (hard): –1
│
├── searchTrend = rising: +2
├── searchTrend = stable: 0
├── searchTrend = declining: –1
│
├── intent = commercial OR transactional: +2
├── intent = informational: +1
│
└── searchVolume > 1,000: +2
    searchVolume 100–1,000: +1
    searchVolume < 100: 0
```

Filter out keywords where:
- The site already ranks in positions 1–3. Pull from `get_search_insight` with `kind: top_rankings` if Keytomic is connected, or from the user's GSC export.
- Difficulty > 70 AND the site domain rating is below 30.
- The intent does not match the site's conversion goal.
- The query is a navigational brand query for a competitor.

## Step 4: Build the keyword map

Give the keyword map (saved to `seo/keyword-map.csv` when you work in the site's repository):

```csv
keyword,search_volume,difficulty,trend,intent,priority_score,page_type,notes
"best X tool",1200,35,rising,commercial,8,/vs page or /alternatives,Ready to build
"how to X",400,20,stable,informational,5,/blog post,Quick win
"X pricing",900,15,stable,transactional,7,/pricing or dedicated landing,Existing page to optimize
```

Sort by `priority_score` descending, then `search_volume` descending.

Group into clusters (saved to `seo/keyword-clusters.md` when you work in the site's repository):

```markdown
# Keyword clusters
Generated: <ISO date> | Site: <domain>

## Quick wins (difficulty ≤ 30, vol ≥ 100)
- "how to X" (vol: 400, diff: 20, stable)

## Commercial targets (best, vs, alternative)
- "best X tool" (vol: 1200, diff: 35, rising) → /vs/x-vs-y

## Informational (long-tail, low competition)
- ...

## High-volume (hold: build authority first)
- ...
```

## Step 5: Surface the shortlist

Present 10–20 priority targets to the user, grouped by cluster. For each row:
- Keyword and monthly search volume
- Difficulty and trend
- Suggested page type (new post, landing page, existing page to update)
- One-line angle

Do not write the content. Offer to chain `content-gap` to plan the content calendar or `content-optimizer` to optimize an existing article.

## Do not

- Fabricate search volume, difficulty, or trend numbers
- Recommend keywords labelled "probably low competition" with no data to back it
- Suggest targeting a head term (difficulty > 70) for a site with a low domain rating
- Run `search_keywords` without telling the user it uses a monthly credit
- Use `add_keywords_to_calendar` or any write tool without an explicit yes from the user

## Related

- `content-gap` — plan content around the keyword shortlist
- `content-optimizer` — optimize existing articles for target keywords
- `site-performance` — find quick wins from current rankings
- `content-calendar` — schedule and write articles for chosen keywords
