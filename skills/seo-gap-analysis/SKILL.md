---
name: seo-gap-analysis
description: This skill should be used when the user asks to "run gap analysis", "find striking-distance keywords", "analyze GSC data", "find keyword gaps", or "identify ranking opportunities". Requires Google Search Console integration. Identifies keywords ranked 5-20 and diagnoses why they aren't ranking higher.
version: 0.1.0
---

# SEO Gap Analysis

Identify the highest-value ranking opportunities from Google Search Console data by isolating keywords in positions 5-20 (the "gap zone"), diagnosing why each underperforms, classifying competitive threat, and scoring every opportunity for effort-to-impact ratio.

This skill orchestrates `scripts/gap_finder.py` for data collection, dispatches the `competitor-scout` agent (`$CLAUDE_PLUGIN_ROOT/agents/competitor-scout.md`) for threat analysis, and references `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md` for the 5-diagnosis framework, threat classification, gap zone scoring, and dual output conventions.

---

## Phase 1: Check Prerequisites

Verify GSC integration is configured before proceeding. Gap analysis depends on real ranking data.

### Verify GSC Configuration

Check in order:

1. **`scripts/gap_finder.py`** -- Confirm the script exists at `$CLAUDE_PLUGIN_ROOT/scripts/gap_finder.py`. If missing, stop immediately.
2. **GSC credentials** -- Check for `credentials.json` and `token.pickle` in the project root. These authenticate against the GSC API.
3. **Python environment** -- Verify Python 3.12+ and dependencies (`google-auth`, `google-auth-oauthlib`, `google-api-python-client`) are installed.
4. **Site property** -- Confirm which verified GSC property to analyze. Ask if unspecified.

### Handle Missing Prerequisites

If any prerequisite is missing, refuse gracefully:

- State which prerequisite is missing and why it blocks execution.
- Direct the user to `SETUP.md` for the full GSC integration walkthrough.
- Offer the `seo-audit` skill or direct `competitor-scout` dispatch as GSC-free alternatives.

Do not ask more than one clarifying question. If only the site property is unknown, ask and proceed. If credentials or the script are missing, stop with setup instructions.

---

## Phase 2: Collect Data

Pull keyword performance data from GSC and filter to the gap zone.

### Run the Gap Finder Script

Execute via Bash:

```
python $CLAUDE_PLUGIN_ROOT/scripts/gap_finder.py \
  --site "https://example.com" \
  --days 90 \
  --min-position 5 \
  --max-position 20 \
  --min-impressions 10 \
  --output gap_raw.json
```

Adjust `--days` if the user requests a different window (28, 60, or 90 days are typical). The `--min-impressions` threshold filters noise from single-impression queries.

### Validate and Sort

The script produces a JSON array with standard fields from `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md`: `keyword`, `position`, `impressions`, `clicks`, `ctr`, `url`, and `diagnosis` (one of the five diagnoses or `UNCLASSIFIED`).

Verify results fall within positions 5-20. Sort by impressions descending. Note the total count and top 10 by impressions for user review.

If zero results, inform the user. Possible causes: site too new, no keywords in positions 5-20, or date range too narrow. Suggest expanding the range or lowering the impressions threshold.

---

## Phase 3: Diagnose

Apply the 5-diagnosis framework from `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md` to every gap zone keyword. The script provides initial heuristic classifications; review and adjust each.

### Review Script Classifications

- **`NO_PAGE`** -- Verify the ranking URL does not target this keyword as its primary topic. If it does, reclassify.
- **`NO_INTERNAL_LINKS`** -- Verify via crawl data if available. If adequate links exist, reclassify. Flag as unverified when crawl data is unavailable.
- **`WEAK_TITLE`** -- Read the ranking URL's title tag. Check for keyword presence within the first 60 characters and CTR modifiers. If well-optimized, reclassify.
- **`STRUCTURAL_ISSUE`** -- Check for Core Web Vitals failures, missing schema, canonicalization errors, or mobile issues. Cross-reference `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/references/ranking-factors.md`.
- **`NEEDS_HUB`** -- Verify three or more related keywords appear in the gap zone without a connecting hub page. If a hub exists and is well-linked, reclassify.
- **`UNCLASSIFIED`** -- Manually inspect the ranking URL, title, link profile, and keyword cluster to assign a diagnosis.

### Identify Keyword Clusters

Group keywords sharing a parent topic. Multiple `NEEDS_HUB` keywords reinforce each other -- one hub page addresses all simultaneously. Record cluster boundaries for scoring: a five-keyword cluster fixable by one hub outranks five unrelated single-fix keywords.

Overwrite the `diagnosis` field for any reclassified keyword. Record reasoning for the final report.

---

## Phase 4: Analyze Competition

Feed gap zone keywords into the `competitor-scout` agent for threat classification. Threat level is a critical scoring input.

### Prepare the Input

Prioritize keywords for competitive analysis:

1. **Top 20 by impressions** -- Largest traffic opportunities needing informed threat assessment.
2. **All NEEDS_HUB cluster heads** -- Hub creation is a significant investment; threat determines ROI.
3. **Remaining UNCLASSIFIED keywords** -- May have unusual competitive dynamics.

For datasets under 30 keywords, send all. For larger datasets, send the prioritized set and infer threat for remaining keywords from the nearest analyzed keyword in the same cluster.

### Dispatch the Competitor Scout

Send selected keywords to `$CLAUDE_PLUGIN_ROOT/agents/competitor-scout.md` as a JSON array preserving all fields. The agent returns enriched entries with `threat_level`, `competitors` (top 3 profiles), `win_factors`, and `displacement_strategy` (MEDIUM/LOW only).

### Apply Threat Levels to Full Dataset

Merge results back. For unanalyzed keywords, infer threat from the closest cluster match. Default to `MEDIUM` (flagged as unverified) when no match exists.

---

## Phase 5: Score Opportunities

Calculate priority scores per the formula in `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md`: `priority = impressions * position_proximity_factor * threat_discount`

### Position Proximity Factor

- Positions 5-7: 1.0
- Positions 8-10: 0.8
- Positions 11-14: 0.6
- Positions 15-17: 0.4
- Positions 18-20: 0.2

### Threat Discount

- LOW: 1.0
- MEDIUM: 0.6
- HIGH: 0.3

### Rank and Tier

Sort by priority score descending. Assign tiers:

- **Tier 1 (Top Opportunities)** -- Top 20%. High demand, favorable position, manageable competition. Immediate action.
- **Tier 2 (Strong Opportunities)** -- Next 30%. Address after Tier 1.
- **Tier 3 (Monitor)** -- Bottom 50%. Revisit after Tier 1-2 work produces results.

### Cluster Scoring

For NEEDS_HUB clusters, sum all member priority scores into a cluster-level score. A cluster of five medium-scoring keywords may collectively outrank any single Tier 1 keyword. Rank clusters alongside individual keywords.

### Flag Quick Wins

Mark mechanical fixes with immediate impact regardless of tier:

- `WEAK_TITLE` at positions 5-10 with high impressions -- title rewrite moves the needle within days.
- `NO_INTERNAL_LINKS` where the page targets the keyword -- adding 3-5 internal links takes 30 minutes.

---

## Phase 6: Produce Output

Generate dual-format reports per `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md`.

### Markdown Report

Save to `reports/gap-analysis-YYYY-MM-DD.md`:

1. **Executive Summary** -- Total gap zone keywords, date range, site property, total impressions, estimated traffic gain if Tier 1 keywords reach position 3.
2. **Tier 1 Opportunities** -- Table (Keyword | Position | Impressions | Diagnosis | Threat | Score | Action) with brief narratives.
3. **Tier 2 Opportunities** -- Same table, one-sentence narratives.
4. **Cluster Opportunities** -- NEEDS_HUB clusters with members, cluster score, and hub recommendations.
5. **Quick Wins** -- Mechanical fixes under 30 minutes with specific changes (new title text, linking sources).
6. **Threat Landscape** -- Threat distribution, top competitor domains, recurring win factors.
7. **Full Dataset** -- Complete keyword table sorted by priority score.
8. **Methodology** -- Data source, date range, diagnosis framework, scoring formula.

### JSON Report

Save to `reports/gap-analysis-YYYY-MM-DD.json`:

```json
{
  "site": "https://example.com",
  "date_range": { "start": "2025-12-10", "end": "2026-03-09", "days": 90 },
  "summary": {
    "total_gap_keywords": 0,
    "total_impressions": 0,
    "total_clicks": 0,
    "tier_1_count": 0,
    "tier_2_count": 0,
    "tier_3_count": 0,
    "cluster_count": 0,
    "quick_win_count": 0,
    "threat_breakdown": { "HIGH": 0, "MEDIUM": 0, "LOW": 0 }
  },
  "keywords": [
    {
      "keyword": "example query",
      "position": 8.3,
      "impressions": 1200,
      "clicks": 42,
      "ctr": 0.035,
      "url": "https://example.com/page",
      "diagnosis": "WEAK_TITLE",
      "threat_level": "MEDIUM",
      "priority_score": 576.0,
      "tier": 1,
      "is_quick_win": true,
      "cluster_id": null,
      "recommended_action": "Rewrite title to front-load target keyword"
    }
  ],
  "clusters": [
    {
      "cluster_id": "topic-name",
      "parent_topic": "Parent Topic",
      "member_keywords": ["keyword 1", "keyword 2", "keyword 3"],
      "cluster_score": 2400.0,
      "hub_recommendation": "Create hub page covering the parent topic",
      "diagnosis": "NEEDS_HUB"
    }
  ],
  "competitive_summary": {
    "keywords_analyzed": 0,
    "threat_breakdown": { "HIGH": 0, "MEDIUM": 0, "LOW": 0 },
    "top_competitor_domains": [],
    "recurring_win_factors": []
  }
}
```

Use standard conventions: uppercase for diagnosis and threat levels, integers for tiers, floats for scores, kebab-case for cluster IDs. Append a sequence number for same-day reruns.

---

## Phase 7: Hand Off

Present results and connect the user to the next workflow step.

### Present Key Findings

Summarize: total gap zone keywords and impression volume, Tier 1 count and traffic potential, quick win count, most common diagnosis (reveals systemic issues), and threat landscape overview.

### Recommend Next Actions

1. **Quick wins first.** Execute title rewrites and internal link additions immediately. Offer to dispatch the `on-page-optimizer` agent for automated fixes on local files.

2. **Tier 1 content creation.** For `NO_PAGE` or `NEEDS_HUB` keywords, recommend `/seo-content` to create targeting content. The gap analysis JSON feeds directly into content planning.

3. **Hub page creation.** Create hubs in cluster-score priority order. Each hub addresses multiple gap zone keywords simultaneously -- the highest-leverage content investment.

4. **Re-analysis cadence.** Re-run monthly. Keywords improving out of the gap zone confirm strategy. Static keywords need deeper investigation. JSON output enables programmatic comparison across runs.

5. **Audit integration.** If `STRUCTURAL_ISSUE` is prevalent, recommend the `seo-audit` skill for technical review before content investment. Technical blockers nullify content improvements.

### Connect to the Content Pipeline

For the highest-priority opportunities, use `/seo-content` to generate SEO-optimized content with brand voice integration. The gap analysis report provides keyword targeting, competitive context, and format recommendations the content skill needs.

---

## Coordination Notes

**Data pipeline.** Strict order: `gap_finder.py` --> diagnosis review --> `competitor-scout` --> scoring --> reporting. Each stage enriches the dataset. Do not skip or reorder.

**Fundamentals references.** All classifications, scoring, and output conventions come from `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md`.

**Competitor scout integration.** The agent accepts the gap analysis JSON array directly and returns enriched entries preserving all original fields. No format transformation needed.

**Content pipeline integration.** JSON output serves as input to `seo-content`. The skill reads gap analysis data to pre-populate content briefs.

**Iterative analysis.** Monthly re-runs recommended. JSON structure supports cross-run comparison: track improvements, stagnation, and new gap zone entries.
