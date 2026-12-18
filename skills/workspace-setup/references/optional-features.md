# Optional features: Step 7 of the guided setup

This file is part of the `workspace-setup` skill. Use it in Step 7 of Workflow 1, after the status card of Step 1. The rows, the reads, and the pending states are in Step 1 of SKILL.md.

Go through the pending rows in the order of the card. Then, if AI Visibility is set up and was not pending, ask one time if the user wants to see or change the prompts. AI Visibility also comes when the user asks for it. These features are optional: say in one line what each one does, and accept a skip at once. For each write, show the exact change and its cost, get a yes, call the tool, then read again and show the result. Later changes can also be made with the skills named in Related of SKILL.md.

## AI Visibility: prompt discovery and the prompts

It shows how often AI answers (ChatGPT, Gemini, Perplexity and others) name the brand, from the questions buyers ask.

1. Brand profile review not complete → the setup refuses with `brand_profile_review_required`. Give the `profileUrl` link and skip this feature.
2. Setup status `not_started` or `failed` → offer prompt discovery: Keytomic researches the site and the brand profile and saves Suggested prompts. Keytomic pays for it; it activates no prompt and starts no check. After a yes, call `start_visibility_setup`. Its result gives the status from before the start (`not_started` means it started now); do not call it again in this run.
3. Status `running` (after a start, or from earlier) → go on with the next feature, then read `get_visibility` with `sections: ["overview", "suggestions"]` again, at most 3 times, about 30 seconds apart. Still running → tell the user it continues in Keytomic, give `visibilityUrl`, and stop this feature. `failed` after a start in this run → say so, give `visibilityUrl`, and offer no new start.
4. Read the prompts: `get_visibility` with `sections: ["overview", "suggestions", "prompts"]`. Show the Active prompts and the Suggested prompts (best first) as one numbered list, each with its topic, intent, and a mark when it names the brand (`branded` true for a Suggested prompt, type `branded` for a saved prompt), and `activeSlotsLeft`. Then ask: keep them as they are, or change them? With `activeLimit` 0, say the plan has no Active prompts and stop this feature.
5. To add prompts, draft up to 5 more from the brand profile (offer, audience, competitors) and the user's answers in this run: real questions a buyer asks an AI assistant, each 10 to 500 characters, each with a topic. Let the user pick, edit, add, or remove from the numbered list in one answer (for example "1, 3, 5, and edit 7"), up to `activeSlotsLeft`. With no slot left, offer to pause or archive Active prompts first: show the whole plan (the pauses, then the adds) and get one yes for it; pause first, then read `suggestions` again for `activeSlotsLeft`, then add. If the add is refused after the pause, tell the user and offer to make the paused prompt Active again. This skill has no result for each prompt; to find weak prompts, use the `ai-visibility` skill.
6. Branded prompts: a Suggested prompt with `branded` true, or a text that names a brand term (`brandTerms` of the suggestions section). The site can add at most one in total, and none when `activeBrandedCount` is above 0. Count the picked Suggested prompts, the edits, and the drafts together; when there are too many, ask the user which one to keep, or none.
7. Before the yes, show the final list and the cost: each check asks each Active prompt on each AI platform of the site, and each answer uses one observation of the plan (Active prompts × platforms for each check). Say how the count of Active prompts changes. Then call `add_visibility_prompts` with the picked Suggested prompts as `selectedPromptIds` and the new or edited texts as `customPrompts`. Show the Active prompts of the result and each skipped prompt with its reason; reason `edit` is a Suggested prompt that an earlier edit made: offer to change it with item 8.
8. To change an Active prompt: `update_visibility_prompt` with the text and `expectedRevision`, or with a state (paused or archived), after a yes. A text edit of an Active prompt makes a new prompt with a new promptId and archives the old one, which keeps its answers: say so before the yes.
9. Refusals: `check_running` → a check runs now; try again when it ends. `active_prompt_limit_reached` → say the plan's Active limit is reached; offer to pause a prompt, never an upgrade. `setup_branded_limit_exceeded` → drop a branded prompt (item 6), then ask again. `saved_prompt_limit_reached`, `prompt_duplicate`, or `prompt_revision_conflict` → give the message, read the prompts again, and ask.
10. Say when the next check runs: `nextRunAt` of the overview. Starting a check now belongs to the `ai-visibility` skill.

## Local SEO

Only when `list_sites` has a `localSeo` key for the site. It tracks the business in Google Maps for local searches. Pass `businessId` when the site has more than one business.

- No business → ask one time if the business serves customers in one area and has a Google Maps listing. If not, the row is "not used" for the rest of this run: do not count it as pending, and do not offer it again in Step 8. If yes, give the `localSeoUrl` of `get_local_rankings`: the owner links the Maps Listing in Keytomic. No tool does it.
- `businessProfile` not_connected, needs_reconnect, or wrong_business → the owner connects or fixes the Google Business Profile in Keytomic: give the `localSeoUrl` of `get_local_rankings` for that business. No tool does it.
- No keywords → suggest up to 5 local searches from the brand profile, such as "<service> near me" or "<service> <city>". Each keyword is 49 map searches in each weekly Grid Scan, against the workspace's Local SEO Usage Limit: read `get_project` with `sections: ["usage"]` and show what is left before the yes. After a yes, call `set_local_seo_keywords` with every keyword.

## Search Competitors

It compares the site with competitors in Google search.

- `first_visit` → give the `searchCompetitorsUrl`: the owner starts the first analysis in Keytomic. No tool starts it.
- `no_country` → the brand profile needs a primary country and language: edit it with Workflow 3 of SKILL.md, after a yes.
- `profile_review_required` → the brand profile review comes first: give the `profileUrl`.

## Reddit Opportunities

It finds Reddit threads where the brand can help.

- Last scan failed → say so with its date. If `checkNowAvailableAt` is null or past, offer a scan with `scan_reddit` (Keytomic pays; after a yes); otherwise say the next scan runs at `nextCheckAt`. A `manual_check_used` refusal of `scan_reddit` → give `checkNowAvailableAt` and `nextCheckAt`.
- No topics → offer one or both ways:
  - Start a scan with `scan_reddit`: Keytomic pays, and the first scan makes the topics from the brand profile. One manual scan each UTC day: when `checkNowAvailableAt` of the settings is in the future, do not offer it; give that time and `nextCheckAt`.
  - Write up to `topicLimit` topics with the user. Ask for the subreddits (empty searches all of Reddit) and the Agent Mode (founder or user: the voice of the replies). Save them with `update_reddit_settings`. A save with new topics makes one AI call. It starts no scan: the threads come with the next daily scan at `nextCheckAt`.

## Backlink gap competitors

The gap list finds sites that link to competitors but not to this site. Read the list from `backlinkOpportunityCompetitorDomains` in the profile section.

- None → let the user pick up to 10 domains, starting from the brand profile competitors (the `domain` of each). After a yes, call `set_backlink_competitors`.
- A change → `set_backlink_competitors` replaces the whole list: send every domain to keep plus the change, at most 10, after a yes.
- It spends no credits; the gaps come after the next view of the Backlinks page. Read the profile section again to confirm. These are not the Search Competitors (`add_search_competitor`) or the brand profile competitors (Workflow 3 of SKILL.md); if the user says "add a competitor", ask which list.
