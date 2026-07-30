#!/usr/bin/env python3
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


ID_FIELDS = {"douyin": "aweme_id", "xiaohongshu": "note_id"}
VALID_TYPES = {"单人", "多人"}
VALID_BOUNDS = {"exact", "lower_bound"}
CORE_XHS_BRANCHES = {"standard_name", "exact_name_topic", "personal_profile"}
CONDITIONAL_XHS_BRANCHES = {
    "studio_profile",
    "work",
    "role",
    "event_program",
    "brand_campaign",
    "result_led_cluster",
}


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


def validate_required_surfaces(data, errors):
    surfaces = data.get("required_surfaces")
    if not isinstance(surfaces, list) or not surfaces:
        errors.append("complete Xiaohongshu data requires non-empty required_surfaces")
        return {}

    by_id = {}
    branches = set()
    for index, surface in enumerate(surfaces):
        if not isinstance(surface, dict):
            errors.append(f"required_surfaces[{index}] must be an object")
            continue
        surface_id = surface.get("surface_id")
        branch = surface.get("branch")
        status = surface.get("status")
        if not isinstance(surface_id, str) or not surface_id:
            errors.append(f"required_surfaces[{index}].surface_id must be non-empty")
        elif surface_id in by_id:
            errors.append(f"duplicate required surface_id {surface_id!r}")
        else:
            by_id[surface_id] = surface
        if not isinstance(branch, str) or not branch:
            errors.append(f"required_surfaces[{index}].branch must be non-empty")
        else:
            branches.add(branch)
        if status not in {"completed", "not_applicable"}:
            errors.append(f"required_surfaces[{index}] is not completed/not_applicable")
        if status == "completed":
            if surface.get("active_state_verified") is not True:
                errors.append(f"required_surfaces[{index}] active state was not verified")
            if not isinstance(surface.get("proof"), str) or not surface["proof"].strip():
                errors.append(f"required_surfaces[{index}].proof must be non-empty")
            if surface.get("no_new_load_cycles", 0) < 3:
                errors.append(f"required_surfaces[{index}] has fewer than 3 saturation cycles")
        elif not isinstance(surface.get("proof"), str) or not surface["proof"].strip():
            errors.append(f"required_surfaces[{index}] not_applicable requires evidence in proof")

    missing_core = CORE_XHS_BRANCHES - branches
    if missing_core:
        errors.append(f"missing core Xiaohongshu branches: {sorted(missing_core)}")
    missing_conditional = CONDITIONAL_XHS_BRANCHES - branches
    if missing_conditional:
        errors.append(
            "conditional branches must be completed or explicitly not_applicable: "
            f"{sorted(missing_conditional)}"
        )

    standard_surfaces = {
        s.get("filter")
        for s in surfaces
        if s.get("branch") == "standard_name" and s.get("status") == "completed"
    }
    missing_filters = {"全部", "图文", "视频"} - standard_surfaces
    if missing_filters:
        errors.append(f"standard_name is missing filters: {sorted(missing_filters)}")
    return by_id


def validate_profile_reconciliation(data, errors):
    rows = data.get("profile_reconciliation")
    if not isinstance(rows, list) or not rows:
        errors.append("complete Xiaohongshu data requires profile_reconciliation")
        return
    personal = 0
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"profile_reconciliation[{index}] must be an object")
            continue
        if row.get("account_type") == "personal":
            personal += 1
        if row.get("identity_verified") is not True:
            errors.append(f"profile_reconciliation[{index}] identity is not verified")
        if row.get("status") != "reconciled":
            errors.append(f"profile_reconciliation[{index}] is not reconciled")
        if row.get("unexplained_gap") != 0:
            errors.append(f"profile_reconciliation[{index}] has an unexplained gap")
        observed = row.get("observed_since_cutoff")
        captured = row.get("captured_since_cutoff")
        inaccessible = row.get("inaccessible_since_cutoff")
        if not all(isinstance(v, int) and v >= 0 for v in (observed, captured, inaccessible)):
            errors.append(f"profile_reconciliation[{index}] counts must be non-negative integers")
        elif captured + inaccessible < observed:
            errors.append(f"profile_reconciliation[{index}] does not account for observed posts")
    if personal != 1:
        errors.append("profile_reconciliation must contain exactly one personal account row")


def validate(data, expected_platform, allow_draft=False):
    errors, warnings = [], []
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

    completeness = data.get("completeness_status")
    if completeness not in {"complete", "incomplete"}:
        errors.append("completeness_status must be complete or incomplete")
    final_mode = completeness == "complete" and not allow_draft
    if not final_mode:
        warnings.append("dataset is an incomplete/draft audit and must not be rendered as a final ranking")

    surface_by_id = {}
    if platform == "xiaohongshu" and final_mode:
        parse_iso(data.get("discovery_frozen_at_bjt"), "discovery_frozen_at_bjt", errors)
        surface_by_id = validate_required_surfaces(data, errors)
        validate_profile_reconciliation(data, errors)
        pending = data.get("excluded_or_pending", [])
        if not isinstance(pending, list):
            errors.append("excluded_or_pending must be an array")
        else:
            for index, item in enumerate(pending):
                if not isinstance(item, dict):
                    errors.append(f"excluded_or_pending[{index}] must be an object")
                elif item.get("possible_finalist") is True:
                    errors.append(f"excluded_or_pending[{index}] is still a possible finalist")

    posts = data.get("posts")
    if not isinstance(posts, list):
        errors.append("posts must be an array")
        return errors, warnings
    if data.get("run_mode") == "independent_rerun" and not data.get("search_log"):
        errors.append("independent_rerun requires a non-empty search_log")

    id_field = ID_FIELDS[platform]
    seen, sort_keys = {}, []
    for index, post in enumerate(posts):
        if not isinstance(post, dict):
            errors.append(f"posts[{index}] must be an object")
            continue
        post_id = post.get(id_field)
        if not isinstance(post_id, str) or not post_id.strip():
            errors.append(f"posts[{index}].{id_field} must be a non-empty string")
        elif post_id in seen:
            errors.append(f"duplicate {id_field} {post_id!r} at posts[{seen[post_id]}] and posts[{index}]")
        else:
            seen[post_id] = index

        for field in ("title", "author", "url", "likes_detail_display", "relevance_evidence"):
            if not isinstance(post.get(field), str) or not post[field].strip():
                errors.append(f"posts[{index}].{field} must be a non-empty string")

        published = parse_iso(post.get("published_bjt"), "published_bjt", errors, index)
        parse_iso(post.get("likes_verified_at_bjt"), "likes_verified_at_bjt", errors, index)
        if platform == "xiaohongshu" and post.get("published_source") != "detail_visible":
            errors.append(f"posts[{index}].published_source must be detail_visible")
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
        if post.get("likes_detail_bound") not in VALID_BOUNDS:
            errors.append(f"posts[{index}].likes_detail_bound must be exact or lower_bound")

        if post.get("content_type") not in VALID_TYPES:
            errors.append(f"posts[{index}].content_type must be 单人 or 多人")
        if post.get("content_format_verified") is not True:
            errors.append(f"posts[{index}].content_format_verified must be true")
        if post.get("relevance_status") != "confirmed":
            errors.append(f"posts[{index}].relevance_status must be confirmed")
        if post.get("threshold_status") != "qualified":
            errors.append(f"posts[{index}].threshold_status must be qualified")
        if post.get("verification_status") != "detail_verified":
            (warnings if allow_draft else errors).append(f"posts[{index}] is not detail_verified")

        source_ids = post.get("source_surface_ids")
        if not isinstance(source_ids, list) or not source_ids:
            errors.append(f"posts[{index}].source_surface_ids must be a non-empty array")
        elif final_mode:
            for source_id in source_ids:
                surface = surface_by_id.get(source_id)
                if not surface:
                    errors.append(f"posts[{index}] references unknown surface {source_id!r}")
                elif surface.get("status") != "completed" or surface.get("active_state_verified") is not True:
                    errors.append(f"posts[{index}] references unverified surface {source_id!r}")

        url = post.get("url", "")
        if platform == "xiaohongshu" and post_id and post_id not in url and "xhslink.com" not in url:
            warnings.append(f"posts[{index}] URL contains neither note_id nor xhslink.com")
        sort_keys.append((likes, published.timestamp() if published else float("-inf")))

    if sort_keys != sorted(sort_keys, reverse=True):
        errors.append("posts are not sorted by likes descending, then publication time descending")
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Validate a social-post dataset.")
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--platform", choices=sorted(ID_FIELDS), required=True)
    parser.add_argument("--allow-draft", action="store_true", help="validate an incomplete audit without authorizing final rendering")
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
