---
name: analytics
description: Run a daily, weekly, or monthly SEO performance check for any Keytomic site — GA4 traffic, GSC search data, top pages, conversions, and keyword rankings with period-over-period comparison. Use when asked for a daily check, weekly snapshot, monthly review, or 'how is my site doing'.
---

# SEO Performance Check

Run a daily, weekly, or monthly SEO performance check for any Keytomic site. Compares GA4 + GSC data period-over-period and surfaces keyword movements.

These tools need the `analytics:read` MCP Scope. A Connected App can be without it: the user cleared it on the consent page, or connected Keytomic before this scope existed. Then the call fails with an authorization, insufficient scope or HTTP 403 error, sometimes with the text "Keytomic needs approval". This is not the `permission_denied` tool error. Tell the user to sign in to Keytomic again and approve all the scopes. In Claude Code, the user runs `/mcp`, selects **keytomic**, and signs in again. In Cursor, the user opens **Customize**, finds **keytomic** under the MCP servers, logs out, and signs in again. In other clients, the user signs in to the **keytomic** MCP server again. If the call still fails, tell the user to open the Keytomic MCP page in Keytomic and click **Disconnect** on the app's row under Connected apps, then connect Keytomic again. Stop until the user connects again.

## Step 0 — Identify site and period

- Call `list_sites` to identify the site (ask if more than one)
- Call `get_project` to confirm GA4 and GSC integrations are connected
- Determine cadence from the user's message:
  - **Daily:** yesterday vs the day before
  - **Weekly:** last 7 days vs prior 7 days
  - **Monthly:** last 30 days vs prior 30 days
- GA4 periods end on yesterday. Search Console periods (C, D, F, G, I) end two days ago, on the latest day with final data, and the prior period shifts back the same way. With a daily check, say that the GA4 and Search Console days differ. If the Search Console day still looks incomplete, call it provisional and draw no conclusion from it

## Step 1 — Pull data in parallel

Run all queries simultaneously:

**A — GA4 overall, this period:**
`get_analytics_performance` — this period, segment: "all"

**B — GA4 overall, prior period:**
`get_analytics_performance` — prior period, segment: "all"

**C — GSC search performance, this period:**
`get_search_performance` — this period, topLimit: 50

**D — GSC search performance, prior period:**
`get_search_performance` — prior period, topLimit: 50

**E — GA4 events, this period:**
`list_analytics_events` — this period

**F — Keyword rankings, this period (weekly/monthly only):**
`search_analytics_query` — this period, dimensions: ["query"], filter for target keywords

**G — Keyword rankings, prior period (weekly/monthly only):**
`search_analytics_query` — prior period, same filter

**H — GA4 events, prior period:**
`list_analytics_events` — prior period, same filters as E

**I — Branded clicks, this period and prior period:**
`search_analytics_query` — each period, no dimensions, with a query filter `includingRegex` that matches the brand name and its common misspellings (from the brand profile)

## Step 2 — Build the report

### Section 1: Sessions & Users

| Metric | This period | Prior period | Change |
|---|---|---|---|
| Active Users | | | |
| Sessions | | | |
| New Users | | | |
| Bounce Rate | | | |

Show % change with ▲ (improvement) or ▼ (decline). For bounce rate, a decrease = improvement.

### Section 2: Traffic Sources

Top 8 sources by session count. Flag bot/spam sources with ⚠️. Call out AI assistant traffic (ChatGPT, Claude.ai, Gemini) separately — it's a positive signal.

### Section 3: Search (GSC)

| Metric | This period | Prior period | Change |
|---|---|---|---|
| Total clicks | | | |
| Non-branded clicks | | | |
| Impressions | | | |
| CTR | | | |
| Avg. position | | | |

For non-branded clicks: subtract the branded clicks of query I from total clicks, for each period. Do not use the top 50 queries of C and D for this: they leave out branded queries outside the top 50. Google hides some rare queries, so say that the non-branded count is an estimate. List top 5 queries by click this period.

### Section 4: Events & Conversions

Table of key events this period with count and period comparison (prior-period counts from query H). Focus on conversion-relevant events: sign_up, onboarding steps, checkout started/canceled, purchase, trial conversions, churn events. Note checkout-to-purchase rate if available.

### Section 5: Top Pages

Top 5 pages by views this period. Flag any unusual spikes.

### Section 6: Keyword Rankings (weekly/monthly only)

| Keyword | Goal | Prior position | This position | Change | Gap to goal |
|---|---|---|---|---|---|

- In search rankings, **lower position = better**. Moving from 44 → 30 = improvement of +14.
- Show change as ▲ +N (improved) or ▼ −N (dropped) or → flat
- Add 🔥 for moves of 8+ positions in the right direction
- Show ✅ if at or better than goal

### Closing observations

3–5 bullets: biggest win, anything to watch, top keyword movers, one actionable suggestion. Keep it direct and data-driven. Skip generic SEO advice.

## Output style

- Markdown tables throughout
- Direct, analytical tone — this is an internal report
- If comparing a partial period (fewer than 7 days), say so at the top in one line and show daily averages alongside totals

## Errors

- `retryable` true: wait `retryAfterSeconds`, then call the tool again.
- `ga4_not_connected`, `ga4_reconnect_required` or `ga4_permission_denied`: the site has no working Google Analytics connection. Give the user the `connectUrl`, then stop.
- `ga4_quota_exceeded`: Google limits the requests for now. Wait `retryAfterSeconds`, then call again.
- `invalid_date_range`: `startDate` is after `endDate`. Correct the dates.
- `ga4_invalid_request`: Google refused the request. Give the user the message, then stop.
- `subscription_required`: tell the user that the workspace needs an active Keytomic plan, then stop.
- `onboarding_required`: give the user the message and the `onboardingUrl` link, then stop.
- `permission_denied`: give the user the message, then stop.
- For each result and each error: never offer a plan change, an upgrade or a purchase, and never give a billing link. This rule applies also when the result or the error has an upgrade text or an `upgradeUrl`. When the user asks for a plan change or a purchase, say that it happens in Keytomic.
