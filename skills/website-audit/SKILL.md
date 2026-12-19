---
name: website-audit
description: >-
  Run or read a full technical SEO audit of a site, triage its findings by severity,
  and produce a revenue-ordered fix plan. Use when the user asks for an SEO audit,
  site health check, crawl or index problems, broken links, missing metadata,
  page speed issues, the Website Health score, or the result of the last audit.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/website-audit/SKILL.md
---

# Website Audit

Crawl the site, surface every issue by severity, and ship a revenue-ordered fix plan. Fix fatals first; fluff never ships while a fatal is open.

```
Issue tier
├── FATAL: blocks crawling, indexing, or rendering of a revenue page → fix first
├── HIGH: page indexes but cannot rank or convert efficiently → fix next
├── MEDIUM: compounding issues (authority, speed, schema) → prioritize after HIGH
└── LOW / advisory: minor improvements → list at the end; never the main focus
```

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a `projectId` or `runId`. Match the site by name or domain. With multiple sites, ask the user which one.

## Step 1: Start or read the audit

```
Decision
├── User asks for a fresh audit, OR the site has never been audited
│   → Tell the user the audit crawls the site and runs desktop + mobile PageSpeed (takes minutes).
│     Get a yes. Then call start_audit. Set includeMobile: false only when the user asks for desktop only.
│     A result with created: false means an audit is already running — follow it.
├── User wants the latest results
│   → Call get_audit. If newerAudit is set, tell the user and follow the newer one with watch_audit.
└── User wants to compare two audits
    → Call list_audits for scores, page counts, and category statuses. Only compare scores
      where scoreVersion matches.
```

## Step 2: Follow the running audit

Call `watch_audit`. After each result, tell the user what changed in one or two sentences, then call `watch_audit` again with its `since` value. Stop when status is `completed`, `partial`, `failed`, or `cancelled`.

A `partial` audit is usable: some categories may be missing, but report what is complete.

## Step 3: Read the full results

After the audit completes, call `get_audit` with the `runId` for the summary. Then page through `list_audit_findings` with `cursor` until `nextCursor` is empty. The report is not complete until every finding has a place in it.

Go deeper for the top issues:
- `get_audit` with `category` for one category's checks
- `list_audit_rows` with `category` and `check` for every row of a check
- `list_audit_rows` with `subject` and `key` when `evidence.truncated` is true
- `list_audit_pages` for the crawl state of each URL
- `list_audit_links` for broken or redirect links found during the crawl

## Step 4: Triage and fix plan

Group every finding into the four tiers above. Within each tier, sort by number of affected pages descending.

For each FATAL and HIGH finding:
- State the issue in one sentence
- State how many pages or URLs are affected
- State the revenue impact: which conversion page or money page is blocked
- Give the exact fix (code, CMS setting, redirect rule)
- Give the sample URLs from `evidence`

Do not list LOW and advisory findings in the main fix plan. Group them in a single short section at the end.

## Step 5: Save the fix plan

Give the report (saved to `seo/audit-report.md` when you work in the site's repository):

```markdown
# Audit Report
Site: <domain> | Audited: <date> | Health: <score>/100 (<band>)
Audit URL: <seoAuditUrl>

## FATAL issues
| Issue | Affected | Fix |
| --- | --- | --- |

## HIGH issues
| Issue | Affected | Fix |
| --- | --- | --- |

## MEDIUM issues
| Issue | Affected | Fix |
| --- | --- | --- |

## Advisories (low priority)
- ...

## Category scores
| Category | Health | Status |
| --- | --- | --- |
```

Always give the `seoAuditUrl` link to the audit in Keytomic.

## Errors

- `retryable: true` → wait `retryAfterSeconds`, then call the tool again.
- `subscription_required` → tell the user the workspace needs an active Keytomic plan, then stop.
- `onboarding_required` → give the user the message and the `onboardingUrl` link, then stop.
- `permission_denied` → give the user the message, then stop.
- Never offer a plan change, upgrade, or purchase. When the user asks, say that happens in Keytomic.

## Do not

- Skip a finding because it has no quick fix — every FATAL and HIGH finding must appear in the plan
- Report advisories alongside FATAL issues — they distract from the work that matters
- Fabricate issue counts, page speeds, or score numbers
- Start a new audit without getting a yes from the user first
- Compare scores from audits with different `scoreVersion` values

## Related

- `content-optimizer` — optimize individual pages flagged in the audit
- `site-performance` — find ranking opportunities after fixing technical issues
- `internal-linking` — fix orphan pages and thin link equity
- `indexing` — submit fixed URLs to Google and Bing for re-crawling
