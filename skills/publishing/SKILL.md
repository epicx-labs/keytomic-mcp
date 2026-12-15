---
name: publishing
description: >-
  Publish a Keytomic article to the site's CMS and check where it was published.
  Use when the user wants to publish an article, send it to WordPress, Webflow,
  Shopify, Framer, Contentful, Notion, GoHighLevel, a webhook or API destination,
  as a draft or live post, wants to know whether or where an article was published,
  or asks about publishing destinations.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/publishing/SKILL.md
---

# Publishing

Publish a content calendar article to a connected CMS destination. `publish_draft` needs the `content:publish` and `content:read` MCP scopes. If a call fails with an authorization or scope error, tell the user to sign in to the keytomic MCP server again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId, topicId, or destinationId. Name a topic by its title and scheduled day; name a destination by its name and provider.

## Workflow 1: Publish an article

```
Step  Action
1.    Find the topic with list_calendar_topics. The topic must have an article ready.
      If it has none, offer to write it with the content-calendar skill.

2.    Read destinations with get_project (sections: ["destinations"]).
      └── No destination → give the user the connectUrl; the owner connects one in Keytomic. Stop.
      └── A destination with status needs_attention → give its fixUrl; do not publish to it.
      └── Several destinations → ask the user which one.

3.    Pick the mode.
      └── draft (default): article sent as a draft (not visible on the live site)
      └── publish: article goes live immediately
      └── A destination with draftMode not_supported → takes only publish
      └── A destination with draftMode receiver_decides (webhook) → the receiver decides

4.    Before the first publish_draft call, for every destination, tell the user the article,
      the destination and the mode, and get a yes. Then call publish_draft WITHOUT confirm.
      Most calls return status: plan and send nothing. A first draft to a destination that
      finds posts only by a stored id (such as GoHighLevel) is sent on this call.
      When the result is a plan, show it: destination, mode, expected URL, new post or
      update, daily publish usage. Call again with confirm: true only after the user agrees.
      Read the status of each result: a result that is not a plan was already sent.

5.    If the call times out or returns internal_error, call get_publication_status first.
      The publish can still finish; a second call can use a second daily publish or add a second post.
```

An imported post changed on the site after import: tell the user a publish will replace those changes, and ask first.

## Workflow 2: Check publication status

When the user asks whether or where an article was published: call `get_publication_status`. It returns the latest publication for each mode of each destination that has one.

Report: destination name, mode, status (`sent_as_draft`, `published`, `sent_to_receiver`), public URL, and whether it updated an earlier post.

## The report

After a publish: status, public URL (a draft has none), whether it updated an earlier post, and whether it used a daily publish.

For a status check: each destination with mode, status, and URL. For a failed publication, give `failureMessage` and `fixUrl`.

## Errors

- `publishing_destination_unavailable` → read `get_project` sections `["destinations"]` again; give `fixUrl`.
- `draft_mode_not_supported` → offer mode `publish` (returns a plan first).
- `publication_in_progress` → read `get_publication_status` before retrying.
- `publish_failed` → give `fixUrl`; read `get_publication_status` before retrying.
- `article_slug_taken` → ask the user for a new slug, change it with `update_draft`, then call `publish_draft` again.
- `draft_not_publishable` → the article has no title, slug, text, or valid image URL. Offer `update_draft`.
- `usage_limit_reached` → give `limitName`, used/limit, and `resetsAt`. Stop the publishes.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- Scope/auth error → tell the user to sign in to keytomic MCP again and approve all scopes.
- Any error with a `fixUrl` → give the message and the link, then stop.
- Never offer a plan upgrade or billing link.

## Do not

- Call `publish_draft` with `confirm: true` without first showing the plan from the planless call
- Publish to a destination with status `needs_attention`
- Tell the user a timed-out publish definitely failed — check `get_publication_status` first
- Tell the user the live page shows Keytomic's structured data when `seoPluginCanOverride` is true

## Related

- `content-calendar` — write or edit the article before publishing
- `indexing` — submit the published URL to Google and Bing after it goes live
- `on-page-seo` — review the article's SEO fields before publishing
