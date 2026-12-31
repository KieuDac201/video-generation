#!/usr/bin/env python3
"""
Programmatic Creative Excellence Validator (zero external dependencies).

Validates machine-checkable rules across the 4-Agent Creative Studio V3 pipeline:
  1. `research` : validates content_research JSON schema & non-empty core fields
  2. `hooks`    : validates >=5 hooks, all 10 required fields per hook, no generic intros
  3. `episode`  : validates episode/blueprint JSON (aha_moment, emotional_timeline,
                  upgraded retention_timeline, engagement_strategy, publish_copy
                  caption + hashtags, and strict user constraints such as mascot_enabled=false)
  4. `review`   : validates 11-category 100%-weight rubric, 5-perspective audience
                  simulation, UNVERIFIED honesty, and approval threshold math (>=9.0
                  weighted, no verified <8.0, hook/content_value/retention >=9.0,
                  zero critical blockers).

Usage:
  python3 scripts/validate_creative.py research path/to/content_research.json
  python3 scripts/validate_creative.py hooks path/to/hook_matrix.json
  python3 scripts/validate_creative.py episode path/to/episode.json
  python3 scripts/validate_creative.py review path/to/creative_review.json
"""

import argparse
import json
import sys
from pathlib import Path

RUBRIC_WEIGHTS = {
    "hook": 15,
    "content_value": 15,
    "retention": 15,
    "storytelling": 10,
    "visual_explanation": 10,
    "emotional_engagement": 8,
    "shareability": 7,
    "animation": 5,
    "voice_and_sound": 5,
    "originality": 5,
    "payoff_and_rewatch": 5,
}

CRITICAL_CATEGORIES = ("hook", "content_value", "retention")

REQUIRED_RESEARCH_KEYS = (
    "source_topic",
    "core_question",
    "core_answer",
    "target_audience",
    "viewer_prior_knowledge",
    "common_misconceptions",
    "surprising_facts",
    "counterintuitive_insights",
    "relatable_situations",
    "curiosity_opportunities",
    "visual_explanation_opportunities",
    "must_cover_points",
    "factual_sources",
)

REQUIRED_HOOK_KEYS = (
    "hook_type",
    "spoken_hook",
    "first_frame",
    "first_motion",
    "on_screen_text",
    "sound_design",
    "viewer_expected_thought",
    "curiosity_gap",
    "promised_payoff",
    "transition_to_main_content",
)

BANNED_GENERIC_OPENERS = (
    "xin chào các bạn",
    "chào mừng các bạn",
    "hôm nay chúng ta sẽ",
    "bạn có biết không",
)

REQUIRED_PERSPECTIVES = {
    "impatient_scroller",
    "complete_beginner",
    "informed_viewer",
    "muted_viewer",
    "niche_regular",
}


def validate_research(data: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for k in REQUIRED_RESEARCH_KEYS:
        if k not in data:
            errors.append(f"Missing required key: '{k}'")
    for k in ("source_topic", "core_question", "core_answer"):
        if not str(data.get(k) or "").strip():
            errors.append(f"Field '{k}' must be non-empty")
    if not data.get("must_cover_points"):
        errors.append("Field 'must_cover_points' must contain at least 1 core point")
    if not data.get("visual_explanation_opportunities"):
        warnings.append("Field 'visual_explanation_opportunities' is empty")
    if not data.get("factual_sources"):
        warnings.append("Field 'factual_sources' is empty — cite reliable principles/sources")
    return errors, warnings


def validate_hooks(data: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    hooks = data.get("hooks")
    if not isinstance(hooks, list) or len(hooks) < 5:
        errors.append(f"At least 5 hooks required (found {len(hooks) if isinstance(hooks, list) else 0})")
        return errors, warnings

    seen_spoken = set()
    for idx, h in enumerate(hooks, 1):
        if not isinstance(h, dict):
            errors.append(f"Hook #{idx} is not an object")
            continue
        for k in REQUIRED_HOOK_KEYS:
            if not str(h.get(k) or "").strip():
                errors.append(f"Hook #{idx} missing or empty field '{k}'")
        spoken = str(h.get("spoken_hook") or "").strip().lower()
        if spoken in seen_spoken:
            errors.append(f"Hook #{idx} duplicates another spoken_hook")
        seen_spoken.add(spoken)
        for banned in BANNED_GENERIC_OPENERS:
            if spoken.startswith(banned):
                errors.append(f"Hook #{idx} starts with banned generic opener: '{banned}'")

    if len(hooks) > 10:
        warnings.append(f"Hook matrix has {len(hooks)} hooks (>10 recommended cap)")
    return errors, warnings


def validate_episode(data: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    if not str(data.get("source_topic") or "").strip():
        warnings.append("Missing 'source_topic' (recommended to lock user topic fidelity)")

    # Check Visual Aha Moment
    aha = data.get("aha_moment")
    if not isinstance(aha, dict):
        errors.append("Missing mandatory 'aha_moment' object")
    else:
        for k in ("concept", "viewer_previous_belief", "viewer_new_understanding", "visual_metaphor", "animation_sequence"):
            if not str(aha.get(k) or "").strip():
                errors.append(f"aha_moment.{k} must be non-empty")
        if aha.get("understandable_without_audio") is not True:
            warnings.append("aha_moment.understandable_without_audio is not true")

    # Check Emotional Timeline
    emo = data.get("emotional_timeline")
    if not isinstance(emo, list) or not emo:
        errors.append("Missing mandatory 'emotional_timeline' list")
    else:
        for idx, e in enumerate(emo, 1):
            for k in ("start_sec", "end_sec", "target_emotion", "viewer_thought"):
                if k not in e or str(e.get(k)).strip() == "":
                    errors.append(f"emotional_timeline[{idx}] missing '{k}'")

    # Check Upgraded Retention Timeline
    ret = data.get("retention_timeline")
    if not isinstance(ret, list) or not ret:
        errors.append("Missing mandatory 'retention_timeline' list")
    else:
        for idx, r in enumerate(ret, 1):
            for k in ("start_sec", "end_sec", "purpose", "viewer_question", "new_information", "reason_to_continue", "dropoff_risk", "mitigation"):
                if k not in r or str(r.get(k)).strip() == "":
                    errors.append(f"retention_timeline[{idx}] missing '{k}'")

    # Check Engagement Strategy
    eng = data.get("engagement_strategy")
    if not isinstance(eng, dict) or not str(eng.get("primary_goal") or "").strip():
        errors.append("Missing 'engagement_strategy.primary_goal'")

    # Check publish_copy (caption + hashtags)
    pub = data.get("publish_copy")
    if not isinstance(pub, dict):
        errors.append("Missing 'publish_copy' (caption + hashtags)")
    else:
        if not str(pub.get("caption") or "").strip():
            errors.append("publish_copy.caption must be non-empty")
        tags = pub.get("hashtags") or []
        if not isinstance(tags, list) or len(tags) < 5:
            errors.append(f"publish_copy.hashtags should have 6–10 tags (found {len(tags) if isinstance(tags, list) else 0})")
        elif len(tags) > 12:
            warnings.append(f"publish_copy.hashtags has {len(tags)} tags (>10 may look spammy)")

    # Check user constraint: mascot_enabled == false -> no actors allowed
    uc = data.get("user_constraints") or {}
    mascot_enabled = data.get("mascot_enabled", uc.get("mascot_enabled", True))
    if mascot_enabled is False:
        for sc in data.get("scenes") or []:
            if sc.get("actors"):
                errors.append(f"mascot_enabled is false, but scene '{sc.get('id')}' still defines actors")

    return errors, warnings


def validate_review(data: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    scores = data.get("rubric_scores")
    if not isinstance(scores, list):
        errors.append("Missing 'rubric_scores' list")
        return errors, warnings

    by_cat = {}
    total_weight = 0
    for item in scores:
        cat = item.get("category")
        w = item.get("weight")
        if cat not in RUBRIC_WEIGHTS:
            errors.append(f"Unknown rubric category: '{cat}'")
            continue
        if w != RUBRIC_WEIGHTS[cat]:
            errors.append(f"Category '{cat}' weight is {w}, expected {RUBRIC_WEIGHTS[cat]}")
        by_cat[cat] = item
        total_weight += w or 0

    missing_cats = set(RUBRIC_WEIGHTS) - set(by_cat)
    if missing_cats:
        errors.append(f"Missing rubric categories: {sorted(missing_cats)}")
    if total_weight != 100:
        errors.append(f"Rubric weights sum to {total_weight}, expected 100")

    # Verify audience simulation (5 qualitative perspectives)
    sim = data.get("audience_simulation") or []
    found_perspectives = {s.get("perspective") for s in sim if isinstance(s, dict)}
    missing_p = REQUIRED_PERSPECTIVES - found_perspectives
    if missing_p:
        warnings.append(f"Missing audience_simulation perspectives: {sorted(missing_p)}")

    # Compute weighted score across verified categories only
    v_weight = 0
    v_weighted_sum = 0.0
    below_8 = []
    critical_below_9 = []

    for cat, item in by_cat.items():
        verified = bool(item.get("verified"))
        sc = item.get("score")
        if not verified:
            if sc is not None:
                errors.append(f"Unverified category '{cat}' must have score=null (got {sc})")
            continue
        if not isinstance(sc, (int, float)) or not (0 <= sc <= 10):
            errors.append(f"Verified category '{cat}' has invalid score: {sc}")
            continue
        if sc >= 9 and not item.get("evidence"):
            errors.append(f"Category '{cat}' scored {sc}/10 without concrete evidence")
        v_weight += RUBRIC_WEIGHTS[cat]
        v_weighted_sum += sc * RUBRIC_WEIGHTS[cat]
        if sc < 8.0:
            below_8.append(f"{cat}={sc}")
        if cat in CRITICAL_CATEGORIES and sc < 9.0:
            critical_below_9.append(f"{cat}={sc}")

    weighted_avg = round(v_weighted_sum / v_weight, 2) if v_weight > 0 else 0.0

    blockers = data.get("critical_blockers") or {}
    has_blocker = any(
        bool(blockers.get(k))
        for k in ("factual_error", "misleading_clickbait", "technical_blocker", "missed_user_requirement")
    )

    eligible_for_approval = (
        v_weight > 0
        and weighted_avg >= 9.0
        and not below_8
        and not critical_below_9
        and not has_blocker
        and all(by_cat.get(c, {}).get("verified") for c in CRITICAL_CATEGORIES)
    )

    verdict = str(data.get("verdict") or "").upper()
    if verdict == "APPROVED" and not eligible_for_approval:
        reasons = []
        if weighted_avg < 9.0:
            reasons.append(f"weighted_avg={weighted_avg} < 9.0")
        if below_8:
            reasons.append(f"categories < 8.0: {', '.join(below_8)}")
        if critical_below_9:
            reasons.append(f"critical categories < 9.0: {', '.join(critical_below_9)}")
        if has_blocker:
            reasons.append("critical_blockers present")
        errors.append(f"Verdict is APPROVED but fails approval criteria ({'; '.join(reasons)})")

    print(
        f"[RUBRIC SUMMARY] verified_weight={v_weight}% | weighted_score={weighted_avg}/10 | eligible_for_approval={eligible_for_approval} | verdict={verdict}",
        flush=True,
    )
    return errors, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Creative Excellence V3 JSON artifacts")
    parser.add_argument("kind", choices=["research", "hooks", "episode", "review"])
    parser.add_argument("json_path", type=Path)
    args = parser.parse_args()

    data = json.loads(args.json_path.read_text(encoding="utf-8"))
    validators = {
        "research": validate_research,
        "hooks": validate_hooks,
        "episode": validate_episode,
        "review": validate_review,
    }
    errors, warnings = validators[args.kind](data)
    for w in warnings:
        print(f"[WARNING] {w}")
    for e in errors:
        print(f"[ERROR] {e}")
    if errors:
        print(f"[FAIL] {args.kind} validation failed with {len(errors)} error(s).")
        sys.exit(1)
    print(f"[PASS] {args.kind} validation passed ({len(warnings)} warning(s)).")


if __name__ == "__main__":
    main()
