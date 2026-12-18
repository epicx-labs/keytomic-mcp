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

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId, promptId, checkId, or entityId. If the user has more than one site, ask which one.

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
2. `get_visibility_report` with `latestCheck: true`, `sections: ["summary", "sources", "actions"]`, and `limit: 5`.
3. `get_visibility_report` with `latestCheck: true`, `sections: ["answers"]`, `outcomes: ["mentioned"]`, and `rowLimit: 100`. Weak prompts are the Active prompts whose `promptId` is in no row: no AI platform mentioned the brand for them in this check.

Do not ask for `trend` or `topics` here: they are large, and with `latestCheck` the trend has one check only. Do not read the `check` section of `get_visibility`: it can call DataForSEO.

### Rules

- **Values.** Each `value` is already a percentage (0–100). Give the numerator and denominator with it ("7.4%, 7 of 95"). A metric whose `state` is not `available` is "not measured". `change` null → "no earlier data to compare".
- **The check.** Name the check day from `latestCheck.startedAt` and its AI platforms. `status` not `completed` → say the results are partial. `failedResponses` above 0 → say how many answers failed.
- **Platforms.** One bar for each row of `platformScorecards`, by `visibility.value`, highest first.
- **Competitor share.** Each row of `competitorShare`: `appearances` of `mentionDenominator`, highest first, the brand (`isTargetBrand`) marked. Rows with 0 appearances go in one line under the chart.
- **Sources.** The top 5 of `sources.domains`, with `retrieval.value` and its numerator and denominator, and `relationship` (owned, competitor, or third party). Then `sources.totals`.
- **Weak prompts.** List them by topic, at most 10, then the count of the rest. Say that one check is a small sample. A branded prompt (`type` branded) that is weak is the first to name.
- **Action items.** The `actions` section brings the Action items up to date with the newest check each time it is read (no AI call, no credits). Show `stats` (open, high impact, in progress, done) and the first 5 open actions by `rank`, each with its `tool`, impact, and target. `actions.error` → leave the section out. `hidden` → one line with the reason and count.

### Next steps

At most 5, from the open Action items by `rank`. Map each `tool` to the work:

```
tool             → Next step
├── content_refresh → refresh the page at pageUrl (blog-refresher skill)
├── own_page        → improve the page at pageUrl (on-page-seo skill)
├── calendar        → write a new article on the prompt (content-calendar skill)
├── outreach        → ask the site at pageUrl to name the brand; no tool sends it
└── rule no_page    → write a page that answers the prompt (content-gap skill)
```

For weak prompts with no Action item, suggest content that answers the prompt. Say that content may improve AI visibility; never promise it.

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

### Top cited sources
| Domain | Cited in | Type |

### Weak prompts (no mention in this check)

### Action items · <open> open, <high> high impact
| # | Action | Impact | For prompts |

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

- Filters: `platforms`, `intents`, `topics`, `outcomes`, `promptType`, `approvedCompetitorIds` (the entityId of filterOptions.competitors), `locales`. Take the values from `filterOptions`.
- One prompt: `promptId` from the prompts section of `get_visibility`, with only `startDate` and `endDate`.
- The report counts only the AI platforms of the plan, and leaves out older answers of a platform the plan no longer has. Name the date range and the platforms.

## Workflow 4: Settings

Read `get_visibility` overview first: the settings and the limits of the plan. `update_visibility_settings` replaces the settings: send every AI platform and every run day it must have (1 to 3 UTC run days, such as `["mon", "thu"]`), within the limits. More platforms use more observations in each check (Active prompts × platforms). Show the change, get a yes, save, and read again. `tier_limit_exceeded` → give the limit from the overview.

## Workflow 5: Run a check

1. Call `start_visibility_check` without `confirm`. It returns the plan and starts nothing.
2. Show the plan: the observations the check needs and the observations left this month, or, while the schedule runs the checks, `usesExtraRun` and `extraRunsLeft` (an Extra Run is a Keytomic grant and uses no observations). `canStart` false → give `blockedReason`; for `manual_check_not_allowed`, give `nextRunAt`.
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
- `check_running` → a check runs now; prompts cannot change until it ends.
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

- `content-gap` — write content that answers the prompts where the brand is missing
- `blog-refresher`, `on-page-seo`, `content-calendar` — do the Action items
- `reddit-opportunities` — join the conversations AI platforms cite
- `workspace-setup` — edit the brand profile and competitors that AI Visibility tracks
- `site-performance` — AI visibility next to Google Search and GA4
