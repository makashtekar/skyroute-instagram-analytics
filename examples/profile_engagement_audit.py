"""
Profile Engagement & Content Format Audit.

Computes:
- Follower count, following count, total media count
- Engagement Rate % per post & average across recent posts
- Content format split (Reels/Video vs. Image/Carousel)
- Top-performing posts and top hashtags used
- Exports CSV + Markdown summary report into ./out/
"""

import argparse
import csv
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.skyroute_client import SkyRouteAnalyticsClient


def extract_hashtags(caption: str) -> list[str]:
    return [tag.lower() for tag in re.findall(r"#([A-Za-z0-9_]+)", caption or "")]


def format_iso(ts: int | float | None) -> str:
    if not ts:
        return ""
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def run_audit(username: str, pages: int = 1, out_dir: Path = Path("out")) -> None:
    client = SkyRouteAnalyticsClient()
    handle = username.lstrip("@")
    out_dir.mkdir(parents=True, exist_ok=True)

    user_id = client.get_user_id(handle)
    profile = client.get_profile_hover(user_id)
    followers = int(profile.get("followers_count") or 0)

    posts = []
    cursor = None
    for _ in range(pages):
        res = client.get_user_posts(handle, pagination_token=cursor)
        posts.extend(res.get("posts") or [])
        cursor = res.get("pagination_token")
        if not cursor:
            break

    reels_res = client.get_user_reels(user_id)
    reels = reels_res.get("reels") or []

    enriched_rows = []
    hashtag_counter: Counter[str] = Counter()
    format_stats: dict[str, list[float]] = {}

    for post in posts:
        likes = int(post.get("like_count") or 0)
        comments = int(post.get("comment_count") or 0)
        reposts = int(post.get("repost_count") or 0)
        er_pct = ((likes + comments) / followers * 100.0) if followers > 0 else 0.0
        media_type = post.get("media_type") or ("video" if post.get("video_url") else "image")
        caption = (post.get("caption") or "").replace("\n", " ").strip()

        for tag in extract_hashtags(caption):
            hashtag_counter[tag] += 1

        format_stats.setdefault(media_type, []).append(er_pct)
        enriched_rows.append(
            {
                "code": post.get("code"),
                "url": f"https://www.instagram.com/p/{post.get('code')}/",
                "media_type": media_type,
                "taken_at": format_iso(post.get("taken_at")),
                "like_count": likes,
                "comment_count": comments,
                "repost_count": reposts,
                "engagement_rate_pct": round(er_pct, 4),
                "caption_preview": caption[:120],
            }
        )

    csv_path = out_dir / f"{handle}_posts.csv"
    if enriched_rows:
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(enriched_rows[0].keys()))
            writer.writeheader()
            writer.writerows(enriched_rows)

    avg_er = (
        sum(r["engagement_rate_pct"] for r in enriched_rows) / len(enriched_rows)
        if enriched_rows
        else 0.0
    )
    avg_reel_plays = (
        sum(int(r.get("play_count") or 0) for r in reels) / len(reels) if reels else 0.0
    )
    top_post = max(enriched_rows, key=lambda r: r["engagement_rate_pct"], default=None)

    lines = [
        f"# Instagram Analytics Audit: @{handle}",
        "",
        f"- **User ID:** `{user_id}`",
        f"- **Followers:** {followers:,}",
        f"- **Following:** {int(profile.get('following_count') or 0):,}",
        f"- **Total Posts:** {int(profile.get('media_count') or 0):,}",
        f"- **Sampled Feed Posts:** {len(enriched_rows)}",
        f"- **Average Post Engagement Rate:** {avg_er:.3f}%",
        f"- **Average Reel Plays (last {len(reels)} Reels):** {avg_reel_plays:,.0f}",
        "",
        "## Engagement Rate by Format",
        "| Format | Posts | Avg ER% |",
        "| :--- | ---: | ---: |",
    ]
    for fmt, vals in sorted(format_stats.items()):
        lines.append(f"| {fmt} | {len(vals)} | {sum(vals)/len(vals):.3f}% |")

    if top_post:
        lines.extend(
            [
                "",
                "## Top Performing Post",
                f"- **URL:** {top_post['url']}",
                f"- **Engagement Rate:** {top_post['engagement_rate_pct']:.3f}% ({top_post['like_count']:,} likes, {top_post['comment_count']:,} comments)",
                f"- **Caption:** {top_post['caption_preview']}",
            ]
        )

    if hashtag_counter:
        top_tags = ", ".join(f"#{tag} ({cnt})" for tag, cnt in hashtag_counter.most_common(10))
        lines.extend(["", f"## Top Hashtags\n{top_tags}"])

    md_path = out_dir / f"{handle}_summary.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved: {csv_path} and {md_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit an Instagram profile's engagement metrics.")
    parser.add_argument("username", help="Instagram username (e.g. nike, nypost)")
    parser.add_argument("--pages", type=int, default=1, help="Number of post pages (12 posts/page)")
    args = parser.parse_args()
    run_audit(args.username, pages=args.pages)
