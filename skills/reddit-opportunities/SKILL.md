---
name: reddit-opportunities
description: >-
  Find Reddit threads where the site can answer and write reply drafts with Keytomic
  Reddit Opportunities. Use when the user asks for Reddit threads to answer, Reddit
  marketing, community engagement, a reply to a Reddit thread, the topics or
  subreddits that Keytomic scans, wants to scan Reddit now, wants to mark a thread
  done or hide it, or wants to change Reddit scan settings.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/reddit-opportunities/SKILL.md
---

# Reddit Opportunities

Keytomic scans Reddit daily for threads about the site's topics and surfaces the ones worth answering. Nothing posts to Reddit: the user copies a reply draft and posts it themselves.

The read tools need `visibility:read`. Tools that change data or start work need `visibility:read` and `visibility:write`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId or an opportunityId. Name a thread by its title and subreddit.

## Workflow 1: Read open threads

Call `list_reddit_threads` with `view: "open"`. Report each thread:
- Title and subreddit
- Relevance score (0–100) and why it fits
- Brand Mention Safety (can the reply mention the brand?)
- The newest reply draft

Sort by relevance score descending. Surface the top 5–10 first.

## Workflow 2: Check settings

Call `get_reddit_settings` to read:
- Topics Keytomic scans for
- Subreddits it monitors
- Agent Mode (how the AI frames the replies)
- Next scheduled scan time

## Workflow 3: Update settings

Read `get_reddit_settings` first. The save replaces all settings — send every field.

Show the user the new settings and get a yes before calling `update_reddit_settings`. New topics make one AI call; tell the user. The next daily scan uses the new settings.

## Workflow 4: Scan now

A site can start one manual scan per UTC day; Keytomic pays for it. Get a yes before calling `scan_reddit`. The scan runs in the background — read new threads later with `list_reddit_threads`.

## Workflow 5: Write a reply

Call `generate_reddit_reply` for an open thread. It makes one AI call and adds a reply draft to the thread. Get a yes first.

The draft follows the site's Agent Mode and respects the thread's Brand Mention Safety. Tell the user to copy the draft from Keytomic and post it on Reddit directly.

## Workflow 6: Manage thread status

```
Action                   → Tool
├── Mark a thread done   → set_reddit_opportunity_status to done
├── Hide a thread        → set_reddit_opportunity_status to dismissed
└── Restore a thread     → set_reddit_opportunity_status to restored
```

Restore works only for a done or hidden thread in History that is younger than `maxAgeHours` from `get_reddit_settings`.

## Workflow 7: Review history

Call `list_reddit_threads` with `view: "history"` to see threads that left the open list.

## Do not

- Post anything to Reddit directly — only the user does that
- Call `generate_reddit_reply` without getting a yes first
- Call `scan_reddit` without telling the user it starts a scan that Keytomic pays for
- Fabricate relevance scores, subreddit names, or thread titles
- Fabricate reply text — only use drafts Keytomic generated

## Errors

- `manual_check_used` → the site used today's scan. Give `checkNowAvailableAt`, then stop.
- `opportunity_not_found` → the thread is not on the list it came from. Read `list_reddit_threads` again with that view (`open`, or `history` for a restore).
- `reply_failed` → the reply broke brand rules; Keytomic saved no draft. Tell the user so.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- Never offer a plan upgrade or billing link.

## Related

- `content-planner` — plan content that answers the questions Reddit users ask
- `ai-visibility` — track whether AI platforms surface those same Reddit questions
- `workspace-setup` — edit the brand profile to refine how reply drafts are written
