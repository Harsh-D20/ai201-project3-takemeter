"""
Scrapes the first 200 hot posts from r/TrueFilm for the TakeMeter annotation project.

Usage:
    python scraper.py            # full collection run
    python scraper.py --resume   # fill in missing selftexts in existing CSV

Output:
    data/raw_posts.csv — one row per post: title, selftext, url, metadata, empty label column
"""

import csv
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

SUBREDDIT = "TrueFilm"
TARGET_COUNT = 200
OUTPUT_FILE = "data/raw_posts.csv"
DELAY = 2.0  # seconds between requests — be respectful to old.reddit.com
MAX_RETRIES = 4

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}


def scrape_listing_page(subreddit: str, after: str | None = None) -> tuple[list[dict], str | None]:
    """Scrape one page of hot posts from old.reddit.com. Returns (posts, next_after)."""
    url = f"https://old.reddit.com/r/{subreddit}/hot/"
    if after:
        url += f"?after={after}"

    response = requests.get(url, timeout=10, headers=HEADERS)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    posts = []

    for thing in soup.select(".thing.link"):
        if "stickied" in (thing.get("class") or []):
            continue

        title_tag = thing.select_one("a.title")
        title = title_tag.get_text(strip=True) if title_tag else ""
        permalink = thing.get("data-permalink", "")
        if not title or not permalink:
            continue

        flair_tag = thing.select_one(".flair")

        posts.append({
            "id": thing.get("data-fullname", ""),
            "title": title,
            "url": f"https://old.reddit.com{permalink}",
            "score": thing.get("data-score", ""),
            "num_comments": thing.get("data-comments-count", ""),
            "is_self": thing.get("data-domain", "").startswith("self."),
            "flair": flair_tag.get_text(strip=True) if flair_tag else "",
            "selftext": "",
            "label": "",
        })

    # Pagination token is in the "next" button href: ?after=t3_<id>
    next_after = None
    next_button = soup.select_one(".next-button a")
    if next_button:
        match = re.search(r"after=([^&]+)", next_button.get("href", ""))
        if match:
            next_after = match.group(1)

    return posts, next_after


def scrape_post_selftext(url: str) -> str:
    """Fetch the body text of a self post, retrying with backoff on 429."""
    delay = DELAY
    for attempt in range(MAX_RETRIES):
        response = requests.get(url, timeout=10, headers=HEADERS)
        if response.status_code == 429:
            wait = delay * (2 ** attempt)
            print(f"    rate limited — waiting {wait:.0f}s before retry {attempt + 1}/{MAX_RETRIES}")
            time.sleep(wait)
            continue
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        selftext_tag = soup.select_one(".self .usertext-body .md")
        return selftext_tag.get_text(separator="\n", strip=True) if selftext_tag else ""
    raise requests.HTTPError(f"429 after {MAX_RETRIES} retries: {url}")


def collect_posts(count: int = TARGET_COUNT) -> list[dict]:
    """Return `count` hot posts from r/{SUBREDDIT} with body text for self posts."""
    all_posts: list[dict] = []
    after: str | None = None
    page = 1

    print(f"Collecting post list from r/{SUBREDDIT}...")
    while len(all_posts) < count:
        posts, after = scrape_listing_page(SUBREDDIT, after)
        all_posts.extend(posts)
        print(f"  Page {page}: {len(posts)} posts (total so far: {len(all_posts)})")
        page += 1
        if not after:
            print("  Reached end of listing.")
            break
        time.sleep(DELAY)

    all_posts = all_posts[:count]
    _fetch_selftexts(all_posts)
    return all_posts


def _fetch_selftexts(posts: list[dict], skip_filled: bool = False) -> None:
    """Fetch body text for self posts in-place. Skips posts with existing selftext if skip_filled."""
    targets = [p for p in posts if p["is_self"] and (not skip_filled or not p["selftext"])]
    print(f"\nFetching body text for {len(targets)} self posts...")
    for i, post in enumerate(posts):
        if not post["is_self"]:
            continue
        if skip_filled and post["selftext"]:
            continue
        try:
            post["selftext"] = scrape_post_selftext(post["url"])
            print(f"  [{i+1:>3}/{len(posts)}] {post['title'][:70]}")
        except Exception as e:
            print(f"  [{i+1:>3}/{len(posts)}] ERROR: {e}")
        time.sleep(DELAY)


def save_csv(posts: list[dict], filename: str) -> None:
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    fieldnames = ["id", "title", "selftext", "url", "score", "num_comments", "is_self", "flair", "label"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(posts)
    print(f"\nSaved {len(posts)} posts → {filename}")


def load_csv(filename: str) -> list[dict]:
    with open(filename, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def resume_selftexts(filename: str = OUTPUT_FILE) -> None:
    """Load existing CSV, fill in any missing selftexts, and save back."""
    posts = load_csv(filename)
    # Normalise is_self: may be missing (old CSV) or a string "True"/"False"
    for p in posts:
        raw = p.get("is_self", "True")  # assume self post if column absent
        p["is_self"] = raw in ("True", True, "true", "1")
    missing = sum(1 for p in posts if p["is_self"] and not p["selftext"])
    print(f"Loaded {len(posts)} posts from {filename} — {missing} missing selftexts.")
    _fetch_selftexts(posts, skip_filled=True)
    save_csv(posts, filename)


if __name__ == "__main__":
    if "--resume" in sys.argv:
        resume_selftexts(OUTPUT_FILE)
    else:
        posts = collect_posts(TARGET_COUNT)
        save_csv(posts, OUTPUT_FILE)
