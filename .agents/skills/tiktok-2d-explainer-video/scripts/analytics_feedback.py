#!/usr/bin/env python3
"""
Closed-Loop TikTok Analytics Feedback & Channel Knowledge Engine (zero external deps).

Tracks post-publish metrics at 24h / 72h / 7d, compares every video against the channel's
own median baseline (grouped by duration band & format), diagnoses retention/share/follow
patterns, and updates `channel_knowledge.json` so Video #100 is smarter than Video #1.

Usage:
  # Record metrics for one published episode
  python3 scripts/analytics_feedback.py analytics/channel_knowledge.json \
    --record '{"episode_id":"fridge_v1","checkpoint":"72h","format":"visual_experiment","duration_sec":35,"hook_type":"experiment","views":48000,"retention_2s":0.74,"retention_5s":0.56,"avg_watch_time":24.5,"completion_rate":0.42,"share_rate":0.031,"save_rate":0.045,"follow_conversion":0.012,"comment_rate":0.008}'

  # Import batch metrics from CSV (e.g. exported from TikTok Studio or manual sheet)
  python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --import-csv analytics/tiktok_metrics.csv

  # Print concise Markdown execution-learning brief for Creative Director & Video Producer
  python3 scripts/analytics_feedback.py analytics/channel_knowledge.json --brief
"""

import argparse
import csv
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

METRIC_KEYS = [
    "views",
    "retention_2s",
    "retention_5s",
    "avg_watch_time",
    "completion_rate",
    "share_rate",
    "save_rate",
    "follow_conversion",
    "comment_rate",
]


def duration_band(sec: float) -> str:
    if sec <= 25:
        return "short_15_25s"
    if sec <= 40:
        return "medium_26_40s"
    if sec <= 60:
        return "standard_41_60s"
    return "long_61_90s"


def _to_float(val, default: float = 0.0) -> float:
    if val is None or val == "":
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace(",", "")
    if s.endswith("%"):
        return float(s[:-1]) / 100.0
    return float(s)


def load_knowledge(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "schema_version": "3.0",
        "learning_scope": "execution_only_never_override_user_topic",
        "channel_positioning": "Giải mã những thứ bạn sử dụng mỗi ngày bằng 2D animation trực quan",
        "updated_at": None,
        "video_history": [],
        "channel_medians": {"overall": {}, "by_cohort": {}},
        "top_performing_hooks": [],
        "top_performing_formats": [],
        "top_performing_endings": [],
        "pacing_and_reveal_lessons": [],
        "mascot_and_visual_lessons": [],
        "avoid_patterns": [],
        "recent_lessons": [],
    }


def _compute_medians(records: list[dict]) -> dict:
    out = {}
    for k in METRIC_KEYS:
        vals = [r[k] for r in records if isinstance(r.get(k), (int, float)) and r[k] > 0]
        if vals:
            out[k] = round(statistics.median(vals), 4)
    drops = [
        max(0.0, r["retention_2s"] - r["retention_5s"])
        for r in records
        if r.get("retention_2s", 0) > 0 and r.get("retention_5s", 0) > 0
    ]
    if drops:
        out["drop_2s_to_5s"] = round(statistics.median(drops), 4)
    out["sample_size"] = len(records)
    return out


def diagnose_record(rec: dict, baseline: dict) -> list[dict]:
    """Compare a single episode against channel median baseline (cohort or overall)."""
    findings: list[dict] = []
    if not baseline or baseline.get("sample_size", 0) < 2:
        findings.append({
            "signal": "baseline_building",
            "hypothesis": "Kênh đang tích lũy dữ liệu nền (<2 video cùng nhóm) — dùng số liệu này để thiết lập trung vị tham chiếu.",
            "action": "Tiếp tục thử nghiệm đa dạng hook và thời lượng để xây chuẩn trung vị riêng của kênh.",
        })
        return findings

    r2 = rec.get("retention_2s", 0.0)
    r5 = rec.get("retention_5s", 0.0)
    comp = rec.get("completion_rate", 0.0)
    share = rec.get("share_rate", 0.0)
    save = rec.get("save_rate", 0.0)
    follow = rec.get("follow_conversion", 0.0)
    comment = rec.get("comment_rate", 0.0)
    views = rec.get("views", 0.0)

    m_r2 = baseline.get("retention_2s", 0.0)
    m_r5 = baseline.get("retention_5s", 0.0)
    m_drop = baseline.get("drop_2s_to_5s", 0.0)
    m_comp = baseline.get("completion_rate", 0.0)
    m_share = baseline.get("share_rate", 0.0)
    m_save = baseline.get("save_rate", 0.0)
    m_follow = baseline.get("follow_conversion", 0.0)
    m_comment = baseline.get("comment_rate", 0.0)
    m_views = baseline.get("views", 0.0)

    if m_r2 > 0 and r2 > 0 and r2 < m_r2 * 0.88:
        findings.append({
            "signal": "early_drop_2s",
            "hypothesis": f"Rớt mạnh trong 2 giây đầu (ret_2s={r2:.1%} < trung vị {m_r2:.1%}) -> Hook mở đầu hoặc khung hình 0–1s yếu.",
            "action": "Đổi loại hook + tăng tương phản thị giác ngay khung hình 0.05s và hành động mạnh trong 0–1.5s.",
        })
    if m_drop > 0 and r2 > 0 and r5 > 0 and (r2 - r5) > m_drop * 1.25:
        findings.append({
            "signal": "post_hook_drop_2s_5s",
            "hypothesis": f"Rớt mạnh ngay sau hook (tụt {(r2-r5):.1%} từ 2s->5s > trung vị {m_drop:.1%}) -> Nội dung 2–5s chưa đáp ứng kỳ vọng của hook.",
            "action": "Trả lời một phần hoặc đẩy bất ngờ thị giác ngay ở giây 2–5, bỏ lời dẫn rườm rà.",
        })
    if m_comp > 0 and comp > 0 and comp < m_comp * 0.85 and (m_r5 == 0 or r5 >= m_r5 * 0.90):
        findings.append({
            "signal": "mid_video_drop",
            "hypothesis": f"Rớt ở giữa video (completion={comp:.1%} < trung vị {m_comp:.1%}) -> Giải thích dài hoặc nhịp giữa bị chùng.",
            "action": "Rút ngắn thời lượng về mức tối thiểu truyền tải trọn giá trị và tăng nhịp chuyển điểm tập trung mỗi 1.5–3s.",
        })
    if m_comp > 0 and comp >= m_comp and m_share > 0 and share < m_share * 0.80:
        findings.append({
            "signal": "high_completion_low_share",
            "hypothesis": f"Xem hết cao ({comp:.1%}) nhưng ít chia sẻ (share={share:.2%} < trung vị {m_share:.2%}) -> Thiếu lý do khiến người xem muốn gửi cho người khác.",
            "action": "Thiết kế rõ động lực gửi cho bạn bè/người thân ngay từ bước chọn chủ đề và cú chốt.",
        })
    if m_views > 0 and views >= m_views * 1.25 and m_follow > 0 and follow < m_follow * 0.75:
        findings.append({
            "signal": "high_views_low_follow",
            "hypothesis": f"Nhiều lượt xem ({int(views)}) nhưng ít follow ({follow:.2%} < trung vị {m_follow:.2%}) -> Định vị kênh hoặc chuỗi nội dung chưa rõ.",
            "action": "Nhấn mạnh dấu ấn Brand Mascot + bản sắc chuỗi 'Giải mã những thứ bạn dùng mỗi ngày'.",
        })
    if m_save > 0 and save >= m_save * 1.15 and m_comment > 0 and comment < m_comment * 0.75:
        findings.append({
            "signal": "high_save_low_comment",
            "hypothesis": f"Nhiều lượt lưu ({save:.2%}) nhưng ít bình luận ({comment:.2%}) -> Nội dung hữu ích nhưng ít yếu tố gợi dự đoán/tranh luận.",
            "action": "Thêm câu hỏi dự đoán hoặc tình huống đời thực gây đồng cảm để kích thích bình luận tự nhiên.",
        })

    if not findings:
        findings.append({
            "signal": "outperforming_or_healthy",
            "hypothesis": "Chỉ số đạt hoặc vượt trung vị kênh trên các tiêu chí chính.",
            "action": f"Nhân rộng công thức hook '{rec.get('hook_type', 'unknown')}' và format '{rec.get('format', 'unknown')}' trong nhóm {rec.get('duration_band')}.",
        })
    return findings


def recompute_knowledge(kb: dict) -> dict:
    history: list[dict] = kb.get("video_history", [])
    # Deduplicate to latest checkpoint per episode for baseline calculations
    checkpoint_rank = {"24h": 1, "72h": 2, "7d": 3}
    latest_by_ep: dict[str, dict] = {}
    for rec in history:
        ep = rec["episode_id"]
        prev = latest_by_ep.get(ep)
        if not prev or checkpoint_rank.get(rec.get("checkpoint", "24h"), 0) >= checkpoint_rank.get(prev.get("checkpoint", "24h"), 0):
            latest_by_ep[ep] = rec

    latest_list = list(latest_by_ep.values())
    overall_med = _compute_medians(latest_list)
    by_cohort: dict[str, list[dict]] = {}
    for r in latest_list:
        ckey = f"{r.get('duration_band', 'unknown')}::{r.get('format', 'unknown')}"
        by_cohort.setdefault(ckey, []).append(r)

    cohort_meds = {k: _compute_medians(v) for k, v in by_cohort.items()}
    kb["channel_medians"] = {"overall": overall_med, "by_cohort": cohort_meds}

    # Re-diagnose every latest episode against its cohort median (if >=3) else overall median
    hook_scores: dict[str, list[float]] = {}
    format_scores: dict[str, list[float]] = {}
    avoid_counter: dict[str, int] = {}
    recent_lessons: list[str] = []

    for r in latest_list:
        ckey = f"{r.get('duration_band', 'unknown')}::{r.get('format', 'unknown')}"
        base = cohort_meds.get(ckey) if cohort_meds.get(ckey, {}).get("sample_size", 0) >= 3 else overall_med
        diags = diagnose_record(r, base)
        r["diagnostics"] = diags

        ht = r.get("hook_type") or "unknown"
        fm = r.get("format") or "unknown"
        if r.get("retention_2s", 0) > 0:
            hook_scores.setdefault(ht, []).append(r["retention_2s"])
        if r.get("completion_rate", 0) > 0:
            format_scores.setdefault(fm, []).append(r["completion_rate"])

        for d in diags:
            if d["signal"] not in ("baseline_building", "outperforming_or_healthy"):
                avoid_counter[d["signal"]] = avoid_counter.get(d["signal"], 0) + 1
            recent_lessons.append(f"[{r['episode_id']} · {r.get('checkpoint', '24h')}] {d['hypothesis']} -> {d['action']}")

    kb["top_performing_hooks"] = [
        {"hook_type": k, "median_retention_2s": round(statistics.median(v), 4), "samples": len(v)}
        for k, v in sorted(hook_scores.items(), key=lambda kv: statistics.median(kv[1]), reverse=True)
    ]
    kb["top_performing_formats"] = [
        {"format": k, "median_completion_rate": round(statistics.median(v), 4), "samples": len(v)}
        for k, v in sorted(format_scores.items(), key=lambda kv: statistics.median(kv[1]), reverse=True)
    ]
    kb["avoid_patterns"] = [
        {"signal": sig, "occurrences": cnt}
        for sig, cnt in sorted(avoid_counter.items(), key=lambda kv: kv[1], reverse=True)
    ]
    kb["recent_lessons"] = recent_lessons[-12:]
    kb["updated_at"] = datetime.now(timezone.utc).isoformat()
    return kb


def upsert_record(kb: dict, raw: dict) -> dict:
    dur = _to_float(raw.get("duration_sec"), 35.0)
    rec = {
        "episode_id": str(raw["episode_id"]).strip(),
        "checkpoint": str(raw.get("checkpoint", "24h")).strip(),
        "format": str(raw.get("format", "micro_story")).strip(),
        "duration_sec": dur,
        "duration_band": duration_band(dur),
        "hook_type": str(raw.get("hook_type", "unknown")).strip(),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    for k in METRIC_KEYS:
        rec[k] = _to_float(raw.get(k), 0.0)

    history = kb.setdefault("video_history", [])
    replaced = False
    for idx, old in enumerate(history):
        if old.get("episode_id") == rec["episode_id"] and old.get("checkpoint") == rec["checkpoint"]:
            history[idx] = rec
            replaced = True
            break
    if not replaced:
        history.append(rec)
    return rec


def render_brief(kb: dict) -> str:
    overall = (kb.get("channel_medians") or {}).get("overall") or {}
    lines = [
        "# Channel Knowledge Brief (TikTok Analytics Feedback)",
        f"- **Định vị kênh:** {kb.get('channel_positioning', '')}",
        f"- **Số video đã đo:** {overall.get('sample_size', 0)} (cập nhật: {kb.get('updated_at') or 'chưa có dữ liệu'})",
    ]
    if overall.get("sample_size", 0) > 0:
        lines.append(
            f"- **Trung vị kênh:** ret_2s={overall.get('retention_2s', 0):.1%}, ret_5s={overall.get('retention_5s', 0):.1%}, "
            f"completion={overall.get('completion_rate', 0):.1%}, share={overall.get('share_rate', 0):.2%}, "
            f"save={overall.get('save_rate', 0):.2%}, follow={overall.get('follow_conversion', 0):.2%}"
        )
    if kb.get("top_performing_hooks"):
        lines.append("\n## Top Hook Types (theo median retention 2s)")
        for h in kb["top_performing_hooks"][:5]:
            lines.append(f"- `{h['hook_type']}`: {h['median_retention_2s']:.1%} ({h['samples']} video)")
    if kb.get("top_performing_formats"):
        lines.append("\n## Top Formats (theo median completion rate)")
        for f in kb["top_performing_formats"][:5]:
            lines.append(f"- `{f['format']}`: {f['median_completion_rate']:.1%} ({f['samples']} video)")
    if kb.get("recent_lessons"):
        lines.append("\n## Bài học gần nhất cần áp dụng cho video tiếp theo")
        for lesson in kb["recent_lessons"][-6:]:
            lines.append(f"- {lesson}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="TikTok Analytics Feedback & Channel Knowledge Engine")
    parser.add_argument("knowledge_json", help="Path to channel_knowledge.json")
    parser.add_argument("--record", help="JSON string for a single episode analytics checkpoint")
    parser.add_argument("--import-csv", help="Path to CSV file containing TikTok analytics rows")
    parser.add_argument("--brief", action="store_true", help="Print execution-only Markdown brief for Creative Director & Video Producer (never overrides user topic)")
    args = parser.parse_args()

    kb_path = Path(args.knowledge_json)
    kb_path.parent.mkdir(parents=True, exist_ok=True)
    kb = load_knowledge(kb_path)
    changed = False

    if args.record:
        upsert_record(kb, json.loads(args.record))
        changed = True

    if args.import_csv:
        with open(args.import_csv, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row.get("episode_id"):
                    upsert_record(kb, row)
                    changed = True

    if changed:
        recompute_knowledge(kb)
        kb_path.write_text(json.dumps(kb, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[ANALYTICS] Updated {kb_path} ({len(kb['video_history'])} checkpoint record(s))", flush=True)

    if args.brief or not changed:
        print(render_brief(kb))


if __name__ == "__main__":
    main()
