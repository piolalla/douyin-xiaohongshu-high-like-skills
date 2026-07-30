# Final dataset contract

Use one JSON object:

```json
{
  "platform": "douyin",
  "celebrity": "标准姓名",
  "cutoff_bjt": "2026-07-16T00:00:00+08:00",
  "threshold": 50000,
  "verified_at_bjt": "2026-07-21T07:10:00+08:00",
  "run_mode": "independent_rerun",
  "coverage_status": "complete",
  "coverage_gates": {
    "official_profile": {"status": "complete", "notes": ""},
    "name_general": {"status": "complete", "notes": ""},
    "name_video": {"status": "complete", "notes": ""},
    "name_hashtag": {"status": "complete", "notes": ""},
    "dynamic_terms": {"status": "complete", "notes": ""},
    "creator_clusters": {"status": "complete", "notes": ""},
    "proactive_recall_audit": {"status": "complete", "notes": ""}
  },
  "search_log": [],
  "posts": [],
  "excluded_or_pending": []
}
```

Each search-log row must include:

```json
{
  "branch_type": "name_video",
  "query_or_account": "标准姓名",
  "surface": "视频",
  "batches_inspected": 8,
  "effective_loads": 7,
  "raw_cards_read": 160,
  "unique_candidates_added": 24,
  "earliest_visible_date": "2026-06-30",
  "cutoff_crossed": true,
  "ordering": "mixed",
  "consecutive_no_new": 3,
  "terminal_state": "stable_after_cutoff",
  "stop_reason": "3 successful no-new loads after cutoff",
  "errors_or_limits": ""
}
```

Rules:

- `terminal_state` is `exhausted`, `stable_after_cutoff`, or `blocked`.
- `stable_after_cutoff` requires at least three successful no-new pages/loads.
- Mixed or unknown ordering requires at least five effective pages/batches unless terminal state is `exhausted`.
- Failed scrolls do not increment `effective_loads` or `consecutive_no_new`.

Every final post must contain:

```json
{
  "aweme_id": "7660000000000000000",
  "title": "完整文案或简洁作品名",
  "author": "作者昵称",
  "published_bjt": "2026-07-17T12:10:00+08:00",
  "published_display": "07-17 12:10",
  "likes_search_display": "7.0万",
  "likes_detail_display": "70.2K",
  "likes_detail_value": 70200,
  "likes_verified_at_bjt": "2026-07-21T07:10:00+08:00",
  "url": "https://www.douyin.com/video/7660000000000000000",
  "content_format": "video",
  "matched_by": ["tag:#姓名"],
  "tags": ["#姓名"],
  "content_type": "多人",
  "relevance_status": "confirmed",
  "threshold_status": "qualified",
  "verification_status": "detail_verified",
  "source_queries": ["姓名", "#姓名"],
  "user_supplied": false,
  "notes": ""
}
```

Rules:

- Use ISO 8601 with `+08:00`.
- Preserve numeric and raw-display likes.
- Allow `content_type` only `单人` or `多人`.
- Use `detail_verified` only after reading a detail/share page.
- Keep blocked candidates outside `posts`.
- Every `search_only` candidate must include `likes_search_value`.
- If a `search_only` candidate meets the final threshold, `coverage_status` must be `incomplete_draft`.
- Preserve all discovery queries/accounts after merging.
- Approximate dates cannot enter final machine fields.
- `complete` requires every mandatory coverage gate to be `complete` or `exhausted`.
