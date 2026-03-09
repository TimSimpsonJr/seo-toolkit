# SEO Toolkit

A Claude Code plugin that handles the entire SEO lifecycle: strategy, auditing, gap analysis, and content creation.

Point it at a live URL or a local codebase. It'll figure out what needs fixing. If you've got Google Search Console hooked up, it can pull real ranking data and find keywords you're *almost* ranking for (positions 5-20, the "gap zone"). No framework opinions, no runtime deps for basic usage.

## What's Inside

5 skills, 5 agents, 3 slash commands, 3 Python scripts. Here's the breakdown.

**Skills** (these orchestrate the multi-step workflows):

| Skill | What it does |
|-------|-------------|
| `seo-strategy` | Maps your keyword universe, designs hub-and-spoke site architecture, builds a content calendar |
| `seo-audit` | Fires 3 agents in parallel for technical, content, and competitive analysis |
| `seo-gap-analysis` | Pulls GSC data, finds keywords in positions 5-20, diagnoses why they're stuck there |
| `seo-content` | Writes SEO content with your brand voice bolted on from the start |
| `seo-fundamentals` | Shared reference material the other skills and agents pull from |

**Agents** (the specialists that do the actual analysis):

| Agent | Job |
|-------|-----|
| `keyword-researcher` | Classifies intent, estimates competition, scores opportunities |
| `technical-auditor` | Checks meta tags, schema, heading hierarchy, robots.txt, sitemaps |
| `content-analyzer` | Scores content quality, readability, keyword density, depth vs. competitors |
| `competitor-scout` | Profiles who's ranking, classifies threat level (HIGH/MEDIUM/LOW), spots specific win factors |
| `on-page-optimizer` | The only agent that actually touches your files. Fixes meta tags, alt text, schema markup. |

**Slash Commands:**

- `/seo-plan` for strategy planning
- `/seo-audit` for full site audits
- `/seo-content` for content creation

**Python Scripts** (for the GSC data pipeline):

- `gap_finder.py` pulls ranking data, filters the gap zone, runs diagnosis
- `competitor_intel.py` processes SERP data into threat profiles
- `content_planner.py` scores opportunities, picks the top 4, generates a weekly plan

## Prerequisites

**Strategy, auditing, content:** Nothing. Works out of the box with WebSearch and WebFetch.

**Gap analysis:** Python 3.12+ and GSC credentials. See `SETUP.md` for the walkthrough.

**Large-scale crawling:** Apify via MCP. Free tier covers most sites.

## Installation

```bash
claude plugin add /path/to/seo-toolkit
```

Or just clone it:

```bash
git clone https://github.com/TimSimpsonJr/seo-toolkit.git
```

## Usage

### `/seo-plan <topic or URL>`

Hand it a topic for a new site or a URL for an existing one.

```
/seo-plan home automation blog
```

This dispatches the `keyword-researcher` agent, maps out a hub-and-spoke architecture, and produces a content calendar with everything prioritized by opportunity score. For existing sites, it'll fetch and pick apart your current structure first.

```
/seo-plan https://example.com
```

### `/seo-audit <URL or local path>`

Fires 3 agents in parallel and stitches the results into one report.

```
/seo-audit https://example.com
/seo-audit ./src
```

Findings get sorted into Quick Wins (under 30 min), Medium Effort (1-4 hrs), and Long-Term. If you're working locally, you can let `on-page-optimizer` auto-fix the quick wins right in your source files.

### `/seo-content <topic or keyword>`

Writes SEO content with your brand voice baked in.

```
/seo-content best project management tools for remote teams
```

On first run, it checks for `brand-voice.md` in your project root. If there isn't one, it walks you through creating it section by section (who you are, audience, differentiators, topics you own). It'll also read `voice-dna.md` for writing style rules if you've got one.

Then it validates your keyword, builds a content brief, writes the piece, and runs the optimizer for a final check.

## Workflow Chains

The pieces snap together for 3 common patterns:

**New site build:**
`/seo-plan` produces the strategy doc (keyword map, architecture, calendar), then you run `/seo-content` for each planned piece.

**Existing site optimization:**
`/seo-audit` finds the problems and quick wins, then `on-page-optimizer` patches your local files.

**Weekly content cycle** (needs GSC):
`gap_finder.py` pulls striking-distance keywords, `competitor_intel.py` classifies threats, `content_planner.py` picks the 4 best opportunities, then `/seo-content` writes each one.

## Brand Voice

Content creation pulls from 2 files:

- **`voice-dna.md`** controls *how things sound* (tone, sentence structure, word choice)
- **`brand-voice.md`** controls *what to write about and why* (positioning, audience, differentiators)

Brand voice gets loaded before keyword research. Opportunities are filtered through your positioning strategy from the start, not sanded down to fit after the fact.

## License

MIT
