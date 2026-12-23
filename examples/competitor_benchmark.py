"""
Competitor Benchmarking Script for Instagram Data Analysts.

Compares multiple public Instagram handles side-by-side on:
- Followers, Following, Total Media Count
- Avg Likes, Avg Comments, Avg Engagement Rate %
- Avg Reel Plays (from recent Reels)
Exports ./out/competitor_benchmark.csv and ./out/competitor_benchmark.md
"""

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.skyroute_client import SkyRouteAnalyticsClient


def benchmark_handles(handles: list[str], out_dir: Path = Path("out")) -> None:
    client = SkyRouteAnalyticsClient()
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []

    for raw in handles:
        handle = raw.lstrip("@")
        user_id = client.get_user_id(handle)
        profile = client.get_profile_hover(user_id)
        posts_data = client.get_user_posts(handle)
        reels_data = client.get_user_reels(user_id)

        followers = int(profile.get("followers_count") or 0)
        posts = posts_data.get("posts") or []
        reels = reels_data.get("reels") or []

        avg_likes = sum(int(p.get("like_count") or 0) for p in posts) / len(posts) if posts else 0.0
        avg_comments = sum(int(p.get("comment_count") or 0) for p in posts) / len(posts) if posts else 0.0
        avg_er = ((avg_likes + avg_comments) / followers * 100.0) if followers > 0 else 0.0
        avg_reel_plays = sum(int(r.get("play_count") or 0) for r in reels) / len(reels) if reels else 0.0

        rows.append(
            {
                "username": f"@{handle}",
                "followers": followers,
                "media_count": int(profile.get("media_count") or 0),
                "avg_likes": round(avg_likes, 1),
                "avg_comments": round(avg_comments, 1),
                "avg_engagement_rate_pct": round(avg_er, 3),
                "avg_reel_plays": round(avg_reel_plays, 1),
            }
        )

    csv_path = out_dir / "competitor_benchmark.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    md_lines = [
        "# Instagram Competitor Benchmark",
        "",
        "| Handle | Followers | Total Posts | Avg Likes | Avg Comments | Avg ER% | Avg Reel Plays |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['username']} | {r['followers']:,} | {r['media_count']:,} | "
            f"{r['avg_likes']:,.0f} | {r['avg_comments']:,.0f} | "
            f"{r['avg_engagement_rate_pct']:.3f}% | {r['avg_reel_plays']:,.0f} |"
        )

    md_path = out_dir / "competitor_benchmark.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("\n".join(md_lines))
    print(f"\nSaved: {csv_path} and {md_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark multiple Instagram accounts side-by-side.")
    parser.add_argument("handles", nargs="+", help="Instagram handles (e.g. nike adidas puma)")
    args = parser.parse_args()
    benchmark_handles(args.handles)
