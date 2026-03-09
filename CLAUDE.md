# SEO Toolkit Plugin

A Claude Code plugin for full-lifecycle SEO: strategy, auditing, gap analysis, and content creation.

## Structure

- `skills/` — 5 skills covering SEO strategy, audit, gap analysis, content, and fundamentals
- `agents/` — 5 specialist agents for keyword research, technical audit, content analysis, competitor scouting, and on-page optimization
- `commands/` — 3 slash commands: /seo-plan, /seo-audit, /seo-content
- `scripts/` — Python scripts for GSC data processing (gap_finder, competitor_intel, content_planner)

## Key Conventions

- Agents output dual format: Markdown (human-readable) + JSON (machine-readable) to `reports/`
- Brand voice uses two files: `voice-dna.md` (writing style) and `brand-voice.md` (brand positioning)
- Gap analysis requires GSC integration; other features work with WebSearch/WebFetch alone
- MCP integrations (Apify, GSC) are optional — configured in `.mcp.json`
- Use `$CLAUDE_PLUGIN_ROOT` for all intra-plugin path references
