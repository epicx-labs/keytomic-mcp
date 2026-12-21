# Optional features: Step 7 of the guided setup

This file is part of the `workspace-setup` skill. Use it in Step 7 of Workflow 1, after the status card of Step 1. The rows, the reads, and the pending states are in Step 1 of SKILL.md.

Go through the pending rows in the order of the card. Then, if AI Visibility is set up and was not pending, ask one time if the user wants to see or change the prompts. AI Visibility also comes when the user asks for it. These features are optional: say in one line what each one does, and accept a skip at once. For each write, show the exact change and its cost, get a yes, call the tool, then read again and show the result. Later changes can also be made with the skills named in Related of SKILL.md.

## AI Visibility: prompt discovery and the prompts

It shows how often AI answers name the brand. Follow `references/visibility-prompts.md`, which Step 7 of SKILL.md tells you to read.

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
