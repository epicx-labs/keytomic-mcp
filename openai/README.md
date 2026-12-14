# OpenAI plugin package

This folder holds the parts of the Keytomic plugin for ChatGPT and Codex that
only the OpenAI plugin directory reads:

- `plugin.json`: the manifest, with the listing text and the release notes
  under `extensions["com.openai"]`.
- `mcp.json`: the remote MCP server.
- `assets/`: the listing logo. `plugin.json` names the file.

The skills come from the shared `skills/` folder at the repo root.
`onboardingSkill` in `plugin.json` names `workspace-setup`, so ChatGPT offers
the setup interview of that skill after a user installs the plugin.

The review block (the review test cases, the starter prompts for review and
the demo video link) is private, so it is not in this repo. Keep it in
`~/.config/keytomic-openai/review.json`, or pass another path with `--review`.
To get it again, open the listing in the OpenAI dashboard, click
**Download release ZIP**, and copy `extensions["com.openai"].review` from its
`plugin.json`.

The OpenAI plugin directory does not read this repo. Each new version is a ZIP
that you upload in the OpenAI dashboard, and each upload gets a review.
A change to the MCP server needs no new ZIP. A change to a skill or to the
listing text does.

## Release a new version

1. Change `version` in `plugin.json` and write new `release_notes`.
2. Build the ZIP with the build script in the private epicx-labs/keytomic
   repo. The script is not in this repo, because the Claude plugin directory
   refuses a plugin repo that has a `.py` file. From a keytomic checkout:

   ```bash
   pnpm zip:openai --plugin-repo ../keytomic-mcp
   ```

   Give `--plugin-repo` the path of your keytomic-mcp checkout. The script
   writes `dist/keytomic-<version>.zip` in that checkout, with the review
   block in its `plugin.json`. It replaces the Claude Code and Cursor
   sign-in sentence in the skills with the ChatGPT and Codex
   sentence when a skill has it, asks for the scopes of the task instead of
   all the scopes, and fails when a skill still names another client.
3. Upload the ZIP in the OpenAI dashboard and submit it for review.

Keep `name` set to `keytomic`, the same as the live listing.
