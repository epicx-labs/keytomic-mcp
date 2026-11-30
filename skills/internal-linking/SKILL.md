---
name: internal-linking
description: Fix a site's internal link structure using Keytomic — money pages, hub→child downward links, child→hub upward links with correct anchors, and sibling cross-links. Use when a Keytomic user wants to audit and repair their internal linking in one go.
---

# Internal Linking with Keytomic

Fix a site's entire internal link structure in one workflow. Any Keytomic user can run this skill to audit and repair money page coverage, hub→child links, child→hub anchor links, and sibling cross-links.

`list_calendar_topics` and `get_draft` need the `content:read` MCP Scope. `update_draft` needs both `content:read` and `content:write`, and `publish_draft` needs `content:publish` and `content:read`. A Connected App can be without them: the user cleared them on the consent page, or connected Keytomic before these scopes existed. Then the call fails with an authorization, insufficient scope or HTTP 403 error, sometimes with the text "Keytomic needs approval". This is not the `permission_denied` tool error. Tell the user to sign in to Keytomic again and approve all the scopes. In Claude Code, the user runs `/mcp`, selects **keytomic**, and signs in again. In Cursor, the user opens **Customize**, finds **keytomic** under the MCP servers, logs out, and signs in again. In other clients, the user signs in to the **keytomic** MCP server again. If the call still fails, tell the user to open the Keytomic MCP page in Keytomic and click **Disconnect** on the app's row under Connected apps, then connect Keytomic again. Stop until the user connects again.

## The 4 rules this skill enforces

1. Every money page must have ≥3 in-body inbound links from other pages
2. Every hub page must link downward to each of its live child pages in the body
3. Every child page must link upward to its hub using the target keyword (or a close variation) as anchor text
4. Siblings within a cluster cross-link each other where the audience overlaps — minimum 3 cross-links per cluster

## Phase 0 — Setup

- Call `list_sites` to identify the site
- Call `get_project` to read the brand profile and understand the site structure
- Ask the user to confirm or share their cluster plan (hub pages + child pages per cluster) if not already known. If they have a doc or sheet, read it. If not, infer from the site's navigation and published pages.

## Phase 1 — Money page health check

**Goal:** Protect the pages that drive revenue before touching anything else.

1. Identify all money pages (high-intent, commercial pages: pricing, feature pages, landing pages, comparison pages, solution pages). Ask the user to confirm the list if unclear.
2. For each money page, count in-body inbound links from other published pages, using the latest finished Website Audit:
   - Call `list_audits` and take the newest completed audit. If there is none, or it is older than the latest content changes, ask the user before starting one with `start_audit`, then follow it with `watch_audit`.
   - Page through `list_audit_links` (internal links only) and count the distinct source pages that link to each money page.
   - Do not count nav or footer links. A link with the same target and anchor on most of the pages is likely site chrome: open two or three of those source pages and check where it sits. Exclude it only when it is in the nav, header, sidebar or footer, and keep it when it is in the body text.
3. Classify each money page:
   - **Orphan (critical):** 0–2 inbound body links → must fix
   - **Underlinked:** 3–9 inbound body links → improve
   - **Healthy:** 10+ inbound body links → protect, don't remove

Present a money page health table:

| Page | URL | Inbound body links | Status |
|---|---|---|---|

**Stop here.** Ask the user to confirm before proceeding to Phase 2.

## Phase 2 — Hub and child structure audit

**Goal:** Map every cluster and find every gap in the hub↔child link network.

Audit the live pages, not the drafts: a draft can have edits that are not published yet. Use the internal links of the Website Audit from Phase 1 (`list_audit_links`, source page → target URL with anchor text). Use `get_draft` only in Phase 3, to prepare an approved edit. If a page is newer than the audit, ask the user before starting a new one with `start_audit`.

For each cluster:

### 2a — Downward links (hub → child)
- Read the hub's outgoing links from the audit
- Confirm the hub body-links to every live child page
- Flag any child the hub does not link to

### 2b — Upward links (child → hub)
- Read each child's outgoing links from the audit
- Confirm each child links back to its hub in the body
- Confirm the anchor text is the target keyword or a close variation (not "click here", not bare URLs, not "read more")
- Flag weak or missing anchors

### 2c — Sibling cross-links
- Within each cluster, identify children whose audiences overlap
- Confirm at least 3 sibling cross-links exist per cluster
- Flag missing sibling links

Present the full gap table:

| Page | URL | Expected link to | Direction | Anchor needed | Status |
|---|---|---|---|---|---|

**Stop here.** Ask the user to confirm the gap table before fixing anything.

## Phase 3 — Fix gaps

For each gap, in order (money pages first, then hubs, then children, then siblings):

1. `get_draft` — fetch the current draft. A published article can have saved edits that are not live yet, and a publish sends all of them. Before you edit, compare the draft text with the live page at its published URL. If they differ in anything other than the link to add, list those differences and ask the user whether to publish them with the fix or to leave this page as a manual item
2. If the draft already has the link the gap needs, skip steps 3 to 5 and go to step 6 to publish it.
3. Find the best paragraph to insert the link naturally (near a relevant mention, or add a contextual sentence)
4. Add one sentence with the keyword as anchor text — minimum change, no rewrites
5. `update_draft` — save the change
6. Publish the change the way the publishing skill does: read the `destinations` section of `get_project`, tell the user the article, the destination and mode `publish` (live), and get a yes. Call `publish_draft` with mode `publish` and no `confirm`: it returns a plan and sends nothing. Show the plan, and call again with `confirm` set to `true` only after the user agrees.

Count a fix only when `publish_draft` returns status `published`, or `get_publication_status` shows the publication `succeeded`. Then re-fetch each page and confirm the link is live. If a page cannot be edited via Keytomic, flag it as a manual item for the user.

## Phase 4 — Final report

| Metric | Count |
|---|---|
| Money page gaps fixed | |
| Hub → child gaps fixed | |
| Child → hub gaps fixed | |
| Sibling gaps fixed | |
| Manual items remaining | |

List any manual items with what needs to be done and where.

## Errors

- `retryable` true: wait `retryAfterSeconds`, then call the tool again.
- `draft_not_found`: Keytomic cannot find the article now. Read the topic again with `list_calendar_topics` and its `topicId`.
- `topic_not_in_plan`: the topic is locked for now. Tell the user so.
- `article_slug_taken`: another article of the site uses the slug. Ask the user for a different slug.
- `draft_not_publishable`: the article has no title, slug, text or valid image URL yet. Offer to edit it with `update_draft`.
- `publication_in_progress`: a publish of this article to this destination has not ended. Read `get_publication_status` before you try again.
- `publish_failed`: the destination did not confirm the publish, so the article may or may not be there. Give the user the `fixUrl`, and read `get_publication_status` before you try again.
- `draft_replaced_by_refresh`: the site shows a refreshed version of the article. Give the user the message, then stop.
- `usage_limit_reached`: the site used all its daily publishes. Give `limitName`, what was used of `limit`, and `resetsAt` when the error has it. Then stop the publishes.
- `subscription_required`: tell the user that the workspace needs an active Keytomic plan, then stop.
- `onboarding_required`: give the user the message and the `onboardingUrl` link, then stop.
- `permission_denied`: give the user the message, then stop.
- For each result and each error: never offer a plan change, an upgrade or a purchase, and never give a billing link. This rule applies also when the result or the error has an upgrade text or an `upgradeUrl`. When the user asks for a plan change or a purchase, say that it happens in Keytomic.
- Any other error: tell the user what it says. Before a next step that starts work, ask the user.
