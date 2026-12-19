# Internal link rules

The same file is in the `internal-linking` and `content-optimizer` skills. Change both copies together: the OpenAI ZIP build fails when they differ.

1. **Body links only.** Nav, footer, and "Related posts" blocks do not count. A link in the body, inside the text the reader reads, carries the topic and gets the click.
2. **Topic match.** Link only to a page whose topic the paragraph already talks about.
3. **Placement.** At least one new link in the upper 40% of the body, before long code blocks, tables, or examples.
4. **How many.** 2–4 new links in a post. At most one link from a page to the same target.
5. **Anchors.** 3–7 words that say what the target page gives: "check your domain reputation", "compare X and Y pricing". Never "click here", "this tool", or "learn more". Use different anchors for the same target across the site; never one anchor more than 3 times.
6. **No nofollow** on an internal link.
7. **Small edits.** Put the link on a phrase that is already in the text. If no phrase fits, add one new sentence that is useful on its own. Never rewrite the paragraph.
8. **Keytomic articles.** Read the article with `get_draft` first. Show the user each link (the page, the sentence with the anchor, the target) and get a yes. Save with `update_draft` `contentEdits`: each `find` copied exactly from the Markdown text. Never send `contentEdits` and `contentMarkdown` in one call. A published article changes on the live site only after it is published again.
