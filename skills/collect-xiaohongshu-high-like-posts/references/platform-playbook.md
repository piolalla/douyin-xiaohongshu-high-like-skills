# Xiaohongshu discovery playbook

## Source priority

1. Signed-in `xiaohongshu.com/search_result` surfaces.
2. Verified personal/studio/official profiles.
3. Current-session result links carrying access parameters.
4. `xhslink.com` share links.
5. Note detail modal/page for final verification.

## Build the entity map

Derive terms from current platform evidence, not an old final list. Record the evidence URL for each item:

- standard name and unambiguous aliases;
- verified personal and studio/agency accounts;
- works and official work accounts;
- roles;
- events, programs, awards, campaigns, and brands;
- recurring authors, tags, and context clusters found during discovery.

The map may expand during discovery. Every new term must have evidence and a category.

## Required search matrix

Execute and log each applicable row:

| Branch | Required surfaces |
|---|---|
| Standard name | 全部、图文、视频 |
| Exact-name topic | Real topic/tag page; if unavailable, search exact topic text and verify visible topic state |
| Personal account | Verified profile, every visible post through cutoff |
| Studio/agency | Verified profile through cutoff when present |
| Works | `name + work`; relevant official work account/profile |
| Roles | `name + role` |
| Events/programs | `name + event/program/award` |
| Brands/campaigns | `name + brand/campaign`; relevant official account |
| Result-led clusters | Same author, event, tag, or context for likely finalists |

A required row is not complete merely because text was typed. Before capture, verify:

- URL/search keyword matches the intended query;
- selected tab/filter/topic matches the intended surface;
- visible results reflect the intended state.

Store this proof in `coverage-log.jsonl`. If state cannot be verified, mark the row `failed`, do not credit its candidates with that provenance, and trigger fallback/retry.

## Profiles and official accounts

Open the verified personal profile even when name search already finds posts. Capture every note on/after cutoff, not just cards above the like floor, so official-account recall can be reconciled. Do the same for an available studio/agency profile.

For work, brand, media, event, or program accounts, require visible evidence that the account/context is official and the requested person is the subject. Sweep relevant date windows and backfill neighbors around likely finalists.

Log:

- profile URL and verification evidence;
- visible total note count when shown;
- number observed on/after cutoff;
- number captured;
- inaccessible cards and unexplained gaps.

An unexplained profile gap blocks completeness.

## Capture, persistence, and saturation

Xiaohongshu grids can be virtualized and lazy-loaded.

1. Capture current cards before each scroll/load action.
2. Immediately persist `note_id`, exact href, title, author, date display, like display, intended query, verified active query/filter, and capture time.
3. Merge externally by `note_id`; retain all proven discovery sources.
4. Continue past the first old-dated card because results may be relevance-sorted.
5. After crossing cutoff, require three consecutive load cycles with no new in-scope IDs. A load cycle must include a real scroll/load attempt and a post-load capture.
6. Log earliest visible date, raw count, unique additions, and stop reason for every surface.

On reset, resume from durable files. Never manually recreate candidates from recollection or prior console output.

## Candidate and neighbor expansion

Use the candidate floor for initial capture, but also retain below-floor official-profile posts needed for reconciliation. For every possible finalist or supplied omission:

- inspect the author's adjacent posts in the relevant period;
- search the same event/work/role/tag context;
- inspect relevant official accounts;
- add newly evidenced terms to the entity map and run the corresponding branch.

Do not expand CP-only terms. CP metadata can be retained when the standard person is independently confirmed.

## Detail verification

- Enter via the current-session card whenever possible.
- Preserve access parameters.
- If a naked URL fails, re-search and enter through a fresh card.
- Attempt a second valid route before calling an item inaccessible.
- Wait for media and metadata to load before classifying format.
- Read visible publication time; never infer it from note ID encoding.
- Read the main detail like control. Preserve raw display and numeric meaning/bounds.
- Treat `10万+` and similar displays as lower bounds.

## Failure semantics

Login failure, filter mismatch, hashtag failure, unstable loading, unverified profile identity, pending possible finalists, or unexplained reconciliation gaps mean `incomplete`, not “no results.” Required-surface failure prohibits final rendering.
