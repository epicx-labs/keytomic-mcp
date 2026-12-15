---
name: internal-linking
description: >-
  Route link equity and traffic from high-traffic informational pages to money
  pages by injecting contextual links and product callouts. Use when the user
  asks about internal linking, orphan pages, link equity, topic clusters, why
  money pages don't rank, a blog that gets traffic but no signups, or wants to
  fix pages with low click depth.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/internal-linking/SKILL.md
---

# Internal Linking

Route the traffic and link equity that informational posts already earn into the pages that make money. The output is a before/after inbound-link table and in-place edits to source posts. A list of "suggested links" with no edits is a failed run.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Why internal linking is underpaid

On a typical site, informational posts pull 70–80% of organic traffic and most backlinks. The pages that convert — `/pricing`, `/use-cases/*`, `/vs/*`, `/tools/*` — sit 4+ clicks from the homepage with 1 footer link each. Google passes ranking signals through internal links; visitors follow links that appear while they are still reading. Zero new content and zero new backlinks are needed to fix this.

## Inputs

```
SITE URL:    production domain (or pick site with list_sites if Keytomic is connected)
MONEY PAGES: /pricing, /use-cases/*, /vs/*, /tools/*, /features/*, /integrations/* (confirm with user)
TRAFFIC:     high-traffic informational pages (pull from Keytomic or GSC export, or identify from analytics)
```

## Step 1: Identify source pages (high-traffic informational)

**Keytomic is connected:**
Call `get_search_insight` with `kind: top_rankings` and `dimension: page`. Sort by clicks. Take the top 20 non-money pages — these are your sources. Also call `get_search_insight` with `kind: low_hanging_fruits` to flag any money pages at positions 5–20 that need equity.

**Manual / export:**
Use a GSC 90-day clicks export, your analytics tool, or Ahrefs/similar. Take the top 20 informational pages by traffic. If no data: take the top 20 pages by contextual inbound links (use the graph in Step 2).

## Step 2: Identify orphan money pages

Crawl the site's internal link structure (or ask the user to run a crawl with their SEO tool of choice). Classify:

```
Money page
├── contextual inbound links < 3 → ORPHAN (fix first)
├── contextual inbound links 3–9 → UNDERLINKED
└── contextual inbound links ≥ 10 → OK, skip this run
```

Footer and nav links do not count toward the threshold. A sitewide footer link is 1 template link repeated; it carries none of the topical context a body link carries.

Take a snapshot of the before counts before editing anything. When you work in the site's repository, save it in `seo/internal-links-report.md`.

## Step 3: Inject contextual links

Match each source page to 1–3 money page targets whose topic the post already discusses.

**Placement rules:**
1. At least 1 new money link in the upper 40% of the body — before long code blocks, tables, or examples. Readers drop off as they scroll.
2. 2–4 new money links per post. Never more than 1 inline link to the same target from the same page.
3. Anchors are 3–7 descriptive words that say what the target page does: `check your domain reputation`, `invoicing for freelance developers`, `compare X with Y pricing`. Never `click here`, `this tool`, `learn more`.
4. Vary anchors across the site: at least 5 distinct anchors per target, or 1 per linking page when fewer than 5 pages link to it.
5. Never add `nofollow` to an internal link. It discards the equity you are routing.
6. Edit minimally: wrap an existing phrase when it fits. If no phrase fits, add 1 new sentence that is useful on its own. Never rewrite the paragraph.

**For Keytomic-managed articles:**
Read the article with `get_draft` before editing. Show the user the links to add in each post, get a yes, then use `update_draft` with `contentEdits` — each edit has `find` (copied exactly from the Markdown text) and `replace`. Never send both `contentEdits` and `contentMarkdown` in the same call. After the edit, remind the user that published articles need to be republished to update the live page.

## Step 4: Product callouts

Add 1 inline callout per source post (2 for posts over 2,500 words) that hands the reader directly into the matching money page with context.

```
Post topic maps to…
├── An interactive tool (/tools/*) → callout with prefilled input (?domain=, ?url=, ?topic=)
├── A use-case page (/use-cases/*) → callout naming the persona and outcome
├── A comparison (/vs/*) with a named competitor → callout with the one-line verdict
└── Nothing specific → link /pricing with the plan that fits the post's reader; never generic "Sign up"
```

Place the callout after the section that explains the problem and before the step-by-step fix — when the reader most wants the shortcut.

## Step 5: Hub and cluster links

For every money page and every source post, verify:

```
Page type
├── /vs/*        → links to /vs index + 2 sibling comparisons + /pricing
├── /tools/*     → links to /tools index + 2–3 related tools + 1 explaining blog post
├── /use-cases/* → links to /pricing + the 1–2 tools the persona uses
└── /blog/*      → links to its category hub + 1–2 posts in the same cluster
```

Every money page must be reachable in ≤ 3 clicks from the homepage. Pages deeper than 3 clicks get crawled less often and inherit less equity.

For Keytomic articles, show each callout (Step 4) and each hub or cluster link (Step 5) with its exact text, and get a yes before the `update_draft` call, the same as in Step 3.

## Step 6: Verify and report

After editing, re-run the internal link crawl (or update your counts). Give the after counts next to the before counts (in `seo/internal-links-report.md` when you work in the site's repository):

```markdown
# Internal Links Report
Run: <date> | Sources edited: <n> | Links added: <n> | Callouts added: <n>

| Target | Before (contextual) | After | Anchors used | Source posts |
| --- | --- | --- | --- | --- |
| /tools/checker | 1 | 7 | 5 distinct | post-a, post-b, ... |
| /pricing | 0 | 4 | 4 distinct | ... |

Remaining orphans: /use-cases/x (no matching source topic; needs a blog post)
```

## Do not

- Count nav or footer links as contextual inbound links
- Dump links into a "Related reading" block at the bottom of a post as the only fix — links there get fewer clicks and are less useful for equity than body links
- Add `nofollow` to any internal link
- Reuse one exact anchor more than 3 times sitewide
- Link a post to a money page whose topic the post does not discuss
- Send back suggestions without editing the actual content
- Use `update_draft` for a full rewrite unless the user asked for one; use `contentEdits` for surgical fixes

## Related

- `site-performance` — find which pages get the most traffic (top sources to route from)
- `on-page-seo` — optimize the money pages that receive new links
- `content-gap` — write new posts for topics with no source page linking to key money pages
- `website-audit` — check crawl depth and orphan pages at scale
