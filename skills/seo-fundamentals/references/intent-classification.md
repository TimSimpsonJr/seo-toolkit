# Search Intent Classification Reference

Reference for classifying search queries into four intent categories. Use this document when categorizing keywords during research, gap analysis, or content planning.

Search intent (also called "user intent" or "query intent") describes the primary goal behind a search query. Matching content format and depth to intent is one of the strongest on-page ranking signals. Google's algorithms prioritize results that satisfy the dominant intent for a query.

---

## The Four Intent Types

### 1. Informational Intent

The searcher wants to learn something. They are looking for information, explanations, instructions, or answers to questions. No immediate purchase or transaction is intended.

**Keyword signal patterns:**
- "how to [topic]"
- "what is [topic]"
- "why does [topic]"
- "guide to [topic]"
- "tutorial [topic]"
- "[topic] explained"
- "[topic] examples"
- "[topic] definition"
- "difference between [A] and [B]"
- "tips for [topic]"

**SERP features commonly triggered:**
- Featured snippets (paragraph, list, or table)
- People Also Ask boxes
- Knowledge Panels
- Video carousels (especially for "how to" queries)

**Recommended content formats:**
- **Blog posts and articles** -- 1,500-3,000 words for comprehensive coverage of the topic.
- **How-to guides** -- Step-by-step instructions with clear headings per step. Add HowTo schema markup.
- **Tutorials** -- In-depth walkthroughs with examples, screenshots, or code samples.
- **Glossary/definition pages** -- Concise definitions for "what is" queries. Target featured snippets with a clear 40-60 word definition in the opening paragraph.
- **Listicles** -- "X tips for..." or "X examples of..." format for list-oriented queries.
- **Video content** -- Particularly effective for procedural queries ("how to tie a knot," "how to install [software]").

**Optimization priorities:**
- Answer the question directly in the first 100-150 words to target featured snippets.
- Use heading hierarchy to break the topic into scannable subtopics.
- Include a table of contents for guides over 2,000 words.
- Add FAQ schema if the page naturally addresses multiple related questions.
- Link to deeper resources (related guides, tutorials) for users who want more detail.

---

### 2. Commercial Investigation Intent

The searcher is researching before a purchase decision. They are comparing options, reading reviews, or evaluating alternatives. They intend to buy eventually but are not ready yet.

**Keyword signal patterns:**
- "best [product/service]"
- "[product A] vs [product B]"
- "[product] review"
- "[product] reviews [year]"
- "top [number] [products]"
- "[product] comparison"
- "[product] alternatives"
- "[product] pros and cons"
- "is [product] worth it"
- "[product] for [use case]"

**SERP features commonly triggered:**
- Review rich snippets (star ratings)
- Comparison tables in featured snippets
- Shopping ads (less dominant than transactional, but present)
- People Also Ask with evaluative questions

**Recommended content formats:**
- **Comparison posts** -- Side-by-side evaluation of 2-3 options with clear criteria. "[A] vs [B]: Which Is Better for [Use Case]?"
- **Roundup/listicle reviews** -- "Best [Product] for [Year]" with ranked options, pros/cons for each, and a clear winner recommendation.
- **In-depth reviews** -- Single product or service review with hands-on experience, screenshots, and a verdict.
- **Buyer's guides** -- "How to Choose the Right [Product]" with decision criteria and recommendations by segment.
- **Case studies** -- Real results and data that help prospects evaluate effectiveness.

**Optimization priorities:**
- Include comparison tables (Google often pulls these for featured snippets).
- Add the current year to titles and content for freshness signals ("Best CRM Software in 2026").
- Use Product or Review schema markup for products being evaluated.
- Provide a clear recommendation or verdict -- do not leave the reader undecided.
- Front-load the top pick or summary verdict for users who want a quick answer.
- Link to full reviews and to the product/service pages (transactional landing pages).

---

### 3. Transactional Intent

The searcher is ready to take action: buy a product, sign up for a service, download software, or complete a transaction. They have already decided what they want and are looking for where or how to get it.

**Keyword signal patterns:**
- "buy [product]"
- "[product] price"
- "[product] pricing"
- "[product] discount"
- "[product] coupon"
- "[product] deal"
- "order [product]"
- "[product] free trial"
- "[product] sign up"
- "[product] subscription"
- "[product] download"
- "cheap [product]"
- "[product] for sale"
- "[product] near me" (local transactional)

**SERP features commonly triggered:**
- Shopping ads (Google Shopping carousel)
- Product rich snippets with price and availability
- Local pack results (for "near me" queries)
- Site links to specific product/pricing pages

**Recommended content formats:**
- **Product pages** -- Clear product description, pricing, images, reviews, and a prominent call-to-action. Add Product schema markup.
- **Pricing pages** -- Transparent pricing tiers with feature comparison. Include FAQ schema for common pricing questions.
- **Landing pages** -- Focused on a single conversion action with minimal navigation distractions.
- **Category pages** -- For broad transactional queries ("running shoes"), well-organized product listings with filters.
- **Local service pages** -- For "[service] near me" queries, include LocalBusiness schema, address, hours, and a booking/contact CTA.

**Optimization priorities:**
- Make pricing and availability immediately visible -- do not bury conversion information.
- Add Product schema with `offers` (price, currency, availability) for rich snippets.
- Optimize page speed aggressively. Transactional pages have the highest bounce sensitivity to load time.
- Include trust signals: reviews, ratings, security badges, guarantees.
- Ensure mobile checkout or sign-up flow is seamless -- most transactional searches happen on mobile.
- Use clear, action-oriented CTAs: "Start Free Trial," "Buy Now," "Get Quote."

---

### 4. Navigational Intent

The searcher is looking for a specific website, brand, or page. They already know where they want to go and are using Google as a shortcut to navigate there.

**Keyword signal patterns:**
- [Brand name] (e.g., "Salesforce," "Notion")
- [Brand name] + [feature] (e.g., "GitHub actions," "Slack integrations")
- [Brand name] + login (e.g., "Gmail login")
- [Brand name] + [page type] (e.g., "Apple support," "Netflix pricing")
- [Specific product name] (e.g., "iPhone 16 Pro Max")
- [Domain name] (e.g., "reddit.com")

**SERP features commonly triggered:**
- Site links (expanded navigation links below the main result)
- Knowledge Panel (brand information, social links, stock price)
- Brand-owned featured snippets

**Recommended content formats:**
- **Homepage** -- Clear brand identity, navigation, and primary conversion path. Add Organization and WebSite schema with SearchAction.
- **Product feature pages** -- Dedicated pages for each major feature/product that branded searches target.
- **Support/documentation** -- Well-organized help center for "[brand] + help/support" queries.
- **Login/account pages** -- Accessible and properly indexed for "[brand] login" queries.

**Optimization priorities:**
- Own the brand SERP. Ensure the homepage ranks #1 for the brand name.
- Create dedicated landing pages for common "[brand] + [modifier]" searches.
- Use Organization schema on the homepage and sameAs links to social profiles.
- Claim and optimize Google Business Profile for branded local searches.
- Monitor brand SERP for competitors bidding on brand keywords or ranking for brand-adjacent terms.
- Navigational queries are rarely an opportunity for non-brand sites. Do not target another brand's navigational keywords.

---

## Intent Classification Decision Process

When classifying a keyword's intent, follow this process:

1. **Check for navigational signals first.** If the query contains a specific brand name or product name, classify as Navigational unless additional modifiers shift the intent (e.g., "[Brand] vs [Competitor]" is Commercial Investigation despite the brand name).

2. **Check for transactional signals.** Keywords containing "buy," "price," "order," "coupon," or similar action-oriented modifiers indicate the searcher is ready to act. Classify as Transactional.

3. **Check for commercial investigation signals.** Keywords containing "best," "vs," "review," "comparison," or evaluative modifiers indicate pre-purchase research. Classify as Commercial Investigation.

4. **Default to Informational.** If no navigational, transactional, or commercial signals are present, the query is likely Informational. This is the most common intent category, representing roughly 60-70% of all search queries.

**Mixed intent:** Some queries carry multiple intents. For example, "CRM software" could be Informational (learning what CRM software is), Commercial Investigation (comparing options), or Transactional (ready to buy). In mixed-intent cases, examine the actual SERP to determine Google's interpretation. If the top results are comparison articles, classify as Commercial Investigation. If they are product pages, classify as Transactional.

## Intent-to-Content Mapping Summary

| Intent | Primary Content Format | Schema Type | Content Depth |
|---|---|---|---|
| Informational | Blog post, guide, tutorial | Article, HowTo, FAQPage | 1,500-3,000 words |
| Commercial Investigation | Comparison, review, roundup | Product, Review | 2,000-4,000 words |
| Transactional | Product page, pricing page, landing page | Product, LocalBusiness | 500-1,500 words |
| Navigational | Homepage, feature page, support page | Organization, WebSite | Varies by page type |
