---
name: seo-fundamentals
description: This skill should be used when other SEO skills or agents need reference data on "ranking factors", "schema types", "search intent classification", "gap zone diagnosis", or "threat classification". Provides shared SEO knowledge base for the seo-toolkit plugin.
version: 0.1.0
---

# SEO Fundamentals

Serve as the shared knowledge base for all SEO skills and agents in the seo-toolkit plugin. Provide canonical definitions, classification frameworks, and reference data that other components depend on for consistent analysis and reporting.

## Reference Materials Index

Consult the following reference files for detailed data on specific SEO topics:

| Reference File | Purpose |
|---|---|
| `references/ranking-factors.md` | Major Google ranking factor categories: on-page, technical, off-page, and user experience signals. Use when evaluating page quality, diagnosing ranking issues, or prioritizing optimization efforts. |
| `references/schema-types.md` | Common Schema.org types for SEO with key properties and JSON-LD snippet examples. Use when recommending or implementing structured data markup. |
| `references/intent-classification.md` | Four search intent types (Informational, Commercial Investigation, Transactional, Navigational) with keyword signal patterns and recommended content formats. Use when classifying keywords or planning content. |

## The Gap Zone (Positions 5-20)

Define the "Gap Zone" as organic search positions 5 through 20. Keywords ranking in this zone represent the highest-value optimization opportunities because:

- **Already indexed and partially ranking.** Google considers the page relevant enough to rank on page 1-2, meaning the domain has baseline authority for the topic.
- **Not yet capturing meaningful traffic.** Click-through rates drop steeply after position 4. A position 8 result typically captures under 4% of clicks; position 15 captures under 1%.
- **Smallest effort-to-impact ratio.** Moving from position 12 to position 4 often requires targeted on-page improvements rather than fundamental domain authority gains. Compare this to moving an unranked keyword onto page 1, which demands content creation, link building, and time.

Use gap zone filtering as the primary lens when analyzing Google Search Console data. Sort gap zone keywords by impressions descending to surface keywords where ranking improvements yield the largest traffic gains.

### Gap Zone Priority Scoring

Calculate a priority score for each gap zone keyword using three factors:

1. **Impressions** (weight: high) -- Higher impressions indicate larger search demand and greater traffic potential from a ranking improvement.
2. **Position proximity** (weight: medium) -- Keywords closer to position 5 need less improvement to reach high-CTR positions. Prefer positions 5-10 over 15-20 when impressions are comparable.
3. **Threat level** (weight: medium, inverse) -- Lower competitive threat means easier displacement. A LOW-threat keyword at position 10 outscores a HIGH-threat keyword at position 8 if impressions are similar.

Formula (conceptual): `priority = impressions * position_proximity_factor * threat_discount`

## The 5-Diagnosis Framework

Apply the following five diagnoses to every gap zone keyword to identify the root cause of underperformance. Each diagnosis implies a specific remediation action.

### NO_PAGE

No dedicated page exists targeting this keyword. The keyword ranks because a tangentially related page captures some relevance, but no page treats it as its primary topic.

**Signals:** Very low CTR relative to position. No URL in the site maps to the keyword topic. The ranking URL targets a different primary keyword.

**Remediation:** Create a new, focused page targeting this keyword as its primary topic. Link to it from existing related content.

### NO_INTERNAL_LINKS

A page targeting the keyword exists but receives zero or very few internal links. Search engines cannot discover its importance within the site hierarchy.

**Signals:** The page exists but is orphaned or nearly orphaned in the site structure. Crawl analysis shows fewer than 2-3 internal links pointing to the page.

**Remediation:** Add internal links from topically related pages and from hub/pillar pages. Include the keyword or close variants in anchor text.

### WEAK_TITLE

The page exists and has internal links but the title tag does not contain the target keyword or places it too late in the string. The meta description may also be missing or generic.

**Signals:** Decent impressions but CTR is below the expected average for the page's position. Title tag analysis shows the keyword is absent, truncated, or buried after 60 characters.

**Remediation:** Rewrite the title tag to front-load the target keyword. Write a compelling meta description that includes the keyword and a clear value proposition. Keep the title under 60 characters.

### STRUCTURAL_ISSUE

The page has technical SEO problems preventing it from ranking higher: slow load times, mobile rendering issues, missing schema markup, canonicalization errors, or crawlability blocks.

**Signals:** Core Web Vitals failures. Robots.txt or noindex directives partially blocking the page. Canonical tag pointing elsewhere. Missing or invalid structured data.

**Remediation:** Run a technical audit on the specific URL. Fix the identified technical issues in priority order: crawlability > indexability > performance > structured data.

### NEEDS_HUB

Multiple related keywords appear in the gap zone without a clear authority page tying them together. The site lacks a pillar/hub page for this topic cluster.

**Signals:** Three or more semantically related keywords all rank in the gap zone. No single page acts as a comprehensive resource for the parent topic. Internal linking between related pages is sparse or absent.

**Remediation:** Create a hub page covering the parent topic comprehensively. Link all related spoke pages to the hub and from the hub back to each spoke. Structure the hub as a definitive guide or resource page.

## Threat Classification

Classify competitor threat level for each gap zone keyword to determine displacement difficulty. Apply threat levels based on competitor evaluation across four dimensions: content depth, title optimization, recency signals, and domain authority.

### HIGH Threat

Competitors ranking for this keyword include established, high-authority domains with deeply optimized, comprehensive, and recently updated content. Displacement requires significant effort: competing content must be substantially better, the site needs strong domain authority, and the process takes months.

**Characteristics:** Top 3 results are from domains with DR 70+, content exceeds 2,000 words with rich media, titles are keyword-optimized, content was updated within the last 6 months.

**Strategy:** Deprioritize for quick wins. Plan as a long-term play with a differentiation angle (unique data, better UX, different format).

### MEDIUM Threat

Competitors have reasonable content but show exploitable weaknesses: thin content, outdated information, poor title optimization, or moderate domain authority. Displacement is achievable with focused effort.

**Characteristics:** Top results have mixed quality. Some pages are thin (under 1,000 words) or outdated (12+ months). Titles may not contain the exact keyword. Domain authority is moderate (DR 30-70).

**Strategy:** Create content that is demonstrably better in depth, recency, and structure. Target specific weaknesses identified by the competitor-scout agent.

### LOW Threat

Competitors are weak: thin or irrelevant content, forums or user-generated content ranking by default, outdated pages, or low-authority domains. Displacement is achievable quickly with well-optimized content.

**Characteristics:** Top results include forums, Q&A sites, or thin pages under 500 words. Content is outdated (2+ years). Titles are generic or off-topic. Domain authority is low (DR under 30).

**Strategy:** Prioritize as quick wins. Even a well-structured, keyword-optimized page of moderate length can rank within weeks.

## Dual Output Convention

Produce all reports and analysis results in two formats simultaneously:

### Markdown Output

Generate a human-readable Markdown file suitable for review, discussion, and sharing. Structure with clear headings, tables, and bullet points. Save to `reports/` with a descriptive filename and date stamp (e.g., `reports/gap-analysis-2026-03-09.md`).

### JSON Output

Generate a machine-readable JSON file containing the same data in a structured format. Use consistent field names and types across all reports. Save alongside the Markdown file with the same base name (e.g., `reports/gap-analysis-2026-03-09.json`).

The JSON output enables downstream processing: feeding gap analysis results into competitor analysis, piping keyword data into content planning, or aggregating reports over time. The Markdown output ensures every analysis is immediately readable without tooling.

### Standard JSON Fields

Maintain consistent field naming across all JSON outputs:

- `keyword` (string) -- The search query
- `position` (float) -- Average ranking position
- `impressions` (integer) -- Total impressions in the period
- `clicks` (integer) -- Total clicks in the period
- `ctr` (float) -- Click-through rate as a decimal (0.0-1.0)
- `intent` (string) -- One of: `informational`, `commercial_investigation`, `transactional`, `navigational`
- `diagnosis` (string) -- One of: `NO_PAGE`, `NO_INTERNAL_LINKS`, `WEAK_TITLE`, `STRUCTURAL_ISSUE`, `NEEDS_HUB`
- `threat_level` (string) -- One of: `HIGH`, `MEDIUM`, `LOW`
- `priority_score` (float) -- Computed priority score for ranking opportunities
