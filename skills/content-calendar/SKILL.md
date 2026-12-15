---
name: content-calendar
description: >-
  Plan and manage a Keytomic site's content calendar: research keywords, add and
  edit topics, start a calendar run, write articles on demand, read and edit
  article text, and generate hero images. Use when the user asks what articles
  are planned or scheduled, wants keyword ideas with search volume, wants to add,
  move or edit topics, wants to start a calendar run or follow one in progress,
  wants an article written now, wants to read or edit a draft, wants a new hero
  image, or asks about article SEO fields.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/content-calendar/SKILL.md
---

# Content Calendar

Plan, write, and manage articles on a Keytomic content calendar. The daily automation writes and publishes articles on their scheduled days; this skill lets you plan the calendar, trigger articles on demand, and edit drafts directly.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId, topicId, or runId. Name a topic by its title and scheduled day. The read tools need the `content:read` MCP scope. The tools that change data need both `content:read` and `content:write`. If a call fails with an authorization or scope error, tell the user to sign in to the keytomic MCP server again and approve all scopes.

## Workflow 1: Read the calendar

```
The user asks for                     → Tool
├── A day, week, or month's topics    → list_calendar_topics with from and to (UTC, both included)
├── All topics including unscheduled  → list_calendar_topics (no dates); page with startRow / nextStartRow
└── One topic in full                 → list_calendar_topics with topicId
```

Report each topic: title, primary keyword with volume, scheduled day, review status, whether the article is written or published.

When the workspace can open only some topics for now, the content tools return only those and a `lockedTopicCount`. Say how many topics are locked for now. Never offer a plan upgrade or billing link.

## Workflow 2: Research keywords

Before calling `search_keywords`, check `get_project` with `sections: ["keywordSearches"]` tell the user how many searches remain and that each call uses 1 monthly search, which all members of the site share, and get a yes.

Call `search_keywords` with the seed keyword. Report the seed keyword and each related keyword with its `searchVolume`, `difficulty`, `searchTrend`, and CPC. Keywords with no search volume are reference-only.

## Workflow 3: Add topics to the calendar

```
Action                                 → Tool + rules
├── Add keywords from a search result  → add_keywords_to_calendar
│   Send each keyword with its searchVolume, difficulty, and searchTrend from search_keywords unchanged
├── Add a topic from a user-written title → create_calendar_topic (uses 1 keyword search)
└── Move or edit a topic's fields      → update_calendar_topic (show changes, get yes first)
```

Before `add_keywords_to_calendar` or `create_calendar_topic`, tell the user what the call uses and get a yes. Both need articles left this month, or Article Credits, for the new topics. `create_calendar_topic` also uses 1 monthly keyword search: read `get_project` with `sections: ["keywordSearches"]` first and say how many remain. `add_keywords_to_calendar` uses no keyword search.

If `add_keywords_to_calendar` or `create_calendar_topic` returns collisions, nothing was added. Show the collisions. Call again with `allowCannibalization: true` only after the user agrees.

## Workflow 4: Start a calendar run

Call `start_content_calendar` without `confirm` first — it returns a plan and starts nothing. Show the plan to the user. Call again with `confirm: true` only after the user agrees.

After the run starts, follow it with `get_content_calendar_progress` until it ends. Report each stage: status, summary, topic count, and the message Keytomic shows when it stops.

## Workflow 5: Write an article now

Call `generate_article` without `confirm` first. It returns a plan: credits needed, keyword, word count estimate. Show the plan. Call again with `confirm: true` (and `useArticleCredit: true` when the plan uses an Article Credit) only after the user agrees.

After the article starts, follow the topic with `list_calendar_topics` and its `topicId`, then read the article with `get_draft`.

## Workflow 6: Read and edit an article

```
Action                                 → Tool + rules
├── Read the article text              → get_draft (returns Markdown, SEO fields, hero image, publication status)
├── Edit specific text                 → update_draft with contentEdits
│   Each edit: find (copied exactly from the Markdown) + replace
│   Read get_draft first if the Markdown is not in this chat
├── Full rewrite                       → update_draft with contentMarkdown
│   Read get_draft just before — contentMarkdown replaces the whole text; last save wins
│   Keep each [[youtube:ID]] token and each image URL that stays in the article
├── Edit SEO title / description / slug → update_draft with the specific field
├── Edit structured data (JSON-LD)     → get_draft with structuredData, then update_draft with structuredDataEdit
└── New hero image                     → generate_hero_image with creativeDirection and exclusions
    Call without confirm first; show the plan; call with confirm: true after yes
```

Before any edit: show the user the exact fields and new values, get a yes. Keep each `[[youtube:ID]]` token and each image URL that stays in the article: the save removes an image whose URL is no longer in the text. Check `canEdit` in `get_draft` before editing — false means this connection cannot save edits. Tell the user so.

After editing a published article: tell the user the live page does not change until the article is published again (use the `publishing` skill). One exception: only WordPress gets structured data from Keytomic, and a `structuredDataEdit` save can also send it to the live WordPress post. `liveUpdate` from `get_draft` tells when. That send needs the `content:publish` scope and the user's publish permission; without them, the edit saves and goes out with the next publish. When the save will reach the live post, tell the user before you ask for the yes. When `seoPluginCanOverride` is true, an SEO plugin on the site can show its own schema, so never tell the user that the live page shows Keytomic's structured data.

## Workflow 7: Hero image

Call `generate_hero_image` without `confirm` first. The plan shows credits needed (1 Blog Hero Credit per image). Show the plan and get a yes. If the call times out, read the article with `get_draft` before calling again — the image can still finish, and a second call uses a second credit. When the result is `generated_not_attached`, the credit is used and the image is in the Image Studio Media Library: tell the user to attach it in Content Studio. Do not call again.

## The report

- Topics: sorted by scheduled day. Title, primary keyword with volume, review status, written/published state.
- Calendar run: status, each stage summary, topic count, stop message.
- Article: title, primary keyword, day, author, SEO title and description, word count, publication status, published URL, `contentStudioUrl` link.
- After an edit: what changed and what paid calls used. For remaining credits, read `get_project` with `sections: ["usage"]` or `sections: ["keywordSearches"]`.

## Errors

- `draft_not_found` → the topic has no article yet. Read the topic with `list_calendar_topics` and its `topicId`; offer `generate_article`.
- `edit_text_not_found` → the `find` text is not in the article. Nothing was saved. Read the article with `get_draft`, copy the text exactly, resend the edits.
- `edit_text_ambiguous` → the `find` text appears more than once. Add more surrounding text, then resend.
- `usage_limit_reached` → give `limitName`, used/limit, and `resetsAt`. Stop calls that use that limit.
- `insufficient_credits` → give `limitName` and credits remaining. Stop.
- `brand_profile_incomplete` → offer to fill missing fields with `update_brand_profile` after the user's yes.
- `active_run_exists` → follow it with `get_content_calendar_progress`.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- Scope/auth error → tell the user to sign in to keytomic MCP again and approve all scopes.
- Never offer a plan upgrade or billing link.

## Do not

- Run `search_keywords` without telling the user it uses a monthly credit
- Call `generate_article` or `start_content_calendar` with `confirm: true` without showing the plan first
- Send both `contentEdits` and `contentMarkdown` in the same `update_draft` call
- Fabricate article text, keyword volumes, or credit counts
- Tell the user an edit to a published article is live before it is published again with the `publishing` skill. The one exception is a `structuredDataEdit` that `liveUpdate` sends to the live WordPress post

## Related

- `keyword-research` — deeper keyword research outside the content calendar
- `content-gap` — plan what topics to add to the calendar
- `publishing` — publish a written article to the connected CMS
- `on-page-seo` — optimize the article's title, structure, and on-page elements
- `blog-refresher` — update an existing article that is declining in search
