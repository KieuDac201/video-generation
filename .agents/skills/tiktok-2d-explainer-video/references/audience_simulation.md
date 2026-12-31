# Qualitative Audience Simulation & Drop-Off Review (`viral_content_reviewer`)

Before issuing `VERDICT: APPROVED` at **Gate A**, `viral_content_reviewer` MUST simulate **5 distinct audience perspectives** to catch hidden drop-off points, jargon, or pacing drag.

> **Transparency Rule:** This is a **qualitative predictive critique**, NOT real audience analytics. **NEVER fabricate retention percentages** (e.g., *"68.4% will drop at 7.2s"*) or claim AI simulation equals real viewer behavior.

---

## The 5 Required Perspectives

1. **Impatient Scroller (`Người xem thiếu kiên nhẫn`):**
   - Decides in `< 1.5s` whether to swipe. Hunts for slow intros, delayed payoffs, or filler lines.
2. **Complete Beginner (`Người không có kiến thức về chủ đề`):**
   - Spots unexplained jargon, skipped logical steps, or confusing diagrams immediately.
3. **Informed Viewer (`Người đã biết kiến thức cơ bản`):**
   - Checks whether the video still offers a fresh insight, sharper visual metaphor, or satisfying *"aha"* twist rather than boring textbook basics.
4. **Muted Viewer (`Người xem đang tắt âm thanh`):**
   - Evaluates the video with **zero sound**: can they follow the hook, conflict, Visual Aha Moment, and payoff purely from visuals, callout pills, and subtitles?
5. **Niche Regular (`Người thường xuyên xem video cùng lĩnh vực`):**
   - Judges originality, visual craft, pacing freshness, and whether the channel feels distinct enough to follow.

---

## Required Output Per Perspective
For each of the 5 perspectives, record concisely:
- `likely_swipe_moment` (timestamp/scene where attention is most at risk)
- `reason_for_interest_loss`
- `confusion_points`
- `redundant_details`
- `strongest_moment`
- `concrete_improvement`
