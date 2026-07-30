#!/usr/bin/env python3
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


ID_FIELDS = {"douyin": "aweme_id", "xiaohongshu": "note_id"}
VALID_TYPES = {"单人", "多人"}
REQUIRED_DOUYIN_GATES = (
    "official_profile",
    "name_general",
    "name_video",
    "name_hashtag",
    "dynamic_terms",
    "creator_clusters",
    "proactive_recall_audit",
)
VALID_GATE_STATES = {"complete", "exhausted", "blocked", "not_run"}
FINAL_GATE_STATES = {"complete", "exhausted"}
VALID_COVERAGE_STATES = {"complete", "incomplete_draft"}
VALID_TERMINAL_STATES = {"exhausted", "stable_after_cutoff", "blocked"}
VALID_ORDERING = {"chronological", "mixed", "unknown"}


def parse_iso(value, field, errors, index=None):
    label = f"posts[{index}].{field}" if index is not None else field
    if not isinstance(value, str) or not value:
        errors.append(f"{label} must be a non-empty ISO 8601 string")
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        errors.append(f"{label} is not valid ISO 8601: {value!r}")
        return None
    if parsed.tzinfo is None:
        errors.append(f"{label} must include a timezone offset")
        return None
    return parsed


def validate_douyin_coverage(data, threshold, allow_draft, errors, warnings):
    coverage_status = data.get("coverage_status")
    if coverage_status not in VALID_COVERAGE_STATES:
        errors.append(
            "coverage_status must be complete or incomplete_draft for a Douyin independent rerun"
        )

    gates = data.get("coverage_gates")
    if not isinstance(gates, dict):
        errors.append("coverage_gates must be an object for a Douyin independent rerun")
        gates = {}

    for gate_name in REQUIRED_DOUYIN_GATES:
        gate = gates.get(gate_name)
        if not isinstance(gate, dict):
            errors.append(f"coverage_gates.{gate_name} must be an object")
            continue
        state = gate.get("status")
        if state not in VALID_GATE_STATES:
            errors.append(
                f"coverage_gates.{gate_name}.status must be one of "
                f"{sorted(VALID_GATE_STATES)}, got {state!r}"
            )
        if coverage_status == "complete" and state not in FINAL_GATE_STATES:
            errors.append(
                f"complete coverage requires {gate_name} to be complete or exhausted"
            )

    search_log = data.get("search_log")
    if not isinstance(search_log, list):
        return
    for index, row in enumerate(search_log):
        if not isinstance(row, dict):
            errors.append(f"search_log[{index}] must be an object")
            continue
        prefix = f"search_log[{index}]"
        for field in ("branch_type", "query_or_account", "surface", "stop_reason"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")
        for field in (
            "batches_inspected",
            "effective_loads",
            "raw_cards_read",
            "unique_candidates_added",
            "consecutive_no_new",
        ):
            if not isinstance(row.get(field), int) or row[field] < 0:
                errors.append(f"{prefix}.{field} must be a non-negative integer")
        if not isinstance(row.get("cutoff_crossed"), bool):
            errors.append(f"{prefix}.cutoff_crossed must be boolean")

        ordering = row.get("ordering")
        terminal = row.get("terminal_state")
        if ordering not in VALID_ORDERING:
            errors.append(
                f"{prefix}.ordering must be one of {sorted(VALID_ORDERING)}"
            )
        if terminal not in VALID_TERMINAL_STATES:
            errors.append(
                f"{prefix}.terminal_state must be one of "
                f"{sorted(VALID_TERMINAL_STATES)}"
            )
        if terminal == "stable_after_cutoff":
            if row.get("cutoff_crossed") is not True:
                errors.append(
                    f"{prefix} cannot be stable_after_cutoff before crossing the cutoff"
                )
            if row.get("consecutive_no_new", -1) < 3:
                errors.append(
                    f"{prefix} stable_after_cutoff requires at least 3 no-new cycles"
                )
        if (
            ordering in {"mixed", "unknown"}
            and terminal not in {"exhausted", "blocked"}
            and row.get("batches_inspected", -1) < 5
        ):
            errors.append(
                f"{prefix} mixed/unknown ordering requires at least 5 effective "
                "pages/batches unless exhausted"
            )
        if coverage_status == "complete" and terminal == "blocked":
            errors.append(f"complete coverage cannot contain blocked {prefix}")

    pending = data.get("excluded_or_pending", [])
    if not isinstance(pending, list):
        errors.append("excluded_or_pending must be an array")
        pending = []
    for index, item in enumerate(pending):
        if not isinstance(item, dict):
            errors.append(f"excluded_or_pending[{index}] must be an object")
            continue
        if item.get("verification_status") != "search_only":
            continue
        likes = item.get("likes_search_value")
        if not isinstance(likes, int) or likes < 0:
            errors.append(
                f"excluded_or_pending[{index}].likes_search_value is required "
                "for search_only candidates"
            )
            continue
        if (
            coverage_status == "complete"
            and isinstance(threshold, int)
            and likes >= threshold
        ):
            errors.append(
                f"complete coverage cannot leave threshold-qualified search_only "
                f"candidate at excluded_or_pending[{index}]"
            )

    if coverage_status == "incomplete_draft":
        if allow_draft:
            warnings.append("coverage_status is incomplete_draft")
        else:
            errors.append(
                "coverage_status is incomplete_draft; rerun with --allow-draft "
                "only for an explicitly labeled draft"
            )


def validate(data, expected_platform, allow_draft=False):
    errors = []
    warnings = []
    platform = data.get("platform")
    if platform != expected_platform:
        errors.append(f"platform must be {expected_platform!r}, got {platform!r}")
    if platform not in ID_FIELDS:
        errors.append(f"unsupported platform: {platform!r}")
        return errors, warnings

    for field in ("celebrity", "run_mode"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"{field} must be a non-empty string")

    cutoff = parse_iso(data.get("cutoff_bjt"), "cutoff_bjt", errors)
    verified_at = parse_iso(data.get("verified_at_bjt"), "verified_at_bjt", errors)
    threshold = data.get("threshold")
    if not isinstance(threshold, int) or threshold < 0:
        errors.append("threshold must be a non-negative integer")

    posts = data.get("posts")
    if not isinstance(posts, list):
        errors.append("posts must be an array")
        return errors, warnings

    if data.get("run_mode") == "independent_rerun" and not data.get("search_log"):
        errors.append("independent_rerun requires a non-empty search_log")
    if platform == "douyin" and data.get("run_mode") == "independent_rerun":
        validate_douyin_coverage(
            data,
            threshold,
            allow_draft,
            errors,
            warnings,
        )

    id_field = ID_FIELDS[platform]
    seen = {}
    sort_keys = []
    for index, post in enumerate(posts):
        if not isinstance(post, dict):
            errors.append(f"posts[{index}] must be an object")
            continue
        post_id = post.get(id_field)
        if not isinstance(post_id, str) or not post_id.strip():
            errors.append(f"posts[{index}].{id_field} must be a non-empty string")
        elif post_id in seen:
            errors.append(
                f"duplicate {id_field} {post_id!r} at posts[{seen[post_id]}] and posts[{index}]"
            )
        else:
            seen[post_id] = index

        for field in ("title", "author", "url", "likes_detail_display"):
            if not isinstance(post.get(field), str) or not post[field].strip():
                errors.append(f"posts[{index}].{field} must be a non-empty string")

        published = parse_iso(post.get("published_bjt"), "published_bjt", errors, index)
        parse_iso(
            post.get("likes_verified_at_bjt"),
            "likes_verified_at_bjt",
            errors,
            index,
        )
        if published and cutoff and published < cutoff:
            errors.append(f"posts[{index}] was published before cutoff")
        if published and verified_at and published > verified_at:
            errors.append(f"posts[{index}] was published after verified_at_bjt")

        likes = post.get("likes_detail_value")
        if not isinstance(likes, int) or likes < 0:
            errors.append(f"posts[{index}].likes_detail_value must be a non-negative integer")
            likes = -1
        elif isinstance(threshold, int) and likes < threshold:
            errors.append(f"posts[{index}] is below threshold: {likes} < {threshold}")

        if post.get("content_type") not in VALID_TYPES:
            errors.append(f"posts[{index}].content_type must be 单人 or 多人")
        if post.get("relevance_status") != "confirmed":
            errors.append(f"posts[{index}].relevance_status must be confirmed")
        if post.get("threshold_status") != "qualified":
            errors.append(f"posts[{index}].threshold_status must be qualified")
        if post.get("verification_status") != "detail_verified":
            message = f"posts[{index}] is not detail_verified"
            (warnings if allow_draft else errors).append(message)
        if not isinstance(post.get("source_queries"), list) or not post["source_queries"]:
            errors.append(f"posts[{index}].source_queries must be a non-empty array")

        url = post.get("url", "")
        if platform == "douyin" and post_id and post_id not in url:
            warnings.append(f"posts[{index}] URL does not contain aweme_id; verify redirect")
        if platform == "xiaohongshu" and post_id and post_id not in url and "xhslink.com" not in url:
            warnings.append(f"posts[{index}] URL contains neither note_id nor xhslink.com")

        published_key = published.timestamp() if published else float("-inf")
        sort_keys.append((likes, published_key))

    expected = sorted(sort_keys, reverse=True)
    if sort_keys != expected:
        errors.append("posts are not sorted by likes descending, then publication time descending")

    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Validate a finalized social-post dataset.")
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--platform", choices=sorted(ID_FIELDS), required=True)
    parser.add_argument(
        "--allow-draft",
        action="store_true",
        help="downgrade non-detail-verified rows to warnings",
    )
    args = parser.parse_args()

    try:
        data = json.loads(args.dataset.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read dataset: {exc}", file=sys.stderr)
        return 2
    if not isinstance(data, dict):
        print("ERROR: dataset root must be an object", file=sys.stderr)
        return 2

    errors, warnings = validate(data, args.platform, args.allow_draft)
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        print(f"Validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(f"Validation passed: {len(data.get('posts', []))} post(s), {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
