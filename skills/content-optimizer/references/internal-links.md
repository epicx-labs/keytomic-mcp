# Internal links for one article

Follow `references/link-rules.md` for every link.

## 1. Find the pages

- **Keytomic articles:** `list_calendar_topics` (all pages). Keep the ones with a written article. The list has no URL: read `get_draft` of each candidate for `publication.url` (only published ones can be linked to).
- **The site's other pages:** `list_sitemap_urls` (product, feature, pricing, and service pages); it needs Search Console. With `gsc_not_connected`, read the sitemap URLs in `sitemapInventory.brand.sources` of `get_project` (sections `["profile"]`) with web fetch. Keytomic does not edit these pages.
- **Traffic:** `get_search_insight` with `kind: top_rankings` and `dimension: page` gives the pages with the most clicks. A link from a page with traffic is worth more. With no Search Console, say the picks are by topic only.

## 2. Links out of this article

Pick 2–4 new targets whose topic the article already talks about (links already there are kept and do not count): at least one money page (pricing, product, feature, service, comparison) when one fits, and related articles in the same topic cluster. Fewer is fine when few pages match the topic. Link only to published pages (a draft has no live URL).

## 3. Links into this article

Pick 2–5 pages that talk about the article's topic, the ones with traffic first. Link into the article only when it is published, or in the same run as its publish.

- **A Keytomic article** → edit it with `update_draft` `contentEdits` after a yes. It changes on the live site only when it is published again: ask about each one.
- **A page that Keytomic does not edit** → read `get_project` `sections: ["destinations"]` for the provider, then ask the user how they edit that page:
  - **WordPress:** "Connect a WordPress MCP server (or plugin) to this client, and I can add the links." When the client has a tool that edits the page, show each link, get a yes for each page, then edit.
  - **A site in a code repository** (often with a webhook or API destination): "Give me the repository (for example on GitHub), and I can add the links and open a pull request." Edit the files only when this client works in that repository, and open the pull request only after a yes.
  - **Other cases, or the user says no:** give a list to do by hand.

## 4. The link map

Show the map in the plan of Step 4 of SKILL.md, before any edit:

```
                    ┌─ /pricing                     "compare plans for small teams"      new
  <this article> ──┼─ /features/keyword-research   "find keywords your rivals miss"     new
     (out)         └─ /blog/related-post           "write a content brief"              kept
  /blog/post-a  ───┐
  /blog/post-b  ───┼─→ <this article>   (in)
  /pricing      ───┘   by hand: WordPress
```

Mark each link `new`, `kept` (already there), or `by hand`.

## 5. The by-hand list

| Page | Find this sentence | Link these words | To |
|---|---|---|---|

Give it after the save, with one line on how to add a link in the user's CMS.
