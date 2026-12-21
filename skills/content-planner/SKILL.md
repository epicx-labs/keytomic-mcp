---
name: content-planner
description: >-
  Plan and write a Keytomic site's content: find what to publish next from
  keyword gaps and AI search gaps, research keywords with search volume and
  difficulty, add and edit calendar topics, start a calendar run, write
  articles now, read and edit article text, and generate hero images. Use when
  the user asks what to write or publish next, what topics are missing, what
  queries to target, for keyword ideas, search volume, keyword difficulty or
  topic clusters, what ChatGPT or Perplexity does not mention the brand for,
  what articles are
  planned or scheduled, wants to add, move or edit topics, wants to start a
  calendar run or follow one, wants an article written now, wants to read or
  edit a draft, wants a new hero image, or asks about article SEO fields.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/content-planner/SKILL.md
---

# Content Planner

Decide what the site publishes next, put it on the Keytomic content calendar, and write it. The daily automation writes and publishes articles on their scheduled days; this skill plans the calendar, writes articles on demand, and edits drafts. Each paid call and each edit waits for the user's yes.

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

Call `list_sites`; if the user has more than one site, ask which one. Never show a projectId, topicId, or runId. Name a topic by its title and scheduled day. The read tools need the `content:read` MCP scope. The tools that change data need both `content:read` and `content:write`. If a call fails with an authorization or scope error, tell the user to sign in to the Keytomic MCP server again and approve all scopes.

When the workspace can open only some topics for now, the content tools return only those and a `lockedTopicCount`. Say how many topics are locked for now. Never offer a plan upgrade or billing link.

## Pick the work

```
User asks
├── What to write next, missing topics, AI search gaps ─→ Workflow 1
├── Keyword ideas, search volume, what to rank for ─────→ Workflow 2
├── What is planned or scheduled ──────────────────────→ Workflow 3
├── Add, move, or edit topics ─────────────────────────→ Workflow 4
├── Start a calendar run, or follow one ───────────────→ Workflow 5
├── Write an article now ──────────────────────────────→ Workflow 6
├── Read or edit an article ───────────────────────────→ Workflow 7
└── A new hero image ──────────────────────────────────→ Workflow 8
```

## Keyword searches

`search_keywords` and `create_calendar_topic` each use 1 monthly keyword search, which all members of the site share. Before them, read `get_project` with `sections: ["keywordSearches"]`, tell the user how many calls the plan needs (1 per seed keyword) and how many searches remain, and get a yes. `add_keywords_to_calendar` uses no keyword search.

Each `search_keywords` call takes one seed keyword; do not join several terms into one seed. The related keywords in the result cover the close variants. `searchTrend` is the monthly trend series, not a label: call a keyword rising, stable or declining from that series (for example, the last 3 months against the 3 before), and say that the label is derived. Keywords with no search volume are reference-only.

## Workflow 1: What to write next

Find the content the site should publish next: queries the site does not rank for, and prompts where AI platforms do not mention the brand. Do not write articles in this workflow: build the plan, get approval, then queue it.

**Step 1: Site context.** Call `get_project` with `sections: ["profile"]` for the niche, audience, offer, and competitor domains.

**Step 2: Existing content.** Call `list_calendar_topics` without dates and page with `startRow` until `nextStartRow` is empty. Note the primary keywords and scheduled days. Do not propose content that already exists or is planned.

**Step 3: Keyword gaps.** Call `search_keywords` (see Keyword searches) for each seed the user cares about, or for 3–5 seeds from the brand profile. Leave out keywords the site already ranks in positions 1–5 for (`get_search_insight` with `kind: top_rankings`) and keywords that planned topics cover. Pick the best gaps: difficulty ≤ 50, search volume ≥ 100, rising or stable trend.

**Step 4: AI visibility gaps.** When AI Visibility is set up, call `get_visibility` with `sections: ["overview", "prompts"]` for the tracked prompts (it has no mention data), then `get_visibility_report` for the last 30 days. Find the prompts where the brand has no mention or low visibility, and the competitor cited most on each. When it is not set up, say so, offer the `ai-visibility` skill to set it up, and skip this step.

**Step 5: Cluster.** Group the gaps by search intent. One cluster is one piece of content. For each cluster, decide:

```
Action
├── new      → no page covers this intent; write a new article
├── rewrite  → a page covers it weakly; update that article in place
└── merge    → two weak pages overlap; fold them into one URL
```

Prefer rewrite or merge over a near-duplicate new article. Cap the batch at **5 items**; keep the rest for the next batch.

**Step 6: Approval.** Show the plan and wait:

```markdown
# Content plan
Site: <domain> | Date: <date>
Keyword searches used: <n> | Remaining: <n>
AI prompts with low or no brand visibility: <n> of <n tracked>

| Cluster | Intent | Action | Suggested title | Priority | Source |
| --- | --- | --- | --- | --- | --- |
| "how to X" | informational | new | How to X in 2026 | high | keyword gap, vol 800 diff 25 |
| "best X for Y" | commercial | new | Best X for Y | high | AI visibility gap |
```

Name cannibalization risks (two clusters with near-identical intent). List editorial listicles the brand is missing from (from the AI visibility sources) for outreach after the content is live.

**Step 7: Queue.** After the yes:
- Each `new` item → `add_keywords_to_calendar` (Workflow 4) with the `searchVolume`, `difficulty`, and `searchTrend` that `search_keywords` returned in Step 3. Do not search again. Only for a keyword with no values yet, search it (see Keyword searches).
- Each `rewrite` item → do not change its topic or start a new article (a topic with an article gives `topic_has_article`). Improve the existing article with the `content-optimizer` skill when it is available, else with Workflow 7.
- Each `merge` item → pick the stronger URL, fold the useful content of the weaker page into it, and tell the user to 301 the weaker URL in their CMS or server; no tool makes a redirect.

Then offer to write the `new` articles now (Workflow 6) or to leave them for the daily automation.

## Workflow 2: Keyword research

Map seed keywords to a ranked target list.

**Step 1: Expand each seed** into close variants, modifier combinations (best, top, how to, what is, vs, alternative, free, pricing, a year or a city), and long-tail questions. Group them by intent: `informational` (how to, what is, guide), `commercial` (best, vs, review, alternative), `transactional` (buy, pricing, free trial, sign up), `navigational` (brand + feature).

**Step 2: Pull the data** with `search_keywords` (see Keyword searches). Report each keyword with its `searchVolume`, `difficulty`, `searchTrend`, and CPC.

**Step 3: Score.**

```
Score components
├── difficulty <= 30: +3 · 31–60: +1 · > 60: –1
├── trend rising: +2 · stable: 0 · declining: –1
├── intent commercial or transactional: +2 · informational: +1
└── searchVolume > 1,000: +2 · 100–1,000: +1 · < 100: 0
```

Leave out keywords the site already ranks in positions 1–3 for (`get_search_insight` with `kind: top_rankings`), keywords with difficulty > 70 when the site has a low domain rating, keywords whose intent does not match the site's goal, and a competitor's brand queries.

**Step 4: Shortlist.** Show 10–20 targets by cluster, highest score first: keyword, volume, difficulty, trend, page type (new post, landing page, or an existing page to update), and a one-line angle. When you work in the site's repository, also save the map to `seo/keyword-map.csv`. Then offer to add the chosen keywords to the calendar (Workflow 4).

## Workflow 3: Read the calendar

```
The user asks for                     → Tool
├── A day, week, or month's topics    → list_calendar_topics with from and to (UTC, both included)
├── All topics including unscheduled  → list_calendar_topics (no dates); page with startRow / nextStartRow
└── One topic in full                 → list_calendar_topics with topicId
```

Report each topic sorted by scheduled day: title, primary keyword with volume, scheduled day, review status, and whether the article is written or published.

## Workflow 4: Add and edit topics

```
Action                                    → Tool + rules
├── Add keywords from a search result     → add_keywords_to_calendar
│   Send each keyword with its searchVolume, difficulty, and searchTrend from search_keywords unchanged
├── Add a topic from a user-written title → create_calendar_topic (uses 1 keyword search)
└── Move or edit a topic's fields         → update_calendar_topic (show the changes, get a yes first)
```

Before `add_keywords_to_calendar` or `create_calendar_topic`, tell the user what the call uses and get a yes. Both need articles left this month, or Article Credits, for the new topics.

If `add_keywords_to_calendar` or `create_calendar_topic` returns collisions, nothing was added. Show the collisions. Call again with `allowCannibalization: true` only after the user agrees.

## Workflow 5: Start a calendar run

Call `start_content_calendar` without `confirm` first: it returns a plan and starts nothing. Show the plan. Call again with `confirm: true` only after the user agrees.

After the run starts, follow it with `get_content_calendar_progress` until it ends. Report each stage: status, summary, topic count, and the message Keytomic shows when it stops.

## Workflow 6: Write an article now

Call `generate_article` without `confirm` first. It returns a plan: credits needed, keyword, word count estimate. Show the plan. Call again with `confirm: true` (and `useArticleCredit: true` when the plan uses an Article Credit) only after the user agrees.

After the article starts, follow the topic with `list_calendar_topics` and its `topicId`, then read the article with `get_draft`.

## Workflow 7: Read and edit an article

```
Action                                 → Tool + rules
├── Read the article text              → get_draft (returns Markdown, SEO fields, hero image, publication status)
├── Edit specific text                 → update_draft with contentEdits
│   Each edit: find (copied exactly from the Markdown) + replace
│   Read get_draft first if the Markdown is not in this chat
├── Full rewrite                       → update_draft with contentMarkdown
│   Read get_draft just before — contentMarkdown replaces the whole text; last save wins
├── Edit SEO title / description / slug → update_draft with the specific field
└── Edit structured data (JSON-LD)     → get_draft with structuredData, then update_draft with structuredDataEdit
```

To improve an article against the top Google results, add links, or publish it, use the `content-optimizer` skill when it is available.

Before any edit: show the user the exact fields and new values, and get a yes. Keep each `[[youtube:ID]]` token and each image URL that stays in the article: the save removes an image whose URL is no longer in the text. Check `canEdit` in `get_draft` before editing; false means this connection cannot save edits. Tell the user so.

After editing a published article: tell the user the live page does not change until the article is published again. One exception: only WordPress gets structured data from Keytomic, and a `structuredDataEdit` save can also send it to the live WordPress post. `liveUpdate` from `get_draft` tells when. That send needs the `content:publish` scope and the user's publish permission; without them, the edit saves and goes out with the next publish. When the save will reach the live post, tell the user before you ask for the yes. When `seoPluginCanOverride` is true, an SEO plugin on the site can show its own schema, so never tell the user that the live page shows Keytomic's structured data.

## Workflow 8: Hero image

Call `generate_hero_image` with `creativeDirection` and `exclusions`, without `confirm` first. The plan shows the credits needed (1 Blog Hero Credit for each image). Show the plan and get a yes, then call with `confirm: true`. If the call times out, read the article with `get_draft` before calling again: the image can still finish, and a second call uses a second credit. When the result is `generated_not_attached`, the credit is used and the image is in the Image Studio Media Library: tell the user to attach it in Content Studio. Do not call again.

## The report

- Article: title, primary keyword, day, author, SEO title and description, word count, publication status, published URL, `contentStudioUrl` link.
- After an edit or a paid call: what changed and what it used. For the credits left, read `get_project` with `sections: ["usage"]` or `sections: ["keywordSearches"]`.

## Errors

- `draft_not_found` → the topic has no article yet. Read the topic with `list_calendar_topics` and its `topicId`; offer `generate_article`.
- `edit_text_not_found` → the `find` text is not in the article. Nothing was saved. Read the article with `get_draft`, copy the text exactly, and send the edits again.
- `edit_text_ambiguous` → the `find` text appears more than once. Add more text around it, then send again.
- `topic_has_article` → a written article's topic cannot change its scheduled day.
- `usage_limit_reached` → give `limitName`, used/limit, and `resetsAt`. Stop the calls that use that limit.
- `insufficient_credits` → give `limitName` and the credits left. Stop.
- `brand_profile_incomplete` → offer to fill the missing fields with `update_brand_profile` after the user's yes.
- `active_run_exists` → follow it with `get_content_calendar_progress`.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- A scope or sign-in error → tell the user to sign in to the Keytomic MCP server again and approve all scopes.
- Never offer a plan upgrade or billing link.

## Do not

- Call `search_keywords` or `create_calendar_topic` without saying that it uses a monthly keyword search.
- Call `add_keywords_to_calendar` before the user approves the plan or the keywords.
- Call `generate_article`, `generate_hero_image`, or `start_content_calendar` with `confirm: true` without showing the plan first.
- Propose more than 5 items in one batch.
- Send both `contentEdits` and `contentMarkdown` in the same `update_draft` call.
- Invent article text, keyword volumes, difficulty, trends, visibility data, or credit counts.
- Tell the user that an edit to a published article is live before it is published again, except a `structuredDataEdit` that `liveUpdate` sends to the live WordPress post.

## Related

- `content-optimizer` — improve one article against the top Google results, link it, and publish it
- `site-performance` — find which articles are declining and need a refresh instead of new content
- `ai-visibility` — track how AI platforms mention the brand on the target prompts
- `search-competitors` — the keywords competitors rank for and the site does not
