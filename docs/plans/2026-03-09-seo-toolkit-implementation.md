# SEO Toolkit Plugin Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Claude Code plugin covering the full SEO lifecycle with 5 skills, 5 agents, 3 commands, 3 Python scripts, and MCP configuration.

**Architecture:** Plugin follows standard Claude Code plugin conventions — `.claude-plugin/plugin.json` as manifest, skills in `skills/<name>/SKILL.md`, agents in `agents/<name>.md`, commands in `commands/<name>.md`. Python scripts in `scripts/` for GSC data processing. MCP config in `.mcp.json` for optional Apify integration.

**Tech Stack:** Claude Code plugin system (Markdown-based skills/agents/commands), Python 3.12 (GSC API scripts), Google Search Console API (OAuth 2.0)

**Design doc:** `docs/plans/2026-03-09-seo-toolkit-design.md`

---

### Task 1: Plugin Foundation

**Files:**
- Create: `.claude-plugin/plugin.json`
- Create: `.gitignore`
- Create: `CLAUDE.md`

**Step 1: Create plugin.json**

```json
{
  "name": "seo-toolkit",
  "description": "Full-lifecycle SEO plugin: strategy and planning, site auditing and optimization, gap analysis, and SEO-optimized content creation with brand voice integration",
  "version": "0.1.0",
  "author": {
    "name": "Tim Simpson"
  },
  "license": "MIT",
  "keywords": ["seo", "content-strategy", "keyword-research", "site-audit", "gap-analysis", "brand-voice"]
}
```

**Step 2: Create .gitignore**

```
# Python
__pycache__/
*.py[cod]
*.egg-info/
venv/
.env

# GSC credentials
token.pickle
credentials.json

# Reports (generated output)
reports/

# OS
.DS_Store
Thumbs.db
```

**Step 3: Create CLAUDE.md**

```markdown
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
```

**Step 4: Commit**

```bash
git add .claude-plugin/plugin.json .gitignore CLAUDE.md
git commit -m "feat: add plugin foundation — manifest, gitignore, CLAUDE.md"
```

---

### Task 2: SEO Fundamentals Skill + Reference Materials

This is the shared knowledge base that other skills and agents reference. Build it first.

**Files:**
- Create: `skills/seo-fundamentals/SKILL.md`
- Create: `skills/seo-fundamentals/references/ranking-factors.md`
- Create: `skills/seo-fundamentals/references/schema-types.md`
- Create: `skills/seo-fundamentals/references/intent-classification.md`

**Step 1: Create SKILL.md**

```markdown
---
name: seo-fundamentals
description: Shared SEO reference material used by other skills and agents. Auto-invoked when SEO concepts need clarification — ranking factors, schema types, search intent classification. Not typically invoked directly by users.
version: 0.1.0
---

# SEO Fundamentals

Shared knowledge base for the SEO Toolkit plugin. This skill provides reference material on core SEO concepts used across strategy, audit, gap analysis, and content creation workflows.

## Reference Materials

- `references/ranking-factors.md` — Google ranking signals organized by category
- `references/schema-types.md` — Common Schema.org types with implementation examples
- `references/intent-classification.md` — Search intent taxonomy with keyword signal patterns

## Core Concepts

### The Gap Zone
Keywords ranked positions 5-20 where you have existing authority but aren't converting to page-1 traffic. These represent the highest-ROI optimization targets.

### The 5-Diagnosis Framework
When a gap zone keyword is identified, diagnose WHY it isn't ranking higher:
1. **NO_PAGE** — No dedicated page targets this keyword. Create one.
2. **NO_INTERNAL_LINKS** — Page exists but lacks internal link support.
3. **WEAK_TITLE** — Title tag isn't competitive against page-1 results.
4. **STRUCTURAL_ISSUE** — Content structure doesn't match what Google rewards for this query type.
5. **NEEDS_HUB** — Multiple related keywords lack a central authority hub page.

### Threat Classification
When analyzing competitors for a keyword:
- **HIGH** — 80+ Domain Rating, brand terms, structural moats (Wikipedia, Amazon, etc.). Avoid direct competition.
- **MEDIUM** — 30-60 day displacement window. Winnable with better content and on-page optimization.
- **LOW** — Thin content, weak domains, outdated pages. Quick wins.

### Dual Output Convention
All agents and scripts produce two output formats:
- **Markdown** — Human-readable report with analysis and recommendations
- **JSON** — Machine-readable data for downstream processing and dashboard integration
```

**Step 2: Create ranking-factors.md**

Write a reference covering the major Google ranking factor categories: on-page (title tags, meta descriptions, headings, content quality, keyword usage), technical (page speed, mobile-friendliness, HTTPS, Core Web Vitals, crawlability), off-page (backlinks, domain authority), and user experience (dwell time, bounce rate, CTR). Keep it factual and concise — this is reference material, not a tutorial.

**Step 3: Create schema-types.md**

Write a reference covering the most common Schema.org types for SEO: Article, BlogPosting, Product, FAQPage, HowTo, LocalBusiness, Organization, BreadcrumbList, WebSite (with SearchAction). For each type, include the key properties and a brief JSON-LD snippet example.

**Step 4: Create intent-classification.md**

Write a reference covering the 4 search intent types:
- **Informational** — "how to", "what is", "guide", "tutorial". User wants to learn.
- **Commercial Investigation** — "best", "vs", "review", "comparison", "top". User is evaluating options.
- **Transactional** — "buy", "price", "discount", "coupon", "order". User wants to purchase.
- **Navigational** — Brand names, specific product names. User wants a specific page.

Include keyword signal patterns for each type and recommended content formats.

**Step 5: Commit**

```bash
git add skills/seo-fundamentals/
git commit -m "feat: add seo-fundamentals skill with ranking factors, schema types, and intent classification references"
```

---

### Task 3: Keyword Researcher Agent

**Files:**
- Create: `agents/keyword-researcher.md`

**Step 1: Create the agent**

Frontmatter:
```yaml
---
name: keyword-researcher
description: Researches keywords for SEO strategy and content planning. Use this agent to analyze search intent, find content gaps, estimate competition, and score keyword opportunities. Triggers on "keyword research", "find keywords", "keyword analysis", "search intent", "content gaps".
tools: WebSearch, WebFetch, Read, Grep, Glob
model: sonnet
---
```

Body should instruct the agent to:
1. Take seed keywords or a topic as input
2. Use WebSearch to find related keywords, "people also ask" patterns, and SERP features
3. Classify each keyword by intent (reference `seo-fundamentals/references/intent-classification.md`)
4. Estimate competition by analyzing what's currently ranking (authority signals, content depth)
5. Score keywords using the formula: high impressions + mid position + low/medium threat = best opportunity
6. Output an intent-classified keyword list as both Markdown table and JSON
7. Highlight quick wins (low competition + high intent) vs. long-term plays (high competition + high volume)

**Step 2: Commit**

```bash
git add agents/keyword-researcher.md
git commit -m "feat: add keyword-researcher agent — intent classification and opportunity scoring"
```

---

### Task 4: Technical Auditor Agent

**Files:**
- Create: `agents/technical-auditor.md`

**Step 1: Create the agent**

Frontmatter:
```yaml
---
name: technical-auditor
description: Audits websites and local codebases for technical SEO issues. Use this agent to check meta tags, canonical URLs, heading hierarchy, schema markup, image alt text, robots.txt, and sitemaps. Triggers on "technical SEO", "SEO audit", "meta tags", "schema markup", "site audit".
tools: WebFetch, Read, Glob, Grep, Bash
model: sonnet
---
```

Body should instruct the agent to:
1. Accept either a live URL (use WebFetch) or a local file path (use Read/Glob/Grep)
2. Check a comprehensive technical SEO checklist:
   - Title tags (present, length 50-60 chars, unique per page)
   - Meta descriptions (present, length 150-160 chars, unique)
   - Canonical URLs (present, self-referencing or correct)
   - Heading hierarchy (single H1, logical H2-H6 nesting)
   - Image alt text (present, descriptive, includes keywords where natural)
   - Schema markup (present, valid JSON-LD, appropriate type)
   - robots.txt (exists, not blocking important pages)
   - Sitemap (exists, referenced in robots.txt)
   - HTTPS (all resources loaded over HTTPS)
   - Mobile viewport meta tag
   - Open Graph and Twitter Card tags
   - Internal link structure
3. Classify each issue by severity: CRITICAL, WARNING, INFO
4. Output findings as Markdown report with file/URL references and JSON data

**Step 2: Commit**

```bash
git add agents/technical-auditor.md
git commit -m "feat: add technical-auditor agent — comprehensive technical SEO checklist"
```

---

### Task 5: Content Analyzer Agent

**Files:**
- Create: `agents/content-analyzer.md`

**Step 1: Create the agent**

Frontmatter:
```yaml
---
name: content-analyzer
description: Analyzes content quality for SEO effectiveness. Use this agent to assess keyword usage, readability, heading structure, internal linking, and content depth compared to competitors. Triggers on "content analysis", "content quality", "SEO content review", "readability", "content score".
tools: WebFetch, Read, Grep, WebSearch
model: sonnet
---
```

Body should instruct the agent to:
1. Accept a URL or local file as input, plus an optional target keyword
2. Analyze content across these dimensions:
   - **Keyword usage** — Target keyword in title, H1, first paragraph, throughout body, meta description
   - **Heading structure** — Logical hierarchy, keyword-rich subheadings, proper nesting
   - **Readability** — Sentence length, paragraph length, use of bullet points and lists
   - **Content depth** — Word count, topic coverage, subtopics addressed
   - **Internal linking** — Number of internal links, relevance of anchor text
   - **Competitor comparison** — Use WebSearch to find top 3 competing pages, compare depth and structure
3. Generate a content quality score (0-100) with breakdown
4. Provide specific actionable recommendations for improvement
5. Output as Markdown report and JSON

**Step 2: Commit**

```bash
git add agents/content-analyzer.md
git commit -m "feat: add content-analyzer agent — content quality scoring and competitor comparison"
```

---

### Task 6: Competitor Scout Agent

**Files:**
- Create: `agents/competitor-scout.md`

**Step 1: Create the agent**

Frontmatter:
```yaml
---
name: competitor-scout
description: Researches competitor websites for SEO intelligence. Use this agent to analyze who ranks for target keywords, classify threat levels, and identify specific win factors. Triggers on "competitor analysis", "competitor research", "who ranks for", "competitive intelligence", "SERP analysis".
tools: WebSearch, WebFetch, Read
model: sonnet
---
```

Body should instruct the agent to:
1. Accept keywords (or a gap analysis JSON file) as input
2. For each keyword, search and analyze the top 3 organic results
3. Evaluate each competitor across 4 dimensions:
   - Content depth (word count, structure, comprehensiveness)
   - Title optimization (keyword placement, click-worthiness)
   - Recency signals (publication date, freshness indicators, year in URL)
   - Domain authority signals (well-known brand, industry authority, DR estimates)
4. Classify threat level: HIGH, MEDIUM, LOW (per the seo-fundamentals definitions)
5. Identify specific win factors — not generic observations but concrete tactics:
   - "Comparison table above the fold"
   - "2026 in URL slug for recency signal"
   - "FAQ schema markup capturing People Also Ask"
   - "Hub page with 15+ internal links to subtopic pages"
6. Recommend displacement strategy for MEDIUM/LOW threats
7. Output as Markdown report and JSON with per-keyword threat profiles

**Step 2: Commit**

```bash
git add agents/competitor-scout.md
git commit -m "feat: add competitor-scout agent — threat classification and win factor analysis"
```

---

### Task 7: On-Page Optimizer Agent

**Files:**
- Create: `agents/on-page-optimizer.md`

**Step 1: Create the agent**

Frontmatter:
```yaml
---
name: on-page-optimizer
description: Applies SEO improvements to local source files. Use this agent to fix meta tags, improve heading hierarchy, add alt text, insert schema markup, and optimize on-page elements. Triggers on "optimize page", "fix SEO", "add meta tags", "add schema", "improve on-page SEO".
tools: Read, Edit, Write, Glob, Grep
model: sonnet
---
```

Body should instruct the agent to:
1. Accept a local file path or directory as input, plus optional target keyword
2. Read the source files and identify on-page SEO improvements:
   - Add or improve title tags (50-60 chars, keyword-front-loaded)
   - Add or improve meta descriptions (150-160 chars, includes keyword, compelling CTA)
   - Fix heading hierarchy (ensure single H1, logical H2-H6 flow)
   - Add alt text to images (descriptive, natural keyword inclusion)
   - Insert or fix JSON-LD schema markup (appropriate type from schema-types.md reference)
   - Add internal links where relevant anchor text exists
   - Add Open Graph and Twitter Card meta tags
3. Apply changes using the Edit tool — never overwrite entire files
4. Report all changes made with before/after examples
5. Be format-aware: handle HTML, JSX/TSX, Markdown, Astro, Hugo templates, etc.

**Step 2: Commit**

```bash
git add agents/on-page-optimizer.md
git commit -m "feat: add on-page-optimizer agent — applies SEO improvements to local source files"
```

---

### Task 8: SEO Strategy Skill

**Files:**
- Create: `skills/seo-strategy/SKILL.md`

**Step 1: Create the skill**

Frontmatter:
```yaml
---
name: seo-strategy
description: Use when planning SEO strategy for a new or existing site. Covers site ideation, niche selection, keyword universe mapping, site architecture, URL structure, hub-and-spoke content models, and content calendar planning. Triggers on "SEO strategy", "site planning", "keyword strategy", "content plan", "site architecture", "SEO plan".
version: 0.1.0
---
```

Body should define a structured workflow:

1. **Discovery** — Ask about the site's purpose, target audience, and business goals. If an existing site, analyze what's already there.
2. **Niche & Audience Definition** — Define the target niche, ideal customer profile, and content themes they care about.
3. **Keyword Universe Mapping** — Dispatch `keyword-researcher` agent with seed topics. Organize results into keyword clusters by intent and topic.
4. **Site Architecture** — Design URL structure, plan hub pages (pillar content) and spoke pages (supporting articles), define internal linking strategy.
5. **Content Calendar** — Prioritize keyword clusters by opportunity score. Create a phased content calendar: foundational pages first, then supporting content, then ongoing blog/content pieces.
6. **Output** — Generate a strategy document containing: keyword map, site architecture diagram (text-based), content calendar, and recommended next steps.

The skill should reference `seo-fundamentals` for intent classification and note that it dispatches the `keyword-researcher` agent.

**Step 2: Commit**

```bash
git add skills/seo-strategy/
git commit -m "feat: add seo-strategy skill — site planning, keyword mapping, and content calendar workflow"
```

---

### Task 9: SEO Audit Skill

**Files:**
- Create: `skills/seo-audit/SKILL.md`

**Step 1: Create the skill**

Frontmatter:
```yaml
---
name: seo-audit
description: Use when auditing an existing website for SEO issues. Dispatches parallel agents to check technical SEO, content quality, and competitive positioning. Produces a prioritized report with quick wins and long-term fixes. Triggers on "SEO audit", "site audit", "check SEO", "analyze site", "SEO review", "technical audit".
version: 0.1.0
---
```

Body should define the audit workflow:

1. **Input** — Accept a URL for live site analysis, or a local path for codebase analysis. Optionally accept specific pages to focus on.
2. **Parallel Agent Dispatch** — Launch 3 agents simultaneously:
   - `technical-auditor` — checks meta tags, schema, heading hierarchy, etc.
   - `content-analyzer` — assesses content quality, keyword usage, readability
   - `competitor-scout` — researches who else ranks for the site's target keywords
3. **Aggregation** — Combine all agent findings into a unified report.
4. **Prioritization** — Classify all findings into:
   - **Quick Wins** — Fix in <30 minutes, high impact (missing meta descriptions, broken schema, alt text)
   - **Medium Effort** — Fix in 1-4 hours, moderate impact (content gaps, heading restructuring)
   - **Long-Term** — Requires sustained effort (building hub pages, earning backlinks, content depth)
5. **Action Plan** — For each finding, provide the specific fix with file/URL references.
6. **Optional: Auto-Fix** — If the user approves, dispatch `on-page-optimizer` agent to apply quick wins to local files.

**Step 2: Commit**

```bash
git add skills/seo-audit/
git commit -m "feat: add seo-audit skill — parallel agent dispatch and prioritized reporting"
```

---

### Task 10: SEO Gap Analysis Skill

**Files:**
- Create: `skills/seo-gap-analysis/SKILL.md`

**Step 1: Create the skill**

Frontmatter:
```yaml
---
name: seo-gap-analysis
description: Use when analyzing striking-distance keywords using Google Search Console data. Requires GSC integration. Identifies keywords ranked 5-20, diagnoses why they aren't ranking higher, and feeds results into competitor analysis. Triggers on "gap analysis", "striking distance", "GSC analysis", "keyword gaps", "ranking opportunities".
version: 0.1.0
---
```

Body should define the gap analysis workflow:

1. **Prerequisites Check** — Verify GSC is configured. Check for `scripts/gap_finder.py` and required Python dependencies. If not configured, explain setup steps and refuse gracefully: "Gap analysis requires Google Search Console integration. Run `pip install -r scripts/requirements.txt` and configure OAuth credentials. See SETUP.md for details."
2. **Data Collection** — Run `gap_finder.py` to pull 90-day keyword data from GSC. Filter to positions 5-20 (the gap zone). Sort by impression volume.
3. **Diagnosis** — For each gap keyword, apply the 5-diagnosis framework:
   - NO_PAGE, NO_INTERNAL_LINKS, WEAK_TITLE, STRUCTURAL_ISSUE, NEEDS_HUB
   - The script handles initial classification; the skill reviews and adjusts.
4. **Competitor Analysis** — Feed top gap keywords into `competitor-scout` agent for threat classification.
5. **Opportunity Scoring** — Score each keyword: high impressions + mid position + low threat = best opportunity.
6. **Output** — Dual format report (Markdown + JSON) to `reports/` directory with:
   - Top 10 opportunity keywords with diagnosis and recommended action
   - Threat landscape per keyword
   - Estimated traffic gain if moved to page 1
7. **Handoff** — Recommend using `/seo-content` for the highest-priority opportunities.

**Step 2: Commit**

```bash
git add skills/seo-gap-analysis/
git commit -m "feat: add seo-gap-analysis skill — GSC-driven gap zone diagnosis and opportunity scoring"
```

---

### Task 11: SEO Content Skill + Brand Voice Template

**Files:**
- Create: `skills/seo-content/SKILL.md`
- Create: `skills/seo-content/references/brand-voice-template.md`

**Step 1: Create the brand voice template**

This is the template used when walking a user through creating their `brand-voice.md`. Structure it as a series of sections with prompts:

```markdown
# Brand Voice Profile

## Who We Are
<!-- What does your brand/company/site do? One paragraph. -->

## Our Audience
<!-- Who are you writing for? Describe your ideal reader/customer. -->

## Our Differentiators
<!-- What makes you different from competitors? What's your unique angle? -->

## Topics We Own
<!-- What subjects should your site be THE authority on? List 3-5 topic areas. -->

## Topics We Avoid
<!-- What's outside your scope? What should you NOT write about? -->

## Our Tone
<!-- How should content feel? (e.g., authoritative but approachable, technical but accessible) -->

## Content Principles
<!-- 3-5 rules for how you create content. Examples:
- We show, don't tell — every claim includes a concrete example
- We lead with the user's problem, not our solution
- We use data and specifics over vague claims -->
```

**Step 2: Create SKILL.md**

Frontmatter:
```yaml
---
name: seo-content
description: Use when creating SEO-optimized content — blog posts, landing pages, articles, product descriptions. Integrates brand voice positioning and writing style. Walks users through brand-voice.md creation if one doesn't exist. Triggers on "write SEO content", "SEO article", "SEO blog post", "create content", "content creation", "SEO copywriting".
version: 0.1.0
---
```

Body should define the content creation workflow:

1. **Brand Voice Check** — Look for `brand-voice.md` in the project root. If missing:
   - Announce: "I don't see a brand-voice.md file. This defines your brand positioning — who you are, your audience, and what topics you own. Let me walk you through creating one."
   - Load `references/brand-voice-template.md` as the template
   - Ask the user each section one at a time (one question per message)
   - Write the completed `brand-voice.md` to the project root
2. **Writing Style Check** — Look for `voice-dna.md` (user's writing style file). If found, read it and apply its style rules throughout. If not found, note that content will use a neutral professional tone.
3. **Topic & Keyword Validation** — Accept the content topic from the user. Dispatch `keyword-researcher` agent to validate the target keyword, find related keywords, and assess competition.
4. **Content Brief** — Generate a content brief:
   - Primary keyword + secondary keywords
   - Search intent classification
   - Recommended content format (how-to, listicle, comparison, guide, etc.)
   - Suggested heading structure (H1, H2s, H3s)
   - Target word count based on competitor analysis
   - Key points to cover
   - Internal linking opportunities
5. **Content Creation** — Write the content following:
   - Brand voice positioning (from `brand-voice.md`)
   - Writing style rules (from `voice-dna.md`)
   - SEO best practices (keyword in title, H1, first paragraph, natural usage throughout)
   - Heading hierarchy with keyword-rich subheadings
   - Meta description suggestion
   - Schema markup recommendation
6. **Quality Review** — Dispatch `on-page-optimizer` agent to review the output for SEO completeness.
7. **Output** — The content itself, plus metadata: target keyword, secondary keywords, meta description, suggested schema type, internal linking suggestions.

**Step 3: Commit**

```bash
git add skills/seo-content/
git commit -m "feat: add seo-content skill with brand voice template — content creation with voice integration"
```

---

### Task 12: Slash Commands

**Files:**
- Create: `commands/seo-plan.md`
- Create: `commands/seo-audit.md`
- Create: `commands/seo-content.md`

**Step 1: Create /seo-plan command**

```markdown
---
description: Plan SEO strategy for a new or existing site — keyword research, site architecture, content calendar
argument-hint: <topic, niche, or URL>
allowed-tools: [WebSearch, WebFetch, Read, Glob, Grep, Bash]
---

# SEO Strategy Planning

You are starting an SEO strategy planning session.

## Input

The user wants to plan SEO for: $ARGUMENTS

## Instructions

1. Invoke the `seo-strategy` skill to guide this workflow
2. If the input is a URL, analyze the existing site first before planning
3. If the input is a topic/niche, start from scratch with audience and keyword research
4. Dispatch the `keyword-researcher` agent for keyword data
5. Produce a complete strategy document with keyword map, site architecture, and content calendar
```

**Step 2: Create /seo-audit command**

```markdown
---
description: Run a full SEO audit on a website or local codebase — technical, content, and competitive analysis
argument-hint: <url or local path>
allowed-tools: [WebSearch, WebFetch, Read, Glob, Grep, Bash]
---

# SEO Audit

You are running a full SEO audit.

## Input

Target for audit: $ARGUMENTS

## Instructions

1. Invoke the `seo-audit` skill to guide this workflow
2. Determine if the input is a live URL or a local file path
3. Dispatch `technical-auditor`, `content-analyzer`, and `competitor-scout` agents in parallel
4. Aggregate findings into a prioritized report: quick wins, medium effort, long-term
5. Offer to dispatch `on-page-optimizer` for auto-fixing quick wins on local files
```

**Step 3: Create /seo-content command**

```markdown
---
description: Create SEO-optimized content — blog posts, landing pages, articles with brand voice integration
argument-hint: <topic or keyword>
allowed-tools: [WebSearch, WebFetch, Read, Write, Edit, Glob, Grep, Bash]
---

# SEO Content Creation

You are creating SEO-optimized content.

## Input

Content topic: $ARGUMENTS

## Instructions

1. Invoke the `seo-content` skill to guide this workflow
2. Check for `brand-voice.md` — walk user through creation if missing
3. Check for `voice-dna.md` — apply writing style if present
4. Dispatch `keyword-researcher` agent to validate the target keyword
5. Generate a content brief, then write the content
6. Dispatch `on-page-optimizer` agent for quality review
```

**Step 4: Commit**

```bash
git add commands/
git commit -m "feat: add slash commands — /seo-plan, /seo-audit, /seo-content"
```

---

### Task 13: Python Scripts — gap_finder.py

**Files:**
- Create: `scripts/requirements.txt`
- Create: `scripts/gap_finder.py`

**Step 1: Create requirements.txt**

```
google-api-python-client>=2.0.0
google-auth-httplib2>=0.2.0
google-auth-oauthlib>=1.2.0
```

**Step 2: Create gap_finder.py**

The script should:
1. Authenticate with GSC using OAuth 2.0 (look for `credentials.json` in project root, store `token.pickle`)
2. Accept command-line args: `--site-url` (required), `--days` (default 90), `--min-position` (default 5), `--max-position` (default 20), `--output-dir` (default `reports/`)
3. Query GSC API for search analytics data over the specified period
4. Filter to gap zone (positions 5-20), sort by impressions descending
5. For each keyword, apply gap diagnosis heuristics:
   - NO_PAGE: Very low CTR relative to position (no strong page ranking)
   - WEAK_TITLE: Decent impressions but CTR below average for position
   - NEEDS_HUB: Multiple related keywords in gap zone without a clear authority page
   - NO_INTERNAL_LINKS and STRUCTURAL_ISSUE: Flag for manual review (these require page analysis)
6. Output to `reports/gap-analysis-YYYY-MM-DD.json` and `reports/gap-analysis-YYYY-MM-DD.md`
7. JSON format: array of objects with `keyword`, `position`, `impressions`, `clicks`, `ctr`, `diagnosis`, `priority_score`
8. Markdown format: top 10 opportunities with diagnosis cards

Use Python's full path: `C:\Users\tim\AppData\Local\Programs\Python\Python312\python.exe`

**Step 3: Commit**

```bash
git add scripts/requirements.txt scripts/gap_finder.py
git commit -m "feat: add gap_finder.py — GSC data fetch, gap zone filtering, and diagnosis"
```

---

### Task 14: Python Scripts — competitor_intel.py

**Files:**
- Create: `scripts/competitor_intel.py`

**Step 1: Create the script**

The script should:
1. Accept command-line args: `--input` (path to gap analysis JSON, required), `--output-dir` (default `reports/`)
2. Load the gap analysis JSON
3. For each top keyword (limit to top 10 by priority score):
   - Use Python `subprocess` to call a web search (or accept pre-fetched SERP data)
   - Alternatively, output a template that Claude's `competitor-scout` agent fills in
4. For each competitor found, evaluate:
   - Content depth (estimated word count from page content)
   - Title optimization
   - Recency signals
   - Domain authority signals (from a hardcoded list of known high-DR domains)
5. Classify threat level: HIGH, MEDIUM, LOW
6. Identify specific win factors
7. Output to `reports/competitive-YYYY-MM-DD.json` and `reports/competitive-YYYY-MM-DD.md`

Note: Since this script can't easily do web searches from Python alone, design it to either:
- Accept pre-fetched competitor data as a JSON input (gathered by the `competitor-scout` agent)
- Or produce a template that lists what data needs to be gathered, which Claude then fills

**Step 2: Commit**

```bash
git add scripts/competitor_intel.py
git commit -m "feat: add competitor_intel.py — threat classification and win factor analysis"
```

---

### Task 15: Python Scripts — content_planner.py

**Files:**
- Create: `scripts/content_planner.py`

**Step 1: Create the script**

The script should:
1. Accept command-line args: `--gap-report` (path to gap analysis JSON), `--competitive-report` (path to competitive intel JSON), `--brand-voice` (optional path to brand-voice.md), `--output-dir` (default `reports/`)
2. Load both reports
3. For each keyword, compute opportunity score:
   - Base score from impressions and position proximity
   - Boost for LOW/MEDIUM threat levels, penalize HIGH
   - Boost for high-intent keywords (Commercial Investigation, Transactional)
4. Classify intent for each keyword using keyword signal patterns:
   - "how to", "guide", "tutorial" → Informational
   - "best", "vs", "review", "comparison" → Commercial Investigation
   - "buy", "price", "discount" → Transactional
   - Brand names → Navigational
5. Sort by opportunity score, select top 4 for weekly plan
6. For each selected keyword, generate:
   - Suggested article title (SEO-optimized, front-loaded keyword)
   - Content brief (recommended format, target word count, key points)
   - Priority label (P1 or P2)
   - If brand-voice.md provided, filter for alignment with brand topics
7. Output to `reports/content-plan-YYYY-MM-DD.json` and `reports/content-plan-YYYY-MM-DD.md`

**Step 2: Commit**

```bash
git add scripts/content_planner.py
git commit -m "feat: add content_planner.py — opportunity scoring and weekly content plan generation"
```

---

### Task 16: MCP Configuration + Setup Documentation

**Files:**
- Create: `.mcp.json`
- Create: `SETUP.md`

**Step 1: Create .mcp.json**

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["-y", "@anthropic/apify-mcp-server"],
      "env": {
        "APIFY_TOKEN": ""
      },
      "disabled": true
    }
  }
}
```

Note: Apify MCP server is disabled by default. Users enable it by adding their API token and setting `disabled: false`.

**Step 2: Create SETUP.md**

Write setup documentation covering:
1. **Basic usage** — Plugin works with WebSearch/WebFetch out of the box. No setup required for strategy planning, auditing, and content creation.
2. **Google Search Console setup** (for gap analysis):
   - Create Google Cloud project (free)
   - Enable Search Console API
   - Create OAuth Desktop App credentials
   - Download `credentials.json` to project root
   - Install Python dependencies: `pip install -r scripts/requirements.txt`
   - First run triggers browser auth, stores `token.pickle`
3. **Apify setup** (optional, for large-scale crawling):
   - Create free Apify account
   - Get API token
   - Update `.mcp.json` with token and set `disabled: false`

**Step 3: Commit**

```bash
git add .mcp.json SETUP.md
git commit -m "feat: add MCP config and setup documentation"
```

---

### Task 17: Create GitHub Repository

**Step 1: Create the repo on GitHub**

```bash
cd C:/Users/tim/OneDrive/Documents/Projects/seo-toolkit
gh repo create TimSimpsonJr/seo-toolkit --public --source=. --push --description "Full-lifecycle SEO plugin for Claude Code — strategy, auditing, gap analysis, and content creation"
```

**Step 2: Verify the push**

```bash
gh repo view TimSimpsonJr/seo-toolkit --web
```

---

### Task 18: Generate MANIFEST.md

Per the user's global instructions, generate a MANIFEST.md since this is an owned repo.

**Files:**
- Create: `MANIFEST.md`

**Step 1: Generate MANIFEST.md**

Follow the format: Stack, Structure, Key Relationships. 50-80 lines total.

**Step 2: Commit and push**

```bash
git add MANIFEST.md
git commit -m "docs: add MANIFEST.md structural map"
git push
```
