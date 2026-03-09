# SEO Toolkit Plugin — Design Document

## Overview

A Claude Code plugin covering the full SEO lifecycle: site ideation and strategy, evaluation and optimization of existing sites, and ongoing SEO-boosting content creation. General-purpose across content/blog sites, business/SaaS, and e-commerce.

Works with both local codebases (reading/writing source files) and live sites (fetching URLs, inspecting pages). Outputs are format-agnostic — the plugin focuses on SEO strategy and content, not specific frameworks.

## Data Sources

- **Built-in:** Claude's WebSearch and WebFetch for SERP analysis, competitor research, and page inspection
- **Google Search Console (free):** Real ranking data, clicks, impressions. Required for gap analysis. OAuth 2.0 authentication via Python scripts.
- **Apify (free tier):** Web scraping at scale for site crawling and SERP extraction. Configured as MCP server.
- **Extensible:** Plugin is structured so additional MCP integrations can be added later.

## Brand Voice Integration

The plugin uses two voice files for content creation:

- **`voice-dna.md`** — Writing style rules: tone, sentence structure, word choice. Controls *how* things sound. User's existing file.
- **`brand-voice.md`** — Brand positioning: who you are, audience, differentiators, topics you should own. Controls *what* to write and *why*. Created per-project; the `seo-content` skill walks users through creating one if it doesn't exist.

Brand voice is a prerequisite for content creation, not a polish step. It's loaded before keyword research so opportunities are filtered through positioning strategy.

## Plugin Structure

```
seo-toolkit/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   ├── seo-strategy/
│   │   └── SKILL.md
│   ├── seo-audit/
│   │   └── SKILL.md
│   ├── seo-gap-analysis/
│   │   └── SKILL.md
│   ├── seo-content/
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── brand-voice-template.md
│   └── seo-fundamentals/
│       ├── SKILL.md
│       └── references/
│           ├── ranking-factors.md
│           ├── schema-types.md
│           └── intent-classification.md
├── agents/
│   ├── keyword-researcher.md
│   ├── technical-auditor.md
│   ├── content-analyzer.md
│   ├── competitor-scout.md
│   └── on-page-optimizer.md
├── commands/
│   ├── seo-audit.md
│   ├── seo-plan.md
│   └── seo-content.md
├── scripts/
│   ├── gap_finder.py
│   ├── competitor_intel.py
│   └── content_planner.py
└── .mcp.json
```

## Skills

### seo-strategy
Site ideation, keyword research, content planning, site architecture mapping.
- Walks through niche selection, audience definition, keyword universe mapping
- Site architecture: URL structure, hub-and-spoke content models, internal linking strategy
- Dispatches `keyword-researcher` agent for data gathering
- Output: strategy document with keyword map, site architecture, content calendar skeleton

### seo-audit
Technical and content audit of existing sites.
- Technical SEO checklist: meta tags, canonical URLs, robots.txt, sitemap, page speed, mobile-friendliness, schema markup
- Dispatches `technical-auditor` + `content-analyzer` + `competitor-scout` in parallel
- Aggregates findings into prioritized report with quick wins vs. long-term fixes
- Works on both live URLs (WebFetch) and local codebases (Read/Grep)

### seo-gap-analysis
Striking-distance keyword analysis using GSC data.
- Requires GSC integration (refuses gracefully without it)
- Runs `gap_finder.py` to pull positions 5-20 keywords over 90 days
- Applies 5-diagnosis framework: NO_PAGE, NO_INTERNAL_LINKS, WEAK_TITLE, STRUCTURAL_ISSUE, NEEDS_HUB
- Feeds results into `competitor-scout` for threat classification
- Output: dual format (Markdown report + JSON data)

### seo-content
SEO-optimized content creation with brand voice integration.
- First action: checks for `brand-voice.md` in project root. If missing, walks user through creation (who are you, audience, differentiators, topics to own)
- Reads `voice-dna.md` for writing style
- Reads `brand-voice.md` for positioning/strategy filter
- Can consume gap analysis + competitor intel reports as input
- Dispatches `keyword-researcher` for target keyword validation
- Guides content creation: headline, meta description, heading structure, internal links, schema markup
- After drafting, runs `on-page-optimizer` agent to review output

### seo-fundamentals
Shared reference material loaded by other skills. Not user-facing.
- Ranking factors reference
- Schema type reference
- Intent classification taxonomy (How-To, Commercial Investigation, Transactional, Informational)

## Agents

### keyword-researcher
- **Tools:** WebSearch, WebFetch
- **Input:** Topic or seed keywords
- **Output:** Intent-classified keyword list with scores (volume proxy via impressions, intent type, competition estimate)
- Uses intent classification: How-To, Commercial Investigation, Transactional, Informational
- Scoring formula: impressions + position proximity + threat level

### technical-auditor
- **Tools:** WebFetch, Read, Glob, Grep
- **Input:** URL or local path
- **Output:** Technical issues list — missing meta tags, bad canonicals, no schema, heading hierarchy problems, image alt text gaps, robots.txt issues, sitemap problems

### content-analyzer
- **Tools:** WebFetch, Read, Grep
- **Input:** URL or local file
- **Output:** Content quality score — keyword usage, readability, heading structure, internal link density, content depth vs. competitors

### competitor-scout
- **Tools:** WebSearch, WebFetch
- **Input:** Keywords + optional gap analysis JSON
- **Output:** Threat-classified competitor profiles (HIGH/MEDIUM/LOW) with specific win factors per keyword
- HIGH: 80+ DR, brand terms, structural moats
- MEDIUM: 30-60 day displacement window
- LOW: thin content, weak domains
- Identifies specific tactics: comparison tables, recency signals, structural elements

### on-page-optimizer
- **Tools:** Read, Edit, Write, Glob, Grep
- **Input:** Local source files
- **Output:** Applied SEO improvements — meta tags, heading fixes, alt text, schema markup insertion

## Slash Commands

### /seo-audit <url>
Kicks off a full SEO audit. Dispatches parallel agents and aggregates results.

### /seo-plan <topic or url>
Starts strategy planning for a new or existing site.

### /seo-content <topic>
Begins SEO-optimized content creation workflow with brand voice integration.

## Python Scripts

### gap_finder.py
- **Source:** GSC API (OAuth 2.0)
- Pulls 90-day keyword data, filters positions 5-20
- Applies gap diagnosis (NO_PAGE, NO_INTERNAL_LINKS, WEAK_TITLE, STRUCTURAL_ISSUE, NEEDS_HUB)
- Outputs Markdown + JSON to reports/

### competitor_intel.py
- **Source:** WebSearch / Apify
- Takes gap analysis JSON as input
- Searches top 3 competitors per keyword
- Classifies threats (HIGH/MEDIUM/LOW) with win factors
- Outputs Markdown + JSON to reports/

### content_planner.py
- **Source:** Gap + competitor reports
- Scores opportunities (impressions + position + threat)
- Classifies intent (How-To, Commercial Investigation, Transactional, Informational)
- Generates prioritized weekly plan (4 articles, P1/P2 labels)
- Outputs Markdown + JSON to reports/

## Workflow Chains

### New site build
`/seo-plan` → seo-strategy skill → keyword-researcher agent → strategy doc → `/seo-content` per piece

### Existing site audit
`/seo-audit <url>` → parallel agents (technical-auditor + content-analyzer + competitor-scout) → prioritized report → on-page-optimizer for fixes

### Weekly content cycle (requires GSC)
`gap_finder.py` → `competitor_intel.py` → `content_planner.py` → `/seo-content` per planned article

### Content creation
`/seo-content <topic>` → check brand-voice.md (create if missing) → read voice-dna.md → keyword-researcher validates target → write content → on-page-optimizer reviews

## MCP Configuration

`.mcp.json` provides optional integrations:
- **Apify:** Site crawling and SERP scraping at scale
- **GSC:** Can be added as MCP server alternative to Python scripts

Both are optional — the plugin works with WebSearch/WebFetch alone, with reduced capability.
