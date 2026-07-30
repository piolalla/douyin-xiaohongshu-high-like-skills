# Douyin platform playbook

## Source priority

1. Verified official profile/feed: mandatory for the named person.
2. `so.douyin.com`: public discovery.
3. `douyin.com/search`: signed-in supplementary discovery.
4. Relevant verified studio, work, event, and media profiles.
5. `douyin.com/jingxuan`: recent supplement only.
6. Work detail or public share page: final verification.

## Official profile coverage

- Confirm official identity from visible nickname, verification badge, handle, and profile context.
- Record account URL/ID and the evidence used.
- Inspect all video and note works from the cutoff through one older boundary batch.
- Expand horizontal carousels and enter the profile feed; a carousel is never complete profile coverage.
- Capture each visible batch before scrolling.
- If dates are approximate, open details until the cutoff boundary is exact.
- Reconcile the profile-window IDs during the proactive recall audit.

If the official profile is unavailable, mark `official_profile` blocked and make the run `incomplete_draft`.

## Search matrix

Run:

- standard name in 综合, 视频, and exposed 图文/笔记 tabs;
- `#标准姓名`;
- standard name plus dynamically discovered work, role, event, activity, format, and official hashtag terms;
- relevant studio/agency, work/event, and high-yield creator profiles;
- same-author and same-event neighbors for potential finalists.

Do not create CP-only searches. Eligibility requires the standard name or an unambiguous person subject.

## Dynamic term and creator graphs

From each batch, record recurring:

- work and event names;
- role names;
- official hashtags;
- activities such as red carpet, live, interview, roadshow, performance, fan interaction, behind-the-scenes, photo/note;
- authors and verified source accounts.

Prioritize clusters containing:

- a candidate at or above the discovery floor;
- multiple near-threshold cards;
- official/person/studio/work accounts;
- dates near the cutoff;
- repeated results across branches.

Continue expanding until each high-yield cluster is covered or explicitly blocked. Do not hard-code terms for a particular celebrity.

## Pagination and infinite scroll

### Numbered pagination

1. Capture the current page before changing pages.
2. Record page number, card count, unique IDs, earliest date, and additions.
3. Continue to a confirmed final page or, after crossing the cutoff, three consecutive pages with no new in-scope candidates.
4. With mixed/unknown ordering, inspect at least five effective pages before applying the three-page stability rule.

### Infinite or virtual lists

1. Capture the current visible batch.
2. Identify the actual scrolling surface.
3. Scroll and verify an effective load using at least one changed signal: visible IDs, link count, scroll position, or scroll height.
4. Append before the next scroll because older cards may unmount.
5. Require three consecutive effective load cycles with no new in-scope candidates after crossing the cutoff.

An unchanged scroll caused by the wrong surface, timeout, or lazy-load failure is a failed attempt, not a no-new batch. Retry or mark the gate blocked.

## Card parsing

A real card should yield:

- `/video/<aweme_id>` or `/note/<aweme_id>`;
- title/text;
- author;
- date or relative date;
- like display.

Do not confuse pagination, comments, shares, duration, AI summaries, or viewer counts with likes. Preserve the raw display and normalize numeric likes.

## Detail verification

Capture:

- title;
- primary like display;
- exact Beijing publication time;
- author;
- ID and canonical URL;
- name/tag relevance;
- video/note format;
- single/multi judgment.

Try the canonical detail page, then the public share page when supported. Never promote search-card evidence to detail verification.

## Coverage gate states

Use:

- `complete`: required work performed and stopping rule satisfied;
- `exhausted`: UI reached a confirmed terminal end;
- `blocked`: required work could not be completed;
- `not_run`: branch was skipped.

Only `complete` and `exhausted` satisfy a final run.

## Common failure modes

- using only the first 综合 page;
- treating a failed scroll as a stable batch;
- stopping after one old card in mixed ordering;
- relying on the official-account search carousel instead of the profile feed;
- searching only the person’s name and missing official captions without it;
- running only one event term instead of expanding the dynamic term graph;
- skipping studio, work, event, or high-yield author clusters;
- using a large raw candidate count as evidence of recall;
- waiting for the user to identify omissions instead of running a proactive recall audit;
- passing schema validation while required coverage gates are blocked.
