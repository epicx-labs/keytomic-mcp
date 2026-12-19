---
name: backlinks
description: >-
  Read a site's backlinks, anchor text distribution, domain authority, broken
  links, and backlink gaps from Keytomic. Use when the user asks which sites link
  to them, about anchor text, broken or new backlinks, link authority or spam
  scores, which sites link to a competitor but not to them, link building targets,
  outreach opportunities, or wants to change their backlink competitor list.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/backlinks/SKILL.md
---

# Backlinks

Read the site's backlink profile and competitor gap list. `get_backlinks` needs `visibility:read`. `set_backlink_competitors` needs `visibility:read` and `visibility:write`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId.

## Workflow 1: Read the backlink profile

Call `get_backlinks`. It reads saved data and uses no credits. `fetchedAt` says when Keytomic last updated it.

If no report is saved yet, give the user the `backlinksUrl`. The Backlinks page reads the data when the user opens it.

Report the profile:
- **Backlinks**: the referring page URL, anchor text, domain authority (0–100), dofollow/nofollow, spam score, and whether the link is broken or new.
- **Gaps**: pages that link to a competitor but not to the site, with the outreach draft Keytomic generated.
- **Data age**: when `fetchedAt` was.

## Workflow 2: Analyze the profile

```
User asks about              → surface from the data
├── Best links               → sort by domain authority descending; flag dofollow
├── Broken links             → filter broken: true; fix or reclaim these first
├── Spam links               → spam score above 60 in links, plus extraToxicLinks (toxic links of a large site that are not in links)
├── New links                → filter new: true; acknowledge or build on these
├── Anchor text distribution → group by anchor, count; flag over-optimized exact-match anchors
└── Link gaps                → list competitor gap pages with their outreach drafts
```

A null spam score means DataForSEO has no score: call the link unverified, not clean. `linkChecks` tells what a browser found on each checked link's page: leave links marked `page_gone` or `not_on_page` out of a disavow list. When `totalBacklinks` is above the saved links, `extraNewLinks` also has new links that are not in `links`.

For the gap list: each row shows the competitor page that is linked, the domain, and the outreach draft. Tell the user the gaps update after the next time the Backlinks page is opened.

## Workflow 3: Update competitor list

The backlink gap list compares the site against up to 10 competitor domains.

1. Read the current list from `competitorDomains` in `get_backlinks`.
2. Show the user the full new list (not just the change). Get a yes.
3. Call `set_backlink_competitors`. It replaces the list — send every domain the list must have. An empty list clears it.
4. Tell the user that gaps for new competitors appear after the next Backlinks page view.

## Do not

- Fabricate domain authority scores, traffic, or spam scores
- Use `set_backlink_competitors` with more than 10 domains (the tool rejects it)
- Send a partial competitor list — the call replaces the whole list
- Recommend disavowing a link without noting the spam score and checking the context first

## Errors

- `invalid_domains` → a value is not a valid domain. Ask the user for a domain like `rival.com`.
- `too_many_competitors` → more than 10 domains. Ask the user which to keep.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- Never offer a plan upgrade or billing link.

## Related

- `content-gap` — write content that earns contextual backlinks for target topics
- `internal-linking` — distribute the equity from high-authority inbound links across the site
- `website-audit` — check if any inbound links land on broken or redirected pages
- `site-performance` — correlate link acquisition with ranking improvements
