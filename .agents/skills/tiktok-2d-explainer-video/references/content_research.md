# Content Research Guide (`content_researcher`)

**Scope:** Deeply research the **user-provided topic** to uncover accurate knowledge, surprising facts, counterintuitive insights, misconceptions, and visualizable explanations.
**Strict Prohibition:** NEVER perform Topic Discovery, NEVER suggest alternative topics, and NEVER override the user's requested topic or scope.

---

## 1. Research Objectives
1. **Preserve User Intent & Scope:** Lock `source_topic` and every user constraint (e.g., target duration, tone, no-mascot, mandatory opening scene).
2. **Core Knowledge Extraction:** Define the exact `core_question`, accurate `core_answer`, and non-negotiable `must_cover_points` required to satisfy the user's request completely.
3. **Audience Mental Model:** Identify `viewer_prior_knowledge` (what a general viewer already assumes) and `common_misconceptions` (what people get wrong).
4. **Curiosity & Contrast Mining:**
   - `surprising_facts`: Verified facts that contradict intuition or feel fresh.
   - `counterintuitive_insights`: Paradoxes or unexpected mechanisms inside the topic.
   - `relatable_situations`: Everyday Vietnamese/global moments where the viewer encounters this topic.
   - `curiosity_opportunities`: Questions viewers naturally ask once they hear the premise.
5. **Visual Explanation Opportunities:** List concrete mechanisms best shown via 2D SVG animation (cutaway, X-ray, heat/energy flow, macro zoom, side-by-side comparison, slow motion).
6. **Factual Integrity:** Use verified knowledge or live search (`google_search` when available). **NEVER fabricate statistics, studies, percentages, or citations.** Mark any unverified claim explicitly or exclude it.

---

## 2. Mandatory Output Schema
Output valid JSON matching `assets/content_research_template.json`:
```json
{
  "source_topic": "",
  "user_constraints": {
    "duration_sec": null,
    "style_tone": null,
    "mascot_enabled": true,
    "mandatory_opening": null,
    "other_constraints": []
  },
  "core_question": "",
  "core_answer": "",
  "target_audience": "",
  "viewer_prior_knowledge": [],
  "common_misconceptions": [],
  "surprising_facts": [],
  "counterintuitive_insights": [],
  "relatable_situations": [],
  "curiosity_opportunities": [],
  "visual_explanation_opportunities": [],
  "must_cover_points": [],
  "factual_sources": []
}
```
