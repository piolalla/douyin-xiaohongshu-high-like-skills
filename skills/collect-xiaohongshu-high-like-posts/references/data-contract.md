# Dataset contract

Use one JSON object:

```json
{
  "platform": "xiaohongshu",
  "celebrity": "标准姓名",
  "cutoff_bjt": "2026-07-01T00:00:00+08:00",
  "threshold": 20000,
  "verified_at_bjt": "2026-07-24T12:00:00+08:00",
  "run_mode": "independent_rerun",
  "completeness_status": "complete",
  "discovery_frozen_at_bjt": "2026-07-24T10:00:00+08:00",
  "required_surfaces": [],
  "profile_reconciliation": [],
  "search_log": [],
  "excluded_or_pending": [],
  "posts": []
}
```

## Required surfaces

Each applicable required branch must have a record:

```json
{
  "surface_id": "standard-name-video",
  "branch": "standard_name",
  "query": "标准姓名",
  "filter": "视频",
  "status": "completed",
  "active_state_verified": true,
  "proof": "URL keyword and selected 视频 tab verified",
  "raw_cards": 120,
  "unique_additions": 18,
  "earliest_visible_bjt": "2026-06-20T00:00:00+08:00",
  "no_new_load_cycles": 3,
  "stop_reason": "cutoff crossed and saturated",
  "errors": []
}
```

Required branch categories are `standard_name`, `exact_name_topic`, `personal_profile`, `studio_profile` when present, `work`, `role`, `event_program`, `brand_campaign`, and `result_led_cluster`. Mark a truly inapplicable conditional branch `not_applicable` with evidence; do not silently omit it.

## Profile reconciliation

For personal and applicable studio profiles, store:

```json
{
  "account_type": "personal",
  "profile_url": "https://www.xiaohongshu.com/user/profile/...",
  "identity_verified": true,
  "visible_total_notes": 106,
  "observed_since_cutoff": 12,
  "captured_since_cutoff": 12,
  "inaccessible_since_cutoff": 0,
  "unexplained_gap": 0,
  "status": "reconciled"
}
```

## Final posts

Every final post must contain:

```json
{
  "note_id": "6a5a0bc40000000001033bb9",
  "title": "作品标题或正文首句",
  "author": "作者昵称",
  "published_bjt": "2026-07-18T12:10:00+08:00",
  "published_display": "07-18 12:10",
  "published_source": "detail_visible",
  "likes_search_display": "2.5万",
  "likes_detail_display": "2.6万",
  "likes_detail_value": 26000,
  "likes_detail_bound": "exact",
  "likes_verified_at_bjt": "2026-07-24T12:00:00+08:00",
  "url": "https://www.xiaohongshu.com/explore/NOTE_ID?xsec_token=...",
  "content_format": "video",
  "content_format_verified": true,
  "matched_by": ["standard_name", "official_context"],
  "relevance_evidence": "Detail visibly identifies the requested person",
  "tags": ["#姓名"],
  "content_type": "单人",
  "relevance_status": "confirmed",
  "threshold_status": "qualified",
  "verification_status": "detail_verified",
  "source_queries": ["姓名"],
  "source_surface_ids": ["standard-name-all"],
  "user_supplied": false,
  "notes": ""
}
```

Rules:

- Use ISO 8601 with `+08:00`.
- `published_source` must be `detail_visible`; do not infer dates from IDs.
- Keep raw likes plus numeric value and `likes_detail_bound`: `exact` or `lower_bound`.
- `10万+` is `lower_bound`; do not claim exact ordering among overlapping lower bounds.
- Allow `content_type` only `单人` or `多人`.
- Use `detail_verified` only after reading the detail page.
- Every `source_query` must point to a completed, active-state-verified surface via `source_surface_ids`.
- Keep blocked, approximate-date, uncertain-relevance, or uncertain-format records in `excluded_or_pending`.
- Each pending item must include `possible_finalist: true|false` and a reason.
- Preserve exact access parameters or a verified working share URL.
- Preserve all proven discovery sources after merging.

## Completeness

`completeness_status: complete` requires:

- non-empty `discovery_frozen_at_bjt`;
- all applicable required surfaces completed and state-verified;
- personal and applicable studio profiles reconciled with zero unexplained gap;
- no pending `possible_finalist`;
- all final posts detail-verified.

Any violation requires `completeness_status: incomplete`. Incomplete data may be validated as a draft audit but must not be rendered as a final ranking.
