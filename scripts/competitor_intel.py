#!/usr/bin/env python3
"""
competitor_intel.py — Process competitor data from the competitor-scout agent,
classify threat levels, identify win factors, and produce competitive
intelligence reports.

Works in two modes:
  1. With pre-fetched competitor data (--competitor-data): processes and
     classifies threats using the agent-gathered SERP data.
  2. Without competitor data: generates a template JSON listing the data
     the competitor-scout agent needs to gather for each keyword.

Called by the seo-gap-analysis skill or directly from the CLI.

Usage:
    # Generate a template for the competitor-scout agent to fill:
    python scripts/competitor_intel.py \\
        --input reports/gap-analysis-2026-03-09.json

    # Process pre-fetched competitor data:
    python scripts/competitor_intel.py \\
        --input reports/gap-analysis-2026-03-09.json \\
        --competitor-data reports/competitor-scout-data.json
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Known high-DR domains (DR 70+).  Used as a heuristic when the competitor-
# scout agent has not provided an explicit domain_authority_tier.
HIGH_DR_DOMAINS = {
    # Major publications
    "nytimes.com", "washingtonpost.com", "theguardian.com", "bbc.com",
    "bbc.co.uk", "cnn.com", "reuters.com", "bloomberg.com", "forbes.com",
    "businessinsider.com", "techcrunch.com", "wired.com", "theverge.com",
    "arstechnica.com", "engadget.com", "mashable.com", "huffpost.com",
    # Tech giants and major SaaS
    "google.com", "microsoft.com", "apple.com", "amazon.com", "github.com",
    "stackoverflow.com", "medium.com", "linkedin.com", "twitter.com",
    "facebook.com", "youtube.com", "reddit.com", "quora.com",
    # Reference and education
    "wikipedia.org", "wikimedia.org", "britannica.com", "harvard.edu",
    "mit.edu", "stanford.edu", "oxforddictionaries.com",
    # Major commerce and review sites
    "yelp.com", "tripadvisor.com", "trustpilot.com", "g2.com",
    "capterra.com", "gartner.com", "pcmag.com", "cnet.com",
    "tomsguide.com", "zdnet.com",
    # Major marketing / SEO authority sites
    "hubspot.com", "moz.com", "ahrefs.com", "semrush.com",
    "searchengineland.com", "searchenginejournal.com", "neilpatel.com",
    "backlinko.com", "contentmarketinginstitute.com",
    # Government and organizations
    "nih.gov", "cdc.gov", "who.int", "un.org", "nasa.gov",
    # Shopping
    "ebay.com", "walmart.com", "target.com", "bestbuy.com",
    "homedepot.com", "lowes.com", "etsy.com", "shopify.com",
}

# Moderate-DR domains (DR 30-70).
MODERATE_DR_DOMAINS = {
    "dev.to", "hashnode.dev", "freecodecamp.org", "css-tricks.com",
    "smashingmagazine.com", "sitepoint.com", "digitalocean.com",
    "zapier.com", "buffer.com", "sproutsocial.com",
    "mailchimp.com", "canva.com", "notion.so", "atlassian.com",
    "monday.com", "asana.com", "trello.com", "clickup.com",
    "webflow.com", "squarespace.com", "wix.com", "godaddy.com",
}

# Year-like patterns for recency detection.
YEAR_PATTERN = re.compile(r"\b(20[0-9]{2})\b")

# Current year for freshness comparison.
CURRENT_YEAR = datetime.now().year

# Position proximity factors (mirrors gap_finder.py).
POSITION_PROXIMITY = {
    (5, 7): 1.0,
    (8, 10): 0.8,
    (11, 14): 0.6,
    (15, 17): 0.4,
    (18, 20): 0.2,
}

# Threat discount for priority scoring.
THREAT_DISCOUNT = {
    "LOW": 1.0,
    "MEDIUM": 0.6,
    "HIGH": 0.3,
}


# ---------------------------------------------------------------------------
# Domain Authority Inference
# ---------------------------------------------------------------------------


def _extract_domain(url: str) -> str:
    """Extract the registrable domain from a URL."""
    # Strip protocol.
    domain = url.split("://", 1)[-1]
    # Strip path.
    domain = domain.split("/", 1)[0]
    # Strip port.
    domain = domain.split(":", 1)[0]
    # Strip www. prefix.
    if domain.startswith("www."):
        domain = domain[4:]
    return domain.lower()


def infer_domain_authority_tier(domain: str) -> str:
    """Classify domain authority tier from hardcoded lists.

    Returns HIGH, MODERATE, or LOW.
    """
    domain = domain.lower()
    if domain.startswith("www."):
        domain = domain[4:]

    if domain in HIGH_DR_DOMAINS:
        return "HIGH"
    if domain in MODERATE_DR_DOMAINS:
        return "MODERATE"

    # Check if this is a subdomain of a known high-DR domain.
    for known in HIGH_DR_DOMAINS:
        if domain.endswith("." + known):
            return "HIGH"
    for known in MODERATE_DR_DOMAINS:
        if domain.endswith("." + known):
            return "MODERATE"

    return "LOW"


# ---------------------------------------------------------------------------
# Competitor Evaluation
# ---------------------------------------------------------------------------


def evaluate_content_depth(competitor: dict) -> int:
    """Score content depth 1-10 from competitor data.

    Uses word_count if available, falls back to content snippet length.
    """
    word_count = competitor.get("word_count", 0)

    # If the agent provided a content_depth_score, use it directly.
    if "content_depth_score" in competitor:
        return max(1, min(10, competitor["content_depth_score"]))

    # Estimate from word count.
    if word_count >= 3000:
        return 9
    if word_count >= 2000:
        return 8
    if word_count >= 1500:
        return 7
    if word_count >= 1000:
        return 6
    if word_count >= 700:
        return 5
    if word_count >= 500:
        return 4
    if word_count >= 300:
        return 3
    if word_count >= 100:
        return 2
    return 1


def evaluate_title_optimization(competitor: dict, keyword: str) -> int:
    """Score title optimization 1-10.

    Checks: keyword presence, front-loading, CTR modifiers, length.
    """
    # If the agent provided a score, use it directly.
    if "title_optimization_score" in competitor:
        return max(1, min(10, competitor["title_optimization_score"]))

    title = competitor.get("title", "").lower()
    kw_lower = keyword.lower()
    score = 3  # baseline

    if not title:
        return 1

    # Keyword in title.
    if kw_lower in title:
        score += 3
        # Front-loaded (keyword in first 30 chars).
        if title.index(kw_lower) < 30:
            score += 1

    # CTR modifiers: year markers, power words, numbers.
    ctr_modifiers = [
        str(CURRENT_YEAR), str(CURRENT_YEAR + 1),
        "best", "top", "guide", "how to", "review", "comparison",
        "free", "ultimate", "complete", "definitive",
    ]
    modifier_count = sum(1 for mod in ctr_modifiers if mod in title)
    score += min(modifier_count, 2)

    # Title length penalty (too long or too short).
    if len(title) > 65:
        score -= 1
    elif len(title) < 20:
        score -= 1

    return max(1, min(10, score))


def evaluate_recency(competitor: dict) -> int:
    """Score recency signals 1-10.

    Checks: publication/update dates, year references in title/URL,
    staleness indicators.
    """
    # If the agent provided a score, use it directly.
    if "recency_score" in competitor:
        return max(1, min(10, competitor["recency_score"]))

    score = 5  # neutral baseline

    title = competitor.get("title", "")
    url = competitor.get("url", "")
    snippet = competitor.get("snippet", "")
    combined = f"{title} {url} {snippet}"

    # Check for year references.
    years_found = [int(y) for y in YEAR_PATTERN.findall(combined)]

    if years_found:
        most_recent = max(years_found)
        if most_recent >= CURRENT_YEAR:
            score += 3  # Current or future year -- very fresh.
        elif most_recent == CURRENT_YEAR - 1:
            score += 1  # Last year -- somewhat fresh.
        elif most_recent <= CURRENT_YEAR - 2:
            score -= 2  # Stale.
        if most_recent <= CURRENT_YEAR - 3:
            score -= 1  # Very stale.

    # Check for explicit date signals from the agent.
    publish_date = competitor.get("publish_date") or competitor.get("date_published")
    update_date = competitor.get("update_date") or competitor.get("date_updated")

    latest_date = update_date or publish_date
    if latest_date:
        try:
            dt = datetime.fromisoformat(latest_date.replace("Z", "+00:00"))
            age_days = (datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now() - dt).days
            if hasattr(age_days, "__int__"):
                pass
            else:
                age_days = (datetime.now() - dt).days
        except (ValueError, TypeError):
            age_days = None

        if age_days is not None:
            if age_days <= 90:
                score += 2
            elif age_days <= 180:
                score += 1
            elif age_days >= 730:
                score -= 2
            elif age_days >= 365:
                score -= 1

    return max(1, min(10, score))


def evaluate_domain_authority(competitor: dict) -> tuple[str, int]:
    """Evaluate domain authority tier and return (tier, score).

    Uses the agent-provided tier if available, otherwise infers from
    the hardcoded domain lists.
    """
    # If the agent already classified the tier, use it.
    tier = competitor.get("domain_authority_tier")
    if tier and tier.upper() in ("HIGH", "MODERATE", "LOW"):
        tier = tier.upper()
    else:
        domain = _extract_domain(competitor.get("url", ""))
        tier = infer_domain_authority_tier(domain)

    # Convert tier to a 1-10 score for aggregation.
    score_map = {"HIGH": 9, "MODERATE": 6, "LOW": 3}
    return tier, score_map.get(tier, 3)


# ---------------------------------------------------------------------------
# Threat Classification
# ---------------------------------------------------------------------------


def classify_threat(competitors: list[dict], keyword: str) -> str:
    """Classify the overall threat level for a keyword based on its competitors.

    HIGH:   Top 3 dominated by DR 70+ with strong content.
    MEDIUM: Exploitable weaknesses in at least two dimensions.
    LOW:    Weak across multiple dimensions.
    """
    if not competitors:
        return "LOW"

    high_dr_count = 0
    strong_content_count = 0
    total_weakness_count = 0

    for comp in competitors[:3]:  # Focus on top 3.
        depth = evaluate_content_depth(comp)
        title_opt = evaluate_title_optimization(comp, keyword)
        recency = evaluate_recency(comp)
        da_tier, da_score = evaluate_domain_authority(comp)

        # Count high-DR competitors.
        if da_tier == "HIGH":
            high_dr_count += 1

        # Count strong content (7+ on multiple dimensions).
        strong_dims = sum(1 for s in [depth, title_opt, recency] if s >= 7)
        if strong_dims >= 2:
            strong_content_count += 1

        # Count weaknesses (score < 5 on any dimension).
        weak_dims = sum(1 for s in [depth, title_opt, recency, da_score] if s < 5)
        total_weakness_count += weak_dims

    # HIGH: top 3 dominated by DR 70+ with strong content.
    if high_dr_count >= 2 and strong_content_count >= 2:
        return "HIGH"

    # LOW: weak across multiple dimensions.
    if total_weakness_count >= 6:  # Average 2+ weaknesses per competitor.
        return "LOW"

    # Default to MEDIUM.
    return "MEDIUM"


# ---------------------------------------------------------------------------
# Win Factor Identification
# ---------------------------------------------------------------------------


def identify_win_factors(competitors: list[dict], keyword: str) -> list[str]:
    """Identify specific, evidence-based win factors from competitor analysis.

    Returns actionable observations referencing specific competitors.
    """
    factors = []

    if not competitors:
        factors.append(
            "No organic competitors found — well-optimized content can rank quickly."
        )
        return factors

    # Check for stale year markers in titles.
    stale_titles = []
    for i, comp in enumerate(competitors[:3], 1):
        title = comp.get("title", "")
        years = [int(y) for y in YEAR_PATTERN.findall(title)]
        if years and max(years) < CURRENT_YEAR:
            stale_titles.append(
                f"Competitor {i} ({_extract_domain(comp.get('url', ''))}) "
                f"has {max(years)} in title"
            )
    if stale_titles:
        joined = "; ".join(stale_titles)
        factors.append(
            f"{joined} — a {CURRENT_YEAR}-dated page signals freshness."
        )

    # Check for thin content.
    thin_competitors = []
    for i, comp in enumerate(competitors[:3], 1):
        word_count = comp.get("word_count", 0)
        if word_count and word_count < 500:
            thin_competitors.append(
                f"Competitor {i} ({_extract_domain(comp.get('url', ''))}) "
                f"has only ~{word_count} words"
            )
    if thin_competitors:
        joined = "; ".join(thin_competitors)
        factors.append(
            f"{joined} — comprehensive content (1,500+ words) provides "
            f"significantly more value."
        )

    # Check for missing schema signals.
    schema_missing = []
    for i, comp in enumerate(competitors[:3], 1):
        has_schema = comp.get("has_faq_schema", False) or comp.get("has_schema", False)
        if not has_schema:
            schema_missing.append(i)
    if len(schema_missing) >= 2:
        positions = ", ".join(str(p) for p in schema_missing)
        factors.append(
            f"Competitors at positions {positions} lack FAQ/structured data "
            f"schema — FAQPage markup could earn rich results."
        )

    # Check for poor title optimization.
    weak_titles = []
    for i, comp in enumerate(competitors[:3], 1):
        title_score = evaluate_title_optimization(comp, keyword)
        if title_score < 5:
            weak_titles.append(
                f"Competitor {i} ({_extract_domain(comp.get('url', ''))}) "
                f"title score {title_score}/10"
            )
    if weak_titles:
        joined = "; ".join(weak_titles)
        factors.append(
            f"Weak title optimization: {joined} — a keyword-optimized, "
            f"front-loaded title with CTR modifiers improves click-through."
        )

    # Check for low-authority domains in top 3.
    low_da_count = sum(
        1 for comp in competitors[:3]
        if evaluate_domain_authority(comp)[0] == "LOW"
    )
    if low_da_count >= 2:
        factors.append(
            f"{low_da_count} of top 3 competitors are low-authority domains "
            f"— even moderate domain authority provides a significant advantage."
        )

    # Check for missing comparison tables, media, or structural elements.
    for i, comp in enumerate(competitors[:3], 1):
        weaknesses = comp.get("weaknesses", [])
        for w in weaknesses:
            if len(factors) < 8:  # Cap at 8 factors.
                domain = _extract_domain(comp.get("url", ""))
                factors.append(f"Competitor {i} ({domain}): {w}")

    # Ensure at least 3 factors.
    if len(factors) < 3:
        # Add generic but still keyword-specific factors.
        has_current_year = any(
            str(CURRENT_YEAR) in comp.get("title", "")
            for comp in competitors[:3]
        )
        if not has_current_year:
            factors.append(
                f"None of the top 3 include {CURRENT_YEAR} in their title — "
                f"adding a year marker signals freshness to searchers."
            )

        avg_depth = sum(
            evaluate_content_depth(c) for c in competitors[:3]
        ) / max(len(competitors[:3]), 1)
        if avg_depth < 6:
            factors.append(
                f"Average content depth across top 3 is {avg_depth:.1f}/10 — "
                f"a comprehensive, well-structured page can outperform."
            )

        if len(factors) < 3:
            factors.append(
                f"Consider adding original data, case studies, or interactive "
                f"elements that competitors lack for '{keyword}'."
            )

    return factors[:8]  # Cap at 8 factors.


# ---------------------------------------------------------------------------
# Enrichment Pipeline
# ---------------------------------------------------------------------------


def enrich_keyword(keyword_entry: dict, competitor_data: dict | None) -> dict:
    """Enrich a gap analysis keyword entry with competitive intelligence.

    If competitor_data is provided for this keyword, evaluate and classify.
    Otherwise, mark as needing scout data.
    """
    keyword = keyword_entry["keyword"]
    enriched = dict(keyword_entry)  # Preserve all original fields.

    if competitor_data and keyword in competitor_data:
        kw_data = competitor_data[keyword]
        competitors = kw_data.get("competitors", [])

        # Evaluate each competitor.
        evaluated_competitors = []
        for comp in competitors[:3]:
            depth = evaluate_content_depth(comp)
            title_opt = evaluate_title_optimization(comp, keyword)
            recency = evaluate_recency(comp)
            da_tier, da_score = evaluate_domain_authority(comp)

            evaluated = dict(comp)
            evaluated["content_depth_score"] = depth
            evaluated["title_optimization_score"] = title_opt
            evaluated["recency_score"] = recency
            evaluated["domain_authority_tier"] = da_tier
            evaluated_competitors.append(evaluated)

        # Classify threat.
        threat = classify_threat(competitors, keyword)
        enriched["threat_level"] = threat

        # Identify win factors.
        win_factors = identify_win_factors(competitors, keyword)
        enriched["win_factors"] = win_factors

        # Store evaluated competitors.
        enriched["competitors"] = evaluated_competitors

        # Preserve SERP features if provided.
        if "serp_features" in kw_data:
            enriched["serp_features"] = kw_data["serp_features"]

        # Preserve displacement strategy if provided by the agent.
        if "displacement_strategy" in kw_data:
            enriched["displacement_strategy"] = kw_data["displacement_strategy"]

        # Apply threat discount to priority score.
        base_score = keyword_entry.get("priority_score", 0)
        discount = THREAT_DISCOUNT.get(threat, 0.6)
        enriched["priority_score_weighted"] = round(base_score * discount, 1)

    else:
        enriched["threat_level"] = "UNASSESSED"
        enriched["win_factors"] = []
        enriched["competitors"] = []
        enriched["priority_score_weighted"] = keyword_entry.get("priority_score", 0)

    return enriched


# ---------------------------------------------------------------------------
# Template Generation
# ---------------------------------------------------------------------------


def generate_scout_template(keywords: list[dict]) -> dict:
    """Generate a template JSON for the competitor-scout agent to fill.

    The template lists each keyword and the data fields needed per competitor.
    """
    template = {
        "_instructions": (
            "This template was generated by competitor_intel.py. "
            "For each keyword below, use the competitor-scout agent to search "
            "the SERP, profile the top 3 organic results, and fill in the "
            "competitor data. Then re-run competitor_intel.py with "
            "--competitor-data pointing to the completed file."
        ),
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "keywords": {},
    }

    for entry in keywords:
        keyword = entry["keyword"]
        template["keywords"][keyword] = {
            "serp_features": [],
            "competitors": [
                {
                    "rank": i,
                    "url": "",
                    "domain": "",
                    "title": "",
                    "snippet": "",
                    "word_count": 0,
                    "has_faq_schema": False,
                    "has_schema": False,
                    "publish_date": "",
                    "update_date": "",
                    "weaknesses": [],
                    "domain_authority_tier": "",
                    "content_depth_score": None,
                    "title_optimization_score": None,
                    "recency_score": None,
                }
                for i in range(1, 4)
            ],
        }

    return template


# ---------------------------------------------------------------------------
# Output Generation
# ---------------------------------------------------------------------------


def generate_json_report(results: list[dict], output_path: str):
    """Write the competitive intelligence results as a JSON file."""
    report = {
        "generated": datetime.now().strftime("%Y-%m-%d"),
        "keywords_analyzed": len(results),
        "threat_breakdown": {
            "HIGH": sum(1 for r in results if r.get("threat_level") == "HIGH"),
            "MEDIUM": sum(1 for r in results if r.get("threat_level") == "MEDIUM"),
            "LOW": sum(1 for r in results if r.get("threat_level") == "LOW"),
            "UNASSESSED": sum(1 for r in results if r.get("threat_level") == "UNASSESSED"),
        },
        "keywords": results,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"JSON report written to {output_path}")


def generate_markdown_report(results: list[dict], output_path: str):
    """Write a Markdown competitive intelligence report."""
    today = datetime.now().strftime("%Y-%m-%d")

    threat_counts = defaultdict(int)
    for r in results:
        threat_counts[r.get("threat_level", "UNASSESSED")] += 1

    # Identify top displacement opportunities (MEDIUM/LOW with highest scores).
    displacement_opportunities = sorted(
        [r for r in results if r.get("threat_level") in ("MEDIUM", "LOW")],
        key=lambda r: r.get("priority_score_weighted", 0),
        reverse=True,
    )[:3]

    lines = []
    lines.append("# Competitive Intelligence Report")
    lines.append("")
    lines.append(f"**Generated:** {today}")
    lines.append(f"**Keywords Analyzed:** {len(results)}")
    lines.append("")

    # --- Section 1: Summary ---
    lines.append("## 1. Competitive Intelligence Summary")
    lines.append("")
    lines.append("### Threat Breakdown")
    lines.append("")
    lines.append("| Threat Level | Count |")
    lines.append("|-------------|-------|")
    for level in ("HIGH", "MEDIUM", "LOW", "UNASSESSED"):
        count = threat_counts.get(level, 0)
        if count > 0:
            lines.append(f"| {level} | {count} |")
    lines.append("")

    if displacement_opportunities:
        lines.append("### Top Displacement Opportunities")
        lines.append("")
        for i, opp in enumerate(displacement_opportunities, 1):
            lines.append(
                f"{i}. **{opp['keyword']}** (Threat: {opp['threat_level']}, "
                f"Weighted Score: {opp.get('priority_score_weighted', 'N/A')})"
            )
        lines.append("")

    # --- Section 2: Per-Keyword Analysis ---
    lines.append("## 2. Per-Keyword Analysis")
    lines.append("")

    for entry in results:
        keyword = entry["keyword"]
        threat = entry.get("threat_level", "UNASSESSED")
        lines.append(f"### {keyword}")
        lines.append("")
        lines.append(f"**Threat Level:** {threat}")

        serp_features = entry.get("serp_features", [])
        if serp_features:
            lines.append(f"**SERP Features:** {', '.join(serp_features)}")

        lines.append(f"**Position:** {entry.get('position', 'N/A')}")
        lines.append(f"**Impressions:** {entry.get('impressions', 'N/A'):,}" if isinstance(entry.get('impressions'), int) else f"**Impressions:** {entry.get('impressions', 'N/A')}")
        lines.append("")

        competitors = entry.get("competitors", [])
        if competitors:
            lines.append("#### Competitor Profiles")
            lines.append("")
            lines.append("| Rank | Domain | Content Depth | Title Opt. | Recency | Domain Authority | Weaknesses |")
            lines.append("|------|--------|---------------|------------|---------|------------------|------------|")
            for comp in competitors:
                domain = comp.get("domain") or _extract_domain(comp.get("url", ""))
                depth = comp.get("content_depth_score", "?")
                title_opt = comp.get("title_optimization_score", "?")
                recency = comp.get("recency_score", "?")
                da_tier = comp.get("domain_authority_tier", "?")
                weaknesses = comp.get("weaknesses", [])
                weak_str = "; ".join(weaknesses) if weaknesses else "None identified"
                rank = comp.get("rank", "?")
                lines.append(
                    f"| {rank} | {domain} | {depth}/10 | {title_opt}/10 | "
                    f"{recency}/10 | {da_tier} | {weak_str} |"
                )
            lines.append("")

        win_factors = entry.get("win_factors", [])
        if win_factors:
            lines.append("#### Win Factors")
            lines.append("")
            for j, factor in enumerate(win_factors, 1):
                lines.append(f"{j}. {factor}")
            lines.append("")

        strategy = entry.get("displacement_strategy")
        if strategy and threat in ("MEDIUM", "LOW"):
            lines.append("#### Displacement Strategy")
            lines.append("")
            lines.append(f"- **Content Format:** {strategy.get('content_format', 'N/A')}")
            lines.append(f"- **Target Word Count:** {strategy.get('target_word_count', 'N/A')}")
            must_include = strategy.get("must_include", [])
            if must_include:
                lines.append(f"- **Must Include:** {', '.join(must_include)}")
            lines.append(f"- **Recommended Title:** {strategy.get('recommended_title', 'N/A')}")
            lines.append(f"- **Differentiation Angle:** {strategy.get('differentiation_angle', 'N/A')}")
            lines.append("")

        lines.append("---")
        lines.append("")

    # --- Section 3: Priority Matrix ---
    lines.append("## 3. Priority Matrix")
    lines.append("")
    lines.append("| Keyword | Threat | Top Competitor DR | Weakest Dimension | Win Factor Count | Priority |")
    lines.append("|---------|--------|-------------------|-------------------|------------------|----------|")

    for entry in sorted(results, key=lambda r: r.get("priority_score_weighted", 0), reverse=True):
        keyword = entry["keyword"]
        threat = entry.get("threat_level", "UNASSESSED")
        competitors = entry.get("competitors", [])

        # Top competitor DR.
        top_dr = "N/A"
        if competitors:
            tiers = [c.get("domain_authority_tier", "LOW") for c in competitors]
            if "HIGH" in tiers:
                top_dr = "HIGH"
            elif "MODERATE" in tiers:
                top_dr = "MODERATE"
            else:
                top_dr = "LOW"

        # Weakest dimension across competitors.
        weakest = "N/A"
        if competitors:
            dim_avgs = {}
            for dim_name, eval_fn in [
                ("Content Depth", lambda c: evaluate_content_depth(c)),
                ("Title Opt.", lambda c: evaluate_title_optimization(c, keyword)),
                ("Recency", lambda c: evaluate_recency(c)),
            ]:
                scores = [eval_fn(c) for c in competitors[:3]]
                dim_avgs[dim_name] = sum(scores) / len(scores) if scores else 10
            weakest = min(dim_avgs, key=dim_avgs.get)

        win_count = len(entry.get("win_factors", []))

        # Priority label.
        if threat == "LOW":
            priority = "IMMEDIATE"
        elif threat == "MEDIUM":
            priority = "SHORT-TERM"
        elif threat == "HIGH":
            priority = "LONG-TERM"
        else:
            priority = "ASSESS"

        lines.append(
            f"| {keyword} | {threat} | {top_dr} | {weakest} | "
            f"{win_count} | {priority} |"
        )

    lines.append("")

    # Methodology note.
    lines.append("## Methodology")
    lines.append("")
    lines.append("- **Threat classification:** Based on domain authority tier, content depth, title optimization, and recency signals across top 3 organic competitors.")
    lines.append("- **HIGH threat:** Top 3 dominated by DR 70+ domains with 2+ scoring 7+ on content depth, title optimization, and recency. Displacement timeline: months to years.")
    lines.append("- **MEDIUM threat:** Exploitable weaknesses in at least two dimensions. Mixed domain authority. Displacement timeline: 30-60 days.")
    lines.append("- **LOW threat:** Weak across multiple dimensions — thin content, stale pages, low-authority domains. Displacement timeline: days to weeks.")
    lines.append("- **Win factors:** Evidence-based observations referencing specific competitors and SERP signals.")
    lines.append("- **Domain authority:** Estimated from a hardcoded list of known high-DR (70+) and moderate-DR (30-70) domains. Supplement with Ahrefs/SEMrush/Moz data if available.")
    lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Markdown report written to {output_path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Process competitor data for threat classification and win factor "
            "analysis. Works with gap analysis output from gap_finder.py."
        )
    )
    parser.add_argument(
        "--input",
        required=True,
        dest="input_path",
        help="Path to gap analysis JSON (from gap_finder.py or seo-gap-analysis skill)",
    )
    parser.add_argument(
        "--competitor-data",
        default=None,
        dest="competitor_data_path",
        help=(
            "Path to competitor data JSON (from competitor-scout agent). "
            "If omitted, generates a template for the agent to fill."
        ),
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        help="Output directory for reports (default: reports/)",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=10,
        help="Number of top keywords to analyze by priority score (default: 10)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # Load gap analysis data.
    input_path = Path(args.input_path)
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    with open(input_path, "r", encoding="utf-8") as f:
        gap_data = json.load(f)

    # Handle both array format (direct gap_finder output) and object format
    # (full gap analysis report from the skill).
    if isinstance(gap_data, list):
        keywords = gap_data
    elif isinstance(gap_data, dict):
        keywords = gap_data.get("keywords", [])
    else:
        print("ERROR: Unexpected JSON format in input file.", file=sys.stderr)
        sys.exit(1)

    if not keywords:
        print("No keywords found in the input file.", file=sys.stderr)
        sys.exit(1)

    # Sort by priority_score and take top N.
    keywords_sorted = sorted(
        keywords,
        key=lambda k: k.get("priority_score", 0),
        reverse=True,
    )[:args.top_n]

    print(f"Loaded {len(keywords)} keywords from {input_path}.")
    print(f"Processing top {len(keywords_sorted)} by priority score.")

    # Set up output directory.
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    today_stamp = datetime.now().strftime("%Y-%m-%d")

    # Load competitor data if provided.
    competitor_data = None
    if args.competitor_data_path:
        cd_path = Path(args.competitor_data_path)
        if not cd_path.exists():
            print(
                f"ERROR: Competitor data file not found: {cd_path}",
                file=sys.stderr,
            )
            sys.exit(1)

        with open(cd_path, "r", encoding="utf-8") as f:
            raw_cd = json.load(f)

        # The competitor data can be structured in several ways:
        # 1. A dict keyed by keyword: {"keyword1": {competitors: [...]}, ...}
        # 2. A list of keyword objects with "keyword" field (agent output format).
        # 3. A dict with a "keywords" key containing one of the above.
        if isinstance(raw_cd, dict):
            if "keywords" in raw_cd:
                inner = raw_cd["keywords"]
                if isinstance(inner, dict):
                    competitor_data = inner
                elif isinstance(inner, list):
                    competitor_data = {item["keyword"]: item for item in inner if "keyword" in item}
                else:
                    competitor_data = {}
            else:
                # Assume dict keyed by keyword.
                competitor_data = raw_cd
        elif isinstance(raw_cd, list):
            competitor_data = {item["keyword"]: item for item in raw_cd if "keyword" in item}
        else:
            print(
                "WARNING: Unexpected competitor data format. Proceeding in template mode.",
                file=sys.stderr,
            )

        if competitor_data:
            print(f"Loaded competitor data for {len(competitor_data)} keywords.")

    if competitor_data is None:
        # Template mode: generate template for the competitor-scout agent.
        template = generate_scout_template(keywords_sorted)
        template_path = str(output_dir / f"competitor-scout-template-{today_stamp}.json")
        with open(template_path, "w", encoding="utf-8") as f:
            json.dump(template, f, indent=2, ensure_ascii=False)
        print(f"\nNo competitor data provided. Generated scout template:")
        print(f"  {template_path}")
        print(
            f"\nNext steps:\n"
            f"  1. Dispatch the competitor-scout agent with the template.\n"
            f"  2. Save the agent's output as a JSON file.\n"
            f"  3. Re-run: python scripts/competitor_intel.py \\\n"
            f"       --input {args.input_path} \\\n"
            f"       --competitor-data <agent-output>.json"
        )
        return

    # Enrichment mode: process competitor data.
    results = []
    for entry in keywords_sorted:
        enriched = enrich_keyword(entry, competitor_data)
        results.append(enriched)

    # Summary.
    threat_counts = defaultdict(int)
    for r in results:
        threat_counts[r.get("threat_level", "UNASSESSED")] += 1

    print(f"\nThreat classification summary:")
    for level in ("HIGH", "MEDIUM", "LOW", "UNASSESSED"):
        count = threat_counts.get(level, 0)
        if count > 0:
            print(f"  {level}: {count}")

    # Output reports.
    json_path = str(output_dir / f"competitive-{today_stamp}.json")
    md_path = str(output_dir / f"competitive-{today_stamp}.md")

    generate_json_report(results, json_path)
    generate_markdown_report(results, md_path)

    print(f"\nDone. {len(results)} keywords analyzed.")


if __name__ == "__main__":
    main()
