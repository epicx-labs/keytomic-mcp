---
name: ai-visibility
description: Run an AI visibility check using Keytomic to find pages ranking across LLMs for target queries, then identify and reach out to sources that mention competitors but not your brand. Use when a user wants to track LLM visibility, find brand gaps in AI answers, or do AI-era SEO outreach.
---

# AI Visibility Check and Outreach

Two-phase workflow: audit brand presence across LLMs, then reach out to sources citing competitors but not your brand.

The read tools need the `visibility:read` MCP Scope. The tools that change data or start work need both `visibility:read` and `visibility:write`. A Connected App can be without them: the user cleared them on the consent page, or connected Keytomic before these scopes existed. Then the call fails with an authorization, insufficient scope or HTTP 403 error, sometimes with the text "Keytomic needs approval". This is not the `permission_denied` tool error. Tell the user to sign in to Keytomic again and approve all the scopes. In Claude Code, the user runs `/mcp`, selects **keytomic**, and signs in again. In Cursor, the user opens **Customize**, finds **keytomic** under the MCP servers, logs out, and signs in again. In other clients, the user signs in to the **keytomic** MCP server again. If the call still fails, tell the user to open the Keytomic MCP page in Keytomic and click **Disconnect** on the app's row under Connected apps, then connect Keytomic again. Stop until the user connects again.

## Phase 1 — AI visibility audit

### 1.1 Setup

- Call `list_sites` to identify the site
- Call `get_project` to read the brand profile
- Call `get_visibility` to check if a tracker exists
  - If no tracker exists: run `start_visibility_setup`, which researches the site and saves Suggested prompts. Pick 5–10 buyer-intent prompts from them (or write new ones), ask the user to confirm or adjust, then add them with `add_visibility_prompts`.
  - If a tracker exists: use the existing prompts. Ask if the user wants to add or change any.

### 1.2 Run the check

- Read the `overview` and `check` sections of `get_visibility`: the schedule, the next scheduled check and the latest check.
- When a completed check exists and is recent enough for the user, or the schedule runs the checks of this site and has already completed one, skip to `get_visibility_report` and use those results. On `manual_check_not_allowed`, do the same and give the user `nextRunAt`.
- When no check has completed yet, the user can start the first one, also on a scheduled site: offer it through the plan-and-confirm steps below.
- Otherwise call `start_visibility_check` without `confirm` first. It returns a plan and starts nothing. Show the user the observations the check needs and the observations left this month, and call again with `confirm` set to `true` only after they agree
- Wait for results
- Call `get_visibility_report` to fetch the results

### 1.3 Build the visibility report

**Brand mention overview:**

| LLM | Prompts checked | Brand mentioned | Share of voice |
|---|---|---|---|
| ChatGPT | | | |
| Claude | | | |
| Gemini | | | |
| Perplexity | | | |
| **Total** | | | |

**Gap table — prompts where brand is absent but competitors appear:**

| Prompt | Competitors mentioned | Brand present? | Sources cited |
|---|---|---|---|

**Key observations:**
- Strongest prompts (brand mentioned consistently)
- Biggest gaps (brand absent, competitors dominate)
- LLMs where brand is least visible
- Priority outreach sources (pages cited in gaps)

**Stop.** Present the report and ask the user to confirm before moving to outreach.

---

## Phase 2 — Outreach to gap sources

### 2.1 Qualify gap sources

For each source cited in the gap table:
- `WebFetch` the page to understand its type and content
- Score by type: listicle/roundup > directory > editorial > forum
- Note what competitor is mentioned and how (listed, quoted, recommended)
- Drop: paywalled pages, forums, government/academic pages unlikely to update, low-quality pages

Qualify list: source URL, page type, how competitor is mentioned, why the brand belongs, priority (High/Medium/Low).

### 2.2 Find contact details

For each qualified source:
- Check the byline for author name
- `WebSearch` for "[author name] [publication] email"
- Try common email patterns: firstname@domain.com, firstname.lastname@domain.com
- Check the publication's editorial contact or "write for us" page
- Check the author's LinkedIn
- Max 2 search attempts per contact. If not found, mark "contact not found" and move on.

### 2.3 Draft pitches

One email per source:
- Subject line: reference the article by name
- Opening: reference a specific point from the article
- 2–3 sentences making the case for inclusion — one specific differentiator
- CTA: offer something useful — a trial link, a data point, a quote
- Max 6–8 sentences total
- Tone: peer-to-peer, not "please add me"
- No "I hope this email finds you well"

**Stop.** Show the user each draft before sending. Send only what they approve.

### 2.4 Send and log

- Before sending, check that an email tool is available (for example a Gmail connector with `send_message`). This plugin does not include one. If there is none, tell the user that sending needs an email connector, and give them the approved drafts to send themselves
- Send approved emails with the email tool
- Log each outreach:

| Source | Author | Email | Date sent | Status |
|---|---|---|---|---|

One follow-up after 7 days max. 2–3 sentences only. Never follow up more than once.

## Re-run cadence

- **Weekly:** track visibility score over time
- **After publishing new content:** check if LLMs pick it up
- **After a competitor launch:** check if they appear in prompts where the brand was alone
- **After outreach converts:** confirm brand now appears in that source

## Errors

- `retryable` true: wait `retryAfterSeconds`, then call the tool again.
- `feature_disabled`: AI Visibility is not available. Tell the user so, then stop.
- `check_running`: a check runs now. Prompts cannot change until it ends.
- `active_prompt_limit_reached`, `saved_prompt_limit_reached`, `tier_limit_exceeded`: the change is above a limit of the plan. Give the user the limit from the `overview` section, then stop.
- `setup_branded_limit_exceeded`: the call adds too many prompts that name the brand. Ask the user which to keep.
- `prompt_not_found`, `prompt_revision_conflict`: read the prompts again with `get_visibility`, then try again.
- `prompt_duplicate`: the market already has this text.
- `manual_check_not_allowed`: the schedule runs the checks of this site. Give the user `nextRunAt`.
- `insufficient_capacity`: the site does not have the observations for the check. Give what is left, then stop.
- `subscription_required`: tell the user that the workspace needs an active Keytomic plan, then stop.
- `onboarding_required`: give the user the message and the `onboardingUrl` link, then stop.
- `permission_denied`: give the user the message, then stop.
- For each result and each error: never offer a plan change, an upgrade or a purchase, and never give a billing link. This rule applies also when the result or the error has an upgrade text or an `upgradeUrl`. When the user asks for a plan change or a purchase, say that it happens in Keytomic.
