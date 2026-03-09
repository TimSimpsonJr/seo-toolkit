---
name: seo-strategy
description: This skill should be used when the user asks to "plan SEO strategy", "create a keyword strategy", "design site architecture", "build a content calendar", "plan a new site", or discusses SEO planning for a new or existing site. Covers site ideation, niche selection, keyword universe mapping, and content calendar creation.
version: 0.1.0
---

# SEO Strategy

Plan a complete SEO strategy covering niche definition, keyword research, site architecture, and content calendaring. Adapt the workflow based on whether the target is a new site (starting from scratch) or an existing site (building on what already ranks). The end product is a strategy document the user can execute against over weeks or months.

This skill orchestrates the `keyword-researcher` agent for data gathering and references `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md` for intent classification, threat assessment, and dual output conventions.

---

## Phase 1: Discover

Understand what the site is, who it serves, and what success looks like before touching keyword data.

### For a New Site

Ask the user about each of the following, one topic at a time. If the user provides a topic or niche upfront, skip to clarifying questions about audience and goals.

- **Purpose and value proposition.** What does the site do? What problem does it solve? What differentiates it?
- **Target audience.** Who is the ideal visitor -- role, experience level, search goals?
- **Business model.** How does the site generate value -- ad revenue, product sales, SaaS subscriptions, lead generation, affiliate commissions? This determines which intent types matter most.
- **Competitive landscape.** Name 2-3 competitor or aspirational peer sites to seed later analysis.
- **Constraints.** Content production capacity, technical skills, timeline expectations.

### For an Existing Site

Analyze what exists before proposing changes:

- Fetch the homepage and 3-5 key pages using WebFetch. Catalog URL structure, navigation hierarchy, and content topics.
- Identify existing content themes and strongest pages based on internal linking and prominence.
- Check `robots.txt` and `sitemap.xml` to understand crawl scope.
- Note obvious technical issues as context for architecture planning. Do not conduct a full audit -- that is the `seo-audit` skill's responsibility.
- Ask the user what is working, what is not, and what their growth goals are.

Record all discovery findings in a structured brief before proceeding.

---

## Phase 2: Define Niche and Audience

Translate discovery findings into a positioning statement and audience profile. These definitions filter every keyword and content decision downstream.

### Establish the Target Niche

Narrow focus to a defensible niche -- the intersection of a topic area and an audience segment where the site can build authority. Broad niches ("digital marketing") are nearly impossible to dominate; narrow niches ("email marketing automation for solo founders") are winnable.

- State the niche in one sentence: "[Site] helps [audience] with [topic] by [unique angle]."
- Identify 3-5 **content pillars** -- major topic areas the site will cover. Each pillar becomes a hub page in the architecture phase.
- Define what the site will NOT cover. Exclusions are as important as inclusions for topical authority.

### Build the Ideal Customer Profile

Create a one-paragraph profile of the target reader covering:

- **Role or identity** -- job title, business type, or life stage.
- **Experience level** -- beginner, intermediate, expert. Sets content depth and vocabulary.
- **Primary pain points** -- the 2-3 problems driving them to search.
- **Decision stage** -- learning, evaluating, or ready to buy? Maps to intent types in `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/references/intent-classification.md`.
- **Preferred content formats** -- long guides, quick answers, comparison tables, video tutorials, templates.

### Validate with the User

Present the niche statement, content pillars, and customer profile for confirmation before proceeding. Adjusting these after keyword research is far more costly than getting them right now.

---

## Phase 3: Map Keyword Universe

Dispatch the `keyword-researcher` agent to build a comprehensive keyword map. The agent does the heavy lifting; this skill orchestrates what to do with the results.

### Prepare Seed Topics

Convert content pillars from Phase 2 into seed topics. For each pillar, generate 2-3 seed keywords representing the core of that topic area. Example:

- Pillar: "CRM Selection" --> Seeds: "best CRM software," "how to choose a CRM," "CRM comparison"
- Pillar: "Sales Pipeline" --> Seeds: "sales pipeline management," "sales funnel stages," "pipeline tracking tools"

### Dispatch the Keyword Researcher

Send each set of seed topics to the `keyword-researcher` agent (`$CLAUDE_PLUGIN_ROOT/agents/keyword-researcher.md`). For each batch, the agent produces:

- Keywords classified by intent (Informational, Commercial Investigation, Transactional, Navigational) per `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/references/intent-classification.md`.
- Competition estimates (HIGH, MEDIUM, LOW) based on SERP analysis.
- Opportunity scores on a 1-10 scale combining demand, competition, and intent value.
- Clusters grouping related keywords targetable by a single page.

### Organize the Keyword Universe

Consolidate all outputs into a unified keyword map organized by pillar, then cluster. For each cluster, record:

- **Primary keyword** -- highest-opportunity keyword, becomes the page's target.
- **Secondary keywords** -- supporting keywords the same page can capture.
- **Intent type** -- dominant intent for the cluster.
- **Competition level** -- aggregate competition.
- **Opportunity score** -- weighted average score.

Flag clusters spanning multiple pillars as cross-hub linking opportunities.

### Identify Gaps in the Map

Review for missing coverage:

- Intent types underrepresented? All Informational with no Transactional pages means no conversion path.
- Pillars with significantly fewer clusters? May indicate a weak pillar or a research gap needing additional seeds.
- High-opportunity clusters outside any pillar? May suggest a new pillar worth adding.

Run additional keyword researcher dispatches for any gaps discovered.

---

## Phase 4: Design Site Architecture

Translate the keyword map into a URL structure and internal linking plan. Architecture determines how search engines understand topical hierarchy and how link equity flows between pages.

### Plan the Hub-and-Spoke Model

Each content pillar maps to a **hub page** (pillar page). Each keyword cluster maps to a **spoke page** (supporting article). Structure:

```
/pillar-topic/                  (Hub page — comprehensive overview)
/pillar-topic/cluster-keyword/  (Spoke page — focused article)
/pillar-topic/cluster-keyword/  (Spoke page — focused article)
```

For each hub page, define:

- **URL slug** -- short, keyword-rich, no dates or IDs.
- **Target keyword** -- the broadest, highest-volume keyword for the pillar.
- **Content format** -- comprehensive guide or resource page (2,500-4,000 words) linking to every spoke.
- **Internal linking role** -- links to all spokes; spokes link back. Also links to other hubs where topics overlap.

For each spoke page, define:

- **URL slug** -- descriptive, containing the cluster's primary keyword.
- **Target keyword** -- the cluster's primary keyword.
- **Content format** -- determined by intent per `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/references/intent-classification.md` (blog post for Informational, comparison for Commercial Investigation, landing page for Transactional).
- **Parent hub** -- which hub page this spoke belongs to.

### Define Internal Linking Strategy

Define these linking rules for distributing authority and signaling topical relationships:

1. **Hub-to-spoke.** Every hub links to all its spokes using descriptive anchor text containing the spoke's target keyword.
2. **Spoke-to-hub.** Every spoke links back to its parent hub in the introduction and conclusion.
3. **Cross-spoke.** Spokes within the same hub link to each other when topically relevant. Limit to 2-3 cross-links per spoke.
4. **Cross-hub.** Hubs link to other hubs where topics overlap.
5. **Anchor text.** Use descriptive anchor text including the destination's target keyword. Avoid generic anchors ("click here"). Vary text across linking pages.

### Produce the Architecture Diagram

Generate a text-based architecture diagram showing the hierarchy:

```
Homepage
|
+-- /crm-selection/ [Hub: "Best CRM Software"]
|   +-- /crm-selection/small-business/ [Spoke: "Best CRM for Small Business"]
|   +-- /crm-selection/enterprise/ [Spoke: "Enterprise CRM Comparison"]
|   +-- /crm-selection/free-crm/ [Spoke: "Free CRM Tools"]
|
+-- /sales-pipeline/ [Hub: "Sales Pipeline Management"]
|   +-- /sales-pipeline/stages/ [Spoke: "Sales Funnel Stages Explained"]
|   +-- /sales-pipeline/tracking/ [Spoke: "Pipeline Tracking Tools"]
```

Include cross-hub link annotations where applicable.

---

## Phase 5: Build Content Calendar

Prioritize keyword clusters into a phased content calendar that balances quick wins against long-term authority building within the user's content production capacity.

### Prioritize Clusters

Sort all clusters using a composite priority weighing three factors:

1. **Opportunity score** (from keyword researcher) -- higher scores mean better demand-to-competition ratio. Weight highest.
2. **Strategic importance** -- hub pages take priority over spokes regardless of keyword scores, because hubs establish the topical framework spokes depend on.
3. **Intent value** -- Commercial Investigation and Transactional clusters generate more direct business value. Weight based on the business model from Phase 1.

### Phase the Calendar

Divide the content calendar into three phases:

**Phase A: Foundation (Weeks 1-4).** Publish hub pages and the highest-priority spoke for each hub. Hubs can launch as substantial but not exhaustive -- they grow as spokes are added. Prioritize:

- All hub pages (one per content pillar).
- 1-2 spoke pages per hub, chosen from the highest-opportunity clusters.
- Homepage optimization (if applicable).
- Essential transactional pages (pricing, sign-up, contact) if the business model requires them.

**Phase B: Expansion (Weeks 5-12).** Fill in spoke pages across all hubs, alternating between hubs to build pillars evenly. Target:

- 2-4 spoke pages per week (adjust to user's capacity).
- Update hub pages to link to new spokes as they publish.
- Begin cross-hub linking as overlap topics are covered.

**Phase C: Ongoing (Week 13+).** Shift to a sustained content cadence. Focus on:

- Remaining keyword clusters not yet covered.
- Content refresh and updates for published pages (especially hub pages).
- New clusters discovered through ongoing keyword research or search performance data.
- Seasonal or trending content when relevant to the niche.
- Gap analysis keywords once enough content exists to generate GSC data (recommend the `seo-gap-analysis` skill at this stage).

### Build the Calendar Table

Produce a week-by-week calendar table:

| Week | Page | Type | Target Keyword | Intent | Priority | Status |
|------|------|------|----------------|--------|----------|--------|
| 1 | /crm-selection/ | Hub | best CRM software | Commercial Investigation | P1 | Planned |
| 1 | /crm-selection/small-business/ | Spoke | best CRM for small business | Commercial Investigation | P1 | Planned |
| 2 | /sales-pipeline/ | Hub | sales pipeline management | Informational | P1 | Planned |

Assign each entry a priority level: P1 (highest opportunity, publish first), P2 (strong opportunity, publish in expansion), P3 (lower opportunity or long-term play, publish when capacity allows).

---

## Phase 6: Produce Output

Compile all phases into a single strategy document following the dual output convention from `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md`.

### Markdown Strategy Document

Save to `reports/seo-strategy-YYYY-MM-DD.md` with these sections:

1. **Executive Summary** -- one paragraph stating niche, target audience, and strategic approach.
2. **Niche and Audience Profile** -- niche statement, content pillars, and customer profile from Phase 2.
3. **Keyword Universe Map** -- keyword data by pillar and cluster with intent, competition, and opportunity scores.
4. **Site Architecture** -- hierarchy diagram from Phase 4 with URL slugs, target keywords, content formats, and linking rules.
5. **Content Calendar** -- phased week-by-week table from Phase 5.
6. **Next Steps** -- immediate actions:
   - Start Phase A content using `/seo-content` for keyword targeting and brand voice integration.
   - Set up Google Search Console (reference `SETUP.md` for gap analysis later).
   - Revisit the strategy after Phase B to run `seo-gap-analysis`.

### JSON Strategy Document

Save to `reports/seo-strategy-YYYY-MM-DD.json` with this structure:

```json
{
  "niche": "One-sentence niche statement",
  "audience_profile": {
    "role": "...",
    "experience_level": "...",
    "pain_points": ["..."],
    "preferred_formats": ["..."]
  },
  "content_pillars": [
    {
      "name": "Pillar Name",
      "hub_url": "/pillar-slug/",
      "hub_keyword": "primary keyword",
      "clusters": [
        {
          "primary_keyword": "...",
          "secondary_keywords": ["..."],
          "intent": "informational",
          "competition": "MEDIUM",
          "score": 7.5,
          "spoke_url": "/pillar-slug/spoke-slug/",
          "content_format": "blog_post",
          "calendar_phase": "A",
          "calendar_week": 1,
          "priority": "P1"
        }
      ]
    }
  ],
  "internal_linking_rules": [
    "Hub pages link to all child spokes",
    "Spokes link back to parent hub",
    "Cross-spoke links within same hub (2-3 per page)",
    "Cross-hub links where topics overlap"
  ],
  "calendar_summary": {
    "phase_a_weeks": "1-4",
    "phase_b_weeks": "5-12",
    "phase_c_weeks": "13+",
    "total_planned_pages": 0,
    "pages_per_week": 0
  }
}
```

Use lowercase with underscores for intent values (`informational`, `commercial_investigation`, `transactional`, `navigational`) and uppercase for competition levels (`HIGH`, `MEDIUM`, `LOW`), consistent with the standard JSON fields in `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md`.

### Present and Iterate

Present the executive summary and content calendar to the user. Offer to adjust any phase: refine the niche, add or remove pillars, reprioritize clusters, or change the cadence. Encourage revisiting the strategy as the site grows and search performance data becomes available.
