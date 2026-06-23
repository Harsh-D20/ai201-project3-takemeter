# TakeMeter — Project Planning

## 1. Community Selection

**Chosen community**: r/TrueFilm

r/TrueFilm is a subreddit dedicated to serious film discussion. Unlike r/movies, which skews toward casual reactions and box office commentary, r/TrueFilm has explicit community norms that discourage low-effort posts — most submissions attempt substantive engagement with film as art, craft, or cultural object.

This makes it a strong fit for a classification task for two reasons. First, the discourse is varied by design: the same subreddit contains analytical essays on cinematography, personal confessions sparked by a film, genuine questions from newcomers, and community housekeeping from moderators. A classifier needs meaningful signal differences between classes, and r/TrueFilm provides them. Second, the community's high standards create natural contrast: a "hot take" here is still more considered than one on a casual subreddit, which sharpens the distinguishing boundary between an unsupported opinion and a reasoned one. This makes the classification task harder — and therefore more interesting — than it would be in a lower-effort community.

---

## 2. Classification Taxonomy

Four mutually exclusive labels:

### reasoned_take
An opinion about a film or aspect of cinema supported with specific evidence, formal observations, or structured argument — not just personal reaction.

- *"No Country For Old Men — The Characterization of Sheriff Bell"* — Analyzes how Bell's narration and deliberate passivity function thematically across the film.
- *"Eraserhead, Skinamarink, and The Backrooms all arrive at the same discovery: space itself can become the monster."* — Argues a cross-film thesis using specific formal observations from each work.

### hot_take
An opinion about a film or aspect of cinema grounded primarily in personal preference or emotional reaction, without substantive supporting evidence.

- *"I'm a film buff and frankly, I'm not that into European films overall. I find them typically pretentious."* — Asserts a sweeping preference with no analytical support.
- *"Chinatown's ending is forced."* — States a strong evaluative claim as personal feeling, not argued position.

### question
A genuine, non-rhetorical question that invites community discussion or seeks information, where the poster does not pre-assert a position in the body of the post.

- *"Substack channels about film?"* — Seeks recommendations with no embedded opinion.
- *"Why do people refer to blockbuster films in a derogatory way?"* — Invites community explanation without pre-asserting an answer.

### moderator
A post serving a community management function rather than contributing direct discourse: weekly threads, AMAs, event announcements, or off-topic posts that do not fit the three discourse labels.

- *"What Have You Been Watching? (Week of June 21, 2026)"* — Weekly megathread for general viewing discussion.
- *"Casual Discussion Thread (June 17, 2026)"* — Standing weekly thread for off-topic conversation.

---

## 3. Hard Edge Cases

**reasoned_take vs. hot_take** — The hardest boundary in this taxonomy. Some posts open with a personal reaction and then build a supporting argument; others use the structure of an argument while the "evidence" is actually just more personal feeling. The distinguishing question is: *does the post use external facts, formal observations, or comparative examples to support its claim, or does it rely solely on how the poster felt?* A post claiming a film is underrated because of its lighting, editing pace, and thematic coherence is a reasoned_take; a post making the same claim because it resonated personally is a hot_take. When genuinely uncertain, I default to hot_take — it is the more conservative label that avoids over-crediting a weak argument.

**question vs. hot_take** — Posts that use a question-format title as a rhetorical device while the body asserts an opinion. Sample 99 ("Was any other film lovers let down by Obsession?") and Sample 100 ("Is anyone better than PTA at ensemble casts?") both follow this pattern: the title solicits others but the body spends its length asserting a position. The governing rule: if the body devotes more words to asserting a view than genuinely seeking one, it is a hot_take regardless of the title's grammatical form.

**question vs. reasoned_take** — Posts that open with a stated question but then provide a substantial analytical answer within the same post body. Sample 82 ("What is the Backrooms actually doing to Mary?") poses a question in the title but the body is a developed interpretive argument. The label follows the body's dominant mode: if the post answers its own question at length, it is a reasoned_take.

---

## 4. Data Collection Plan

**Source**: r/TrueFilm hot posts scraped from old.reddit.com, paginated across the 200 highest-ranked hot posts at the time of collection (June 2026). Post titles and full body text were collected; comments were excluded.

**Observed distribution across 200 labeled samples**:
- reasoned_take: ~35%
- question: ~31%
- hot_take: ~28%
- moderator: ~7%

This distribution reflects organic posting frequency in the community rather than artificial balancing, and that is intentional. Moderators post infrequently by design; their underrepresentation in the data mirrors their underrepresentation in the wild, which is the correct prior for a real deployment.

**If a label is underrepresented**: For the three main discourse labels (reasoned_take, hot_take, question), meaningful underrepresentation would warrant scraping additional posts from r/TrueFilm's "top" or "new" feeds to supplement. For moderator, the natural scarcity is accepted as-is; class-weighted loss or oversampling can address the imbalance at training time without distorting the dataset's ecological validity.

---

## 5. Evaluation Metrics

**Accuracy** is reported but is not the primary metric. With a ~35/31/28/7 class split, a model that always predicts reasoned_take would achieve 36% accuracy — unacceptable performance that accuracy alone would not adequately penalize.

**Per-class F1** for each of the four labels, reported individually. This is the most important diagnostic: it reveals whether the model has learned the moderator class at all (small, easy to ignore) and whether it can distinguish reasoned_take from hot_take (the hardest conceptual boundary). A model with strong aggregate performance but a near-zero F1 on moderator is not deployable.

**Macro F1** (unweighted average of per-class F1) as the headline summary metric. Macro F1 penalizes poor performance on minority classes equally with majority classes, which is appropriate here because failing on moderator posts or systematically confusing questions with takes would both cause real problems in a deployed community tool.

**Confusion matrix** as a qualitative diagnostic. The reasoned_take/hot_take cell is the most informative entry: high confusion there signals the model has not internalized the factual-support distinction and is instead relying on surface features like post length or vocabulary.

Weighted F1 is also reported for completeness but is not used as the headline metric, since it can mask poor minority-class performance behind strong majority-class scores.

---

## 6. Definition of Success

**Minimum bar ("good enough" for deployment)**:
- Macro F1 ≥ 0.65
- Per-class F1 ≥ 0.50 on all four labels, including moderator

At this level the classifier has learned something meaningful about every class. No label can be entirely ignored — a model that never predicts moderator scores 0.0 on that class and will fall below the macro threshold even with strong performance elsewhere.

**Target (genuinely useful)**:
- Macro F1 ≥ 0.75
- Per-class F1 ≥ 0.65 on all four labels

At this level the classifier reliably distinguishes the main discourse types and could surface discussion quality signals in a real community tool without requiring manual review of every post.

**Stretch goal**:
- Per-class F1 ≥ 0.75 across all labels
- reasoned_take/hot_take confusion rate below 20%

This would indicate the model has internalized the factual-support distinction and is not just exploiting surface-level patterns.

**Failure condition**: Macro F1 < 0.55, or per-class F1 of 0.0 on any label. Either outcome means the classifier has not learned the taxonomy and is not suitable for deployment.

**Evaluation setup**: An 80/20 stratified train/test split on the 200 labeled samples yields ~160 training and ~40 test examples. The test set is small, so reported metrics will carry wide confidence intervals — results should be interpreted directionally rather than as precise benchmarks. These thresholds are objectively measurable: at evaluation time there is no ambiguity about whether a given run hit the bar.
