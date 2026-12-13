---
name: analytics
description: >-
  Report a site's Google Analytics 4 traffic, sessions, bounce rate, traffic
  sources, top pages, countries, and events including AI-assistant traffic.
  Use when the user asks about users, sessions, new users, bounce rate,
  traffic sources, top pages, countries, traffic from AI assistants or ChatGPT,
  organic search traffic, GA4 events, conversions, or key events.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/analytics/SKILL.md
---

# Analytics

Pull the site's Google Analytics 4 data: performance metrics, traffic sources, top pages, countries, and events. All data comes from the GA4 property the site owner connected in Keytomic.

## Setup

Call `list_sites` and pick the site. Call `get_project` with `sections: ["integrations"]` to confirm Google Analytics is connected. If not, give the user the `connectUrl` and stop. Never show a projectId.

## Workflow 1: Traffic overview

The default for "how is the site doing":

Call `get_analytics_performance` for the period the user names, or the last 28 days. It returns users, sessions, new users, and bounce rate with their change against the previous period of the same length, plus the top traffic sources, pages, and countries.

Report each number with its change. `bounceRate` and `share` are fractions 0–1; show them as percentages. Note when results are up to 6 hours old (`generatedAt`).

## Workflow 2: Specific segment

Apply filters when the question asks for them:

```
User asks about
├── Organic search only           → trafficSegment: "organic"
├── AI assistant traffic (ChatGPT, Perplexity, Gemini) → trafficSegment: "llm"
├── A specific country            → country: ISO code (e.g. "US", "GB")
└── A device type                 → device: "desktop" | "mobile" | "tablet"
```

For AI-assistant traffic specifically: set `trafficSegment: "llm"`. To show what share of total sessions comes from AI platforms, also read the same period and filters without `trafficSegment`, and divide the AI sessions by those total sessions. Do not divide by the organic sessions: organic is only one part of the total.

## Workflow 3: Events and key events

When the user asks about conversions, signups, purchases, goal completions, or specific GA4 events:

Call `list_analytics_events`. Use `eventName` to filter to one event, and `limit` for more than 100 events. Report `eventCount`, `totalUsers`, and `keyEvents`.

Note: GA4 counts key events only from the day the owner marked them as key events, so `keyEvents` can be lower than `eventCount`. Say so when the numbers diverge.

## Setting the period

Set `startDate` and `endDate` as `YYYY-MM-DD`. Without them, the period is the 28 days ending yesterday. For common periods:

```
Period shorthand → startDate / endDate
├── "last week"    → Monday to Sunday last week
├── "this month"   → 1st of this month to yesterday (on the 1st, there is no data for this month yet: say so)
├── "last 90 days" → 90 days ago to yesterday
└── "last year"    → first to last day of last year
```

## The report

- Name the period and the comparison period.
- For performance: each metric with its value and change (up/down, % or absolute).
- For sources: the top 5 sources by sessions with their share.
- For pages: the top 5 pages by sessions with their share.
- For events: event name, count, users, and key events flag.
- Surface the one or two findings that need action: a source growing fast, a page dropping, AI traffic emerging.

Save to `seo/analytics-report.md` when the user asks for a written report and you work in the site's repository.

## Errors

- `ga4_not_connected` or `ga4_reconnect_required` → give the user the `connectUrl`, then stop.
- `ga4_quota_exceeded` → wait `retryAfterSeconds`, then retry.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- Never offer a plan upgrade or billing link.

## Do not

- Compare periods with different lengths (28 days vs. 30 days) without noting the difference
- Report `bounceRate` as a raw decimal — always convert to a percentage
- Fabricate or extrapolate traffic numbers from one day
- Treat "AI traffic" as organic traffic — `llm` and `organic` are separate segments

## Related

- `search-performance` — Google Search Console data for ranking and query analysis
- `content-gap` — use traffic data to find posts worth refreshing or expanding
- `blog-refresher` — recover declining traffic with a content update
