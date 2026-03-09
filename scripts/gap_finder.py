#!/usr/bin/env python3
"""
gap_finder.py — Fetch GSC search analytics data, filter to the gap zone
(positions 5-20), apply diagnostic heuristics, and output scored results.

Called by the seo-gap-analysis skill via Bash.

Usage:
    python scripts/gap_finder.py \
        --site "https://example.com" \
        --days 90 \
        --min-position 5 \
        --max-position 20 \
        --min-impressions 10 \
        --output gap_raw.json
"""

import argparse
import json
import os
import pickle
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]
GSC_API_SERVICE = "searchconsole"
GSC_API_VERSION = "v1"
GSC_ROW_LIMIT = 25000

# Expected CTR by position bracket (rough industry benchmarks).
# Used to detect anomalously low CTR that signals NO_PAGE or WEAK_TITLE.
EXPECTED_CTR = {
    (1, 1): 0.30,
    (2, 2): 0.15,
    (3, 3): 0.10,
    (4, 4): 0.07,
    (5, 7): 0.04,
    (8, 10): 0.025,
    (11, 14): 0.015,
    (15, 17): 0.008,
    (18, 20): 0.005,
}

# Position proximity factors for priority scoring.
# Closer to position 5 = higher factor.
POSITION_PROXIMITY = {
    (5, 7): 1.0,
    (8, 10): 0.8,
    (11, 14): 0.6,
    (15, 17): 0.4,
    (18, 20): 0.2,
}


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------


def authenticate(credentials_path: str, token_path: str):
    """Authenticate with Google Search Console via OAuth 2.0.

    Looks for an existing token.pickle; if absent or expired, runs the
    OAuth flow using credentials.json and stores the resulting token.
    """
    creds = None

    if os.path.exists(token_path):
        with open(token_path, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                print(
                    f"ERROR: credentials.json not found at {credentials_path}",
                    file=sys.stderr,
                )
                print(
                    "Download OAuth client credentials from Google Cloud Console "
                    "and place the file at the project root.",
                    file=sys.stderr,
                )
                sys.exit(1)

            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_path, SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(token_path, "wb") as f:
            pickle.dump(creds, f)

    return build(GSC_API_SERVICE, GSC_API_VERSION, credentials=creds)


# ---------------------------------------------------------------------------
# GSC Data Fetch
# ---------------------------------------------------------------------------


def fetch_search_analytics(service, site_url: str, start_date: str, end_date: str):
    """Query GSC Search Analytics API for keyword-level data.

    Returns rows with keys, clicks, impressions, ctr, and position
    broken down by query and page.
    """
    all_rows = []
    start_row = 0

    while True:
        request_body = {
            "startDate": start_date,
            "endDate": end_date,
            "dimensions": ["query", "page"],
            "rowLimit": GSC_ROW_LIMIT,
            "startRow": start_row,
        }

        response = (
            service.searchanalytics()
            .query(siteUrl=site_url, body=request_body)
            .execute()
        )

        rows = response.get("rows", [])
        if not rows:
            break

        all_rows.extend(rows)
        start_row += len(rows)

        # GSC caps at 25,000 rows per request; paginate if needed.
        if len(rows) < GSC_ROW_LIMIT:
            break

    return all_rows


# ---------------------------------------------------------------------------
# Gap Zone Filtering
# ---------------------------------------------------------------------------


def filter_gap_zone(rows, min_position: float, max_position: float, min_impressions: int):
    """Filter GSC rows to the gap zone and minimum impression threshold.

    Each row is transformed into a flat dict with standard field names.
    When a keyword appears on multiple pages, keep only the row with the
    highest impressions (the primary ranking URL).
    """
    # Deduplicate: keep the best-performing URL per keyword.
    best_by_keyword = {}

    for row in rows:
        keys = row.get("keys", [])
        if len(keys) < 2:
            continue

        keyword = keys[0]
        url = keys[1]
        position = row.get("position", 0)
        impressions = row.get("impressions", 0)
        clicks = row.get("clicks", 0)
        ctr = row.get("ctr", 0.0)

        if not (min_position <= position <= max_position):
            continue
        if impressions < min_impressions:
            continue

        entry = {
            "keyword": keyword,
            "url": url,
            "position": round(position, 1),
            "impressions": impressions,
            "clicks": clicks,
            "ctr": round(ctr, 4),
        }

        existing = best_by_keyword.get(keyword)
        if existing is None or impressions > existing["impressions"]:
            best_by_keyword[keyword] = entry

    # Sort by impressions descending.
    results = sorted(best_by_keyword.values(), key=lambda r: r["impressions"], reverse=True)
    return results


# ---------------------------------------------------------------------------
# Diagnosis Heuristics
# ---------------------------------------------------------------------------


def _expected_ctr_for_position(position: float) -> float:
    """Return the expected CTR benchmark for a given position."""
    pos_int = int(round(position))
    for (lo, hi), ctr in EXPECTED_CTR.items():
        if lo <= pos_int <= hi:
            return ctr
    return 0.005  # fallback for positions outside mapped range


def _position_proximity_factor(position: float) -> float:
    """Return the position proximity scoring factor."""
    pos_int = int(round(position))
    for (lo, hi), factor in POSITION_PROXIMITY.items():
        if lo <= pos_int <= hi:
            return factor
    return 0.2  # fallback for positions outside mapped range


def diagnose_keywords(entries: list[dict]) -> list[dict]:
    """Apply gap zone diagnosis heuristics to each keyword entry.

    Heuristics applied:
    - NO_PAGE:      Very low CTR relative to expected CTR for position.
    - WEAK_TITLE:   Decent impressions but CTR below average for position.
    - NEEDS_HUB:    Detected at the cluster level (see identify_hub_candidates).
    - NO_INTERNAL_LINKS / STRUCTURAL_ISSUE: Flagged for manual review since
      these require page-level crawl data the script cannot access.

    Returns entries with 'diagnosis' and 'priority_score' fields added.
    """
    if not entries:
        return entries

    # Compute the dataset's median CTR per position bracket to use as a
    # secondary benchmark alongside the global expected-CTR table.
    bracket_ctrs = defaultdict(list)
    for entry in entries:
        pos_int = int(round(entry["position"]))
        for lo, hi in EXPECTED_CTR:
            if lo <= pos_int <= hi:
                bracket_ctrs[(lo, hi)].append(entry["ctr"])
                break

    bracket_medians = {}
    for bracket, ctrs in bracket_ctrs.items():
        bracket_medians[bracket] = statistics.median(ctrs) if ctrs else 0.0

    for entry in entries:
        position = entry["position"]
        ctr = entry["ctr"]
        expected = _expected_ctr_for_position(position)

        # Determine which bracket the keyword falls into.
        pos_int = int(round(position))
        dataset_median = 0.0
        for (lo, hi), med in bracket_medians.items():
            if lo <= pos_int <= hi:
                dataset_median = med
                break

        # --- NO_PAGE ---
        # Very low CTR suggests no dedicated page exists; a tangential page
        # is capturing some impressions but not converting to clicks.
        if ctr < expected * 0.3:
            entry["diagnosis"] = "NO_PAGE"

        # --- WEAK_TITLE ---
        # CTR is below expected but not drastically so. The page exists but
        # the title/description is not compelling enough.
        elif ctr < min(expected * 0.7, dataset_median * 0.9) if dataset_median > 0 else ctr < expected * 0.7:
            entry["diagnosis"] = "WEAK_TITLE"

        # --- Flags for manual review ---
        # NO_INTERNAL_LINKS and STRUCTURAL_ISSUE require crawl data or
        # page-level analysis that this script cannot perform. Mark keywords
        # where CTR is reasonable but position is stagnant as UNCLASSIFIED
        # so the skill can triage them.
        else:
            entry["diagnosis"] = "UNCLASSIFIED"

        # Priority score: impressions * position_proximity_factor.
        # Threat discount is not applied here (requires competitor analysis).
        proximity = _position_proximity_factor(position)
        entry["priority_score"] = round(entry["impressions"] * proximity, 1)

    return entries


def identify_hub_candidates(entries: list[dict], threshold: int = 3) -> list[dict]:
    """Detect NEEDS_HUB clusters: groups of related keywords sharing a URL
    prefix or common word stems, all sitting in the gap zone.

    When three or more keywords share a common URL path (same directory) and
    none has a strong CTR, reclassify them as NEEDS_HUB.
    """
    # Group by URL directory (one level up from the page).
    url_groups = defaultdict(list)
    for entry in entries:
        url = entry.get("url", "")
        # Extract the directory: everything up to the last slash.
        if "/" in url:
            parts = url.rstrip("/").rsplit("/", 1)
            directory = parts[0] if len(parts) > 1 else url
        else:
            directory = url
        url_groups[directory].append(entry)

    # Also group by shared 2-gram prefixes in keywords for semantic clustering.
    bigram_groups = defaultdict(list)
    for entry in entries:
        words = entry["keyword"].lower().split()
        if len(words) >= 2:
            bigram = " ".join(words[:2])
            bigram_groups[bigram].append(entry)

    # Mark clusters that meet the threshold.
    hub_keywords = set()

    for directory, group in url_groups.items():
        if len(group) >= threshold:
            for entry in group:
                hub_keywords.add(entry["keyword"])

    for bigram, group in bigram_groups.items():
        if len(group) >= threshold:
            for entry in group:
                hub_keywords.add(entry["keyword"])

    # Reclassify matched keywords, but only if they were UNCLASSIFIED
    # (don't override a more specific diagnosis like NO_PAGE).
    for entry in entries:
        if entry["keyword"] in hub_keywords and entry["diagnosis"] == "UNCLASSIFIED":
            entry["diagnosis"] = "NEEDS_HUB"

    return entries


# ---------------------------------------------------------------------------
# Output Generation
# ---------------------------------------------------------------------------


def generate_json_report(entries: list[dict], output_path: str):
    """Write the gap analysis results as a JSON array."""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
    print(f"JSON report written to {output_path}")


def generate_markdown_report(entries: list[dict], output_path: str, site_url: str, days: int):
    """Write a Markdown report with the top 10 opportunities and diagnosis cards."""
    today = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

    total_impressions = sum(e["impressions"] for e in entries)
    total_clicks = sum(e["clicks"] for e in entries)

    # Diagnosis distribution.
    diagnosis_counts = defaultdict(int)
    for e in entries:
        diagnosis_counts[e["diagnosis"]] += 1

    # Top 10 by priority score.
    top_10 = sorted(entries, key=lambda e: e["priority_score"], reverse=True)[:10]

    lines = []
    lines.append(f"# Gap Analysis Report")
    lines.append("")
    lines.append(f"**Site:** {site_url}")
    lines.append(f"**Period:** {start_date} to {today} ({days} days)")
    lines.append(f"**Total gap zone keywords:** {len(entries)}")
    lines.append(f"**Total impressions:** {total_impressions:,}")
    lines.append(f"**Total clicks:** {total_clicks:,}")
    lines.append("")

    # Diagnosis summary.
    lines.append("## Diagnosis Distribution")
    lines.append("")
    lines.append("| Diagnosis | Count |")
    lines.append("|-----------|-------|")
    for diag, count in sorted(diagnosis_counts.items(), key=lambda x: x[1], reverse=True):
        lines.append(f"| {diag} | {count} |")
    lines.append("")

    # Top 10 opportunities.
    lines.append("## Top 10 Opportunities")
    lines.append("")

    for i, entry in enumerate(top_10, 1):
        lines.append(f"### {i}. {entry['keyword']}")
        lines.append("")
        lines.append(f"- **Position:** {entry['position']}")
        lines.append(f"- **Impressions:** {entry['impressions']:,}")
        lines.append(f"- **Clicks:** {entry['clicks']:,}")
        lines.append(f"- **CTR:** {entry['ctr']:.2%}")
        lines.append(f"- **URL:** {entry['url']}")
        lines.append(f"- **Diagnosis:** `{entry['diagnosis']}`")
        lines.append(f"- **Priority Score:** {entry['priority_score']}")
        lines.append("")

        # Diagnosis card with actionable guidance.
        diag = entry["diagnosis"]
        if diag == "NO_PAGE":
            lines.append(
                "> **Action:** Create a dedicated page targeting this keyword. "
                "The current ranking URL targets a different topic."
            )
        elif diag == "WEAK_TITLE":
            lines.append(
                "> **Action:** Rewrite the title tag to front-load this keyword. "
                "Write a compelling meta description. Keep the title under 60 characters."
            )
        elif diag == "NEEDS_HUB":
            lines.append(
                "> **Action:** Create a hub/pillar page connecting related content. "
                "Link all spoke pages to and from the hub."
            )
        elif diag == "NO_INTERNAL_LINKS":
            lines.append(
                "> **Action:** Add 3-5 internal links from topically related pages. "
                "Use the target keyword or close variants as anchor text."
            )
        elif diag == "STRUCTURAL_ISSUE":
            lines.append(
                "> **Action:** Run a technical audit on this URL. Check Core Web Vitals, "
                "canonicalization, mobile rendering, and structured data."
            )
        else:
            lines.append(
                "> **Action:** Manual review needed. Inspect the ranking URL, title, "
                "link profile, and keyword cluster to assign a diagnosis."
            )
        lines.append("")

    # Full dataset table.
    lines.append("## Full Dataset")
    lines.append("")
    lines.append("| Keyword | Position | Impressions | Clicks | CTR | Diagnosis | Score |")
    lines.append("|---------|----------|-------------|--------|-----|-----------|-------|")
    for entry in sorted(entries, key=lambda e: e["priority_score"], reverse=True):
        lines.append(
            f"| {entry['keyword']} | {entry['position']} | "
            f"{entry['impressions']:,} | {entry['clicks']:,} | "
            f"{entry['ctr']:.2%} | {entry['diagnosis']} | "
            f"{entry['priority_score']} |"
        )
    lines.append("")

    # Methodology.
    lines.append("## Methodology")
    lines.append("")
    lines.append(f"- **Data source:** Google Search Console API")
    lines.append(f"- **Date range:** {start_date} to {today} ({days} days)")
    lines.append(f"- **Gap zone:** Positions 5-20")
    lines.append(f"- **Diagnosis framework:** 5-diagnosis model (NO_PAGE, WEAK_TITLE, NEEDS_HUB, NO_INTERNAL_LINKS, STRUCTURAL_ISSUE)")
    lines.append(f"- **Scoring:** `impressions * position_proximity_factor` (threat discount applied after competitor analysis)")
    lines.append("")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Markdown report written to {output_path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fetch GSC data, filter to gap zone, diagnose, and score opportunities."
    )
    parser.add_argument(
        "--site", "--site-url",
        required=True,
        dest="site_url",
        help="GSC site property URL (e.g. https://example.com or sc-domain:example.com)",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="Number of days of data to fetch (default: 90)",
    )
    parser.add_argument(
        "--min-position",
        type=float,
        default=5,
        help="Minimum position for gap zone (default: 5)",
    )
    parser.add_argument(
        "--max-position",
        type=float,
        default=20,
        help="Maximum position for gap zone (default: 20)",
    )
    parser.add_argument(
        "--min-impressions",
        type=int,
        default=10,
        help="Minimum impressions threshold to filter noise (default: 10)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output JSON file path (default: reports/gap-analysis-YYYY-MM-DD.json)",
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        help="Output directory for reports (default: reports/)",
    )
    parser.add_argument(
        "--credentials",
        default=None,
        help="Path to credentials.json (default: project root)",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="Path to token.pickle (default: project root)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # Resolve paths relative to this script's parent directory (project root
    # when invoked as scripts/gap_finder.py from the repo root).
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent

    credentials_path = args.credentials or str(project_root / "credentials.json")
    token_path = args.token or str(project_root / "token.pickle")

    # Date range.
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=args.days)).strftime("%Y-%m-%d")
    today_stamp = datetime.now().strftime("%Y-%m-%d")

    # Output paths.
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.output:
        json_path = args.output
        # Derive markdown path from json path.
        md_path = str(Path(json_path).with_suffix(".md"))
    else:
        json_path = str(output_dir / f"gap-analysis-{today_stamp}.json")
        md_path = str(output_dir / f"gap-analysis-{today_stamp}.md")

    # Authenticate.
    print(f"Authenticating with Google Search Console...")
    service = authenticate(credentials_path, token_path)

    # Fetch data.
    print(f"Fetching search analytics for {args.site_url} ({start_date} to {end_date})...")
    rows = fetch_search_analytics(service, args.site_url, start_date, end_date)
    print(f"Fetched {len(rows)} total rows from GSC.")

    # Filter to gap zone.
    entries = filter_gap_zone(rows, args.min_position, args.max_position, args.min_impressions)
    print(f"Filtered to {len(entries)} gap zone keywords (positions {args.min_position}-{args.max_position}, min {args.min_impressions} impressions).")

    if not entries:
        print("No keywords found in the gap zone. Consider expanding the date range or lowering --min-impressions.")
        # Write empty reports.
        generate_json_report([], json_path)
        generate_markdown_report([], md_path, args.site_url, args.days)
        return

    # Diagnose.
    print("Applying gap zone diagnosis heuristics...")
    entries = diagnose_keywords(entries)
    entries = identify_hub_candidates(entries)

    # Summary.
    diagnosis_counts = defaultdict(int)
    for e in entries:
        diagnosis_counts[e["diagnosis"]] += 1

    print(f"\nDiagnosis summary:")
    for diag, count in sorted(diagnosis_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {diag}: {count}")

    print(f"\nTop 5 by priority score:")
    top_5 = sorted(entries, key=lambda e: e["priority_score"], reverse=True)[:5]
    for e in top_5:
        print(f"  {e['keyword']}: position={e['position']}, impressions={e['impressions']}, score={e['priority_score']}, diagnosis={e['diagnosis']}")

    # Output.
    generate_json_report(entries, json_path)
    generate_markdown_report(entries, md_path, args.site_url, args.days)

    print(f"\nDone. {len(entries)} gap zone keywords processed.")


if __name__ == "__main__":
    main()
