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
