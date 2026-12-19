# SERP check, information gain, and on-page checks

## The SERP

`serpSnapshot` of `get_draft` has the keyword, the market, the check time, and each result's rank, title, URL, domain, and whether it is on the site's own domain. It has no page text.

- `serpSnapshot` null → say no SERP was saved for this article. Ask whether to read the top results with the client's web search; with no web search, skip the comparison and do only the on-page checks.
- Say the check time: a snapshot older than about 3 months can be out of date.
- Check `market`, `locationCode`, and `languageCode` against the article's language and the results: when they disagree (for example market United Kingdom with a German language code, and English results), say so; the results may not be the ones the article competes with.
- A result on the site's own domain → name it: the article can compete with the site's own page.
- Read the top 5 results (not the site's own) with the client's web fetch, when it has one. A page that does not load → leave it out and say so. With no web fetch, compare by titles and domains only, and say the comparison is partial.

For each page read, note: the H2 sections, the word count (about), the facts and numbers with their sources, tables, lists, FAQ, images or tools, and the date it was last updated.

## The gap table

| Element | This article | #1 | #2 | #3 | #4 | #5 |
|---|---|---|---|---|---|---|
| Words (about) | | | | | | |
| Answers the query in the first 100 words | | | | | | |
| <each main section> | | | | | | |
| Table | | | | | | |
| FAQ | | | | | | |
| Data with a source | | | | | | |

- A section that 3 or more results have and the article does not → high priority.
- A section that 1 or 2 have → medium.
- Something none of them have → information gain (below).

## Information gain

Information gain is what the article gives that the top results do not. Use only these sources, and name each one in the plan:

1. The brand: `get_project` sections `["profile"]` (the offer, the products, the audience, the guardrails). Only what it says.
2. The site's own data: Search Console and Google Analytics through the Keytomic tools.
3. A primary source the client can open: an official page, a study, a standard, documentation. Give its URL.
4. The user: experience, numbers, cases, or quotes they give in this conversation. Ask for them: "Do you have a number, a customer result, or a step from your own work for this section?"

Never use a fact from a competitor page as the gain: that is the same information. Never invent a number, a quote, a case, or a test. When a section needs a fact that no source gives, write the section without it, or ask the user.

## On-page checks

Check each item against the primary keyword. Fix only what fails; no small word changes just to touch the article.

| Check | Pass |
|---|---|
| SEO title (`seoTitle`) | 40–55 characters without a " \| Brand" ending, keyword near the front, a clear benefit or modifier, not the same as another title of the site |
| Meta description (`seoDescription`) | 135–155 characters, says what the reader gets, no keyword stuffing |
| Title (`title`, the H1) | matches the query and the SEO title; one H1 only |
| Lead | the first 80–120 words answer the query directly |
| H2s | real questions and sub-intents of the query, not "Overview" or "Details" |
| Table | at least one table for data, steps, prices, or a comparison, when the topic has such data |
| FAQ | 3–5 short answers to real questions (from Search Console queries or the SERP), when the top results have one |
| Freshness | no out-of-date year, number, or product name |

For a title, write 3 options and recommend one. Patterns: how-to "How to <task>", list "<N> best <things> for <audience>", comparison "<A> vs <B>: which is better", definition "What is <term>?". Do not add hype words the SERP does not use.
