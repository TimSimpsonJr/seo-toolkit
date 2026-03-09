# SEO Toolkit

A Claude Code plugin that covers the full SEO lifecycle: strategy and planning, site auditing, gap analysis, and content creation with brand voice integration.

It works with live URLs (via WebSearch/WebFetch), local codebases (reading and editing source files), and optionally Google Search Console for real ranking data. No framework opinions, no runtime dependencies for basic usage.

## What's Inside

**5 Skills** that orchestrate multi-step SEO workflows:

| Skill | What it does |
|-------|-------------|
| `seo-strategy` | Site planning, keyword universe mapping, content calendar creation |
| `seo-audit` | Parallel agent dispatch for technical, content, and competitive analysis |
| `seo-gap-analysis` | Striking-distance keyword identification using GSC data (positions 5-20) |
| `seo-content` | SEO-optimized content creation with brand voice integration |
| `seo-fundamentals` | Shared reference material (ranking factors, schema types, intent classification) |

**5 Agents** that handle specific analysis tasks:

| Agent | Role |
|-------|------|
| `keyword-researcher` | Intent classification, competition estimation, opportunity scoring |
| `technical-auditor` | Meta tags, schema, heading hierarchy, robots.txt, sitemap checks |
| `content-analyzer` | Content quality scoring, readability, keyword usage, competitor comparison |
| `competitor-scout` | Threat classification (HIGH/MEDIUM/LOW), win factor identification |
| `on-page-optimizer` | Applies SEO fixes to local source files (meta tags, alt text, schema markup) |

**3 Slash Commands** for quick access:

- `/seo-plan` - Strategy planning
- `/seo-audit` - Full site audit
- `/seo-content` - Content creation

**3 Python Scripts** for GSC data processing:

- `gap_finder.py` - Pulls ranking data, filters the gap zone, applies diagnosis
- `competitor_intel.py` - Processes competitor SERP data into threat profiles
- `content_planner.py` - Scores opportunities and generates a weekly content plan

## Prerequisites

**Basic usage (strategy, auditing, content):** None. The plugin works out of the box with Claude's built-in WebSearch and WebFetch.

**Gap analysis:** Requires Python 3.12+ and Google Search Console credentials. See `SETUP.md` for the full walkthrough.

**Large-scale crawling:** Optional Apify integration via MCP. Free tier is enough for most sites.

## Installation

Add the plugin to your Claude Code project:

```bash
claude plugin add /path/to/seo-toolkit
```

Or clone it and point Claude Code at the directory:

```bash
git clone https://github.com/TimSimpsonJr/seo-toolkit.git
```

## Usage

### `/seo-plan <topic or URL>`

Builds an SEO strategy from scratch. Give it a topic for a new site, or a URL for an existing one.

```
/seo-plan home automation blog
```

This kicks off keyword research, designs a hub-and-spoke site architecture, and produces a prioritized content calendar. The `keyword-researcher` agent handles the data gathering; the skill assembles it into a strategy doc.

```
/seo-plan https://example.com
```

For existing sites, it fetches and analyzes current structure before planning improvements.

### `/seo-audit <URL or local path>`

Runs 3 agents in parallel (technical-auditor, content-analyzer, competitor-scout) and aggregates findings into a prioritized report.

```
/seo-audit https://example.com
```

```
/seo-audit ./src
```

Findings get classified as Quick Wins (<30 min), Medium Effort (1-4 hrs), or Long-Term. After the report, you can let the `on-page-optimizer` agent auto-fix quick wins on local files.

### `/seo-content <topic or keyword>`

Creates SEO-optimized content with your brand voice baked in.

```
/seo-content best project management tools for remote teams
```

First run checks for `brand-voice.md` in your project root. If it doesn't exist, the skill walks you through creating one (who you are, your audience, differentiators, topics you own). It also reads `voice-dna.md` for writing style rules if you have one.

Then it validates keywords, generates a content brief, writes the piece, and runs `on-page-optimizer` for a final SEO review.

## Workflow Chains

These commands chain together for common SEO workflows:

**New site build:**
`/seo-plan` produces strategy doc with keyword map and content calendar, then `/seo-content` for each planned piece.

**Existing site optimization:**
`/seo-audit` identifies issues and quick wins, then `on-page-optimizer` applies fixes to local files.

**Weekly content cycle (requires GSC):**
`gap_finder.py` pulls striking-distance keywords, `competitor_intel.py` classifies threats, `content_planner.py` picks the best 4 opportunities, then `/seo-content` writes each one.

## Brand Voice

Content creation uses 2 files:

- **`voice-dna.md`** controls how things sound (tone, sentence structure, word choice)
- **`brand-voice.md`** controls what to write and why (positioning, audience, differentiators)

Brand voice isn't a polish step. It's loaded before keyword research so that opportunities get filtered through your positioning strategy from the start.

## License

MIT
