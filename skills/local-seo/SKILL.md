---
name: local-seo
description: >-
  Improve a local business's place on Google Maps with Keytomic Local SEO and
  its Google Business Profile. Use when the user asks how their business ranks
  on Google Maps or in the map pack, which local businesses beat them, why a
  competitor shows first, how their Google Business Profile performs (calls,
  direction requests, views), wants to read or reply to Google reviews, get
  more reviews, write a Google Business Profile post, change the description,
  website, phone, categories or opening hours on Google, or change the Local
  SEO keywords.
metadata:
  version: 1.0.0
  author: keytomic
  source: https://github.com/epicx-labs/keytomic-mcp/blob/main/skills/local-seo/SKILL.md
---

# Local SEO

Keytomic searches Google Maps each week for the business's Local SEO keywords from 49 points around it (a Grid Scan), and reads its Google Business Profile live from Google. This skill tells the owner where the business shows on the map, how the leaders are different, and the next actions. Then it makes the changes that Keytomic can make on Google, each after a yes.

The read tools need `local:read`. The tools that change data need `local:read` and `local:write`. `list_calendar_topics` (Workflow 3) needs `content:read`. If a call fails with a scope error, tell the user to sign in to keytomic MCP again and approve all scopes.

## Onboarding first

Before other work on a Keytomic site, call `get_project` with the default sections for that site (after `list_sites`) and check the onboarding gate of the `workspace-setup` skill. If a required item is missing, first do only the guided setup steps of that skill for the missing items, unless the user says to continue without it in this conversation. Then come back to this request.

## Setup

Call `list_sites`. Each site lists its businesses (Maps Listings) in `localSeo.businesses`, each with its `businessProfile` state when Keytomic can connect profiles. A site with more than one business: ask which one, and pass its `businessId` to every call. Name a business by its title and address. Never show a projectId, businessId, reviewId or postId.

```
State                                     → What to do
├── No businesses, or status not_linked   → give the localSeoUrl: the owner links the Maps Listing
│                                           on the Local SEO page. No tool links it.
├── businessProfile not_connected,        → the rankings work; the profile parts do not. Give the
│   needs_reconnect or wrong_business       localSeoUrl: the owner connects the right Google account.
├── No businessProfile field              → only the rankings; the profile and review tools are not there.
├── No localSeo key in list_sites         → Local SEO is off, or this connection lacks local:read. Tell the user
│                                           to sign in to keytomic MCP again and approve all scopes. Still
│                                           missing → stop.
└── Keyword status not_scanned            → no Grid Scan searched it yet. Give nextScanAt.
```

The first setup (link, connect, first keywords) is in the `workspace-setup` skill.

## Workflow 1: Local SEO report

Read, in this order. All reads spend nothing.

1. `get_local_rankings` with no `keyword`: the keywords, the latest Grid Scan, the report and `changes`.
2. `get_local_rankings` with the main keyword (the one the user names, else the first keyword): its leaderboard: the top 20 Maps Businesses, plus the business itself (`isOwner: true`) when it is not among them, with what Google Maps shows about each. About 25 KB: read one keyword unless the user asks for more.
3. When the profile is connected: `get_business_profile` with `sections: ["performance", "info", "hours", "details", "posts"]`, and `list_business_profile_reviews` (first page).

Report:

1. **Map position.** For each keyword: found at `foundCount` of 49 points, in the top 3 at `top3Count`, average rank `averageRank` where it was found. Draw the `grid` of the main keyword as text: 7 rows from the north, each from west to east, the rank at each point, `·` where the business is not in the top 100 (null), `x` for `failed` and `?` for `pending`. The business is in the middle. Name the side where it is weak, for example "not found north of the office".
2. **What changed.** When `changes` is not null: the rank, found and top 3 numbers before and after for each keyword, and `ownerInsights` and the `insights` of each keyword (title, detail, next step). Keytomic words these as "at the same time", not as causes: keep that wording. Null → this is the first scan.
3. **How the leaders differ.** One table: the business against the 3 leaders of the leaderboard (most `pointsInTop3`). Columns: points in the top 3 (`pointsInTop3`), average rank, and from `business`: stars and reviews (`rating.value`, `rating.votesCount`), photos (`totalPhotos`), extra categories (`additionalCategories`), claimed (`isClaimed`). Leave out an entry whose `business` is null. Name the biggest difference. Say "the leaders have", never "they rank because": the data shows differences, not causes. Do not copy their phone numbers or addresses.
4. **Profile checks** (connected profile only):
   - Categories: the main category against the leaders; extra categories that most leaders use and the business does not, when they fit the business.
   - Reviews: `totalCount` and `averageRating` against the leaders; reviews with no owner reply.
   - Photos: the business's `totalPhotos` from the leaderboard against the leaders. No tool adds photos: the owner adds them on Google.
   - Posts: the days since the newest post. More than 30 days → stale.
   - Description: empty or short, or without the main service and the city.
   - Website: not the site's domain → ask the user. A phone of another country than the address → ask the user; do not call it an error.
   - Hours: missing, or open 24 hours on every day → ask whether that is true.
   - `details.hasPendingEdits: true` → Google is checking an edit; say so.
5. **Customer actions.** `performance`: calls, direction requests, website clicks, Maps views and Search views of the last 28 days against the 28 days before, and the search terms of the last month.
6. **Keytomic's first step.** `firstStep`, as Keytomic words it (title, detail, next step), when it is not null.
7. **Next 5 actions,** strongest first. Each says who does it: Keytomic after a yes (Workflows 2 to 5), or the owner on Google (photos, the main category, asking customers for reviews).

## Workflow 2: Reviews

1. Call `list_business_profile_reviews`. Show the reviews with no owner reply first, low stars first. Page with `nextPageToken` as `pageToken`. `business_profile_not_verified` → Google lists no reviews because the business is not verified, or the Google account is not its owner: tell the user.
2. For each review the user picks, write a reply:
   - Thank the reviewer, and name what the review says.
   - A low-star review: say sorry for the problem, say what changes or how to reach the business, no argument.
   - Short: 2 to 4 sentences. In the language of the review.
   - No private data, no offer of money or a reward for a changed review.
   - For a clinic, a lawyer or a similar service: never confirm that the reviewer was a customer or a patient.
3. Call `reply_to_review` with `reviewId` and `comment` and no `confirm`: it returns the plan and sends nothing.
4. Show the plan with the exact reply. It is public on Google under the business name. Get a yes, then call again with the same input and `confirm: true`. A changed reply needs a new plan call. One review at a time.
5. Read the reviews again: the reply state is `live`, `checking` (Google checks it) or `refused`.

`delete_review_reply` deletes an owner reply (the review stays): plan call, show the plan with the reply, get a yes, then `confirm: true`.

**More reviews.** Give the `reviewUrl` (details section) and a short message the owner can send to recent customers. Never write reviews, never ask only happy customers, never offer a reward for a review: Google does not allow these.

Reviewer names and review text stay in this conversation. Never put them in a file.

## Workflow 3: Posts

1. Find a subject: a new article of the site (published topics of `list_calendar_topics`), an offer or an event the user names, or a service of the brand profile.
2. Write the post:
   - `update`: text (at most 1,500 characters) and a button.
   - `offer`: a title (at most 58 characters), start and end day (YYYY-MM-DD), text, `couponCode` and `terms` (send an empty text when there is none).
   - `event`: a title, start and end day and time (HH:MM), text and a button.
   - Button: `none`, `call` (calls the profile's phone), or `book`, `order`, `buy`, `learn_more`, `sign_up` with a `link`.
   - Text only: a post with a photo is made on the Local SEO page.
3. Call `create_business_profile_post` without `confirm`: it returns the plan. Show the plan with the exact post, get a yes, then call again with the same input and `confirm: true`. Each confirmed call makes one more post. A changed post needs a new plan call.
4. Delete a post: call `delete_business_profile_post` with its post id without `confirm`, show the plan with the post text from the `posts` section, get a yes, then `confirm: true`.

## Workflow 4: Profile edits

Each edit: read the current value with `get_business_profile`, call the tool without `confirm` (the plan; it sends nothing), show the old value and the plan, get a yes, then call again with the same input and `confirm: true`. A changed input needs a new plan call. Google checks the edit before it shows.

```
Change                         → Tool
├── Description (≤ 750 chars),  → update_business_profile_info with edit { field, value }
│   website, phone                (one field per call)
├── Add an extra category       → add_business_profile_category with the name as Google writes it
├── Remove an extra category    → remove_business_profile_category with its name from the info section
└── Opening hours, holidays     → update_business_profile_hours with only what changes
```

- A good description says what the business does, for whom, and where, in plain words, with no keyword lists and no links.
- Categories: add only categories that describe the business. The plan shows all the categories after the edit. No tool changes the main category: the owner does it on Google.
- Hours: send the days that change, each with all its periods after the edit, and the special days to add or remove.
- Never suggest adding keywords or a city to the business name: Google does not allow it.

When the edit tools are not there, Keytomic cannot edit profiles, or this connection lacks `local:write`: tell the user to sign in to keytomic MCP again and approve all scopes. If the tools are still not there, give the exact text, and the owner makes the change on Google.

## Workflow 5: Keywords

1. Read the current keywords from `get_local_rankings`.
2. Suggest up to 5 searches a nearby customer makes: the service plus the city or area, the service plus "near me", and the main category. Use the brand profile and the Search Console queries that name a place. Not the brand name.
3. Each keyword is 49 map searches in each weekly Grid Scan, against the workspace's Local SEO Usage Limit. Read `get_project` with `sections: ["usage"]` and show what is left. Get a yes.
4. Call `set_local_seo_keywords` with every keyword the list must have (1 to 5, each at most 80 characters): it replaces the list. The next weekly Grid Scan searches them.

## Do not

- Call with `confirm: true` before the user saw the plan of that exact input and said yes
- Write reviews, ask only happy customers for reviews, or offer a reward for one
- Suggest keywords in the business name, a fake address, or a category that does not describe the business
- Say a leader ranks because of one difference
- Fabricate ranks, review counts, photo counts or performance numbers
- Copy reviewer names, review text, or the phone numbers and addresses of other businesses into a file

## Errors

- `business_required` → the site has more than one business. Ask which one, then call again with its `businessId`.
- `business_not_found` → read `list_sites` again for the businesses.
- `listing_required` → no Maps Listing: give the `localSeoUrl`.
- `unknown_keyword` → the keyword is not a Local SEO keyword of the business; the error lists them.
- `business_profile_not_connected`, `business_profile_needs_reconnect`, `business_profile_wrong_business` → give the `localSeoUrl`: the owner connects the Google account that manages this business.
- `business_profile_not_verified` → Google lists no reviews for this profile (Workflow 2).
- `business_profile_unavailable` → Google did not answer. On a read: wait `retryAfterSeconds`, then retry one time. On an edit: the edit may be on Google or not. Read it again (`list_business_profile_reviews` or `get_business_profile`) before any new call, so that no second post or reply goes out.
- `business_profile_rate_limited` → Google allows 10 edits a minute for each profile. Wait a minute.
- `business_profile_edit_refused` → Google did not accept the edit. The owner makes it on Google.
- `hours_unsupported` → Keytomic cannot edit these hours. The owner edits them on Google.
- `category_no_match` → no category with that exact name. Ask for the name as Google writes it.
- `review_gone`, `post_gone` → read the reviews or the posts again.
- `keywords_invalid` → at most 5 different keywords, each at most 80 characters.
- `keywords_required` → keep at least one keyword.
- `search_failed` → wait `retryAfterSeconds`, then retry.
- `subscription_required`, `trial_not_included` → Local SEO needs an active paid plan. Tell the user, then stop.
- `permission_denied` → the user's role cannot change this site. Tell the user to ask a workspace owner.
- Never offer a plan upgrade or billing link, also when the error has `upgradeUrl`.

## Related

- `workspace-setup` — link the Maps Listing, connect the Google Business Profile, and the first keywords
- `content-planner` — articles for local searches, and subjects for posts
- `site-performance` — Search Console queries that name a place
- `search-competitors` — competitors in Google web search, not on the map
