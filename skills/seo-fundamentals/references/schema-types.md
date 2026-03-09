# Schema.org Types for SEO Reference

Comprehensive reference of common Schema.org structured data types that improve search visibility. Use this document when recommending or implementing JSON-LD markup.

Structured data helps search engines understand page content and enables rich results (enhanced SERP features). All examples use JSON-LD format, which Google recommends over Microdata or RDFa.

---

## Article

Use for news articles, blog posts, and editorial content. Enables rich results with headline, author, date, and image in search results. Google News and Discover surfaces use Article markup for content selection.

**Key properties:**
- `headline` (required) -- Article title, max 110 characters
- `author` (required) -- Person or Organization
- `datePublished` (required) -- ISO 8601 date
- `dateModified` -- ISO 8601 date, signals freshness to Google
- `image` (required) -- Representative image, minimum 1200px wide for AMP
- `publisher` (required) -- Organization with name and logo
- `description` -- Article summary

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "How to Optimize Title Tags for SEO",
  "author": {
    "@type": "Person",
    "name": "Jane Smith",
    "url": "https://example.com/authors/jane-smith"
  },
  "datePublished": "2026-03-01",
  "dateModified": "2026-03-09",
  "image": "https://example.com/images/title-tags-guide.jpg",
  "publisher": {
    "@type": "Organization",
    "name": "Example SEO Blog",
    "logo": {
      "@type": "ImageObject",
      "url": "https://example.com/logo.png"
    }
  },
  "description": "A practical guide to writing SEO-optimized title tags that improve click-through rates."
}
```

---

## BlogPosting

A subtype of Article specifically for blog posts. Inherits all Article properties and adds blog-specific context. Use BlogPosting instead of Article when the content is explicitly a blog post published on a blog section of a site.

**Key properties:**
- All Article properties apply
- `wordCount` -- Total word count (helps establish content depth)
- `keywords` -- Comma-separated list of relevant keywords
- `articleSection` -- Blog category or section name

```json
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "10 Technical SEO Mistakes That Kill Rankings",
  "author": {
    "@type": "Person",
    "name": "John Doe"
  },
  "datePublished": "2026-02-15",
  "dateModified": "2026-03-01",
  "image": "https://example.com/images/technical-seo.jpg",
  "publisher": {
    "@type": "Organization",
    "name": "SEO Weekly",
    "logo": {
      "@type": "ImageObject",
      "url": "https://example.com/logo.png"
    }
  },
  "wordCount": 2500,
  "keywords": "technical SEO, ranking factors, site speed",
  "articleSection": "Technical SEO"
}
```

---

## Product

Use for product pages in e-commerce or SaaS sites. Enables rich results with price, availability, reviews, and ratings directly in search results. Product markup significantly improves CTR for transactional queries.

**Key properties:**
- `name` (required) -- Product name
- `description` -- Product description
- `image` (required) -- Product image URL(s)
- `brand` -- Brand name as Organization or Brand type
- `sku` -- Stock keeping unit identifier
- `offers` (required for rich results) -- Pricing and availability
- `aggregateRating` -- Average rating from reviews
- `review` -- Individual reviews

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "SEO Audit Tool Pro",
  "description": "Comprehensive SEO auditing software for technical analysis and reporting.",
  "image": "https://example.com/images/seo-tool-pro.jpg",
  "brand": {
    "@type": "Brand",
    "name": "SEO Tools Inc"
  },
  "sku": "SEO-PRO-2026",
  "offers": {
    "@type": "Offer",
    "price": "49.99",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock",
    "url": "https://example.com/products/seo-audit-tool-pro"
  },
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "4.7",
    "reviewCount": "238"
  }
}
```

---

## FAQPage

Use for pages containing a list of frequently asked questions with answers. Enables FAQ rich results that display expandable question-answer pairs directly in search results, significantly increasing SERP real estate.

**Key properties:**
- `mainEntity` (required) -- Array of Question items
- Each Question requires `name` (the question text) and `acceptedAnswer` with `text` (the answer)

**Guidelines:**
- Only use on pages where the primary content is a list of questions and answers.
- Do not use for a single FAQ; the page must contain multiple Q&A pairs.
- Answer text can include HTML for links and formatting.
- Each question must be unique on the page.

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What is a title tag in SEO?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "A title tag is the HTML element that defines the title of a web page. It appears as the clickable headline in search engine results and in the browser tab. Title tags are one of the most important on-page SEO factors."
      }
    },
    {
      "@type": "Question",
      "name": "How long should a meta description be?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Meta descriptions should be between 120-160 characters. Google may truncate descriptions longer than 160 characters in search results."
      }
    },
    {
      "@type": "Question",
      "name": "Does HTTPS affect SEO rankings?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Yes, HTTPS is a confirmed Google ranking signal since 2014. Sites without HTTPS may receive a minor ranking penalty and display security warnings in browsers."
      }
    }
  ]
}
```

---

## HowTo

Use for instructional content that guides users through a step-by-step process. Enables rich results with numbered steps, images per step, estimated time, and materials/tools needed. Particularly effective for informational queries containing "how to."

**Key properties:**
- `name` (required) -- Title of the how-to
- `step` (required) -- Array of HowToStep items
- `totalTime` -- ISO 8601 duration (e.g., "PT30M" for 30 minutes)
- `estimatedCost` -- MonetaryAmount for procedures with costs
- `supply` -- Materials needed (array of HowToSupply)
- `tool` -- Tools needed (array of HowToTool)
- `image` -- Image of the completed result

Each HowToStep requires:
- `name` -- Step title/summary
- `text` -- Detailed step instructions
- `image` (optional) -- Image for this step
- `url` (optional) -- Link to a page with more detail about this step

```json
{
  "@context": "https://schema.org",
  "@type": "HowTo",
  "name": "How to Perform a Basic SEO Audit",
  "totalTime": "PT1H",
  "step": [
    {
      "@type": "HowToStep",
      "name": "Check title tags and meta descriptions",
      "text": "Open each key page and verify the title tag contains the target keyword, is under 60 characters, and the meta description is between 120-160 characters with a clear value proposition.",
      "url": "https://example.com/seo-audit-guide#step-1"
    },
    {
      "@type": "HowToStep",
      "name": "Validate heading hierarchy",
      "text": "Ensure each page has exactly one H1 tag containing the primary keyword. Verify headings follow a logical H1 > H2 > H3 hierarchy without skipping levels.",
      "url": "https://example.com/seo-audit-guide#step-2"
    },
    {
      "@type": "HowToStep",
      "name": "Test Core Web Vitals",
      "text": "Run each page through PageSpeed Insights. Check that LCP is under 2.5s, INP is under 200ms, and CLS is under 0.1. Note any failing metrics for remediation.",
      "url": "https://example.com/seo-audit-guide#step-3"
    },
    {
      "@type": "HowToStep",
      "name": "Review internal linking structure",
      "text": "Verify that important pages are reachable within 3 clicks from the homepage. Check for orphan pages and ensure hub pages link to supporting content.",
      "url": "https://example.com/seo-audit-guide#step-4"
    }
  ]
}
```

---

## LocalBusiness

Use for businesses with physical locations. Enables the Knowledge Panel, local pack results, and Google Maps integration. Critical for local SEO.

**Key properties:**
- `name` (required) -- Business name
- `address` (required) -- PostalAddress with street, city, state, postal code, country
- `telephone` -- Phone number in international format
- `openingHoursSpecification` -- Operating hours by day
- `geo` -- GeoCoordinates (latitude, longitude)
- `image` -- Business photos
- `priceRange` -- Price range indicator (e.g., "$$")
- `url` -- Business website URL
- `sameAs` -- Array of social media profile URLs

**Subtypes:** Use specific subtypes when applicable: `Restaurant`, `MedicalBusiness`, `LegalService`, `FinancialService`, `RealEstateAgent`, `Store`, etc.

```json
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "Acme Digital Marketing",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "123 Main Street, Suite 400",
    "addressLocality": "Austin",
    "addressRegion": "TX",
    "postalCode": "78701",
    "addressCountry": "US"
  },
  "telephone": "+1-512-555-0100",
  "url": "https://www.acmedigital.example.com",
  "image": "https://www.acmedigital.example.com/photos/office.jpg",
  "priceRange": "$$",
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": 30.2672,
    "longitude": -97.7431
  },
  "openingHoursSpecification": [
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
      "opens": "09:00",
      "closes": "17:00"
    }
  ],
  "sameAs": [
    "https://www.linkedin.com/company/acmedigital",
    "https://twitter.com/acmedigital"
  ]
}
```

---

## Organization

Use on the homepage or about page to define the organization behind a website. Helps Google populate Knowledge Panels and establish entity recognition. Distinct from LocalBusiness in that it represents the organization itself, not a physical location.

**Key properties:**
- `name` (required) -- Organization name
- `url` (required) -- Official website URL
- `logo` (required) -- Logo image URL
- `description` -- Organization description
- `foundingDate` -- When the organization was founded
- `founder` -- Person(s) who founded it
- `sameAs` -- Social media and authoritative profile URLs (Wikipedia, LinkedIn, etc.)
- `contactPoint` -- Customer service or support contact

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "SEO Tools Inc",
  "url": "https://www.seotools.example.com",
  "logo": "https://www.seotools.example.com/logo.png",
  "description": "Provider of SEO analysis and optimization software for digital marketers.",
  "foundingDate": "2020",
  "sameAs": [
    "https://www.linkedin.com/company/seotools",
    "https://twitter.com/seotools",
    "https://github.com/seotools"
  ],
  "contactPoint": {
    "@type": "ContactPoint",
    "telephone": "+1-800-555-0199",
    "contactType": "customer service",
    "availableLanguage": "English"
  }
}
```

---

## BreadcrumbList

Use on every page to define the breadcrumb navigation path. Enables breadcrumb rich results in search, replacing the raw URL with a structured path. Improves both CTR and user understanding of site hierarchy.

**Key properties:**
- `itemListElement` (required) -- Ordered array of ListItem objects
- Each ListItem requires `position` (integer), `name` (display text), and `item` (URL)
- The final item in the list represents the current page and may omit the `item` URL

```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {
      "@type": "ListItem",
      "position": 1,
      "name": "Home",
      "item": "https://example.com/"
    },
    {
      "@type": "ListItem",
      "position": 2,
      "name": "SEO Guides",
      "item": "https://example.com/seo-guides/"
    },
    {
      "@type": "ListItem",
      "position": 3,
      "name": "Technical SEO",
      "item": "https://example.com/seo-guides/technical-seo/"
    },
    {
      "@type": "ListItem",
      "position": 4,
      "name": "Core Web Vitals Guide"
    }
  ]
}
```

---

## WebSite with SearchAction

Use on the homepage to define the site and its internal search functionality. Enables the sitelinks search box in Google results, allowing users to search a site directly from the SERP.

**Key properties:**
- `name` (required) -- Site name as it should appear in search
- `url` (required) -- Homepage URL
- `potentialAction` -- SearchAction defining the site's search URL template

**SearchAction properties:**
- `target` -- URL template with `{search_term_string}` placeholder
- `query-input` -- Declares the required input parameter name

```json
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "SEO Tools Hub",
  "url": "https://www.seotoolshub.example.com",
  "potentialAction": {
    "@type": "SearchAction",
    "target": {
      "@type": "EntryPoint",
      "urlTemplate": "https://www.seotoolshub.example.com/search?q={search_term_string}"
    },
    "query-input": "required name=search_term_string"
  }
}
```

---

## Implementation Guidelines

### Placement

Place JSON-LD structured data in a `<script type="application/ld+json">` tag. Preferred location is the `<head>` section, though Google accepts it anywhere in the HTML body. Multiple JSON-LD blocks can exist on a single page.

### Validation

Validate all structured data before deployment:
- **Google Rich Results Test** (`search.google.com/test/rich-results`) -- Tests eligibility for rich results.
- **Schema.org Validator** (`validator.schema.org`) -- Validates against the full Schema.org specification.
- **Google Search Console** -- Monitor structured data errors and rich result performance over time.

### Multiple Types per Page

A single page can include multiple schema types. Common combinations:
- Article + BreadcrumbList + Organization (blog posts)
- Product + BreadcrumbList + FAQPage (product pages with FAQ section)
- LocalBusiness + Organization + WebSite (homepage of a local business)

Implement each type as a separate JSON-LD block or combine them using `@graph`:

```json
{
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "WebSite", "name": "Example", "url": "https://example.com" },
    { "@type": "Organization", "name": "Example Inc", "url": "https://example.com" }
  ]
}
```

### Common Mistakes

- **Missing required properties.** Google ignores incomplete markup. Always include all required fields.
- **Mismatched content.** Schema data must match visible page content. Declaring a price in schema that differs from the displayed price violates Google's guidelines.
- **Overuse on inappropriate pages.** Only apply FAQ schema to actual FAQ pages. Only apply HowTo schema to genuine step-by-step instructions. Misuse can result in manual actions.
- **Stale data.** Keep `dateModified`, prices, availability, and ratings current. Outdated structured data reduces trust.
- **Self-referencing errors.** Ensure URLs in schema point to valid, accessible pages. Broken URLs in structured data degrade quality signals.
