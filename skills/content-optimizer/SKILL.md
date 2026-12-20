---
name: content-optimizer
description: >-
  Take one Keytomic article, draft or published, from good to ready to rank:
  compare it with the top Google results saved for its keyword, add sourced
  information gain, fix the title, meta description, headings and structure,
  add internal links to and from it across the site with a visual link map,
  save the edits, and publish or keep it as a draft. Use when the user gives a
  Keytomic draft or post (link, title, keyword, or URL) and wants to review,
  improve, optimize, refresh, update, or rewrite it; asks why a post does not
  rank or fell behind competitors; wants a better SEO title or meta
  description, for one article or many pages; wants internal links for an
  article; wants an on-page check of a site page such as a feature or pricing
  page; or wants to publish an article or check where it was published.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/content-optimizer/SKILL.md
---

# Content Optimizer

Make one Keytomic article beat the pages that rank for its keyword, link it into the site, and ship it. The article is a draft or a published post that Keytomic wrote or imported. Every change is shown first and saved only after the user's yes.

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

Call `list_sites`; if the user has more than one site, ask which one. Never show a projectId, topicId, draftId, or destinationId as text; the `contentStudioUrl` link is fine. Name an article by its title and scheduled day.

## Pick the work

```
User asks
├── Improve, refresh, or review an article ─→ Steps 1–7
├── Only the SEO title or meta description ─→ Step 1, then Step 3 (titles part), then Step 6
├── Only internal links for an article ─────→ Step 1, then Step 5, then Step 6
├── Publish an article, or where it went ───→ references/publish.md
├── A site page that is not a Keytomic article (feature, pricing, home) → references/site-pages.md
├── Titles of many pages (low click rate) ──→ references/site-pages.md, "Titles for many pages"
└── Links across the whole site, no one article → the internal-linking skill
```

## Step 1: Find the article

The user gives a Content Studio link, a title, a keyword, or a published URL. `get_draft` needs the topic, so find it with `list_calendar_topics` (page with `startRow: nextStartRow` until it is null) and match the `title` or `primaryKeyword`. The list has no published URL and its `slug` can be empty: for a URL, match its last path part with the title, then confirm with `slug` and `publication.url` of `get_draft`. A Content Studio link names the draft, not the topic: ask for the title when no topic matches. More than one match → ask which one. No article on the topic → offer the content-calendar skill to write it, and stop.

Call `get_draft`. `canEdit` false → this connection cannot save edits: do the review only, and say so. Keep the exact `contentMarkdown`: every `contentEdits` find text comes from it.

When `publication.status` is `published`:
- When the client has web fetch, open `publication.url`. A 404 or an error → say so first: the article is not live there, so ask whether the destination is the real site before any link work.
- Read its search data: `search_analytics_query` with the query dimension and a filter on `publication.url` (last 28 days), and `get_search_insight` with `dimension: page` and `kind: declining`, then `kind: underperforming`. `gsc_not_connected` → say there is no search data, and go on without it. Never guess what the page ranks for.

Check the language: the article text, its title and SEO title, `serpSnapshot.languageCode`, and the brand profile language must agree. When they do not, ask the user which language the article is for before any title or text change.

## Step 2: Compare with the SERP

Read `references/serp-and-gain.md` in this skill folder and follow its SERP part. The SERP is `serpSnapshot` of `get_draft`: the top Google results saved when the brief was written.

## Step 3: Find the gaps and the information gain

Follow the rest of `references/serp-and-gain.md`: the gap table, the information gain from real sources only, and the on-page checks (title, meta description, H1, lead, headings, table, Q&A).

## Step 4: Plan and approve

Show one plan and wait. Do not edit yet.

```markdown
## <article title> · <draft | published> · <primary keyword>
<one line: where it stands against the SERP, and its search data when published>

### Changes
| # | Change | Why (source) | Size |
|---|---|---|---|
| 1 | New section "…" | covered by 4 of top 5; data from <source URL> | +250 words |
| 2 | SEO title "…" → "…" | keyword at front, 52 chars | field |

### Internal links
<the link map of Step 5>
```

The user can take all, some, or none. Each new fact names its source.

## Step 5: Internal links

Read `references/link-rules.md` in this skill folder for the placement and anchor rules, and `references/internal-links.md` for the targets, the links into this article, and the link map.

## Step 6: Save

- Read `get_draft` again right before the save, so the find text is current.
- The user approves the exact text. Before the save, show each body edit as its new sentence or section, in the article's language. When the text differs from the plan (for example, a German sentence for a plan that showed an English anchor), show it and ask again.
- Use `update_draft` with `contentEdits` for each part: each edit has `find` (copied exactly from the text, and found only once in it; add words around it until it is unique) and `replace`, and the fields `title`, `seoTitle`, `seoDescription` for the titles. Use `contentMarkdown` only for a rewrite the user asked for. Never send both in one call.
- Keep each `[[youtube:ID]]` token and each image URL that stays: the save removes an image whose URL is no longer in the text.
- Never change `slug` of a published article unless the user asks: it breaks the links to it.
- Read `get_draft` again and confirm the edits are in.
- A save does not change the live post. Only a publish sends it (references/publish.md). Structured data is the exception: see `structuredData.liveUpdate` in `get_draft`.

## Step 7: Ship

Ask what to do with the article:

- **Publish** (or update the live post) → follow `references/publish.md`.
- **Keep it as a draft** → done; give the `contentStudioUrl`.
- **Change the date** → a topic that has an article cannot change its scheduled day (`update_calendar_topic` gives `topic_has_article`). Say so; the user can publish now or keep it as a draft.

Then, for a published article, offer the indexing skill to ask Google and Bing to crawl the URL again.

## Do not

- Edit before Step 4 is approved, or edit an article whose `canEdit` is false.
- Invent a fact, number, price, quote, test result, ranking, or source. A fact with no source stays out.
- Copy text from a competitor page: write the idea in new words and name the source.
- Remove a strong section of the article only to match competitor length.
- Promise a ranking or traffic result.
- Call `publish_draft` with `confirm: true` without showing its plan first.
- Edit a page outside Keytomic without the user's yes for that page.

## Errors

- `topic_has_article` → the date cannot change for a written article.
- `article_slug_taken` → ask for a new slug, save it, then publish again.
- A scope or sign-in error → tell the user to sign in to the Keytomic MCP server again and approve all scopes.
- Other publish errors → references/publish.md.

## Related

- `internal-linking` — links from the site's high-traffic posts to its money pages, across the whole site
- `content-calendar` — write a new article, or plan the calendar
- `content-gap` — topics the site has no article for
- `site-performance` — find which articles are declining or underperforming
- `indexing` — submit the published URL to Google and Bing
