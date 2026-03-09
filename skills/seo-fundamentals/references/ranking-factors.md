# Google Ranking Factors Reference

Comprehensive reference of major Google ranking factor categories. Use this document when evaluating page quality, diagnosing ranking issues, or prioritizing optimization efforts.

Google uses hundreds of ranking signals. The factors below represent the most impactful and well-documented categories, organized by type.

---

## On-Page Factors

On-page factors are elements directly controllable within a page's HTML and content. These are typically the easiest to optimize and provide the most immediate impact.

### Title Tags

The `<title>` element remains one of the strongest on-page ranking signals. Google uses title tags to understand page topic and displays them as the clickable headline in search results.

**Key considerations:**
- Place the primary keyword near the beginning of the title (front-loading).
- Keep length under 60 characters to avoid truncation in SERPs.
- Make each title unique across the site. Duplicate titles dilute ranking signals.
- Include a compelling value proposition to improve click-through rate.
- Avoid keyword stuffing. One primary keyword per title is sufficient.

### Meta Descriptions

Meta descriptions do not directly influence rankings but significantly affect CTR, which is an indirect ranking signal. Google may rewrite meta descriptions if it considers them unhelpful.

**Key considerations:**
- Keep length between 120-160 characters.
- Include the target keyword naturally. Google bolds matching terms in results.
- Write a clear call to action or value statement.
- Make each description unique. Omit the tag entirely rather than use a duplicate.

### Heading Hierarchy (H1-H6)

Headings communicate content structure to both users and search engines. Proper hierarchy helps Google understand topic relationships and subtopics within a page.

**Key considerations:**
- Use exactly one H1 per page containing the primary keyword.
- Follow logical hierarchy: H2 for main sections, H3 for subsections, and so on.
- Include secondary keywords and topic variations in H2/H3 headings.
- Do not skip heading levels (e.g., jumping from H1 to H4).
- Avoid using headings purely for visual styling; use CSS instead.

### Content Quality

Content quality is Google's most emphasized ranking factor. The Helpful Content system (launched 2022, integrated into core ranking 2024) evaluates whether content is written primarily for people rather than search engines.

**Key considerations:**
- Demonstrate first-hand experience and expertise (E-E-A-T: Experience, Expertise, Authoritativeness, Trustworthiness).
- Cover the topic comprehensively. Thin content (under 300 words for informational queries) rarely ranks.
- Provide original value: unique data, analysis, perspectives, or solutions not available elsewhere.
- Write at an appropriate reading level for the target audience.
- Update content regularly. Freshness matters for time-sensitive topics.
- Avoid AI-generated content without substantial human review and value-add.

### Keyword Usage

Keyword placement and density signal topical relevance. Google's natural language processing (BERT, MUM) understands semantic meaning, reducing the need for exact-match keywords.

**Key considerations:**
- Include the primary keyword in the title, H1, first 100 words, and at least one H2.
- Use semantic variations and related terms throughout the content (LSI keywords).
- Target a natural keyword density of roughly 1-2% for the primary keyword.
- Avoid keyword stuffing. Repetition beyond natural usage triggers quality filters.
- Use the exact-match keyword in the URL slug when possible.

### Internal Linking

Internal links distribute PageRank, establish content hierarchy, and help search engines discover pages.

**Key considerations:**
- Link to related content using descriptive anchor text containing target keywords.
- Ensure every important page is reachable within 3 clicks from the homepage.
- Use a hub-and-spoke model: pillar pages link to supporting pages and vice versa.
- Fix or remove broken internal links regularly.
- Avoid excessive linking (more than 100 internal links per page can dilute value).

---

## Technical Factors

Technical factors determine whether search engines can efficiently crawl, render, and index a site. Technical issues can completely prevent ranking regardless of content quality.

### Page Speed

Page load time affects both ranking and user experience. Google confirmed page speed as a ranking factor in 2010 (desktop) and 2018 (mobile).

**Key considerations:**
- Target a Largest Contentful Paint (LCP) under 2.5 seconds.
- Minimize render-blocking resources (CSS, JavaScript).
- Optimize images: use modern formats (WebP, AVIF), appropriate dimensions, and lazy loading.
- Enable compression (gzip/brotli) and browser caching.
- Use a CDN for geographically distributed audiences.

### Mobile-Friendliness

Google uses mobile-first indexing for all sites as of 2023. The mobile version of a page is the primary version Google indexes and ranks.

**Key considerations:**
- Use responsive design that adapts to all screen sizes.
- Ensure text is readable without zooming (minimum 16px base font).
- Make tap targets (buttons, links) at least 48x48 CSS pixels with adequate spacing.
- Avoid horizontal scrolling on mobile viewports.
- Do not use technologies unsupported on mobile (Flash, certain plugins).

### HTTPS

HTTPS is a confirmed ranking signal (since 2014). Sites without HTTPS receive a minor ranking penalty and display browser security warnings.

**Key considerations:**
- Serve all pages over HTTPS with a valid SSL/TLS certificate.
- Redirect all HTTP URLs to HTTPS with 301 redirects.
- Update internal links and canonical tags to use HTTPS.
- Ensure mixed content (HTTP resources on HTTPS pages) is eliminated.

### Core Web Vitals

Core Web Vitals (CWV) are Google's standardized metrics for page experience, used as a ranking signal since June 2021.

**The three metrics:**
- **Largest Contentful Paint (LCP):** Measures loading performance. Target: under 2.5 seconds. Measures when the largest visible content element finishes rendering.
- **Interaction to Next Paint (INP):** Measures interactivity (replaced FID in March 2024). Target: under 200 milliseconds. Measures responsiveness to user input across the full page lifecycle.
- **Cumulative Layout Shift (CLS):** Measures visual stability. Target: under 0.1. Measures unexpected layout shifts during page load and interaction.

**Key considerations:**
- Measure CWV using PageSpeed Insights, Chrome UX Report, or Search Console's Core Web Vitals report.
- Field data (real user measurements) matters more than lab data for ranking.
- CWV is a tiebreaker signal: it matters most when content quality is comparable between competing pages.

### Crawlability and Indexability

Search engines must be able to discover, crawl, and index pages for them to rank.

**Key considerations:**
- Maintain a valid XML sitemap submitted to Google Search Console.
- Configure `robots.txt` to allow crawling of important pages and block irrelevant paths.
- Use canonical tags (`rel="canonical"`) to prevent duplicate content issues.
- Avoid orphan pages (pages with no internal links pointing to them).
- Monitor crawl budget on large sites (50,000+ pages).
- Check for `noindex` directives that may accidentally block important pages.
- Ensure JavaScript-rendered content is accessible to Googlebot (use server-side rendering or dynamic rendering for critical content).

---

## Off-Page Factors

Off-page factors are signals from external sources that indicate a page's or site's authority and trustworthiness.

### Backlinks

Backlinks remain one of the strongest ranking signals. Google's original PageRank algorithm was built on link analysis, and links continue to influence rankings despite algorithm evolution.

**Key considerations:**
- Quality outweighs quantity. One link from a high-authority, topically relevant site is worth more than dozens of low-quality links.
- Relevance matters: links from sites in the same or adjacent niches carry more weight.
- Anchor text should be natural and varied. Over-optimized anchor text (exact-match keywords) can trigger penalties.
- Avoid link schemes: paid links, link exchanges, PBNs, and automated link building violate Google's guidelines.
- Earned links through valuable content, original research, and digital PR are the safest and most effective strategy.
- Monitor and disavow toxic backlinks from spammy or penalized domains.

### Domain Authority

Domain authority is a composite signal reflecting the overall trust and ranking power of a domain. Google does not use a single "domain authority" metric, but multiple signals collectively establish domain-level trust.

**Contributing signals:**
- Age and history of the domain (longer track record, more trust).
- Total quality backlink profile at the domain level.
- Brand search volume (people searching for the brand name).
- Topical authority: consistent, in-depth coverage of a subject area over time.
- E-E-A-T signals at the site level: author bios, about pages, contact information, editorial standards.

---

## User Experience Factors

User experience signals are indirect ranking factors. Google measures how users interact with search results and pages to evaluate satisfaction.

### Dwell Time

Dwell time is the duration a user spends on a page after clicking a search result before returning to the SERP. Longer dwell time suggests the page satisfied the query.

**Key considerations:**
- Create engaging content that holds attention: clear structure, scannable formatting, multimedia.
- Match content depth to query intent. Informational queries warrant comprehensive content; navigational queries warrant quick answers.
- Place the most important information above the fold to reduce immediate bounces.

### Bounce Rate

Bounce rate measures the percentage of single-page sessions. A high bounce rate on informational content may signal that users found their answer quickly (not always negative), but a high bounce rate on transactional or commercial pages typically indicates poor relevance or UX.

**Key considerations:**
- Ensure content matches the search intent signaled by the keyword.
- Improve page load time to reduce impatience-driven bounces.
- Use clear navigation and internal links to encourage deeper exploration.
- Distinguish between satisfied bounces (user found the answer) and unsatisfied bounces (user left disappointed).

### Click-Through Rate (CTR)

CTR from search results indicates how compelling a listing appears relative to competitors on the same SERP. Consistently above-average CTR for a position can boost rankings; below-average CTR can suppress them.

**Key considerations:**
- Write compelling title tags and meta descriptions that differentiate from competitors.
- Implement structured data to earn rich snippets (star ratings, FAQs, how-to steps).
- Use the current year in titles for time-sensitive content to signal freshness.
- Address the searcher's intent directly in the title. Avoid clickbait that leads to bounces.
- Monitor CTR by query in Google Search Console. Identify and fix below-average performers.
