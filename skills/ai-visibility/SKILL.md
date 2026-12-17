---
name: ai-visibility
description: >-
  Track how AI platforms such as ChatGPT, Perplexity, Gemini, and Copilot mention
  the brand, with Keytomic AI Visibility. Use when the user asks whether AI search
  mentions their brand, about their AI visibility or share of voice against
  competitors, which sources AI answers cite, the prompts Keytomic tracks, wants
  to set up AI Visibility, change its prompts or settings, run a manual check,
  or read the latest AI visibility report.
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

Call `list_sites`. Never show a projectId, promptId, or checkId.

## Workflow 1: Read the current state

Call `get_visibility`. Without `sections` it returns `overview`: the settings, the plan limits, the setup status, and the next scheduled check.

Add `sections` for more detail:

```
Section       → what it returns
├── check     → the check overview: observations needed, used and left, canStart, blockedReason, latestCheck (no results; read them with get_visibility_report and latestCheck: true)
├── prompts   → the active and saved prompts
└── suggestions → prompts the setup discovered but not yet activated
```

## Workflow 2: Set up AI Visibility

If AI Visibility is not set up, call `start_visibility_setup`. It researches the site and saves Suggested prompts. Keytomic pays for it. It activates no prompts and starts no check.

After the setup, follow it with `get_visibility` including `sections: ["overview", "suggestions"]` to show the user the suggested prompts. The user then decides which to activate.

## Workflow 3: Read a report

Call `get_visibility_report`. Without `sections` it returns `summary` only; ask for a list section only when the question needs it.

```
Section  → what it returns
├── summary (default) → the metrics with their change, the score on each AI platform, the competitor
│                       share, mention and citation counts, opportunities, filterOptions
├── trend   → the visibility of each check
├── topics  → the visibility of each topic on each AI platform
├── sources → the top cited domains, pages, and sites (limit rows each, default 20) with totals
├── answers → the AI answers that match the filters: 25 a call (rowLimit), next with startRow = nextStartRow
└── actions → the Action items: open, In progress, and Done actions, hidden ones by reason, stats
```

- Date range: the last 28 days by default. `latestCheck: true` reads the days of the latest check instead and returns the check with its status; do not send dates with it. A check that still runs gives a partial result: say so.
- One prompt's answers: `promptId`, with only `startDate` and `endDate`.
- `actions` reads no report. Like the Action items tab, it first brings the actions up to date with the newest check; it makes no AI call and spends no credits. When Action items are off, it has an `error` and the other sections still return.

Name the date range and AI platforms. The report counts only the answers of the AI platforms that the plan gives the site, and leaves out older answers of an AI platform that the plan no longer has. Give the brand's visibility score and its change, the score on each platform, the competitor share, and, when asked, the top cited sources and the open Action items. Give the `visibilityUrl` link.

## Workflow 4: Manage prompts

```
Action                           → Tool + rules
├── Add prompts                  → add_visibility_prompts (show change, get yes)
├── Edit a prompt's text or state → update_visibility_prompt (show change, get yes)
│   A text edit of an Active prompt can create a new promptId — use the result's promptId after
└── Change run days or platforms  → update_visibility_settings (send every setting; show change, get yes)
```

## Workflow 5: Run a check now

Call `start_visibility_check` without `confirm` first. It returns a plan: how many observations the check needs and how many remain this month. Show the plan. Call again with `confirm: true` only after the user agrees.

A check runs in the background. Read results later with `get_visibility` and `get_visibility_report`.

When the schedule runs checks automatically, a user can only start the first check of a site. For subsequent manual checks, give the user `nextRunAt`.

## Do not

- Call `start_visibility_check` with `confirm: true` without showing the plan first
- Activate or change prompts without showing the change and getting a yes
- Fabricate visibility scores, platform ranks, or source domains
- Promise that published content will improve AI visibility — say it may improve it

## Errors

- `feature_disabled` → AI Visibility is not available on this plan. Tell the user, then stop.
- `check_running` → a check is in progress; prompts cannot change until it ends.
- `active_prompt_limit_reached`, `saved_prompt_limit_reached`, `tier_limit_exceeded` → give the limit from the overview section, then stop.
- `setup_branded_limit_exceeded` → too many prompts name the brand. Ask the user which to keep.
- `prompt_duplicate` → the market already has this text; skip it.
- `manual_check_not_allowed` → the schedule runs checks; give the user `nextRunAt`.
- `insufficient_capacity` → give observations remaining, then stop.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- Never offer a plan upgrade or billing link.

## Related

- `content-gap` — write content that answers the AI prompts where the brand is missing
- `reddit-opportunities` — engage in the conversations AI platforms surface
- `workspace-setup` — edit the brand profile and competitors that AI Visibility tracks
- `site-performance` — combine AI visibility data with organic search rankings
