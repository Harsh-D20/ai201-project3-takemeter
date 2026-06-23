"""
Terminal annotation tool for TakeMeter dataset.

Usage:
    python annotate.py

Controls (single keypress, no Enter needed):
    r / 1  →  Reasoned Take
    h / 2  →  Hot Take
    q / 3  →  Question
    m / 4  →  Moderator
    s      →  Skip (revisit later)
    Ctrl+C →  Quit and save progress
"""

import csv
import os
import sys
import termios
import tty

DATA_FILE = "data/raw_posts.csv"

LABELS = {
    "r": "reasoned_take",
    "1": "reasoned_take",
    "h": "hot_take",
    "2": "hot_take",
    "q": "question",
    "3": "question",
    "m": "moderator",
    "4": "moderator",
}

FIELDNAMES = ["id", "title", "selftext", "url", "score", "num_comments", "is_self", "flair", "label"]

DIVIDER = "─" * 72


def get_key() -> str:
    """Read a single keypress without requiring Enter."""
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def clear():
    os.system("clear")


def load_posts(filename: str) -> list[dict]:
    with open(filename, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_posts(posts: list[dict], filename: str) -> None:
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(posts)


def annotate():
    posts = load_posts(DATA_FILE)
    total = len(posts)

    try:
        for i, post in enumerate(posts):
            if post["label"]:
                continue

            clear()
            done = sum(1 for p in posts if p["label"])

            print(DIVIDER)
            print(f"  Post {i + 1} of {total}   |   {done} labeled   |   {total - done} remaining")
            print(DIVIDER)
            print(f"\n  TITLE: {post['title']}\n")
            print(post["selftext"] if post["selftext"] else "(no body text)")
            print(f"\n{DIVIDER}")
            print("  r/1 → Reasoned Take    h/2 → Hot Take    q/3 → Question    m/4 → Moderator    s → Skip")
            print(DIVIDER)
            print("  Label: ", end="", flush=True)

            while True:
                key = get_key().lower()
                if key in LABELS:
                    post["label"] = LABELS[key]
                    save_posts(posts, DATA_FILE)
                    print(f"{key}  →  {LABELS[key]}")
                    break
                elif key == "s":
                    print("s  →  skipped")
                    break
                elif key == "\x03":  # Ctrl+C
                    raise KeyboardInterrupt

    except KeyboardInterrupt:
        pass

    done = sum(1 for p in posts if p["label"])
    print(f"\nProgress saved: {done}/{total} labeled.")


if __name__ == "__main__":
    annotate()
