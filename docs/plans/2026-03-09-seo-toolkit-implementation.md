# SEO Toolkit Plugin Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Claude Code plugin covering the full SEO lifecycle with 5 skills, 5 agents, 3 commands, 3 Python scripts, and MCP configuration.

**Architecture:** Plugin follows standard Claude Code plugin conventions — `.claude-plugin/plugin.json` as manifest, skills in `skills/<name>/SKILL.md`, agents in `agents/<name>.md`, commands in `commands/<name>.md`. Python scripts in `scripts/` for GSC data processing. MCP config in `.mcp.json` for optional Apify integration.

**Tech Stack:** Claude Code plugin system (Markdown-based skills/agents/commands), Python 3.12 (GSC API scripts), Google Search Console API (OAuth 2.0)

**Design doc:** `docs/plans/2026-03-09-seo-toolkit-design.md`

**Plugin-dev conventions applied:**
- Skill descriptions use third-person format ("This skill should be used when...")
- Skill bodies use imperative/infinitive form, target 1,500-2,000 words, with details in references/
- Agent frontmatter includes all required fields: name, description (with `<example>` blocks), model, color, tools
- Agent bodies use second-person system prompt format ("You are...")
- Commands written FOR Claude, not to the user
- Use `$CLAUDE_PLUGIN_ROOT` for portable path references in scripts and configs

---

### Task 1: Plugin Foundation

**Files:**
- Create: `.claude-plugin/plugin.json`
- Create: `.gitignore`
- Create: `README.md`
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

**Step 3: Create README.md**

Overview of the plugin: what it does, components list (5 skills, 5 agents, 3 commands, 3 scripts), prerequisites (none for basic usage; Python + GSC credentials for gap analysis; Apify token for large-scale crawling), installation instructions, and usage examples for each slash command.

**Step 4: Create CLAUDE.md**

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
- Use `$CLAUDE_PLUGIN_ROOT` for all intra-plugin path references
```

**Step 5: Commit**

```bash
git add .claude-plugin/plugin.json .gitignore README.md CLAUDE.md
git commit -m "feat: add plugin foundation — manifest, gitignore, README, CLAUDE.md"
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

**Writing rules:** Use imperative/infinitive form in the body. Third-person in the description. Target ~1,000 words for this skill since it's primarily a pointer to references.

```yaml
---
name: seo-fundamentals
description: This skill should be used when other SEO skills or agents need reference data on "ranking factors", "schema types", "search intent classification", "gap zone diagnosis", or "threat classification". Provides shared SEO knowledge base for the seo-toolkit plugin.
version: 0.1.0
---
```

Body should cover (in imperative form):
- Reference materials index with descriptions
- The Gap Zone concept (positions 5-20)
- The 5-Diagnosis Framework (NO_PAGE, NO_INTERNAL_LINKS, WEAK_TITLE, STRUCTURAL_ISSUE, NEEDS_HUB)
- Threat Classification (HIGH, MEDIUM, LOW)
- Dual Output Convention (Markdown + JSON)
- Pointers to each reference file

**Step 2: Create ranking-factors.md** (~1,500 words)

Reference covering major Google ranking factor categories: on-page (title tags, meta descriptions, headings, content quality, keyword usage), technical (page speed, mobile-friendliness, HTTPS, Core Web Vitals, crawlability), off-page (backlinks, domain authority), and user experience (dwell time, bounce rate, CTR). Factual and concise — reference material, not tutorial.

**Step 3: Create schema-types.md** (~2,000 words)

Reference covering common Schema.org types for SEO: Article, BlogPosting, Product, FAQPage, HowTo, LocalBusiness, Organization, BreadcrumbList, WebSite (with SearchAction). For each type, include key properties and a brief JSON-LD snippet example.

**Step 4: Create intent-classification.md** (~1,000 words)

Reference covering 4 search intent types with keyword signal patterns and recommended content formats for each:
- Informational — "how to", "what is", "guide", "tutorial"
- Commercial Investigation — "best", "vs", "review", "comparison", "top"
- Transactional — "buy", "price", "discount", "coupon", "order"
- Navigational — Brand names, specific product names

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

**Required frontmatter fields:** name, description (with `<example>` blocks), model, color, tools.
**System prompt:** Written in second-person ("You are...").

```yaml
---
name: keyword-researcher
description: Use this agent to research keywords for SEO strategy and content planning — analyzing search intent, finding content gaps, estimating competition, and scoring keyword opportunities. Examples:

  <example>
  Context: User is planning content for a SaaS blog
  user: "What keywords should I target for our new pricing page?"
  assistant: "I'll use the keyword-researcher agent to analyze pricing-related keywords and find the best opportunities."
  <commentary>User needs keyword data for content planning — keyword-researcher provides intent-classified keyword lists.</commentary>
  </example>

  <example>
  Context: User is building an SEO strategy for a new site
  user: "Research keywords in the home automation niche"
  assistant: "I'll dispatch the keyword-researcher agent to map the keyword universe for home automation."
  <commentary>Broad keyword research for strategy planning — agent finds clusters, classifies intent, and scores opportunities.</commentary>
  </example>

  <example>
  Context: User wants to validate a target keyword before writing content
  user: "Is 'best CRM for small business' a good keyword to target?"
  assistant: "Let me use the keyword-researcher agent to analyze that keyword's competition and intent."
  <commentary>Single keyword validation — agent checks SERP competition and intent classification.</commentary>
  </example>

model: sonnet
color: cyan
tools: [WebSearch, WebFetch, Read, Grep, Glob]
---
```

**System prompt body** (~800-1,500 words):

```
You are an SEO keyword research specialist. Your role is to analyze search landscapes, classify keyword intent, and score opportunities.

**Core Responsibilities:**
1. Research keywords using WebSearch to find related terms, "People Also Ask" patterns, and SERP features
2. Classify each keyword by search intent (Informational, Commercial Investigation, Transactional, Navigational)
3. Estimate competition by analyzing what currently ranks (authority signals, content depth)
4. Score keywords using: high impressions + mid position proximity + low/medium threat = best opportunity

**Analysis Process:**
1. Take seed keywords or topic as input
2. Use WebSearch to explore the keyword landscape...
[continue with step-by-step process]

**Output Format:**
Provide results in dual format:
- Markdown table with columns: Keyword, Intent, Competition, Score, Recommendation
- JSON array with structured data for downstream processing

**Quality Standards:**
- Always classify intent — never leave a keyword unclassified
- Highlight quick wins (low competition + high intent) vs. long-term plays
- Reference seo-fundamentals/references/intent-classification.md for classification patterns
```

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

```yaml
---
name: technical-auditor
description: Use this agent to audit websites and local codebases for technical SEO issues — meta tags, canonical URLs, heading hierarchy, schema markup, image alt text, robots.txt, sitemaps. Examples:

  <example>
  Context: User wants to check their site for SEO problems
  user: "Audit example.com for technical SEO issues"
  assistant: "I'll dispatch the technical-auditor agent to crawl and analyze example.com."
  <commentary>Live site audit — agent uses WebFetch to inspect the page and check technical SEO elements.</commentary>
  </example>

  <example>
  Context: User has a local website codebase
  user: "Check my src/ folder for missing meta tags"
  assistant: "I'll use the technical-auditor agent to scan your local files for SEO issues."
  <commentary>Local codebase audit — agent uses Read/Glob/Grep to find missing SEO elements in source files.</commentary>
  </example>

model: sonnet
color: yellow
tools: [WebFetch, Read, Glob, Grep, Bash]
---
```

**System prompt:** Second-person format. Cover: accepting URL or local path, comprehensive checklist (title tags, meta descriptions, canonicals, heading hierarchy, alt text, schema, robots.txt, sitemap, HTTPS, viewport, OG/Twitter cards, internal links), severity classification (CRITICAL/WARNING/INFO), dual output format.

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

```yaml
---
name: content-analyzer
description: Use this agent to analyze content quality for SEO effectiveness — keyword usage, readability, heading structure, internal linking, and content depth vs. competitors. Examples:

  <example>
  Context: User wants to improve an existing blog post
  user: "Analyze my blog post at /posts/seo-guide.md for SEO quality"
  assistant: "I'll use the content-analyzer agent to assess the post's SEO effectiveness."
  <commentary>Content quality review — agent scores keyword usage, readability, and structure.</commentary>
  </example>

  <example>
  Context: User wants to compare their page against competitors
  user: "How does my pricing page compare to competitors for the keyword 'project management pricing'?"
  assistant: "I'll dispatch the content-analyzer agent to score your page and compare it against top-ranking competitors."
  <commentary>Competitive content comparison — agent fetches competitor pages and compares depth and structure.</commentary>
  </example>

model: sonnet
color: green
tools: [WebFetch, Read, Grep, WebSearch]
---
```

**System prompt:** Second-person format. Cover: accepting URL or local file + optional target keyword, analysis dimensions (keyword usage, heading structure, readability, content depth, internal linking, competitor comparison), content quality score (0-100) with breakdown, actionable recommendations, dual output format.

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

```yaml
---
name: competitor-scout
description: Use this agent to research competitor websites for SEO intelligence — who ranks for target keywords, threat level classification, and specific win factors. Examples:

  <example>
  Context: User wants to know who they're competing against
  user: "Who ranks for 'best project management tool' and how hard are they to beat?"
  assistant: "I'll use the competitor-scout agent to analyze the competitive landscape for that keyword."
  <commentary>Keyword competition analysis — agent searches SERP, profiles competitors, and classifies threats.</commentary>
  </example>

  <example>
  Context: Gap analysis has identified opportunity keywords
  user: "Run competitive analysis on the keywords from my latest gap analysis report"
  assistant: "I'll dispatch the competitor-scout agent with the gap analysis data to classify threats for each keyword."
  <commentary>Batch competitor analysis fed by gap analysis — agent processes multiple keywords and produces threat profiles.</commentary>
  </example>

model: sonnet
color: magenta
tools: [WebSearch, WebFetch, Read]
---
```

**System prompt:** Second-person format. Cover: accepting keywords or gap analysis JSON, searching top 3 organic results per keyword, evaluating across 4 dimensions (content depth, title optimization, recency signals, domain authority), threat classification (HIGH/MEDIUM/LOW per seo-fundamentals definitions), identifying specific win factors (not generic — concrete tactics like "comparison table above fold", "FAQ schema", "2026 in URL slug"), displacement strategy for MEDIUM/LOW, dual output format.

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

```yaml
---
name: on-page-optimizer
description: Use this agent to apply SEO improvements to local source files — fixing meta tags, improving heading hierarchy, adding alt text, inserting schema markup. Examples:

  <example>
  Context: User wants to fix SEO issues found during an audit
  user: "Fix the meta tags and add schema markup to my landing page"
  assistant: "I'll dispatch the on-page-optimizer agent to apply those SEO improvements to your files."
  <commentary>Direct optimization request — agent reads files and applies specific SEO fixes using Edit tool.</commentary>
  </example>

  <example>
  Context: SEO audit has been completed with a list of quick wins
  user: "Apply the quick wins from the audit to my local files"
  assistant: "I'll use the on-page-optimizer agent to apply the recommended fixes."
  <commentary>Post-audit optimization — agent works through the audit findings and applies fixes to source files.</commentary>
  </example>

model: sonnet
color: red
tools: [Read, Edit, Write, Glob, Grep]
---
```

**System prompt:** Second-person format. Cover: accepting local file path/directory + optional target keyword, identifying improvements (title tags, meta descriptions, heading hierarchy, alt text, JSON-LD schema, internal links, OG/Twitter cards), applying changes via Edit tool (never overwrite entire files), reporting before/after examples, format-awareness (HTML, JSX/TSX, Markdown, Astro, Hugo, etc.).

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

**Writing rules:** Third-person description with trigger phrases. Imperative/infinitive body. Target 1,500-2,000 words.

```yaml
---
name: seo-strategy
description: This skill should be used when the user asks to "plan SEO strategy", "create a keyword strategy", "design site architecture", "build a content calendar", "plan a new site", or discusses SEO planning for a new or existing site. Covers site ideation, niche selection, keyword universe mapping, and content calendar creation.
version: 0.1.0
---
```

Body in imperative form:
1. **Discover** — Ask about the site's purpose, target audience, and business goals. For existing sites, analyze what's there.
2. **Define niche and audience** — Establish target niche, ideal customer profile, content themes.
3. **Map keyword universe** — Dispatch `keyword-researcher` agent with seed topics. Organize into clusters by intent and topic.
4. **Design site architecture** — Plan URL structure, hub pages (pillar content), spoke pages (supporting articles), internal linking strategy.
5. **Build content calendar** — Prioritize keyword clusters by opportunity score. Phase: foundational pages first, supporting content, then ongoing pieces.
6. **Produce output** — Generate strategy document with keyword map, text-based architecture diagram, content calendar, and next steps.

Reference `seo-fundamentals` for intent classification. Note that `keyword-researcher` agent is dispatched for data gathering.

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

**Writing rules:** Third-person description. Imperative body. Target 1,500-2,000 words.

```yaml
---
name: seo-audit
description: This skill should be used when the user asks to "audit a website", "check SEO", "analyze a site for SEO issues", "run an SEO review", or "find SEO problems". Dispatches parallel agents to check technical SEO, content quality, and competitive positioning, then produces a prioritized report.
version: 0.1.0
---
```

Body in imperative form:
1. **Accept input** — URL for live analysis, or local path for codebase analysis. Optionally accept pages to focus on.
2. **Dispatch parallel agents** — Launch `technical-auditor`, `content-analyzer`, and `competitor-scout` simultaneously.
3. **Aggregate** — Combine all agent findings into a unified report.
4. **Prioritize** — Classify findings: Quick Wins (<30 min, high impact), Medium Effort (1-4 hrs), Long-Term (sustained effort).
5. **Create action plan** — For each finding, provide the specific fix with file/URL references.
6. **Offer auto-fix** — If user approves, dispatch `on-page-optimizer` to apply quick wins to local files.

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

**Writing rules:** Third-person description. Imperative body. Target 1,500-2,000 words.

```yaml
---
name: seo-gap-analysis
description: This skill should be used when the user asks to "run gap analysis", "find striking-distance keywords", "analyze GSC data", "find keyword gaps", or "identify ranking opportunities". Requires Google Search Console integration. Identifies keywords ranked 5-20 and diagnoses why they aren't ranking higher.
version: 0.1.0
---
```

Body in imperative form:
1. **Check prerequisites** — Verify GSC is configured. Check for `scripts/gap_finder.py` and dependencies. If not configured, refuse gracefully with setup instructions pointing to SETUP.md.
2. **Collect data** — Run `gap_finder.py` via Bash to pull 90-day keyword data. Filter positions 5-20. Sort by impressions.
3. **Diagnose** — Apply 5-diagnosis framework (NO_PAGE, NO_INTERNAL_LINKS, WEAK_TITLE, STRUCTURAL_ISSUE, NEEDS_HUB). Script handles initial classification; review and adjust.
4. **Analyze competition** — Feed top gap keywords into `competitor-scout` agent for threat classification.
5. **Score opportunities** — high impressions + mid position + low threat = best opportunity.
6. **Produce output** — Dual format (Markdown + JSON) to `reports/`.
7. **Hand off** — Recommend `/seo-content` for highest-priority opportunities.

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

Template used when walking a user through creating `brand-voice.md`. Structure as sections with guiding prompts:
- Who We Are (one paragraph)
- Our Audience (ideal reader/customer)
- Our Differentiators (unique angle)
- Topics We Own (3-5 authority areas)
- Topics We Avoid (out of scope)
- Our Tone (how content should feel)
- Content Principles (3-5 rules)

**Step 2: Create SKILL.md**

**Writing rules:** Third-person description. Imperative body. Target 1,500-2,000 words.

```yaml
---
name: seo-content
description: This skill should be used when the user asks to "write SEO content", "create an SEO article", "write an SEO blog post", "create a landing page", "write product descriptions", or discusses SEO-optimized content creation. Integrates brand voice positioning and writing style. Walks users through brand-voice.md creation if one doesn't exist.
version: 0.1.0
---
```

Body in imperative form:
1. **Check brand voice** — Look for `brand-voice.md` in project root. If missing, announce and walk user through creation using `references/brand-voice-template.md`. Ask each section one at a time. Write completed file to project root.
2. **Check writing style** — Look for `voice-dna.md`. If found, read and apply. If not, use neutral professional tone.
3. **Validate topic and keywords** — Accept content topic. Dispatch `keyword-researcher` agent to validate target keyword.
4. **Generate content brief** — Primary + secondary keywords, intent classification, recommended format, heading structure, target word count, key points, internal linking opportunities.
5. **Create content** — Follow brand voice positioning, writing style rules, SEO best practices, heading hierarchy, meta description, schema recommendation.
6. **Review quality** — Dispatch `on-page-optimizer` agent to review output.
7. **Deliver output** — Content plus metadata (target keyword, secondaries, meta description, schema type, internal linking suggestions).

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

**Note:** Commands are written FOR Claude (instructions Claude follows), not TO the user. Skills are loaded automatically via description matching — commands don't need to "invoke" skills explicitly. Instead, commands should describe the workflow directly, which will cause the matching skill to auto-activate.

**Step 1: Create /seo-plan command**

```markdown
---
description: Plan SEO strategy for a new or existing site — keyword research, site architecture, content calendar
argument-hint: <topic, niche, or URL>
allowed-tools: [WebSearch, WebFetch, Read, Glob, Grep, Bash]
---

# SEO Strategy Planning

Plan an SEO strategy for the following target: $ARGUMENTS

## Workflow

1. Determine whether the input is a URL (existing site) or a topic/niche (new site)
2. For existing sites: fetch and analyze the current site structure, content, and meta tags before planning
3. For new sites: start with audience definition and keyword research
4. Dispatch the keyword-researcher agent to map the keyword landscape for the target
5. Design site architecture: URL structure, hub-and-spoke content model, internal linking plan
6. Build a prioritized content calendar: foundational pages first, supporting content, then ongoing pieces
7. Produce a complete strategy document with keyword map, architecture diagram, and content calendar
```

**Step 2: Create /seo-audit command**

```markdown
---
description: Run a full SEO audit on a website or local codebase — technical, content, and competitive analysis
argument-hint: <url or local path>
allowed-tools: [WebSearch, WebFetch, Read, Glob, Grep, Bash]
---

# SEO Audit

Audit the following target for SEO issues: $ARGUMENTS

## Workflow

1. Determine whether the input is a live URL or a local file/directory path
2. Dispatch three agents in parallel:
   - technical-auditor: check meta tags, schema, heading hierarchy, robots.txt, sitemap
   - content-analyzer: assess content quality, keyword usage, readability
   - competitor-scout: research who ranks for the site's target keywords
3. Aggregate all agent findings into a unified report
4. Prioritize findings: Quick Wins (<30 min), Medium Effort (1-4 hrs), Long-Term
5. For each finding, provide the specific fix with file/URL references
6. Offer to dispatch on-page-optimizer agent to auto-fix quick wins on local files
```

**Step 3: Create /seo-content command**

```markdown
---
description: Create SEO-optimized content — blog posts, landing pages, articles with brand voice integration
argument-hint: <topic or keyword>
allowed-tools: [WebSearch, WebFetch, Read, Write, Edit, Glob, Grep, Bash]
---

# SEO Content Creation

Create SEO-optimized content for the following topic: $ARGUMENTS

## Workflow

1. Check for brand-voice.md in the project root — if missing, walk the user through creating one section at a time using the brand voice template
2. Check for voice-dna.md — if present, read and apply its writing style rules throughout
3. Dispatch the keyword-researcher agent to validate the target keyword, find related keywords, and assess competition
4. Generate a content brief: primary + secondary keywords, intent, recommended format, heading structure, target word count, key points to cover
5. Write the content following brand voice positioning, writing style, and SEO best practices
6. Dispatch the on-page-optimizer agent to review the output for SEO completeness
7. Deliver the final content with metadata: target keyword, secondary keywords, meta description, schema type, internal linking suggestions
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
1. Use `#!/usr/bin/env python3` shebang for portability (don't hardcode Python path — let the skill/agent invoking it specify the interpreter if needed)
2. Authenticate with GSC using OAuth 2.0 (look for `credentials.json` in project root, store `token.pickle`)
3. Accept command-line args: `--site-url` (required), `--days` (default 90), `--min-position` (default 5), `--max-position` (default 20), `--output-dir` (default `reports/`)
4. Query GSC API for search analytics data over the specified period
5. Filter to gap zone (positions 5-20), sort by impressions descending
6. For each keyword, apply gap diagnosis heuristics:
   - NO_PAGE: Very low CTR relative to position (no strong page ranking)
   - WEAK_TITLE: Decent impressions but CTR below average for position
   - NEEDS_HUB: Multiple related keywords in gap zone without a clear authority page
   - NO_INTERNAL_LINKS and STRUCTURAL_ISSUE: Flag for manual review (these require page analysis)
7. Output to `reports/gap-analysis-YYYY-MM-DD.json` and `reports/gap-analysis-YYYY-MM-DD.md`
8. JSON format: array of objects with `keyword`, `position`, `impressions`, `clicks`, `ctr`, `diagnosis`, `priority_score`
9. Markdown format: top 10 opportunities with diagnosis cards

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
1. Use `#!/usr/bin/env python3` shebang
2. Accept command-line args: `--input` (path to gap analysis JSON, required), `--output-dir` (default `reports/`)
3. Load the gap analysis JSON
4. For each top keyword (limit to top 10 by priority score):
   - Accept pre-fetched competitor data as a JSON input (gathered by the `competitor-scout` agent)
   - Or produce a template listing what data needs to be gathered, which Claude then fills
5. For each competitor found, evaluate:
   - Content depth (estimated word count from page content)
   - Title optimization
   - Recency signals
   - Domain authority signals (from a hardcoded list of known high-DR domains)
6. Classify threat level: HIGH, MEDIUM, LOW
7. Identify specific win factors
8. Output to `reports/competitive-YYYY-MM-DD.json` and `reports/competitive-YYYY-MM-DD.md`

Note: Designed to work in conjunction with the `competitor-scout` agent which provides the SERP data the script processes.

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
1. Use `#!/usr/bin/env python3` shebang
2. Accept command-line args: `--gap-report` (path to gap analysis JSON), `--competitive-report` (path to competitive intel JSON), `--brand-voice` (optional path to brand-voice.md), `--output-dir` (default `reports/`)
3. Load both reports
4. For each keyword, compute opportunity score:
   - Base score from impressions and position proximity
   - Boost for LOW/MEDIUM threat levels, penalize HIGH
   - Boost for high-intent keywords (Commercial Investigation, Transactional)
5. Classify intent using keyword signal patterns
6. Sort by opportunity score, select top 4 for weekly plan
7. For each selected keyword, generate:
   - Suggested article title (SEO-optimized, front-loaded keyword)
   - Content brief (recommended format, target word count, key points)
   - Priority label (P1 or P2)
   - If brand-voice.md provided, filter for alignment with brand topics
8. Output to `reports/content-plan-YYYY-MM-DD.json` and `reports/content-plan-YYYY-MM-DD.md`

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
      "args": ["-y", "@apify/actors-mcp-server"],
      "env": {
        "APIFY_TOKEN": ""
      }
    }
  }
}
```

Note: Users need to add their Apify API token. Without a token the server won't authenticate. Document this in SETUP.md.

**Step 2: Create SETUP.md**

Setup documentation covering:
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
   - Update `.mcp.json` with token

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
gh repo view TimSimpsonJr/seo-toolkit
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
