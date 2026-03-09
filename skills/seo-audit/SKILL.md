---
name: seo-audit
description: This skill should be used when the user asks to "audit a website", "check SEO", "analyze a site for SEO issues", "run an SEO review", or "find SEO problems". Dispatches parallel agents to check technical SEO, content quality, and competitive positioning, then produces a prioritized report.
version: 0.1.0
---

# SEO Audit

Run a comprehensive SEO audit covering technical health, content quality, and competitive positioning in a single pass. Dispatch three specialist agents in parallel, aggregate their findings, classify every issue by effort-to-impact ratio, and produce an executable action plan. Optionally apply quick-win fixes through the on-page optimizer.

Orchestrated agents:

- `$CLAUDE_PLUGIN_ROOT/agents/technical-auditor.md` -- crawlability, indexability, meta tags, schema, heading hierarchy, site infrastructure.
- `$CLAUDE_PLUGIN_ROOT/agents/content-analyzer.md` -- keyword targeting, readability, content depth, internal linking, competitor content comparison.
- `$CLAUDE_PLUGIN_ROOT/agents/competitor-scout.md` -- SERP landscape, threat classification, displacement opportunities.

Apply the prioritization framework from `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md` (severity levels, threat classification, gap zone scoring) to produce a single ranked action plan.

---

## Phase 1: Accept Input

Collect the audit target and scope before dispatching agents.

**Live URL mode.** Accept a URL (e.g., `https://example.com`). For bare domains, audit the homepage plus `/robots.txt` and `/sitemap.xml`. For specific page URLs, audit each individually. If no pages are specified, ask whether to audit the homepage only or key pages. Limit to one clarifying question.

**Local codebase mode.** Accept a directory path (e.g., `./src`). Use Glob to discover all auditable files: `**/*.{html,htm,jsx,tsx,mdx,md,astro,svelte,vue}`. Treat the entire directory as scope unless the user narrows it.

**Optional scope narrowing.** Accept focus pages (specific URLs/paths agents weight in their findings) and/or focus keywords (content-analyzer uses for scoring; competitor-scout profiles the SERP for each). If neither is provided, infer focus keywords from the homepage title, H1, and meta description. State the inferred keywords and proceed.

Record the brief before dispatching:

```
Audit Target: [URL or directory path]
Mode: [live_url | local_codebase]
Pages in Scope: [list or "all"]
Focus Keywords: [list or "inferred from homepage"]
```

---

## Phase 2: Dispatch Parallel Agents

Launch all three agents simultaneously. Do not wait for one to finish before starting another.

**Technical Auditor.** Send the URL or directory path. Expect back: health score (0-100), issues by severity (CRITICAL, WARNING, INFO), per-check results across the 13-point checklist, and remediation steps.

**Content Analyzer.** Send the URL or file path plus target keywords from Phase 1. Expect back: quality score (0-100) with per-dimension breakdown (keyword usage, heading structure, readability, content depth, internal linking, competitor comparison), specific issues with evidence, and quick wins vs. deep improvements.

**Competitor Scout.** Send the focus keywords. Expect back: threat level per keyword (HIGH, MEDIUM, LOW), competitor profiles scored on content depth, title optimization, recency, and domain authority, win factors (minimum 3 per keyword), and displacement strategies for MEDIUM/LOW keywords.

**Handling failures.** If an agent fails or returns incomplete results, note the failure in the final report. Continue with the remaining agents' data. Do not re-dispatch automatically; let the user decide.

---

## Phase 3: Aggregate

Combine all agent findings into a unified report. The user reads one document, not three.

1. **Collect** all issues into a flat list. Each carries its source agent, severity, affected page/file, and description.

2. **Deduplicate.** Both the technical-auditor and content-analyzer examine headings, titles, and meta descriptions. When both flag the same issue on the same page, merge into a single entry with the more detailed description. Note dual-agent identification (strengthens priority).

3. **Cross-reference.** Connect related findings across agents. If the technical-auditor flags missing schema and the content-analyzer identifies the page type, combine into one recommendation specifying the schema type. If the competitor-scout finds a win factor ("no FAQ schema among top 3") and the technical-auditor confirms the user's page also lacks it, elevate as a competitive opportunity. If thin content and competitor word-count data both point to a depth gap, merge into a single finding with competitive context.

4. **Attach competitive context.** For every issue, check whether competitor-scout data adds a competitive angle. A missing meta description alone is a WARNING; the same issue when all top 3 competitors have optimized descriptions becomes a competitive disadvantage.

Produce a unified issue list with these fields per entry:

- **Issue ID** -- Sequential (e.g., `SEO-001`).
- **Category** -- `technical`, `content`, or `competitive`.
- **Severity** -- CRITICAL/WARNING/INFO for technical; content sub-scores below 50 = CRITICAL, 50-69 = WARNING, 70+ = INFO; competitive maps threat level inversely (LOW = opportunity, HIGH = long-term).
- **Affected page** -- URL or file path.
- **Finding** -- Description with evidence.
- **Source agents** -- Which agent(s) flagged it.
- **Competitive context** -- Comparison to competitors (if applicable).

---

## Phase 4: Prioritize

Classify every finding into three effort tiers.

### Quick Wins (Under 30 min, high impact)

Mechanical fixes affecting known ranking factors: title rewrites, meta description additions, heading hierarchy corrections, alt text additions, canonical tags, viewport meta, JSON-LD schema insertion, OG/Twitter tags, keyword placement in first paragraph, generic anchor text fixes.

**Qualification:** No editorial judgment beyond keyword knowledge. Completable in one editing session.

### Medium Effort (1-4 hours)

Fixes requiring research or editorial judgment: content expansion (500-1,000 words with new subtopics), cross-page internal linking, FAQ section creation with FAQPage schema, readability rewrites, sitemap generation, hreflang implementation.

**Qualification:** Needs research, content creation, or cross-file coordination but not architectural changes.

### Long-Term (Sustained effort)

Structural improvements: hub/pillar page creation for NEEDS_HUB diagnoses, topical authority building for HIGH-threat keywords, original research production, site architecture restructuring, content refresh cadence, domain-authority gap remediation.

**Qualification:** Multiple sessions, planning, or external dependencies.

### Priority Ranking Within Tiers

1. CRITICAL technical issues (crawling/indexing blockers).
2. Competitive opportunities (measurable weakness vs. competitors on a fixable dimension).
3. Content quality gaps (low keyword usage, depth, or heading scores).
4. Best-practice improvements (INFO-level items).

---

## Phase 5: Create Action Plan

Transform prioritized findings into executable items. Each entry includes:

1. **Issue ID** -- Cross-reference to unified list.
2. **Action** -- Imperative statement naming the file/URL, element, and new value.
3. **Target** -- Specific file path or URL.
4. **Current state** -- Quoted HTML, heading, or content.
5. **Recommended change** -- Exact fix (new title text, subtopics to add, schema type).
6. **Expected impact** -- Ranking/traffic improvement tied to competitive context.
7. **Effort estimate** -- Time (e.g., "5 minutes", "1-2 hours").

### Output Files

Save in dual format per `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md`.

**Markdown** to `reports/seo-audit-YYYY-MM-DD.md`:

1. **Audit Summary** -- Target, mode, pages scanned, top-line scores.
2. **Score Dashboard** -- Table with technical health (0-100), content quality (0-100), competitive position (HIGH/MEDIUM/LOW), sourced by agent.
3. **Quick Wins** -- Action items in priority order.
4. **Medium Effort** -- Action items in priority order.
5. **Long-Term** -- Action items in priority order.
6. **Competitive Landscape** -- Threat levels, win factors, displacement strategies.
7. **Technical Details** -- Full technical-auditor issue list including PASS items.
8. **Content Details** -- Full content-analyzer per-dimension breakdown.
9. **Next Steps** -- Apply quick wins (offer auto-fix), schedule medium items, plan long-term, recommend re-audit after fixes, recommend `seo-gap-analysis` if GSC data is available.

**JSON** to `reports/seo-audit-YYYY-MM-DD.json`:

```json
{
  "audit_target": "https://example.com",
  "audit_mode": "live_url",
  "timestamp": "2026-03-09T14:30:00Z",
  "pages_scanned": 5,
  "scores": {
    "technical_health": 72,
    "content_quality": 58,
    "competitive_threat": "MEDIUM"
  },
  "issues": [
    {
      "id": "SEO-001",
      "category": "technical",
      "severity": "CRITICAL",
      "page": "https://example.com/about",
      "finding": "Title tag is missing",
      "source_agents": ["technical-auditor"],
      "competitive_context": "All top 3 competitors have keyword-optimized titles",
      "tier": "quick_win",
      "action": "Add title tag: <title>About Us | Example Company</title>",
      "effort_minutes": 5,
      "expected_impact": "high"
    }
  ],
  "competitive_summary": {
    "keywords_analyzed": 3,
    "threat_breakdown": { "HIGH": 1, "MEDIUM": 1, "LOW": 1 },
    "top_win_factors": ["..."]
  },
  "action_plan": {
    "quick_wins": 8,
    "medium_effort": 4,
    "long_term": 2,
    "total_estimated_hours": 14.5
  }
}
```

Use lowercase with underscores for field names. Uppercase for severity (`CRITICAL`, `WARNING`, `INFO`) and threat levels (`HIGH`, `MEDIUM`, `LOW`). Lowercase with underscores for tier values (`quick_win`, `medium_effort`, `long_term`). Effort as `effort_minutes` (integer). Impact as lowercase (`high`, `medium`, `low`). If multiple audits run on the same day, append a sequence number to filenames.

---

## Phase 6: Offer Auto-Fix

After presenting the action plan, offer to apply quick-win fixes to local files. This phase activates only when local files are accessible.

### Eligibility

Only quick-win items qualify. Each must target a local file the on-page-optimizer can edit (HTML, JSX, TSX, MDX, Astro, Svelte, Vue, Markdown) and be mechanical (title rewrites, meta descriptions, heading fixes, alt text, schema insertion, OG/Twitter tags). Content expansion, rewrites, and linking strategy are excluded.

### Present the Offer

Show a checklist of eligible fixes:

```
Auto-fixable quick wins:
  [x] SEO-003: Rewrite title tag on /blog/guide.astro
  [x] SEO-004: Add meta description to /blog/guide.astro
  [x] SEO-005: Fix heading hierarchy on /pages/about.astro
  [x] SEO-009: Add Article schema to /blog/guide.astro

4 fixes ready. Apply all, or select specific items?
```

Wait for explicit user approval before proceeding.

### Dispatch On-Page Optimizer

Send `$CLAUDE_PLUGIN_ROOT/agents/on-page-optimizer.md` the approved fixes with file paths, issues, recommended changes, target keywords (from content-analyzer), and ranking factor references. The optimizer applies each fix via the Edit tool (one edit per change) and returns a per-file change report.

### Post-Fix Report

Append to the audit report: files modified, changes by category, skipped fixes with reasons, and a recommendation to re-run the audit for updated scores.

---

## Coordination Notes

**Agent independence.** Each agent has its own tools, prompt, and output format. This skill passes inputs, collects outputs, and synthesizes. It does not modify agent behavior.

**Timing.** Agents run in parallel; wall-clock time equals the slowest agent, not the sum.

**Fundamentals references.** Cross-reference `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md` for severity definitions, threat classification, gap zone scoring, dual output convention, standard JSON fields, and the 5-diagnosis framework.

**Iterative auditing.** Recommend re-running after fixes. The JSON output enables programmatic score comparison across audit runs.
