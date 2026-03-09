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
