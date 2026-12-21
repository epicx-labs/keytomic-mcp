---
name: reddit-opportunities
description: >-
  Find Reddit threads where the site can answer, work through them one at a
  time, and write reply drafts with Keytomic Reddit Opportunities. Use when the
  user asks for Reddit threads to answer, Reddit marketing, community
  engagement, a reply to a Reddit thread, how their Reddit replies perform, the
  topics or subreddits that Keytomic scans, wants to scan Reddit now, wants to
  mark a thread done or hide it, or wants to change Reddit scan settings.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/reddit-opportunities/SKILL.md
---

# Reddit Opportunities

Keytomic scans Reddit daily for threads about the site's topics and keeps the ones worth answering. Nothing posts to Reddit: the user copies a reply draft and posts it.

The read tools need `visibility:read`. Tools that change data or start work need `visibility:read` and `visibility:write`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId or an opportunityId. Name a thread by its title and subreddit.

## What a thread row says

`list_reddit_threads` with `view: "open"` gives, for each thread:

- `relevanceScore` (0 to 100) and `fitReason`: how well the thread fits the site, and why.
- `brandMentionSafety`: `safe_to_mention`, `mention_carefully` or `do_not_mention`. It says whether a reply can name the brand.
- `searchTopic`: the Reddit Search Topic that found the thread. Null when the topic was removed.
- `redditResultRank`: the place of the thread among the Reddit results of the scan's Google search for that topic, from 1. That search was limited to reddit.com and to recent posts, so this is **not** a Google position. Use it only to compare threads of the same topic: a lower number came earlier among the Reddit results. Never write "ranks #N on Google".
- `publishedAt`: the post date, often null. `createdAt` is when Keytomic found the thread. When `publishedAt` is null, say "found on" the `createdAt` date, not "posted on".
- `replyDraft`: the newest Reply Draft, or null.

## Workflow 1: Answer threads, one at a time

1. Call `list_reddit_threads` with `view: "open"`. Sort by `relevanceScore` (highest first), then by `brandMentionSafety` (`safe_to_mention` first), then by `redditResultRank` (lowest first).
2. Show the top 5 as a short table: title, subreddit, relevance, mention safety, search topic.
3. Show the first thread: why it fits, the mention safety and what it means for the reply, the topic, and the `permalink`.
4. Ask the user what to do: write a reply draft (Workflow 2), skip it, or hide it (`set_reddit_opportunity_status` with `dismissed`, after the user picks it).
5. After the user posts a reply on Reddit, ask whether to mark the thread done. On a yes, call `set_reddit_opportunity_status` with `done`. Then go to the next thread.
6. At the end, give a short summary: threads answered, skipped and hidden in this conversation.

Threads leave the open list after `maxAgeHours` (`get_reddit_settings`). Say so when the user wants to answer later.

## Workflow 2: Write a reply

Call `generate_reddit_reply` for an open thread. It makes one AI call and adds a Reply Draft to the thread. Get a yes first.

The draft follows the site's Agent Mode and the thread's Brand Mention Safety. Show the draft. Tell the user to copy it from Keytomic and post it on Reddit, and to read the thread rules of the subreddit before posting.

`reply_failed` → Keytomic saved no draft: the reply was empty, too long, or named the brand on a `do_not_mention` thread. Tell the user, and ask before one more try. Do not write your own reply text in its place.

## Workflow 3: How the replies perform

Call `list_reddit_threads` with `view: "history"`. Report `outcomeCounts` (replied, done, hidden, not_answered) as "replied N of M threads in History". Do not give it as a percent: the Reddit page can count it another way. `foundByDay` shows how many threads the scans found each day; it counts UTC days, so it can differ from the page by a day.

Many `not_answered` threads → the user lets threads expire: suggest a fixed time each week to work through the open list (Workflow 1). Many hidden threads → the topics may be too wide: suggest a settings change (Workflow 5).

To find one thread, filter with `outcome` or `search`, and page with `cursor` and `nextCursor`.

## Workflow 4: Read the settings

Call `get_reddit_settings` for:
- the topics Keytomic scans for (empty until the first scan makes them from the brand profile)
- the subreddit filter (empty: all subreddits)
- the Agent Mode: `founder` or `user`, the voice of the replies
- the last scan, `nextCheckAt` (the next daily scan) and `checkNowAvailableAt`

## Workflow 5: Change the settings

Read `get_reddit_settings` first. The save replaces all settings: send every field.

Show the user the new settings and get a yes before calling `update_reddit_settings`. Topics that are new to the site make one AI call: tell the user. The next daily scan uses the new settings.

Good topics are the problems the site's buyers ask about, not the brand name. A topic that finds threads with low relevance is too wide.

## Workflow 6: Scan now

A site can start one manual scan per UTC day, and Keytomic pays for it. Get a yes before calling `scan_reddit`. The scan runs in the background: read the new threads later with `list_reddit_threads`.

## Workflow 7: Change a thread status

```
Action                   → Tool
├── Mark a thread done   → set_reddit_opportunity_status with done
├── Hide a thread        → set_reddit_opportunity_status with dismissed
└── Restore a thread     → set_reddit_opportunity_status with restored
```

Get a yes before each status change. Restore works only for a done or hidden thread in History that is younger than `maxAgeHours`; `restorable` in History says which.

## Do not

- Post anything to Reddit: only the user does that
- Call `generate_reddit_reply` without a yes
- Call `scan_reddit` without a yes: it starts a scan that Keytomic pays for
- Change a thread status without a yes
- Call `redditResultRank` a Google position
- Fabricate relevance scores, subreddit names, thread titles or post dates
- Fabricate reply text: use only drafts that Keytomic generated

## Errors

- `manual_check_used` → the site used today's scan. Give `checkNowAvailableAt`, then stop.
- `opportunity_not_found` → the thread is not on the list it came from. Read `list_reddit_threads` again with that view (`open`, or `history` for a restore).
- `reply_failed` → Keytomic saved no draft (Workflow 2). Tell the user so.
- `brand_profile_review_required` → the owner must confirm the brand profile first: give the `brandProfileUrl`, then stop.
- `scan_in_progress` → a scan is running. Read `list_reddit_threads` after it ends.
- `opportunity_too_old` → the thread is older than `maxAgeHours` and cannot go back on the open list. Tell the user.
- `topic_limit_exceeded` → too many topics. Ask the user which `topicLimit` topics to keep.
- `subreddit_invalid` → a subreddit name is not valid. Ask for names such as r/smallbusiness.
- `invalid_arguments` → `outcome`, `search` and `cursor` work only with `view: "history"`.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- `permission_denied` → the user's role cannot change this site. Tell the user to ask a workspace owner.
- Never offer a plan upgrade or billing link.

## Related

- `content-planner` — plan articles that answer the questions Reddit users ask
- `ai-visibility` — check whether AI answers cite Reddit threads on the same topics
- `workspace-setup` — edit the brand profile to change how reply drafts are written
