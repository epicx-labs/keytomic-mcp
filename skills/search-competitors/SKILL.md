---
name: search-competitors
description: >-
  Compare a site with its competitors in Google search with Keytomic Search
  Competitors, and plan how to beat them. Use when the user asks who their
  competitors are in Google, how they compare with a competitor, what a
  competitor does better, how to beat or outrank a competitor, which keywords
  competitors rank for and the site does not, where a competitor ranks just
  above the site, which competitor pages get the most traffic, what changed for
  a competitor, or wants to add or remove a tracked competitor.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/search-competitors/SKILL.md
---

# Search Competitors

Keytomic compares the site with its Tracked Competitors in Google search: their traffic, keywords, Domain Rating and top pages, the keywords they rank for and the site does not (Keyword Gap), and the keywords where they rank just above the site (Where you are behind). This skill turns that data into a plan to beat them.

The read tools need `visibility:read`. `add_search_competitor` and `remove_search_competitor` need `visibility:read` and `visibility:write`. `add_keywords_to_calendar` needs `content:read` and `content:write`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId or a draftId.

All read tools read saved data: no credits, no new DataForSEO read. The data is from `lastRefreshedAt`; the next refresh is on `nextRefreshOn`. Give the date with the numbers. Visits are estimates from DataForSEO: round them, and call them "estimated visits a month".

## Status first

Call `get_search_competitors`. When `status` is not `ready`, stop the report:

- `first_visit` → there is no analysis yet. Give the `searchCompetitorsUrl`: the owner picks the competitors and starts the first analysis in Keytomic. No tool starts it. `knownCompetitors` are the brand profile competitors the page offers first.
- `no_country` → the brand profile needs a primary country and language (`workspace-setup` skill).
- `profile_review_required` → the brand profile review comes first: give the `searchCompetitorsUrl`.
- `unsupported_market` → Keytomic has no data for that country and language yet.
- A competitor with `state` `analysing` or `waits_for_refresh` has no data yet, and `failed` means its analysis loaded nothing: name it in one line. A part in `notLoaded` failed at the last refresh and shows older data: say so.

## Workflow 1: Competitor report

Use the `get_search_competitors` result. Call the list tools only for more depth.

1. **Head to head.** One table: the site (`owner`) and each competitor. Columns: estimated visits a month (`summary.visits`), keywords on page 1 (`keywordsPage1`), keywords in the top 100 (`keywordsTop100`), Domain Rating, shared keywords (`sharedKeywords`). Sort by visits. Under it, the 12-month trend of each (`history`): the first month, the last month, and the direction. A null month has no data.
2. **What each competitor does.** For each competitor: its top keywords (`summary.topKeywords`) and its top 3 pages (`topPages`). Name what type each page is from its URL: free tool, guide, comparison, list, home page. Say what the pages have in common, for example "2 of its 3 top pages are free tools". When `changes` is not null, give the biggest changes since the refresh before: new pages, keywords won and lost, the change in visits.
3. **Where you are close.** `behind.count` keywords where a competitor is in the top 3 and the site is at positions 4 to 30. Show `behind.top`: the keyword, its searches a month, the site's page and position (`ownerRankSource`: `search_console` is the real average of the last 28 days; `estimate` is a DataForSEO estimate), and the competitor's page and position. These are the fastest wins: improve the site's page. When `keytomicPost` is not null, the page is a Keytomic post that `content-optimizer` can improve.
4. **What they rank for and you do not.** `keywordGap.count` keywords. From `keywordGap.top`, show the keywords that fit the site's offer. Leave out (and say how many you left out):
   - keywords with a competitor's brand or product name in them, also when `isBrand` is false (the brand filter does not find every one)
   - navigational or off-topic searches that the site's buyers do not make, even with high searches
   Mark keywords with difficulty 33 or less as easy, and `inCalendar: true` as planned already.
5. **Links and AI.** When the user wants the full picture: `get_backlinks` (default summary) gives `summary.gaps.byCompetitor`, the linking sites each competitor has and the site does not. It counts the backlink gap competitors (`competitorDomains`), which can differ from the Tracked Competitors. When AI Visibility is set up, the `get_visibility_report` summary gives the competitor share in AI answers (`competitorShare`). Name a competitor that leads in both.
6. **How to beat them.** At most 5 actions, strongest first. Each names the evidence (a number above) and the skill that does it:
   - a page at positions 4 to 30 → improve it with `content-optimizer`
   - a gap keyword that fits → plan an article with `content-planner`
   - a competitor page type that wins (such as free tools) → plan the same type, better
   - a link gap → `backlinks`
   - a weak AI share → `ai-visibility`

## Workflow 2: Detail reads

- **All Keyword Gap rows.** `list_keyword_gap`, most competitor visits first, 50 rows a call by default (`rowLimit` up to 200). Page with `startRow` and `nextStartRow`; `total` counts every row. Filters: `competitor` (one Tracked Competitor), `easyOnly` (difficulty 33 or less), `includeBrand` (also the competitors' brand searches). Read one page at a time; do not read every page unless the user asks.
- **All Where you are behind rows.** `list_keywords_behind`. A keyword where Search Console puts the site at or above the competitor is left out.
- **All top pages of one competitor.** `list_competitor_top_pages` with its `domain`, most estimated visits first. The list can have 100 pages: show the top 10, grouped by page type, with the keyword that brings the most visits (`mainKeyword`). `mainKeyword.ownerPage1Rank` is the site's rank when it is on page 1.

## Workflow 3: Plan from the gaps

When the user picks keywords to target:

1. Show the chosen keywords with their searches a month, difficulty and the competitor that ranks.
2. Tell the user that each keyword becomes one calendar topic, one a day on the site's automation days, and that the topics need articles left this month or Article Credits. Get a yes.
3. Call `add_keywords_to_calendar` with `startDay` (tomorrow in UTC or later) and each keyword with its `searchVolume` and `difficulty` from the gap row, unchanged. Leave out `searchTrend`: the gap rows do not have it, so the topic shows no search demand chart. A keyword with a null `searchVolume` cannot be added. This uses no keyword search.
4. When the result lists collisions, nothing was added. Show the collisions. Call again with `allowCannibalization: true` only after the user agrees.

For a "Where you are behind" keyword, use `content-optimizer` on the site's page, not a new article: a second page on the same keyword competes with the first.

## Workflow 4: Change the Tracked Competitors

`add` in `get_search_competitors` has `maxTracked` (the most competitors), `additionsLeft` (additions this month that Keytomic analyses at once), `knownCompetitors` (from the brand profile) and `suggestions` (sites that share keywords with the site, with `sharedKeywords` and `avgPosition`).

- **Pick a competitor.** A good Search Competitor sells to the same buyers and ranks for the same keywords. A large publisher or a general tool site in `suggestions` shares keywords but is not a business competitor: say so before the user adds it.
- **Add.** Tell the user what will change, and that Keytomic pays for the analysis. Get a yes, then call `add_search_competitor`. `outcome`: `analysing` (Keytomic reads its data now), `saved_data` (a removed competitor comes back with its saved data) or `waits_for_refresh` (its data comes on `nextRefreshOn`).
- **Remove.** Get a yes, then call `remove_search_competitor`. Its saved data stays, so adding it again brings the data back.

These are not the backlink gap competitors (`backlinks` skill) or the brand profile competitors (`workspace-setup` skill). If the user says "add a competitor", ask which list.

## Do not

- Fabricate visits, keyword counts, ranks or Domain Ratings
- Give visits with decimals or as exact numbers: they are estimates
- Recommend a competitor's brand keywords as targets
- Recommend a new article for a keyword where the site already has a page at positions 4 to 30
- Call `add_search_competitor` or `remove_search_competitor` without a yes
- Copy a competitor's page: plan a better page in new words

## Errors

- `trialing` → Search Competitors starts after the workspace's first payment. Tell the user, then stop.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- `not_started` → there is no analysis yet, or the first one still runs. Read `get_search_competitors` for the `searchCompetitorsUrl` and give it.
- `limit_reached` → the site tracks `maxTracked` competitors already. Ask which one to remove first.
- `duplicate_domain` → the domain is a Tracked Competitor already.
- `own_domain` → the domain is the site itself.
- `not_tracked` → the domain is not a Tracked Competitor, or (for `list_competitor_top_pages`) it has no data yet. Read `get_search_competitors` again.
- `invalid_domain` → ask the user for a domain like `rival.com`.
- `usage_limit_reached` or `insufficient_credits` (from `add_keywords_to_calendar`) → give `limitName` and what is left, then stop adding.
- `brand_profile_incomplete` (from `add_keywords_to_calendar`) → the brand profile needs more fields first (`workspace-setup` skill).
- `market_not_supported` → Keytomic has no data for the brand profile's country and language.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `permission_denied` → the user's role cannot change this site. Tell the user to ask a workspace owner.
- Never offer a plan upgrade or billing link.

## Related

- `content-optimizer` — improve the site's page for a keyword where a competitor is just ahead
- `content-planner` — plan articles for the gap keywords
- `backlinks` — the links competitors have and the site does not
- `ai-visibility` — competitor share in AI answers
- `site-performance` — check the rankings after the changes
