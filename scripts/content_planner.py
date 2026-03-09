#!/usr/bin/env python3
"""
content_planner.py — Combine gap analysis and competitive intelligence data
to produce a prioritized weekly content plan with opportunity scoring.

Sits at the end of the pipeline:
  gap_finder.py -> competitor_intel.py -> content_planner.py

For each keyword, computes an opportunity score based on impressions, position
proximity, threat level, and search intent.  Selects the top 4 opportunities
for a weekly plan and generates content briefs.

Usage:
    python scripts/content_planner.py \
        --gap-report reports/gap-analysis-2026-03-09.json \
        --competitive-report reports/competitive-2026-03-09.json \
        --brand-voice brand-voice.md \
        --output-dir reports/
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

WEEKLY_PLAN_SIZE = 4  # Number of keywords to include in the weekly plan.

# Position proximity factors (mirrors gap_finder.py / competitor_intel.py).
POSITION_PROXIMITY = {
    (5, 7): 1.0,
    (8, 10): 0.8,
    (11, 14): 0.6,
    (15, 17): 0.4,
    (18, 20): 0.2,
}

# Threat level multipliers for opportunity scoring.
THREAT_MULTIPLIER = {
    "LOW": 1.3,
    "MEDIUM": 1.0,
    "HIGH": 0.5,
    "UNASSESSED": 0.8,
}

# Intent boost multipliers — Commercial Investigation and Transactional
# keywords convert at higher rates, making them more valuable targets.
INTENT_BOOST = {
    "Commercial Investigation": 1.4,
    "Transactional": 1.3,
    "Informational": 1.0,
    "Navigational": 0.3,  # Rarely actionable for non-brand sites.
}

# ---------------------------------------------------------------------------
# Intent Classification
# ---------------------------------------------------------------------------

# Keyword signal patterns for intent classification.
# Checked in priority order: Navigational is skipped because gap analysis
# already filters brand queries.  Transactional > Commercial > Informational.

TRANSACTIONAL_PATTERNS = [
    r"\bbuy\b",
    r"\bprice\b",
    r"\bpricing\b",
    r"\bdiscount\b",
    r"\bcoupon\b",
    r"\bdeal\b",
    r"\borders?\b",
    r"\bfree trial\b",
    r"\bsign up\b",
    r"\bsubscription\b",
    r"\bdownload\b",
    r"\bcheap\b",
    r"\bfor sale\b",
    r"\bnear me\b",
]

COMMERCIAL_PATTERNS = [
    r"\bbest\b",
    r"\bvs\b",
    r"\bversus\b",
    r"\breview\b",
    r"\breviews\b",
    r"\bcomparison\b",
    r"\bcompare\b",
    r"\balternatives?\b",
    r"\btop \d+\b",
    r"\btop\b",
    r"\bpros and cons\b",
    r"\bis .+ worth\b",
]

INFORMATIONAL_PATTERNS = [
    r"\bhow to\b",
    r"\bwhat is\b",
    r"\bwhat are\b",
    r"\bwhy does\b",
    r"\bwhy do\b",
    r"\bguide\b",
    r"\btutorial\b",
    r"\bexplained\b",
    r"\bexamples?\b",
    r"\bdefinition\b",
    r"\bdifference between\b",
    r"\btips for\b",
    r"\btips\b",
]


def classify_intent(keyword: str) -> str:
    """Classify a keyword's search intent from signal patterns.

    Follows the decision process from intent-classification.md:
    1. Check transactional signals first.
    2. Check commercial investigation signals.
    3. Default to informational.

    Navigational detection is skipped because gap analysis already
    filters out brand-specific queries.
    """
    kw_lower = keyword.lower()

    for pattern in TRANSACTIONAL_PATTERNS:
        if re.search(pattern, kw_lower):
            return "Transactional"

    for pattern in COMMERCIAL_PATTERNS:
        if re.search(pattern, kw_lower):
            return "Commercial Investigation"

    for pattern in INFORMATIONAL_PATTERNS:
        if re.search(pattern, kw_lower):
            return "Informational"

    # Default: informational (60-70% of all search queries).
    return "Informational"


# ---------------------------------------------------------------------------
# Opportunity Scoring
# ---------------------------------------------------------------------------


def _position_proximity_factor(position: float) -> float:
    """Return the position proximity scoring factor."""
    pos_int = int(round(position))
    for (lo, hi), factor in POSITION_PROXIMITY.items():
        if lo <= pos_int <= hi:
            return factor
    return 0.2  # Fallback for positions outside mapped range.


def compute_opportunity_score(keyword_entry: dict) -> float:
    """Compute the opportunity score for a keyword.

    Formula:
        base  = impressions * position_proximity_factor
        score = base * threat_multiplier * intent_boost

    Higher scores indicate better content opportunities.
    """
    impressions = keyword_entry.get("impressions", 0)
    position = keyword_entry.get("position", 20)
    threat_level = keyword_entry.get("threat_level", "UNASSESSED")
    intent = keyword_entry.get("intent", "Informational")

    base = impressions * _position_proximity_factor(position)
    threat_mult = THREAT_MULTIPLIER.get(threat_level, 0.8)
    intent_mult = INTENT_BOOST.get(intent, 1.0)

    return round(base * threat_mult * intent_mult, 1)


# ---------------------------------------------------------------------------
# Brand Voice Filtering
# ---------------------------------------------------------------------------


def load_brand_voice(path: str) -> dict:
    """Parse brand-voice.md and extract relevant sections.

    Returns a dict with keys:
        topics_we_own:  list of topic strings
        topics_we_avoid: list of topic strings
        raw_text:       the full file text
    """
    text = Path(path).read_text(encoding="utf-8")
    result = {
        "topics_we_own": [],
        "topics_we_avoid": [],
        "raw_text": text,
    }

    # Extract "Topics We Own" section.
    own_match = re.search(
        r"#+\s*Topics\s+We\s+Own\s*\n(.*?)(?=\n#+\s|\Z)",
        text,
        re.IGNORECASE | re.DOTALL,
    )
    if own_match:
        section = own_match.group(1)
        # Parse bullet list items.
        result["topics_we_own"] = [
            line.strip().lstrip("-*").strip()
            for line in section.strip().splitlines()
            if line.strip() and line.strip()[0] in "-*"
        ]

    # Extract "Topics We Avoid" section.
    avoid_match = re.search(
        r"#+\s*Topics\s+We\s+Avoid\s*\n(.*?)(?=\n#+\s|\Z)",
        text,
        re.IGNORECASE | re.DOTALL,
    )
    if avoid_match:
        section = avoid_match.group(1)
        result["topics_we_avoid"] = [
            line.strip().lstrip("-*").strip()
            for line in section.strip().splitlines()
            if line.strip() and line.strip()[0] in "-*"
        ]

    return result


def keyword_aligns_with_brand(keyword: str, brand_voice: dict) -> bool:
    """Check whether a keyword aligns with brand topics.

    A keyword passes if:
    1. It does NOT match any "Topics We Avoid" entries.
    2. AND either "Topics We Own" is empty (no filter) or the keyword
       contains at least one word from a "Topics We Own" entry.

    Matching is case-insensitive and uses partial word matching to
    handle morphological variants (e.g., "automate" matches "automation").
    """
    kw_lower = keyword.lower()

    # Check avoidance topics.
    for topic in brand_voice.get("topics_we_avoid", []):
        topic_words = topic.lower().split()
        for word in topic_words:
            if len(word) > 3 and word in kw_lower:
                return False

    # Check owned topics.
    owned = brand_voice.get("topics_we_own", [])
    if not owned:
        return True  # No filter — everything passes.

    for topic in owned:
        topic_words = topic.lower().split()
        for word in topic_words:
            if len(word) > 3 and word in kw_lower:
                return True

    return False


# ---------------------------------------------------------------------------
# Content Brief Generation
# ---------------------------------------------------------------------------

# Intent-to-content mapping (from intent-classification.md).
CONTENT_FORMAT_MAP = {
    "Informational": {
        "format": "Blog post / How-to guide",
        "word_count_range": "1,500-3,000",
        "schema": "Article, HowTo, FAQPage",
    },
    "Commercial Investigation": {
        "format": "Comparison post / Roundup review",
        "word_count_range": "2,000-4,000",
        "schema": "Product, Review",
    },
    "Transactional": {
        "format": "Landing page / Product page",
        "word_count_range": "500-1,500",
        "schema": "Product, LocalBusiness",
    },
    "Navigational": {
        "format": "Feature page / Support page",
        "word_count_range": "Varies",
        "schema": "Organization, WebSite",
    },
}


def generate_article_title(keyword: str, intent: str) -> str:
    """Generate an SEO-optimized article title with front-loaded keyword.

    The keyword appears at or near the start of the title.  The suffix
    varies by intent to maximize CTR.
    """
    # Capitalize each word for title case.
    kw_title = keyword.strip().title()
    year = datetime.now().year

    if intent == "Commercial Investigation":
        # "Best X" pattern or "X: Complete Comparison Guide".
        if keyword.lower().startswith("best "):
            return f"{kw_title} in {year}: Expert Picks and Reviews"
        if "vs" in keyword.lower():
            return f"{kw_title}: Which Is Right for You in {year}?"
        return f"{kw_title}: A Complete Comparison Guide ({year})"

    if intent == "Transactional":
        if "price" in keyword.lower() or "pricing" in keyword.lower():
            return f"{kw_title}: Plans, Costs, and What to Expect ({year})"
        return f"{kw_title}: Get Started Today"

    # Default: informational.
    if "how to" in keyword.lower():
        return f"{kw_title}: A Step-by-Step Guide ({year})"
    if "what is" in keyword.lower():
        return f"{kw_title}: Everything You Need to Know"
    return f"{kw_title}: The Complete Guide ({year})"


def generate_key_points(keyword: str, intent: str, entry: dict) -> list[str]:
    """Generate recommended key points for the content brief.

    Uses keyword, intent, diagnosis, and win factors to produce
    actionable guidance.
    """
    points = []

    # Intent-driven structure points.
    if intent == "Informational":
        points.append(
            f"Open with a concise definition or direct answer to the query "
            f"in the first 100-150 words (target featured snippet)."
        )
        points.append(
            "Break the topic into scannable subsections with a clear heading hierarchy (H2/H3)."
        )
        points.append(
            "Include practical examples, screenshots, or step-by-step instructions."
        )
    elif intent == "Commercial Investigation":
        points.append(
            "Lead with a summary verdict or top pick for readers who want a quick answer."
        )
        points.append(
            "Include a comparison table with clear evaluation criteria."
        )
        points.append(
            "Add the current year to the title and H1 for freshness signals."
        )
        points.append(
            "Provide pros/cons for each option and a definitive recommendation."
        )
    elif intent == "Transactional":
        points.append(
            "Make pricing and availability immediately visible above the fold."
        )
        points.append(
            "Include trust signals: reviews, ratings, security badges, guarantees."
        )
        points.append(
            "Use clear, action-oriented CTAs throughout the page."
        )

    # Diagnosis-driven points.
    diagnosis = entry.get("diagnosis", "")
    if diagnosis == "NO_PAGE":
        points.append(
            f"Create a dedicated page targeting '{keyword}' — no strong page currently exists."
        )
    elif diagnosis == "WEAK_TITLE":
        points.append(
            f"Front-load '{keyword}' in the title tag (first 30 characters) "
            f"and write a compelling meta description under 160 characters."
        )
    elif diagnosis == "NEEDS_HUB":
        points.append(
            "Create a hub/pillar page and link all related spoke pages to and from it."
        )

    # Win factors from competitive analysis.
    win_factors = entry.get("win_factors", [])
    for factor in win_factors[:2]:  # Include top 2 win factors.
        points.append(f"Competitive advantage: {factor}")

    return points


def generate_content_brief(keyword: str, entry: dict) -> dict:
    """Generate a full content brief for a keyword.

    Returns a dict with title, format, word_count, key_points, intent,
    priority, schema, and opportunity_score.
    """
    intent = entry.get("intent", "Informational")
    opportunity_score = entry.get("opportunity_score", 0)

    format_info = CONTENT_FORMAT_MAP.get(intent, CONTENT_FORMAT_MAP["Informational"])

    title = generate_article_title(keyword, intent)
    key_points = generate_key_points(keyword, intent, entry)

    # Priority: top 2 by opportunity score get P1, rest get P2.
    # (Priority is assigned later in the pipeline based on rank.)
    brief = {
        "keyword": keyword,
        "suggested_title": title,
        "intent": intent,
        "recommended_format": format_info["format"],
        "target_word_count": format_info["word_count_range"],
        "schema_recommendation": format_info["schema"],
        "key_points": key_points,
        "opportunity_score": opportunity_score,
        "priority": "",  # Assigned after ranking.
        # Carry forward upstream data for reference.
        "position": entry.get("position"),
        "impressions": entry.get("impressions"),
        "threat_level": entry.get("threat_level", "UNASSESSED"),
        "diagnosis": entry.get("diagnosis", ""),
        "win_factors": entry.get("win_factors", []),
    }

    return brief


# ---------------------------------------------------------------------------
# Data Loading and Merging
# ---------------------------------------------------------------------------


def load_gap_report(path: str) -> list[dict]:
    """Load gap analysis JSON.

    Handles both array format (direct gap_finder.py output) and object
    format with a "keywords" key.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("keywords", [])

    print(f"ERROR: Unexpected format in gap report: {path}", file=sys.stderr)
    sys.exit(1)


def load_competitive_report(path: str) -> dict:
    """Load competitive intelligence JSON and index by keyword.

    Returns a dict keyed by keyword string.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # The competitive report is an object with a "keywords" array.
    if isinstance(data, dict):
        keywords_list = data.get("keywords", [])
        return {entry["keyword"]: entry for entry in keywords_list if "keyword" in entry}

    # If it's already a list, index by keyword.
    if isinstance(data, list):
        return {entry["keyword"]: entry for entry in data if "keyword" in entry}

    return {}


def merge_reports(gap_keywords: list[dict], competitive_index: dict) -> list[dict]:
    """Merge gap analysis and competitive intelligence data.

    Each keyword entry gets enriched with threat_level, win_factors,
    competitors, and displacement_strategy from the competitive report.
    """
    merged = []
    for entry in gap_keywords:
        keyword = entry["keyword"]
        enriched = dict(entry)

        comp_data = competitive_index.get(keyword, {})
        if comp_data:
            enriched["threat_level"] = comp_data.get("threat_level", "UNASSESSED")
            enriched["win_factors"] = comp_data.get("win_factors", [])
            enriched["competitors"] = comp_data.get("competitors", [])
            enriched["serp_features"] = comp_data.get("serp_features", [])
            enriched["displacement_strategy"] = comp_data.get("displacement_strategy")
            enriched["priority_score_weighted"] = comp_data.get(
                "priority_score_weighted", entry.get("priority_score", 0)
            )
        else:
            enriched.setdefault("threat_level", "UNASSESSED")
            enriched.setdefault("win_factors", [])
            enriched.setdefault("competitors", [])

        merged.append(enriched)

    return merged


# ---------------------------------------------------------------------------
# Output: JSON
# ---------------------------------------------------------------------------


def generate_json_output(plan: list[dict], output_path: str):
    """Write the content plan as a JSON file."""
    report = {
        "generated": datetime.now().strftime("%Y-%m-%d"),
        "plan_size": len(plan),
        "content_plan": plan,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"JSON content plan written to {output_path}")


# ---------------------------------------------------------------------------
# Output: Markdown
# ---------------------------------------------------------------------------


def generate_markdown_output(plan: list[dict], output_path: str, brand_voice_path: str | None):
    """Write the content plan as a human-readable Markdown file."""
    today = datetime.now().strftime("%Y-%m-%d")

    lines = []
    lines.append("# Weekly Content Plan")
    lines.append("")
    lines.append(f"**Generated:** {today}")
    lines.append(f"**Articles planned:** {len(plan)}")
    if brand_voice_path:
        lines.append(f"**Brand voice:** Applied ({brand_voice_path})")
    lines.append("")

    # Summary table.
    lines.append("## Plan Overview")
    lines.append("")
    lines.append("| Priority | Keyword | Intent | Threat | Opportunity Score |")
    lines.append("|----------|---------|--------|--------|-------------------|")
    for brief in plan:
        lines.append(
            f"| {brief['priority']} | {brief['keyword']} | "
            f"{brief['intent']} | {brief['threat_level']} | "
            f"{brief['opportunity_score']} |"
        )
    lines.append("")

    # Detailed briefs.
    lines.append("## Content Briefs")
    lines.append("")

    for i, brief in enumerate(plan, 1):
        lines.append(f"### {i}. {brief['keyword']}")
        lines.append("")
        lines.append(f"**Priority:** {brief['priority']}")
        lines.append(f"**Suggested Title:** {brief['suggested_title']}")
        lines.append(f"**Intent:** {brief['intent']}")
        lines.append(f"**Recommended Format:** {brief['recommended_format']}")
        lines.append(f"**Target Word Count:** {brief['target_word_count']}")
        lines.append(f"**Schema:** {brief['schema_recommendation']}")
        lines.append(f"**Opportunity Score:** {brief['opportunity_score']}")
        lines.append("")

        if brief.get("position") is not None:
            lines.append(f"**Current Position:** {brief['position']}")
        if brief.get("impressions") is not None:
            imp = brief["impressions"]
            lines.append(
                f"**Impressions (90d):** {imp:,}" if isinstance(imp, int) else f"**Impressions (90d):** {imp}"
            )
        lines.append(f"**Threat Level:** {brief['threat_level']}")
        if brief.get("diagnosis"):
            lines.append(f"**Diagnosis:** {brief['diagnosis']}")
        lines.append("")

        # Key points.
        lines.append("#### Key Points")
        lines.append("")
        for j, point in enumerate(brief.get("key_points", []), 1):
            lines.append(f"{j}. {point}")
        lines.append("")

        # Win factors.
        win_factors = brief.get("win_factors", [])
        if win_factors:
            lines.append("#### Competitive Win Factors")
            lines.append("")
            for factor in win_factors:
                lines.append(f"- {factor}")
            lines.append("")

        lines.append("---")
        lines.append("")

    # Methodology.
    lines.append("## Scoring Methodology")
    lines.append("")
    lines.append("**Opportunity Score** = `impressions * position_proximity * threat_multiplier * intent_boost`")
    lines.append("")
    lines.append("| Factor | Values |")
    lines.append("|--------|--------|")
    lines.append("| Position proximity | 5-7: 1.0, 8-10: 0.8, 11-14: 0.6, 15-17: 0.4, 18-20: 0.2 |")
    lines.append("| Threat multiplier | LOW: 1.3, MEDIUM: 1.0, HIGH: 0.5, UNASSESSED: 0.8 |")
    lines.append("| Intent boost | Commercial Investigation: 1.4, Transactional: 1.3, Informational: 1.0, Navigational: 0.3 |")
    lines.append("")
    lines.append("**Priority assignment:** Top 2 by opportunity score receive P1; remaining receive P2.")
    lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Markdown content plan written to {output_path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Combine gap analysis and competitive intelligence to produce "
            "a prioritized weekly content plan with content briefs."
        )
    )
    parser.add_argument(
        "--gap-report",
        required=True,
        dest="gap_report",
        help="Path to gap analysis JSON (from gap_finder.py)",
    )
    parser.add_argument(
        "--competitive-report",
        required=True,
        dest="competitive_report",
        help="Path to competitive intelligence JSON (from competitor_intel.py)",
    )
    parser.add_argument(
        "--brand-voice",
        default=None,
        dest="brand_voice",
        help="Optional path to brand-voice.md for topic alignment filtering",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        dest="output_dir",
        help="Output directory for the content plan (default: reports/)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # Validate input files.
    gap_path = Path(args.gap_report)
    comp_path = Path(args.competitive_report)

    if not gap_path.exists():
        print(f"ERROR: Gap report not found: {gap_path}", file=sys.stderr)
        sys.exit(1)
    if not comp_path.exists():
        print(f"ERROR: Competitive report not found: {comp_path}", file=sys.stderr)
        sys.exit(1)

    # Load and merge data.
    print(f"Loading gap report: {gap_path}")
    gap_keywords = load_gap_report(str(gap_path))
    print(f"  {len(gap_keywords)} keywords loaded.")

    print(f"Loading competitive report: {comp_path}")
    competitive_index = load_competitive_report(str(comp_path))
    print(f"  {len(competitive_index)} keywords with competitive data.")

    merged = merge_reports(gap_keywords, competitive_index)
    print(f"  {len(merged)} keywords merged.")

    # Classify intent for each keyword.
    for entry in merged:
        entry["intent"] = classify_intent(entry["keyword"])

    # Compute opportunity score.
    for entry in merged:
        entry["opportunity_score"] = compute_opportunity_score(entry)

    # Apply brand voice filter if provided.
    brand_voice = None
    brand_voice_path = args.brand_voice
    if brand_voice_path:
        bv_path = Path(brand_voice_path)
        if not bv_path.exists():
            print(
                f"WARNING: Brand voice file not found: {bv_path}. "
                f"Skipping brand alignment filter.",
                file=sys.stderr,
            )
            brand_voice_path = None
        else:
            print(f"Loading brand voice: {bv_path}")
            brand_voice = load_brand_voice(str(bv_path))
            owned = brand_voice.get("topics_we_own", [])
            avoided = brand_voice.get("topics_we_avoid", [])
            print(f"  Topics we own: {len(owned)}, Topics we avoid: {len(avoided)}")

            before = len(merged)
            merged = [
                entry for entry in merged
                if keyword_aligns_with_brand(entry["keyword"], brand_voice)
            ]
            filtered = before - len(merged)
            if filtered > 0:
                print(f"  {filtered} keywords filtered out by brand voice alignment.")

    # Sort by opportunity score and select top N.
    merged.sort(key=lambda e: e["opportunity_score"], reverse=True)
    selected = merged[:WEEKLY_PLAN_SIZE]

    if not selected:
        print("No keywords available for the content plan.", file=sys.stderr)
        sys.exit(1)

    print(f"\nTop {len(selected)} keywords selected for weekly plan:")
    for entry in selected:
        print(
            f"  {entry['keyword']}: score={entry['opportunity_score']}, "
            f"intent={entry['intent']}, threat={entry.get('threat_level', 'N/A')}"
        )

    # Generate content briefs.
    plan = []
    for rank, entry in enumerate(selected, 1):
        brief = generate_content_brief(entry["keyword"], entry)
        # Assign priority: top 2 get P1, rest get P2.
        brief["priority"] = "P1" if rank <= 2 else "P2"
        plan.append(brief)

    # Output.
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    today_stamp = datetime.now().strftime("%Y-%m-%d")

    json_path = str(output_dir / f"content-plan-{today_stamp}.json")
    md_path = str(output_dir / f"content-plan-{today_stamp}.md")

    generate_json_output(plan, json_path)
    generate_markdown_output(plan, md_path, brand_voice_path)

    print(f"\nDone. Weekly content plan with {len(plan)} articles generated.")


if __name__ == "__main__":
    main()
