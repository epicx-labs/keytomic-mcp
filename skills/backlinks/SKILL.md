---
name: backlinks
description: >-
  Read a site's backlink profile from Keytomic as an expert report and pick the
  next links to earn. Use when the user asks which sites link to them, how many
  backlinks or referring domains they have, their Domain Rating, new, lost,
  broken or toxic links, anchor text, which sites link to a competitor but not
  to them, link building or outreach targets, how to get press mentions, or
  wants to change their backlink competitor list.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/backlinks/SKILL.md
---

# Backlinks

Read the site's backlink profile and the competitor gap list. Then tell the user what they have, what changed, and the next links to earn. `get_backlinks` needs `visibility:read`. `set_backlink_competitors` needs `visibility:read` and `visibility:write`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Never show a projectId.

`get_backlinks` reads the saved report. It uses no credits and reads no new data. It returns the parts named in `sections`; `summary` is the default. Ask only for the parts the question needs.

```
User asks about                              → sections
├── "How are my backlinks?", a report        → ["summary", "gaps"]  (Workflow 1)
├── Links to get, outreach                   → ["gaps"]  (Workflow 2)
├── New links, lost links                    → ["newLinks"], ["lostLinks"]
├── Toxic or spam links, disavow             → ["toxicLinks"]
├── Best links, broken links, anchor text,
│   which pages get links                    → ["links"] with a larger limit
└── Trend over time                          → ["history"]
```

`status: "not_saved"` → there is no report yet. Give the user the `backlinksUrl`: the Backlinks page reads the data when the user opens it. Then stop.

## Workflow 1: Backlink report

Call `get_backlinks` with `sections: ["summary", "gaps"]`. Report in this order, with numbers from the result only.

1. **Profile.** `summary.backlinks` backlinks from `summary.referringDomains` referring domains, Domain Rating `domainRating` (and the change from `previousDomainRating` when both are there), and the data date (`fetchedAt`). `dofollowShare` is a share from 0 to 1 of the `savedLinks`, not of all backlinks: say "of the N links Keytomic saved".
2. **What changed.** `newReferringDomains`: referring domains first seen in the last 30 days. `lostLinks`: links lost in the last 60 days. Give each number with its window; they count different things over different days, so do not subtract one from the other.
3. **Risk.** `toxicSites`: sites with a link of spam score above 60 whose disavow the user has not confirmed; `highRiskToxicSites` of them are from 80. `brokenLinks`: saved links to a page that is broken. When all are 0, say the profile is clean in one line.
4. **Competitor gaps.** `summary.gaps.sites` sites link to a competitor but not to the site. Show `byType` and `byCompetitor` as two short lists, and say what the mix means, for example "competitors get Resource Page and Press Coverage links; you have none".
5. **Next 5 links.** Do steps 1 to 3 of Workflow 2 on the `gaps` rows of the same result.
6. **Next steps.** At most 5. Each is one action with the tool or skill that does it (see Related).

## Workflow 2: Next links to earn

1. **Pick.** The `gaps` rows come strongest linking site first. Keep the rows that are realistic to get. Leave out:
   - Keytomic already leaves out rows with a spam score above 30. A null `spamScore` is unverified, not clean: keep the row and say so.
   - a `placement` of footer or navigation (sitewide links with low value). Prefer `content`.
   - `dofollow: false`, unless the site is very strong.
   - job pages, review profiles, directories of other businesses, and pages about the competitor's own brand (`referringPageTitle` and `referringPageUrl` show it).
2. **Rank.** By `authority` (0 to 100), then content placement, then the type that is easier to win: a Resource Page or a Listicle before Press Coverage.
3. **Show 5.** For each: the linking page and its domain, `authority`, `type`, the competitor it links to, and `gapAnalysis` (why it fits) in one line.
4. **Outreach drafts.** Only when the user asks for them. Call `get_backlinks` with `sections: ["gaps"]`, `includeOutreach: true` and `gapLimit` set to the place of the last chosen row in the list (the order stays the same). Show the drafts of the chosen rows only. `outreachTo` is a guessed role address on the linking domain, such as editor@: tell the user to find the real contact on that site first. Keytomic sends no email from here.

`gapsTruncated: true` → the list has more rows. Raise `gapLimit` (at most 100) only when the user asks for more.

### Earn mentions by gap type

Give the playbook of the types that `summary.gaps.byType` shows:

- **Resource Page, Listicle, Listicle Mention, Roundup**: a page that lists tools, guides or experts. Show what the site adds that the listed items do not have, and ask to be added.
- **Blog Mention, Guest Post**: an article that names a competitor, or a site that takes guest articles. Offer a fact, a quote, data or a full article that makes the site better.
- **Press Coverage, Press Mention**: answer journalist requests. Journalist request services send these by email, and the user picks a service. Draft a short pitch from the brand profile and the author profiles (`get_project` with `sections: ["profile", "settings"]`). Keytomic has no journalist request data: say that this is guidance, not data.

## Workflow 3: Detail reads

- **New and lost.** `sections: ["newLinks"]` or `["lostLinks"]`: the rows of the New and Lost tabs. A new link: thank the site, or ask it to link to a better page. A lost link: check that the page is still there, then ask the site to put the link back, or redirect the target page when it moved.
- **Toxic.** `sections: ["toxicLinks"]`: the worst link of each site that Toxic risk counts, worst first. `linkChecks` says what a browser found on the page: `page_gone` or `not_on_page` means the link is gone, so no disavow is needed. Recommend a disavow only after you show the spam score and the page. The user confirms disavows on the Backlinks page.
- **Best, broken, anchors, target pages.** `sections: ["links"]` with `limit: 100` (default 25). Go higher (at most 1000) only when the user asks: each row is about 500 characters. These are the saved links, strongest first; `truncated: true` says there are more. Each count from this list is "of the N links read", not of all backlinks.
  - Best: the highest `rank` (0 to 100) with `dofollow: true`.
  - Broken: `isBroken: true` → fix or redirect the target page (`targetPageUrl`) to get the value of the link back.
  - Anchor mix: group `anchorText` as brand, URL, generic ("click here") and keyword. Many exact-match keyword anchors are a risk.
  - Where links go: group by `targetPageUrl`. Money pages (pricing, product, features) with no links → link to them from the pages with strong backlinks (`content-optimizer`).
- **Trend.** `sections: ["history"]`: the daily totals for up to a year. Show the start, the end and the largest change.

## Workflow 4: Update the competitor list

The backlink gap list compares the site with up to 10 competitor domains.

1. Read the current list from `competitorDomains` in `get_backlinks`. With `status: "not_saved"` there is no list in the result: ask the user for the full list before the call, because the call replaces the list that is saved.
2. Show the user the full new list (not only the change). Get a yes.
3. Call `set_backlink_competitors`. It replaces the list: send every domain the list must have. An empty list clears it.
4. Tell the user that the gaps of a new competitor come after the next view of the Backlinks page.

These are not the Search Competitors (`search-competitors` skill) or the brand profile competitors. If the user says "add a competitor", ask which list.

## Data age

The report is from `fetchedAt`. For a paid workspace, a daily check reads new data after `nextSyncAt`. Give the date with the numbers.

## Do not

- Fabricate Domain Rating, spam scores, link counts or traffic
- Call a count from `links` a total: it counts the saved links, cut to `limit`
- Use `set_backlink_competitors` with more than 10 domains (the tool rejects it)
- Send a partial competitor list: the call replaces the whole list
- Recommend a disavow without the spam score and the page check
- Send outreach email, or say that Keytomic sends it: the user sends it

## Errors

- `invalid_domains` → a value is not a valid domain. Ask the user for a domain like `rival.com`.
- `too_many_competitors` → more than 10 domains. Ask the user which to keep.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- `subscription_required` → tell the user the workspace needs an active plan, then stop.
- `permission_denied` → the user's role cannot change this site. Tell the user to ask a workspace owner.
- Never offer a plan upgrade or billing link.

## Related

- `search-competitors` — compare the site with its competitors in Google search
- `content-planner` — plan content that earns links on the gap topics
- `content-optimizer` — link from the pages with strong backlinks to the pages that need them
- `site-performance` — check the rankings after links come in
