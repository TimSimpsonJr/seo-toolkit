---
name: seo-content
description: This skill should be used when the user asks to "write SEO content", "create an SEO article", "write an SEO blog post", "create a landing page", "write product descriptions", or discusses SEO-optimized content creation. Integrates brand voice positioning and writing style. Walks users through brand-voice.md creation if one doesn't exist.
version: 0.1.0
---

# SEO Content

Create SEO-optimized content integrating brand voice positioning, writing style rules, and keyword targeting. Produce publication-ready articles, landing pages, and product descriptions that rank for target keywords while sounding on-brand. Dispatch the `keyword-researcher` agent for keyword validation and the `on-page-optimizer` agent for quality review.

Two voice files control output:

- **`brand-voice.md`** (brand positioning) -- what to write about, who the audience is, what angle to take. Created interactively if missing.
- **`voice-dna.md`** (writing style) -- how the writing sounds: sentence structure, vocabulary, pacing, formatting. Optional.

---

## Phase 1: Check Brand Voice

Locate and load brand positioning data before generating content.

### Search for brand-voice.md

Look for `brand-voice.md` in the project root (also check `brand_voice.md`, `brandvoice.md`). If found, read and extract: Who We Are, Our Audience, Our Differentiators, Topics We Own, Topics We Avoid, Our Tone, and Content Principles.

### Handle Missing brand-voice.md

If absent, announce:

> No `brand-voice.md` found in your project. This file defines your brand positioning -- who you are, who you write for, and what makes your content distinct. I'll walk you through creating one now.

Load `$CLAUDE_PLUGIN_ROOT/skills/seo-content/references/brand-voice-template.md`. Walk the user through each section one at a time:

1. **Who We Are** -- describe the brand in one paragraph.
2. **Our Audience** -- ideal reader or customer.
3. **Our Differentiators** -- unique perspective or methodology.
4. **Topics We Own** -- 3-5 authority areas.
5. **Topics We Avoid** -- out-of-scope subjects.
6. **Our Tone** -- 3-5 adjectives for how content should feel.
7. **Content Principles** -- 3-5 non-negotiable content rules.

Share guiding questions from the template for each section. One section per exchange. After all seven, compile into `brand-voice.md` and write to the project root.

If the file exists but has empty sections, note gaps and ask whether to fill them now or proceed.

---

## Phase 2: Check Writing Style

Look for `voice-dna.md` in the project root. If found, read and apply all style rules: sentence length patterns, paragraph structure, heading conventions, formatting, vocabulary preferences, banned words, and punctuation habits. These rules override defaults and are non-negotiable -- content should be indistinguishable from user-written prose.

If absent, apply neutral professional defaults: clear sentences averaging 15-20 words, 2-4 sentence paragraphs, active voice, concrete language, Oxford comma, sentence-case headers. State that default style is in effect.

Do not walk the user through creating `voice-dna.md` -- that requires a separate writing analysis process.

---

## Phase 3: Validate Topic and Keywords

Accept the content topic and validate the target keyword before committing to a plan.

### Accept Input

Gather required inputs:

- **Topic or title** -- what the content covers.
- **Target keyword** -- primary keyword to rank for. If only a topic is provided, infer 2-3 candidates and ask which to target.
- **Content type** -- blog post, landing page, product description, guide, comparison, how-to, or FAQ. Recommend based on intent if unspecified.

Optional: secondary keywords, word count target, internal linking targets, call to action.

### Dispatch Keyword Researcher

Send the target keyword to `$CLAUDE_PLUGIN_ROOT/agents/keyword-researcher.md`. Request intent classification, competition level, related keywords and long-tail variations, SERP feature opportunities, and content format recommendations.

### Evaluate Viability

Review the keyword researcher's assessment before proceeding. If the keyword is HIGH competition with opportunity score under 4, warn the user and suggest alternatives from the researcher's output:

> Target keyword "[keyword]" faces HIGH competition (score: [X]/10). Top results are from high-authority domains with comprehensive, recent content. Consider these alternatives:
> - "[alternative 1]" -- MEDIUM competition, score: [Y]/10
> - "[alternative 2]" -- LOW competition, score: [Z]/10

Accept the user's final keyword decision regardless. Provide data and let the user choose -- do not refuse to write for any viable keyword.

---

## Phase 4: Generate Content Brief

Compile inputs into a structured brief before writing. Present to the user for approval.

The brief covers:

- **Keywords** -- primary keyword with intent, 5-10 secondaries, LSI terms, question-based variations.
- **Format** -- intent classification per `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/references/intent-classification.md`, recommended format, content angle from brand differentiators.
- **Structure** -- heading hierarchy (H1-H3) with keywords distributed, section outline, word count target: Informational 1,500-3,000, Commercial Investigation 2,000-3,500, Transactional 500-1,500, How-to 1,200-2,500, FAQ 800-1,500.
- **Engagement** -- key takeaways, data/frameworks to include, visual content suggestions, FAQ candidates from People Also Ask.
- **Internal linking** -- pages to link to/from, anchor text recommendations, hub connections.
- **Meta** -- draft meta description (120-160 chars), schema type per `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/references/schema-types.md`, OG/Twitter recommendations.

Ask the user to confirm heading structure, emphasis, and linking before proceeding.

---

## Phase 5: Create Content

Write the full content following the approved brief, brand voice, writing style, and SEO best practices.

### Apply Brand Voice

Thread brand positioning throughout the content:

- **Who We Are** -- write from this identity. Content should feel like it comes from this entity, not a generic author.
- **Our Audience** -- calibrate vocabulary, depth, and assumed knowledge to this reader. Do not explain basics the audience already knows. Do not use unfamiliar terminology without defining it.
- **Our Differentiators** -- weave the unique angle into framing, examples, and analysis. The differentiator should show, not sell.
- **Topics We Own** -- connect to the relevant pillar(s). Reference other owned topics where natural.
- **Topics We Avoid** -- do not stray into excluded areas. If an excluded topic is relevant context, acknowledge it in one sentence and redirect.
- **Our Tone** -- match specified adjectives. If the tone is "direct," eliminate throat-clearing. If "analytical," include data. If "practical," include actionable steps.
- **Content Principles** -- check every principle against the draft. If a principle says "lead with the answer," the first paragraph must deliver the core takeaway.

### Apply Writing Style

If `voice-dna.md` exists, follow its rules as mechanical constraints: sentence length patterns, paragraph structure, heading format, formatting preferences (bold, lists, code), vocabulary preferences and banned words, punctuation habits. Style rules are non-negotiable -- the content should be indistinguishable from what the user writes themselves.

### Follow SEO Best Practices

**Title/H1.** Front-load the primary keyword. Under 60 characters. Compelling enough to earn clicks.

**Heading hierarchy.** Single H1. Keywords in 1-2 H2s. Secondary keywords in remaining H2s/H3s. No skipped levels.

**Keyword placement.** Primary keyword in: H1, first 100 words, at least one H2, meta description, conclusion, primary image alt text. Distribute secondaries naturally. Never sacrifice readability.

**Content depth.** Meet or exceed target word count. Cover every outlined subtopic with substantive evidence, examples, or frameworks.

**Internal links.** Insert using descriptive anchor text. Place contextually where the linked topic is relevant. Avoid clustering.

**Readability.** Short paragraphs, subheadings, lists, tables. Front-load key information.

### Generate Meta Elements

- Meta description (120-160 chars, keyword included, value proposition, call to action).
- JSON-LD schema block per `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/references/schema-types.md`.
- OG/Twitter tag values.

---

## Phase 6: Review Quality

Dispatch `$CLAUDE_PLUGIN_ROOT/agents/on-page-optimizer.md` to review the completed content for title optimization, meta description quality, heading hierarchy, keyword placement, anchor text quality, schema validity, and alt text.

Address findings by severity:

- **CRITICAL** -- fix before delivery (missing H1, missing meta, keyword absent from title).
- **WARNING** -- fix without major restructuring (heading issues, keyword underuse, generic anchors).
- **INFO** -- note in delivery (OG suggestions, minor improvements).

After applying SEO fixes, re-read the content against brand voice and writing style rules. SEO adjustments sometimes introduce phrasing that violates tone or style constraints. Check that title rewrites still match brand tone, keyword insertions read naturally, heading changes maintain logical flow, and no fixes introduced banned vocabulary. If any SEO fix conflicts with brand voice, prioritize brand voice -- slightly suboptimal keyword placement is better than off-brand content.

---

## Phase 7: Deliver Output

Present the completed content with all supporting material the user needs to publish.

### Content Delivery Package

**1. The Content.** Full Markdown, ready for publication. If the user specified a file path, write the content to that file. Otherwise present inline.

**2. SEO Metadata.** Target keyword, intent classification, secondary keywords, actual word count, meta description, and recommended schema type.

**3. Schema Markup.** Complete JSON-LD block ready for insertion. Include `TODO:` markers for properties the skill cannot determine (author URL, publication date, image URLs).

**4. Internal Linking Summary.** Table of all links inserted (anchor text, destination, section location). List additional linking opportunities as suggestions if destinations do not yet exist.

**5. Quality Review Notes.** On-page optimizer findings by severity, fixes applied, and items deferred with rationale.

**6. Next Steps.** Recommend follow-up actions: publish and submit to GSC for indexing, add inbound internal links from existing pages, monitor keyword rankings after 2-4 weeks, run `seo-gap-analysis` in 30-60 days, create supporting spoke content or link from the hub page.

---

## Coordination Notes

**Agent dispatches.** The `keyword-researcher` runs in Phase 3 for keyword validation. The `on-page-optimizer` runs in Phase 6 for quality review. Neither modifies content directly -- this skill applies their recommendations.

**Dual voice system.** Brand voice (`brand-voice.md`) and writing style (`voice-dna.md`) serve different purposes. Brand voice is strategic (positioning, audience, scope). Writing style is mechanical (sentences, formatting, vocabulary). Changing one does not affect the other.

**Content pipeline.** This skill is the content creation endpoint. Upstream: `seo-strategy` produces content calendars, `seo-gap-analysis` identifies NO_PAGE keywords needing content, `seo-audit` surfaces thin content for rewrites.

**Fundamentals references.** Use `$CLAUDE_PLUGIN_ROOT/skills/seo-fundamentals/SKILL.md` for intent classification, schema types, ranking factors, and output conventions.

**Iterative improvement.** Recommend re-optimization cycles: publish, monitor 30-60 days, run gap analysis, refine based on search performance.
