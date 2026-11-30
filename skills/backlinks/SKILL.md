---
name: backlinks
description: Run a backlink gap analysis using Keytomic — find domains linking to competitors but not to your site, qualify them, find contact details, and send personalised outreach pitches. Use when a user wants to build backlinks, close a competitor link gap, or find new link opportunities.
---

# Backlink Check and Outreach

Two-phase workflow: find domains linking to competitors but not to your site, then reach out with personalised pitches.

`get_backlinks` needs the `visibility:read` MCP Scope. `set_backlink_competitors` needs both `visibility:read` and `visibility:write`. A Connected App can be without them: the user cleared them on the consent page, or connected Keytomic before these scopes existed. Then the call fails with an authorization, insufficient scope or HTTP 403 error, sometimes with the text "Keytomic needs approval". This is not the `permission_denied` tool error. Tell the user to sign in to Keytomic again and approve all the scopes. In Claude Code, the user runs `/mcp`, selects **keytomic**, and signs in again. In Cursor, the user opens **Customize**, finds **keytomic** under the MCP servers, logs out, and signs in again. In other clients, the user signs in to the **keytomic** MCP server again. If the call still fails, tell the user to open the Keytomic MCP page in Keytomic and click **Disconnect** on the app's row under Connected apps, then connect Keytomic again. Stop until the user connects again.

## Phase 1 — Backlink gap analysis

### 1.1 Setup

- Call `list_sites` to identify the site
- Call `get_project` to read the brand profile
- Call `get_backlinks` and read `competitorDomains`
  - If the list is empty or wrong: confirm 3–5 competitor domains with the user (or infer from the brand profile). Show the full new list and get a yes, then save it with `set_backlink_competitors` (it replaces the list, max 10 domains). The gaps of a new competitor show after the next view of the Backlinks page, so give the user the `backlinksUrl` and stop until they have opened it.

### 1.2 Pull backlink data

- Call `get_backlinks`. It reads the saved report only and spends no credits. Say when the data was read (`fetchedAt`).
- If no report is saved, give the user the `backlinksUrl` and stop. The Backlinks page reads the data when the user opens it.

### 1.3 Find the gap

Keytomic already computes the gap: the backlink gaps in `get_backlinks` are the pages that link to a competitor but not to the site, one page per linking site, each with an outreach draft. Use that list. Drop any domain that also appears in the site's own backlinks.

### 1.4 Qualify gap domains

For each gap domain:
- `WebFetch` the linking page
- Score by type: listicle/roundup > directory/resource page > editorial > forum
- Score by relevance: does the page cover the site's topic?
- Score by quality: real publication? (Spam domains, link farms → drop)
- Note what the competitor is listed for and whether the site could fit

Priority scoring:
- **High:** listicle/roundup, relevant topic, real publication
- **Medium:** directory or resource page, relevant topic
- **Low:** editorial, loosely relevant, contact hard to find

### Phase 1 output

Gap table sorted by priority:

| Domain | Linking page | Page type | Competitor(s) listed | Why we belong | Priority |
|---|---|---|---|---|---|

**Stop.** Present the gap table and ask for confirmation before starting outreach.

---

## Phase 2 — Outreach

### 2.1 Find contact details

For each approved gap domain:
- Check the linking page for an author byline
- `WebSearch` for "[author name] [publication] email"
- Try email patterns: firstname@domain.com, firstname.lastname@domain.com, hello@domain.com, editor@domain.com
- Check the publication's "contact", "write for us", or "editorial" page
- Check LinkedIn for the author
- Max 2 search attempts. If not found, mark "contact not found" and move on.

### 2.2 Research the page before writing

Re-read the linking page. Note: the article's angle, what the competitor is praised for, what the site does better or differently, and whether there's a specific gap the site could fill.

### 2.3 Draft the pitch

One email per domain:
- Subject: reference the article title by name
- Opening: reference a specific point from the article
- 2–3 sentences making the case for inclusion: one concrete differentiator, one reason it helps their readers
- CTA: offer something useful — a trial, a data point, a quote, a comparison
- Max 6–8 sentences
- Tone: peer-to-peer
- No "I hope this email finds you well", no "quick question"

**Stop.** Show the user each draft before sending. Send only what they approve.

### 2.4 Send and log

- Before sending, check that an email tool is available (for example a Gmail connector with `send_message`). This plugin does not include one. If there is none, tell the user that sending needs an email connector, and give them the approved drafts to send themselves
- Send approved emails with the email tool
- Log each outreach:

| Domain | Page | Author | Email | Date sent | Status |
|---|---|---|---|---|---|

**Follow-up:** one follow-up after 7 days. 2–3 sentences only. Never follow up more than once.

## Re-run cadence

- **Monthly:** refresh the gap list as competitors earn new links
- **After publishing a linkable asset:** target pages covering that specific topic immediately
- **After competitor press coverage:** add the new publication to the outreach queue
- **After a link goes live:** update the log, re-check the domain for other opportunities

## Errors

- `retryable` true: wait `retryAfterSeconds`, then call the tool again.
- `invalid_domains`: a value is not a domain. Ask the user for a domain such as `rival.com`.
- `too_many_competitors`: the list has more than 10 domains. Ask the user which to keep.
- `subscription_required`: tell the user that the workspace needs an active Keytomic plan, then stop.
- `onboarding_required`: give the user the message and the `onboardingUrl` link, then stop.
- `permission_denied`: give the user the message, then stop.
- For each result and each error: never offer a plan change, an upgrade or a purchase, and never give a billing link. This rule applies also when the result or the error has an upgrade text or an `upgradeUrl`. When the user asks for a plan change or a purchase, say that it happens in Keytomic.
