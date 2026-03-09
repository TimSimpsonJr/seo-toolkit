# MANIFEST.md — SEO Toolkit Plugin

## Stack

- Claude Code plugin (Markdown-based skills, agents, commands)
- Python 3.12 (Google Search Console API scripts)
- Google API Client libraries (OAuth 2.0, Search Console)

## Structure

```
seo-toolkit/
├── .claude-plugin/
│   └── plugin.json                 # Plugin manifest (name, version, metadata)
├── .mcp.json                       # MCP server config (Apify integration)
├── CLAUDE.md                       # Internal conventions for Claude Code
├── README.md                       # User-facing documentation
├── SETUP.md                        # Setup guide for GSC + Apify integrations
│
├── skills/
│   ├── seo-fundamentals/
│   │   ├── SKILL.md                # Shared knowledge base (gap zone, diagnosis, threats)
│   │   └── references/
│   │       ├── ranking-factors.md  # Google ranking factor reference
│   │       ├── schema-types.md     # Schema.org types with JSON-LD snippets
│   │       └── intent-classification.md  # 4-type search intent taxonomy
│   ├── seo-strategy/
│   │   └── SKILL.md                # Strategy planning workflow (6 phases)
│   ├── seo-audit/
│   │   └── SKILL.md                # Parallel audit workflow (6 phases)
│   ├── seo-gap-analysis/
│   │   └── SKILL.md                # GSC-driven gap analysis workflow (7 phases)
│   └── seo-content/
│       ├── SKILL.md                # Content creation with brand voice (7 phases)
│       └── references/
│           └── brand-voice-template.md  # Fill-in template for brand-voice.md
│
├── agents/
│   ├── keyword-researcher.md       # Keyword research + intent classification (cyan)
│   ├── technical-auditor.md        # Technical SEO checklist auditor (yellow)
│   ├── content-analyzer.md         # Content quality scorer (green)
│   ├── competitor-scout.md         # Threat classification + win factors (magenta)
│   └── on-page-optimizer.md        # File-modifying SEO optimizer (red)
│
├── commands/
│   ├── seo-plan.md                 # /seo-plan — strategy planning entry point
│   ├── seo-audit.md                # /seo-audit — audit entry point
│   └── seo-content.md              # /seo-content — content creation entry point
│
├── scripts/
│   ├── requirements.txt            # Python deps (google-api-python-client, auth libs)
│   ├── gap_finder.py               # GSC data fetch, gap zone filter, diagnosis
│   ├── competitor_intel.py         # Threat classification from SERP data
│   └── content_planner.py          # Opportunity scoring + weekly content plan
│
└── docs/plans/
    ├── 2026-03-09-seo-toolkit-design.md          # Design document
    └── 2026-03-09-seo-toolkit-implementation.md  # 18-task implementation plan
```

## Key Relationships

- **Commands → Skills**: Each command triggers its matching skill via description matching (/seo-plan → seo-strategy, /seo-audit → seo-audit, /seo-content → seo-content)
- **Skills → Agents**: seo-strategy dispatches keyword-researcher; seo-audit dispatches technical-auditor + content-analyzer + competitor-scout in parallel; seo-content dispatches keyword-researcher + on-page-optimizer
- **seo-fundamentals → Everything**: Shared reference skill consumed by all other skills and agents for intent classification, threat levels, diagnosis codes, and dual output conventions
- **Python pipeline**: gap_finder.py → competitor_intel.py → content_planner.py (sequential data pipeline for GSC-driven analysis)
- **seo-gap-analysis → Scripts**: Skill invokes gap_finder.py via Bash, feeds output to competitor-scout agent, which feeds competitor_intel.py
- **Brand voice**: seo-content skill checks for brand-voice.md (positioning) and voice-dna.md (style) before content creation; brand-voice-template.md guides user through creation
- **on-page-optimizer**: Only agent with write access (Edit/Write tools); all others are read-only analysts
