# Site pages that are not Keytomic articles

A feature, product, pricing, service, or home page has no `get_draft`: no saved SERP, no keyword, and no `update_draft`. Keytomic reads it; the user's CMS or code changes it.

## One page

1. **The page.** Read the URL with web fetch. With no web fetch, ask the user to paste the page text, and skip the checks that need the HTML.
2. **The keyword.** `search_analytics_query` with the query dimension and a filter on the page URL (last 28 days): the query with the most impressions that matches the page's purpose. No Search Console → ask the user.
3. **Technical gate (first).** Nothing else counts while one of these fails:
   - `inspect_urls` with the URL: indexed or not, Google's canonical, and the last crawl.
   - The HTML: one self-referencing canonical, no `noindex`, the H1 and main text in the HTML (not only after JavaScript).
   - `robots.txt` of the site: it does not block Googlebot, Bingbot, OAI-SearchBot, or PerplexityBot on the page.
4. **The SERP.** No snapshot is saved for a site page. With the client's web search, read the top 5 results for the keyword; with none, skip the comparison and say so.
5. **On-page checks and information gain.** Follow `references/serp-and-gain.md` from "The gap table".
6. **The plan.** As in Step 4 of SKILL.md, with the exact old and new text of each change.
7. **The edit.** Follow section 3 of `references/internal-links.md` (WordPress MCP, the repository, or by hand). Each page needs its own yes.

## Titles for many pages

When the user wants the titles of many pages checked:

1. `get_search_insight` with `kind: underperforming` and `dimension: page`: pages with fewer clicks than their position should give. These come first.
2. For each page: the current title (`get_draft` `seoTitle` for a Keytomic article; the HTML `<title>` by web fetch for a site page) and its top query.
3. Show one table and let the user pick:

| Page | Top query | Current title | New title | Why |
|---|---|---|---|---|

4. Save the picked ones: a Keytomic article with `update_draft` `seoTitle` (and `seoDescription` when it changes); a site page by the edit route above. A published article changes on the live site only after a publish.

Use the title checks and patterns of `references/serp-and-gain.md`.
