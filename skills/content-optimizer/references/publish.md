# Publish an article and check where it went

`publish_draft` needs the `content:publish` and `content:read` scopes. A scope error → tell the user to sign in to the Keytomic MCP server again and approve all scopes.

## Publish

1. Read the destinations: `get_project` with `sections: ["destinations"]`.
   - None → give the `connectUrl`; the owner connects one in Keytomic. Stop.
   - `status` needs_attention → give its `fixUrl`; do not publish to it.
   - More than one → ask which one. Name each by its name and provider.
2. Pick the mode:
   - `draft` (the default): sent as a draft, not on the live site.
   - `publish`: live at once.
   - `draftMode` not_supported → `publish` only. `draftMode` receiver_decides (a webhook) → the receiver decides.
3. Tell the user the article, the destination, and the mode, and get a yes. Then call `publish_draft` without `confirm`. Most calls return `status: plan` and send nothing; a first draft to a destination that finds posts only by a stored id (such as GoHighLevel) is sent on this call. Read the status: a result that is not a plan was already sent.
4. Show the plan: destination, mode, expected URL, new post or update, daily publish use. Call again with `confirm: true` only after the user agrees.
5. A timeout or `internal_error` → call `get_publication_status` first. The publish can still finish; a second call can use a second daily publish or add a second post.

An imported post that was changed on the site after import: a publish replaces those changes. Say so and ask first.

After a publish, report: the status, the public URL (a draft has none), whether it updated an earlier post, and whether it used a daily publish.

## Where an article went

`get_publication_status` gives the latest publication for each mode of each destination. Report the destination, mode, status (`sent_as_draft`, `published`, `sent_to_receiver`), and URL. For a failed one, give `failureMessage` and `fixUrl`.

## Errors

- `publishing_destination_unavailable` → read the destinations again; give `fixUrl`.
- `draft_mode_not_supported` → offer mode `publish` (it returns a plan first).
- `publication_in_progress` → read `get_publication_status` before a retry.
- `publish_failed` → give `fixUrl`; read `get_publication_status` before a retry.
- `article_slug_taken` → ask for a new slug, save it with `update_draft`, then call `publish_draft` again.
- `draft_not_publishable` → the article has no title, slug, text, or valid image URL; offer `update_draft`.
- `usage_limit_reached` → give `limitName`, used and limit, and `resetsAt`. Stop the publishes.
- `retryable: true` → wait `retryAfterSeconds`, then retry.
- Any error with a `fixUrl` → give the message and the link, then stop.
- Never offer a plan upgrade or a billing link.
- `seoPluginCanOverride` true in `get_draft` → never say the live page shows Keytomic's structured data.
