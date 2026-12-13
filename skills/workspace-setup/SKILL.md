---
name: workspace-setup
description: >-
  Read and edit a Keytomic site's brand profile, Article Settings, indexing
  settings, author profiles, plan usage, and integrations. Use when the user
  asks what Keytomic knows about their brand, wants to change the brand voice,
  audience, guardrails, offer, tone, article length, URL prefix, authors, or
  default author, asks what their plan allows, wants to see which integrations
  are connected, or asks about Usage Limits.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/workspace-setup/SKILL.md
---

# Workspace Setup

Read the site's brand profile, settings, integrations, and plan — then make targeted edits. Brand profile edits affect how every future article is written. Read before every edit; never guess the current state.

## Setup

Call `list_sites`. Never show a projectId. Call `get_project` before any advice or edit to read the current state.

## Workflow 1: Read the site state

Call `get_project` with the sections the question needs:

```
Section      → what it returns
├── profile  → brand profile (name, domain, niche, audience, Brand Voice, Content Guardrails,
│              Offer Positioning, competitors), review status, setup checklist, Domain Rating
├── settings → Article Settings (tone, length, links, images, YouTube), URL prefix,
│              automatic blog schedule, author profiles, default author
├── integrations → Search Console, GA4, Bing Webmaster, Shopify stores —
│                  status of each; connectUrl for unconnected ones
├── usage    → plan name, subscription state, each Usage Limit with used/remaining (on request)
├── destinations → publishing destinations and their status (on request)
├── property → the Search Console property and the Google account's permission level (on request)
├── keywordSearches → the keyword searches the site has left (on request)
└── (default) → profile + settings + integrations (omit sections for all three)
```

Report the state: what is set, what is missing from the setup checklist, whether the brand profile review is complete, and which Usage Limits are near their cap.

## Workflow 2: Edit the brand profile

The brand profile is the owner's. Edits spend no credits. Only the owner completes the review in Keytomic.

```
Edit target                   → Tool + rules
├── Any brand profile field   → update_brand_profile
│   brandVoice, audienceProfile, contentGuardrails replace their whole section —
│   send every existing field plus the change; other fields update one at a time
├── Add a competitor          → add_brand_profile_competitor (makes 1 AI call; get yes first)
└── Remove a competitor       → remove_brand_profile_competitor
```

Before any brand profile edit: show the user the exact fields and new values, get a yes, then call the tool. After the edit, read `get_project` again and confirm the new values.

## Workflow 3: Edit Article Settings

```
Edit                            → Tool + field
├── Article length, tone, voice,
│   links, images, YouTube,
│   author override             → update_project_settings with articleSettings
│                                  (only the named fields change)
└── URL prefix of the site's
    posts                       → update_project_settings with indexing.urlPrefix
                                   (null clears it)
```

Before a settings edit: show the user the exact fields and new values, get a yes, then call the tool.

## Workflow 4: Manage author profiles

```
Action                → Tool
├── Add an author     → save_author_profile (no authorProfileId)
│                       The first author becomes the default
├── Edit an author    → save_author_profile (with authorProfileId)
│                       Send every field with current values from settings section
├── Set default       → save_author_profile with makeDefault: true
└── Remove an author  → delete_author_profile (ask first; result says the new default)
```

Before you add, edit or set an author as default: show the user the exact fields and new values, get a yes, then call the tool.

## Limits

- Brand profile review happens in Keytomic; give the user the link from `profileUrl` in the profile section.
- Automatic blog schedule is set in Keytomic's automatic blog settings; no tool links to it.
- Plan changes and purchases happen in Keytomic; no tool changes the plan.
- Sitemap inventory, screenshots, and Domain Rating are read-only here. The brand profile competitors are separate from the backlink gap list, which `set_backlink_competitors` sets.
- Put new content rules in Content Guardrails, Brand Voice, or Offer Positioning.

## Errors

- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- `onboarding_required` → give the user the message and the `onboardingUrl` link, then stop.
- `permission_denied` → give the user the message, then stop.
- Never offer a plan upgrade or billing link.

## Do not

- Edit the brand profile without reading `get_project` first
- Send a partial `brandVoice`, `audienceProfile`, or `contentGuardrails` object — these replace the whole section
- Tell the user to put content rules anywhere other than Content Guardrails, Brand Voice, or Offer Positioning
- Offer to change the plan — say that happens in Keytomic

## Related

- `content-calendar` — use the brand profile context when planning and writing articles
- `keyword-research` — use competitor domains from the brand profile for gap analysis
- `analytics` — check integrations status for GA4 and Search Console
