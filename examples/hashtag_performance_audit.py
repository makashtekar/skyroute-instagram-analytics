"""
Hashtag Performance Audit Script.

Fetches recent/top posts for any hashtag via /v1/search_hashtag.php,
ranks them by total interactions (likes + comments), and exports CSV.
"""

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.skyroute_client import SkyRouteAnalyticsClient


def audit_hashtag(hashtag: str, out_dir: Path = Path("out")) -> None:
    client = SkyRouteAnalyticsClient()
    tag = hashtag.lstrip("#")
    out_dir.mkdir(parents=True, exist_ok=True)

    data = client.search_hashtag(tag)
    posts = data.get("posts") or []

    rows = []
    for p in posts:
        likes = int(p.get("like_count") or 0)
        comments = int(p.get("comment_count") or 0)
        rows.append(
            {
                "code": p.get("code"),
                "url": f"https://www.instagram.com/p/{p.get('code')}/",
                "media_type": p.get("media_type"),
                "like_count": likes,
                "comment_count": comments,
                "total_interactions": likes + comments,
                "caption_preview": (p.get("caption") or "").replace("\n", " ").strip()[:100],
            }
        )

    rows.sort(key=lambda r: r["total_interactions"], reverse=True)
    csv_path = out_dir / f"hashtag_{tag}.csv"
    if rows:
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(f"Hashtag #{tag}: {len(rows)} posts ranked by interactions -> {csv_path}")
    for r in rows[:5]:
        print(f"  - {r['url']} ({r['media_type']}): {r['like_count']:,} likes, {r['comment_count']:,} comments")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit top-performing posts for an Instagram hashtag.")
    parser.add_argument("hashtag", help="Hashtag without # (e.g. running, fitness)")
    args = parser.parse_args()
    audit_hashtag(args.hashtag)
