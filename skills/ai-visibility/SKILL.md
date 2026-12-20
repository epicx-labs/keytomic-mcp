---
name: ai-visibility
description: >-
  Track how AI platforms such as ChatGPT, Perplexity, Gemini, Claude, and Google
  AI Mode mention the brand, with Keytomic AI Visibility. Use when the user asks
  whether AI search mentions their brand, about their AI visibility or share of
  voice against competitors, which sources AI answers cite, which prompts are
  weak, the AI Visibility Action items, wants to set up AI Visibility, change
  its prompts or settings, run a manual check, or read the latest AI
  visibility report.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/ai-visibility/SKILL.md
---

# AI Visibility

Keytomic asks AI platforms the questions buyers ask (the prompts) and tracks whether the answers mention the brand or its competitors. This is the AI Visibility page in tool form.

Read tools need `visibility:read`. Tools that change data or start a check need `visibility:read` and `visibility:write`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Do this before any other work on a Keytomic site. Call `list_sites`, then `get_project` with the default sections for that site. If the cmsIntegration step is not completed, also request the `destinations` section: it has the publishing link (`connectUrl` when there is none, or the `fixUrl` of a destination that needs attention). Check these 5 required items:

```
Required item            → Done when
├── Brand profile review → setup.steps item brandProfileReview is completed
├── Publishing           → setup.steps item cmsIntegration is completed, or the destinations
│   destination              section has a destination that needs attention
├── Search Console       → integrations search_console is connected or needs_attention
├── Google Analytics     → integrations google_analytics is connected or needs_attention
└── Bing Webmaster       → integrations bing_webmaster is connected or needs_attention
```

- All 5 done: say nothing about setup.
- One or more missing: your first reply is only a short list of the missing items, each with its link (`connectUrl`, `fixUrl`, or the brand profile link) and one line on what this request loses without it. Ask the user to connect them now or to continue without them, and wait for the answer. Do not do the request in the same reply.
- The choice to continue holds for this conversation; do not ask again in it. If the user wants the guided setup, follow the `workspace-setup` skill when it is available, then come back to this request.
- Only the workspace owner can connect items; no tool connects anything. A `needs_attention` item does not block: mention it one time with its link.

## Setup

Call `list_sites`. Never show a projectId, promptId, checkId, or entityId as text; the `visibilityUrl` link is fine. If the user has more than one site, ask which one.

## Pick the workflow

```
The user says                                        → Workflow
├── "how is my AI visibility", "do AI tools mention
│   us", or no detail                                → Workflow 1: Report of the latest check
├── "set up AI Visibility", "add / change / pause
│   prompts", "which prompts are weak"               → Workflow 2: Prompts
├── a trend, a topic, more sources, the answers,
│   one prompt, or a filter (platform, intent,
│   competitor, outcome, dates)                      → Workflow 3: Detail reads
├── "change the run days / platforms"                → Workflow 4: Settings
└── "run a check now"                                → Workflow 5: Run a check
```

## Workflow 1: Report of the latest check

Make 3 calls:

1. `get_visibility` with `sections: ["overview", "prompts"]` and `promptState: "active"`: the setup status, the AI platforms, `nextRunAt`, and the Active prompts. If the setup is not `completed` or no prompt is Active, say so and go to Workflow 2.
2. `get_visibility_report` with `latestCheck: true`, `sections: ["summary", "sources", "actions"]`, and `limit: 5`. `no_check` → no check has run yet: give `nextRunAt`, offer Workflow 5, and stop.
3. `get_visibility_report` with `latestCheck: true`, `sections: ["answers"]`, `outcomes: ["mentioned"]`, and `rowLimit: 100`; while `nextStartRow` is not null, call again with `startRow: nextStartRow`. Weak prompts are the Active prompts whose `promptId` is in no row: no AI platform mentioned the brand for them in this check. Skip this call while the check is not `completed`: the prompts it has not asked yet would look weak.

Do not ask for `trend` or `topics` here: they are large, and with `latestCheck` the trend has one check only. Do not read the `check` section of `get_visibility`: it can call DataForSEO.

### Rules

- **Values.** Each `value` is already a percentage (0–100). Give "n of m" only for `primaryVisibility`, `citationCoverage`, the platform bars, and the source rows; for other metrics give the value only, because their n of m does not always give the value. Visibility counts only the successful answers of organic prompts (branded prompts are left out), so its m can be smaller than `promptCount` × platforms; say so in one line. A metric whose `state` is not `available` is "not measured". With `latestCheck`, the change compares one day with the day before and is usually null: leave the change out and do not say "no earlier data".
- **The check.** Name the check day from `latestCheck.startedAt` and its AI platforms. `status` not `completed` → say the results are partial and leave out the weak prompts. `failedResponses` above 0 → say how many answers failed, and that a prompt with failed answers can look weak.
- **Platforms.** One bar for each row of `platformScorecards`, by `visibility.value`, highest first.
- **Competitor share.** Each row of `competitorShare`: `appearances` of `mentionDenominator`, highest first, the brand (`isTargetBrand`) marked. Rows with 0 appearances go in one line under the chart. Round each bar to the nearest block.
- **Sources.** The top 5 rows of `sources.domains`, in their order, each with its `citation` value and n of m ("Cited in") and its `relationship`: owned, `approved_competitor` → competitor, `third_party` → third party. Then `sources.totals`.
- **Weak prompts.** List them by topic, at most 10, then the count of the rest. Say that one check is a small sample. A branded prompt (`type` branded) that is weak is the first to name. A prompt added or edited after the check (an edit makes a new promptId) has no answers yet: do not call it weak. Do not use `actions.stats.notNamedPrompts` for this count: it counts in another way.
- **Action items.** The `actions` section brings the Action items up to date with the newest check each time it is read (no AI call, no credits). Show `stats` (open, high impact, in progress, done) and the first 5 rows of `open` by `rank`, each with its `tool`, impact, `pageUrl` (the page to change or the site to ask), and prompts. Name the `inProgress` actions in one line. `actions.error` → leave the section out. `hidden` → one line with each count and reason: `platform_off` (the AI platform is off in the settings), `plan_changed` (out of the plan), `prompt_inactive`, `competitor_removed`, `market_changed`.

### Next steps

At most 5: first the open Action items by `rank`, then, if a slot is left, one weak prompt that no Action item names. Map each action by its `tool` only:

```
tool             → Next step
├── content_refresh → refresh the article at pageUrl (content-optimizer skill)
├── own_page        → improve the page at pageUrl (content-optimizer skill)
├── calendar        → write a new article for its prompts (content-planner skill)
├── outreach        → ask the site at pageUrl to name the brand; no tool sends it
├── reddit          → join the Reddit threads on its prompts (reddit-opportunities skill)
├── brand_profile   → change the brand profile (workspace-setup skill)
└── ai_crawl_health,
    review_site, or
    another value   → give the action and the visibilityUrl: it is done on the AI Visibility page
```

A weak prompt with no Action item → write content that answers it (content-planner skill). Say that content may improve AI visibility; never promise it.

### Layout

Use Markdown and Unicode charts in code blocks, so it reads well in every client. Bars: `█` blocks, 20 for the largest row; a row above 0 gets at least 1 block.

````
## AI Visibility · <site> · check of <day>
<n> prompts on <platforms>. Visibility <value>% (<n> of <m>); share of voice <value>%;
cited in <value>% of answers.

### By AI platform
```
Claude          ████████████████████  15.8%  3 of 19
Google AI Mode  █████████████         10.5%  2 of 19
Perplexity                             0.0%  0 of 19
```

### Who AI names (answers that mention each brand)
```
Semrush         ████████████████████  63 of 95
Keytomic ◀      ██                     7 of 95
```

### Top sources in AI answers
| Domain | Cited in | Type |

### Weak prompts (no mention in this check)

### Action items · <open> open, <high> high impact
| # | Action (tool) | Page or target | Impact | For prompts |

### What to do next
1. …

Next scheduled check: <nextRunAt>. Open the AI Visibility page: <visibilityUrl>
````

## Workflow 2: Prompts

Read `references/visibility-prompts.md` in this skill folder and follow it. It covers the setup (prompt discovery), the pick and edit of prompts, the branded limit, the cost, and weak prompts.

## Workflow 3: Detail reads

Call `get_visibility_report` with only the sections the question needs. The default range is the last 28 days to today; `latestCheck: true` reads the days of the latest check instead (do not send dates with it; it needs a section other than `actions`).

```
Section  → what it returns
├── summary (default) → the metrics with their change, the scorecards, competitorShare,
│                       mentionCitation, opportunities, filterOptions
├── trend   → the visibility of each check (use a date range, not latestCheck)
├── topics  → the visibility of each topic on each platform; show only rows whose state is available
├── sources → the top cited domains, pages, and sites (limit rows each, default 20), totals
├── answers → the AI answers that match the filters: 25 a call (rowLimit, up to 100),
│             next with startRow = nextStartRow
└── actions → the Action items (see Workflow 1)
```

- Filters: `platforms`, `intents`, `topics`, `outcomes`, `promptType`, `approvedCompetitorIds` (the entityId of filterOptions.competitors), `locales`. Take the values from `filterOptions` of the summary: when the user names a topic or competitor, read `summary` first (or in the same call) to match the exact value.
- Name the range in the answer. For a trend, use a date range that covers the checks (not `latestCheck`). The trend has a row for every brand, platform, and series of each check (about 3 KB a check; 2 months is about 200 KB): use at most the last 28 days unless the user asks for more, and then warn it is large. Use the `trend` rows of series `mention` where `isTargetBrand` is true; for each `checkId`, add the numerators and the denominators of its platforms. Show one sparkline of the brand's visibility for each check (`▁▂▃▄▅▆▇█`, scaled from the lowest to the highest check), then the highest and lowest check. When the AI platforms of the checks differ, say so: those checks are not directly comparable.
- One prompt: `promptId` from the prompts section of `get_visibility`, with only `startDate` and `endDate`.
- The report counts only the AI platforms of the plan, and leaves out older answers of a platform the plan no longer has. Name the date range and the platforms.

## Workflow 4: Settings

Read `get_visibility` overview first: `settings` (enabledPlatforms, runDays) and `limits` (`allowedPlatforms`, `maxRunDays`). The run days set the scheduled checks; `schedule.days` is the server job, not the site's days. Scheduled checks run only when `nextRunAt` is set. Before a save, do not promise scheduled checks; after the save, read the overview again and report `nextRunAt` as it is. When it is null, say that no check is scheduled and count no scheduled checks in the cost. `update_visibility_settings` replaces the settings: send `enabledPlatforms` and `runDays` with every value they must have (1 to 3 UTC run days, such as `["mon", "thu"]`). Before the save, check each platform is in `allowedPlatforms` and the run days are at most `maxRunDays`: when the change goes over, say so and ask which day to drop or which platform to leave out; never send a save that goes over. Cost: each check uses Active prompts × platforms observations, and each run day adds about 4 checks a month. For the observations left this month, call `start_visibility_check` without `confirm` (it starts nothing). Show the change and the cost, get a yes, save, and read again. `tier_limit_exceeded` → give the limit from the overview.

## Workflow 5: Run a check

1. Call `start_visibility_check` without `confirm`. It returns the plan and starts nothing.
2. Show the plan in words: `usesExtraRun` true → the check uses one Extra Run (a Keytomic grant) and no observations, with `extraRunsLeft` (say when it is the last one); otherwise the observations it needs and the observations left this month. `canStart` false → say why in words (for `manual_check_not_allowed`: no Extra Run is left and the schedule runs the checks; give `nextRunAt`), and do not call with `confirm`.
3. Call again with `confirm: true` only after the user agrees. The check runs in the background; read the results later with Workflow 1.

## Do not

- Call `start_visibility_check` with `confirm: true` without showing the plan first
- Activate, edit, pause, or archive a prompt, or save settings, without showing the change and getting a yes
- Fabricate visibility scores, platform ranks, competitor counts, or source domains
- Promise that published content will improve AI visibility — say it may improve it
- Read `trend` or `topics` for the default report, or the `check` section for any reason

## Errors

- `feature_disabled` → AI Visibility is off in this deployment. Tell the user, then stop.
- `brand_profile_review_required` → the owner completes the brand profile review first; give `profileUrl` from `get_project`.
- `check_running` → a check runs now; prompts cannot change, and a new check cannot start, until it ends.
- `active_prompt_limit_reached` → the plan's Active limit is reached; offer to pause a prompt.
- `saved_prompt_limit_reached`, `tier_limit_exceeded` → give the limit from the overview.
- `setup_branded_limit_exceeded` → too many prompts name the brand; ask which one to keep.
- `prompt_duplicate`, `prompt_revision_conflict`, `prompt_not_found` → read the prompts again and ask.
- `manual_check_not_allowed` → give `nextRunAt`. `insufficient_capacity` → give the observations left.
- `no_check` → no check has run yet: give `nextRunAt`, or offer Workflow 5.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- Never offer a plan upgrade or billing link.

## Related

- `content-planner` — plan and write content that answers the prompts where the brand is missing
- `content-optimizer`, `content-planner` — do the Action items
- `reddit-opportunities` — join the conversations AI platforms cite
- `workspace-setup` — edit the brand profile and competitors that AI Visibility tracks
- `site-performance` — AI visibility next to Google Search and GA4
