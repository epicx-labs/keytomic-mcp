# Site pages that are not Keytomic articles

A feature, product, pricing, service, or home page has no `get_draft`: no saved SERP, no keyword, and no `update_draft`. Keytomic reads it; the user's CMS or code changes it. A URL is a Keytomic article only when it is the `publication.url` of one; otherwise treat it as a site page.

## One page

1. **The page.** Read the URL with web fetch. With no web fetch, ask the user to paste the page text, and skip the checks that need the HTML.
2. **The keyword.** `search_analytics_query` with the query dimension and a filter on the page URL (last 28 days); read all pages of rows and sort by impressions yourself (rows with 0 clicks can come in name order). Take the top query that matches the page's purpose; skip brand queries (the brand terms of the profile), misspellings, and queries that look like noise. Confirm the keyword with the user. No Search Console → ask the user.
3. **Technical gate (first).** Nothing else counts while one of these fails:
   - `inspect_urls` with the URL: indexed or not, Google's canonical, and the last crawl.
   - The raw HTML (the head too): `<title>`, meta description, one self-referencing canonical, no robots `noindex`, the H1 and the main text in the server HTML. When the client's fetch gives only the page text, say which of these checks it could not do.
   - Bing (in `inspect_urls`): report what it says (crawled, indexed, or not); crawled is not the same as indexed.
   - `robots.txt` of the site: it does not block Googlebot, Bingbot, OAI-SearchBot, or PerplexityBot on the page.
4. **The SERP.** No snapshot is saved for a site page. With the client's web search, read the first 5 results that load (a page that refuses, such as a 403, is left out and named); say the order is the search tool's, not Google's ranks. With no web search, skip the comparison and say so. When the results are list articles and the page is a product page, say so: the page answers a different need.
5. **On-page checks and information gain.** Follow `references/serp-and-gain.md` from "The gap table". For a site page, the fields are the HTML `<title>`, the meta description, and the H1. For AI answers also check: a short definition near the top, a real `<table>` (not a picture or divs), and claims with a source (the guardrails of the profile).
6. **The plan.** As in Step 4 of SKILL.md, with the exact old and new text of each change, and the link map of `references/internal-links.md`.
7. **The edit.** Follow section 3 of `references/internal-links.md` (WordPress MCP, the repository, or by hand). Each page needs its own yes.

## Titles for many pages

When the user wants the titles of many pages checked:

1. `get_search_insight` with `kind: underperforming` and `dimension: page`: pages with fewer clicks than their position should give. Then `kind: low_hanging_fruits` with `dimension: page`: pages just below the top results.
   For each page, read its queries (`search_analytics_query`, query dimension, page filter). When the top query is a brand query, a new title does not fix the click rate (the click often goes to another page of the brand): mark it "keep" and say why.
2. For each page: the current title (`get_draft` `seoTitle` for a Keytomic article; the HTML `<title>` by web fetch for a site page) and its top query.
3. Show one table and let the user pick:

| Page | Top query | Current title | New title | Why |
|---|---|---|---|---|

4. Save the picked ones: a Keytomic article with `update_draft` `seoTitle` (and `seoDescription` when it changes); a site page by the edit route above. A published article changes on the live site only after a publish.

Use the title checks and patterns of `references/serp-and-gain.md`.
