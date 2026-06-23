# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**TakeMeter** is an academic project (CodePath AI201 Week 3) for building a fine-tuned text classifier that evaluates discourse quality in an online community. The focus is on label design, data annotation, model fine-tuning, and honest error analysis.

- **Community**: r/TrueFilm (https://www.reddit.com/r/TrueFilm/hot/?screen_view_count=8&t=all)
- **Data**: 200 samples collected via web scraping

## Classification Taxonomy

Three mutually exclusive labels:

| Label | Definition |
|---|---|
| **Reasoned Take** | Opinion supported with facts about the subject matter |
| **Hot Take** | Opinion based on personal preference, not supported with facts |
| **Question** | Genuine (non-sarcastic, non-rhetorical) question inviting discussion |

## Project Phases

1. Community selection ✓
2. Data collection & taxonomy design ✓
3. Data annotation ✓
4. Model fine-tuning ← current
5. Evaluation & error analysis

## Dataset

> **`data/raw_posts.csv` is finalized ground truth. Do not re-run `scraper.py` or `annotate.py` — both are retired. Any modification to the CSV must be made directly and deliberately.**

200 r/TrueFilm hot posts, fully labeled.

| Column | Description |
|---|---|
| `id` | Reddit fullname (e.g. `t3_abc123`) |
| `title` | Post title — primary text for classification |
| `selftext` | Post body text |
| `url` | old.reddit.com permalink |
| `score` | Upvote score at time of scrape |
| `num_comments` | Comment count at time of scrape |
| `is_self` | `True` for all rows (r/TrueFilm is text-only) |
| `flair` | Post flair (often empty) |Create planning.md in your repo root. Design the section structure yourself. At minimum, your document must substantively address these six questions:

Community: What community did you choose and why? Why is this community a good fit for a classification task — what makes the discourse varied enough to be interesting?
Labels: What are your 2–4 labels? Define each in a complete sentence. Include 2 example posts per label.
Hard edge cases: What type of post will be genuinely ambiguous between two labels? How will you handle it when you encounter it during annotation?
Data collection plan: Where will you collect examples? How many per label? What will you do if a label is underrepresented after 200 examples?
Evaluation metrics: Which metrics will you use to evaluate your model and why are those the right ones for this specific task? (Accuracy alone is not enough — explain what else you need and why.)
Definition of success: What performance would make this classifier genuinely useful? What would you accept as "good enough" for deployment in a real community tool?

Review your evaluation plan: are your success criteria specific enough that you could objectively determine at the end whether you hit them?
| `label` | Ground truth label — one of `reasoned_take`, `hot_take`, `question`, `moderator` |

## Architecture

- **`scraper.py`** — retired; was used to scrape r/TrueFilm listing pages and post body text.
- **`annotate.py`** — retired; was used for terminal-based labeling of the dataset.
- **`vis.ipynb`** — EDA notebook; loads CSV, displays head, sanity-checks missing data, shows class split and flagged samples.
- **Fine-tuning** (not yet implemented) — will use a pre-trained base model (HuggingFace `transformers`) fine-tuned on the annotated CSV.
- **Evaluation** (not yet implemented) — accuracy and per-class F1; qualitative error analysis.

## Development Setup

Python 3.13 venv at `.venv/`. Activate with `source .venv/bin/activate`.

Install dependencies: `pip install requests beautifulsoup4 pandas ipykernel matplotlib`

Open the EDA notebook: `jupyter notebook vis.ipynb`
