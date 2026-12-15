---
name: indexing
description: >-
  Check and request the indexing of a site's pages on Google and Bing.
  Use when the user asks whether their pages or URLs are indexed, why a page
  is not indexed, when Google or Bing last crawled a page, wants to submit URLs
  or sitemaps to Google or Bing, asks about the Google indexing quota, or
  wants to see the indexing status of published posts.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/indexing/SKILL.md
---

# Indexing

Read the indexing status of the site's pages and submit URLs or sitemaps to Google and Bing. `inspect_urls` needs the `gsc:read` and `analytics:read` scopes. `submit_for_indexing` needs `indexing:write`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId or topicId.

## Workflow 1: Read indexing status

```
The user asks for                     → Tool
├── Status of all published posts     → get_indexing_status (reads saved data, no live call)
├── Status of one specific post       → get_indexing_status with url or topicId
└── Live check of specific URLs       → inspect_urls with up to 50 URLs
```

`inspect_urls` uses Google's limit of about 2,000 inspections per property per day. Keytomic checks only the first URLs live on Bing and returns saved Bing results for the rest. Inspect only the URLs the user asks about.

## Workflow 2: Submit for indexing

Before calling `submit_for_indexing`, tell the user what goes to each engine and get a yes:

```
Submit target         → what happens
├── URLs only         → Google gets the site's preferred sitemap; Bing gets each URL
├── sitemapUrls       → every engine gets those sitemaps
└── Neither field     → every engine gets the site's known sitemaps
```

Google and Bing read a submission asynchronously — `inspect_urls` shows no change immediately. Tell the user so after submitting.

Google needs a connected account with Owner or Full permission on the Search Console property. Bing uses the site's URL quota; a sitemap submission uses none.

## The report

**Status report:**
Published, indexed, and pending counts; each post that needs attention with its Google and Bing status. Bing returns crawl dates only, so its status is `crawled` or `not_indexed` — never `indexed`.

**Live check:**
Each URL with its Google verdict (Indexed / Not indexed / Crawled - currently not indexed / etc.), coverage state, last crawl date, and Bing status.

**Submit result:**
Each engine: status (`accepted`, `skipped`, or `failed`), reason, and what it sent. For Bing, give the URL quota remaining.

## Errors

- An engine with status `not_connected` → the owner connects it in Keytomic; give the `connectUrl`.
- An engine with status `scope_missing` → tell the user to sign in to keytomic MCP again.
- A Google entry with `detail.error` → give the message; if it has a `connectUrl`, give the link and stop.
- `gsc_quota_exceeded` → Google rate limits the requests; inspect the remaining URLs later.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- Never offer a plan upgrade or billing link.

## Do not

- Run `inspect_urls` on the entire sitemap — only inspect URLs the user asks about
- Tell the user a submitted URL is indexed immediately — submission is asynchronous
- Inspect more than 50 URLs in a single call

## Related

- `publishing` — publish a new article before submitting it for indexing
- `website-audit` — diagnose crawl blockers that prevent indexing
- `site-performance` — check which published pages appear in search results
- `on-page-seo` — fix `noindex`, canonicals, and redirect chains that block indexing
