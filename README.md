# ai201-project3-takemeter
Video Link: https://youtu.be/zpMgvk5nweM

## Project Description
Online communities run on opinions. NBA subreddits, music theory Discord servers, reality TV recap forums, anime discussion boards — these are spaces where people share takes constantly, and the quality of those takes varies enormously. Some are insightful. Some are hyperbole. Some are just noise. But what makes a good take is genuinely hard to define — it's specific to the community, the context, and the moment.

In this project, you'll build TakeMeter: a fine-tuned text classifier that evaluates discourse quality in an online community of your choosing. You'll define the labels, collect and annotate the data, fine-tune a model, and then honestly assess where it works and where it falls apart.

The hardest part of this project isn't the training pipeline. It's the label design — deciding what you're measuring, what counts as an example, and what to do with the cases that don't fit cleanly. By the end, you'll know more about fine-tuning from having wrestled with one messy dataset than from any amount of reading about it.

## Phase 1 -- Selecting a Community
*Selected Community*: r/TrueFilm, source: https://www.reddit.com/r/TrueFilm/hot/?screen_view_count=8&t=all
*Reasoning*: I am a film enjoyer and upon inspection of this subreddit, there are many high quality posts across positive and negative tasks, questions / discussions, etc.

## Phase 2 -- Data and Taxonomy
*Labels*:
- Reasoned Take: An opinion supported with facts about the subject matter. 
- Hot Take: An  opinion not supported with facts about the subject matter, but rather personal preference.
- Question: A question inviting discussion. The question is not sarcastic or rhetorical, and the poster seems to be asking out of genuine curiosity.

*Data*: collect 200 samples by webscraping the source link above. 

### Ambiguous Posts
Sample 99 -- The post opens with a question soliciting others' experiences, but the body never develops into genuine inquiry. It recounts a personal viewing experience without providing evidence to support its implicit claim, making it a **hot take** dressed in question clothing.

Sample 100 -- The title is phrased as a question, but the body immediately asserts a superlative and offers only loosely connected supporting observations rather than a structured argument. Because the post leads with a strong, unqualified claim rather than an invitation to discuss, it was labeled a **hot take**.

Sample 140 -- A creative writing continuation of an existing film's narrative. It does not express an opinion, ask a question, or engage in critical discourse about the film itself. Since it fits none of the three primary labels, it was labeled **moderator** as the closest available catch-all for off-topic or non-discourse posts.

## Fine-Tuning Approach
Base Model: distilbert-base-uncased
Training Setup:
- 3 training epochs
- 16 training samples per batch
- 32 eval samples per batch
- 1e-4 learning rate

I changed the learning rate from 2e-5 to 1e-4 as it resulted in stronger accuracies.

Baseline Prompt:
>You are classifying posts from r/TrueFilm, a subreddit for serious film discussion.
>Assign each post to exactly one of the following categories.
>
>reasoned_take: An opinion about a film or cinema that is supported with specific evidence, formal observations, or structured argument — not just personal reaction.
>Example: "Eraserhead, Skinamarink, and The Backrooms all arrive at the same discovery: space itself can become the monster."
>
>hot_take: An opinion about a film or cinema grounded primarily in personal preference or emotional reaction, without substantive supporting evidence.
>Example: "I'm a film buff and frankly, I'm not that into European films overall. I find them typically pretentious."
>
>question: A genuine, non-rhetorical question that invites community discussion or seeks information, where the poster does not assert a position in the body.
>Example: "Substack channels about film?"
>
>moderator: A post serving a community management function — weekly threads, AMAs, event announcements, or off-topic posts that do not contribute direct discourse.
>Example: "What Have You Been Watching? (Week of June 21, 2026)"
>
>Disambiguation rules:
>- If a post uses a question-format title but the body asserts an opinion, label it hot_take or reasoned_take based on the body, not the title.
>- If a post opens with a question but then answers it at length with evidence, label it reasoned_take.
>- If a post has some reasoning but the core claim rests on personal feeling rather than external evidence, label it hot_take.
>
>Respond with ONLY the label name.
>Do not explain your reasoning.
>
>Valid labels: \
>reasoned_take \
>hot_take \
>question \
>moderator

Baseline results were collected by parsing the model output and comparing with ground truth of test set.

## Evaluation Report

### Overall Accuracy

| Model | Accuracy | Macro F1 |
|---|---|---|
| Baseline (Groq API, zero-shot) | 0.633 | 0.70 |
| Fine-tuned | 0.567 | 0.61 |

The fine-tuned model underperforms the zero-shot baseline on every aggregate metric. This is a meaningful result: fine-tuning on 160 examples with a noisy reasoned_take/hot_take boundary appears to have hurt more than helped, particularly on the `hot_take` class.

---

### Per-Class Metrics

**Baseline (Groq API, zero-shot)**

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| reasoned_take | 0.53 | 0.82 | 0.64 | 11 |
| hot_take | 0.50 | 0.38 | 0.43 | 8 |
| question | 1.00 | 0.56 | 0.71 | 9 |
| moderator | 1.00 | 1.00 | 1.00 | 2 |
| **macro avg** | **0.76** | **0.69** | **0.70** | **30** |

**Fine-Tuned Model**

| Label | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| reasoned_take | 0.57 | 0.73 | 0.64 | 11 |
| hot_take | 0.25 | 0.12 | 0.17 | 8 |
| question | 0.60 | 0.67 | 0.63 | 9 |
| moderator | 1.00 | 1.00 | 1.00 | 2 |
| **macro avg** | **0.61** | **0.63** | **0.61** | **30** |

The most striking regression is `hot_take`: F1 drops from 0.43 (baseline) to 0.17 (fine-tuned). The fine-tuned model correctly identifies only 1 of 8 true hot takes.

---

### Confusion Matrix — Fine-Tuned Model

|  | **Pred: reasoned_take** | **Pred: hot_take** | **Pred: question** | **Pred: moderator** |
|---|---|---|---|---|
| **True: reasoned_take** | 8 | 2 | 1 | 0 |
| **True: hot_take** | 4 | 1 | 3 | 0 |
| **True: question** | 2 | 1 | 6 | 0 |
| **True: moderator** | 0 | 0 | 0 | 2 |

The dominant error is `hot_take → reasoned_take` (4 instances), followed by `hot_take → question` (3 instances). Together these account for 7 of 13 total errors — nearly all of them originating from the `hot_take` row. The model has effectively collapsed `hot_take` into the other two classes.

---

### Error Analysis

#### Post 1 -- Predicted hot_take, True reasoned_take
*Post Text*:
"Manhunter shows how criminally underrated a movie can be?

I generally avoid movies based on serial killers, but I am truly an avid admirer of this movie upon watching it.
Manhunter is a classic in its own right. Everything from the aesthetic and atmosphere to the music and direction is executed beautifully.
The pacing is relentless, and the tension is so palpable that you cannot look away. Trust me, you wouldn't want to.
It’s an incredibly subtextual screenplay where every Chekhov's gun fires exactly when needed. Reba's blindness is shown beautifully without ever being explicitly mentioned, the fatal bullets are perfectly foreshadowed in the second act, and the absurdism of the Tattler magazine is captured flawlessly.
Michael Mann is nocturnal by nature. He thrives in the dark, utilizing neon signs, street lights, deep isolation, and pale blue moonlight. But here, he deliberately starts and ends the movie with blinding sunlight, a beach, and an unfathomable ocean. It proves Mann had total, uncompromising control over his own signature style, pushing it to an entirely new level.
Michael Mann is a master of visual atmosphere, and the way he portrayed it here deserves immense praise.
What impressed me most is the absolute efficiency of the blueprint. There are absolutely no filler scenes. The script drops you directly into the inciting incident with a hero who is scarred for life, and it closes brilliantly on a happier note, yet with that exact same hero, permanently scarred.
The whole cast did their job so convincingly, surprisingly grounded for a thriller of this kind.
William Petersen grounds the entire film. The way he transitions from calm to terrified and vulnerable in a matter of seconds shows the massive range of his performance.
Opposite him, Tom Noonan is genuinely, deeply scary, and Mann captures the crushing isolation of all these characters perfectly.
And Brian Cox plays Hannibal Lector (spelled Lecktor in the movie for some reason) so convincingly that he completely steals the show in just the two scenes he has. It walked so Silence of The Lambs could run, where Anthony Hopkins won the Oscar for one of the shortest screen times in cinema history as Hannibal. I guess there's something especially terrifying about Hannibal's character, and both actors chose their roles so perfectly.
And the greatest thing about this movie was how unsettling it was without being obvious. There are no severed hands, chopped bodies, pools of blood, or torture machines like you see in typical psychopath movies. Yet I'd count this among the most disturbing movies I've seen. Just the performances and atmosphere alone would make your saliva evaporate in the third act. The buildup crashes down so slowly, and the rollercoaster lands so smoothly.
My only real gripe is the climax. The shootout felt a bit unrealistic, as if Mann briefly let go of the grounded tension he spent two hours building. But for an ’80s moviegoer, it probably wouldn't have been a problem. Ultimately, the visual atmosphere alone cements this as a masterpiece.
If Letterboxd had an option for the top 5 movies list, Manhunter definitely would have been there for me. But why complain? It STILL is in my top 5."

**Why the model is wrong**: The body of the post is dense with specific formal observations — Chekhov’s gun use, Reba’s blindness being shown without being stated, the deliberate inversion of Mann’s signature nocturnal visual style (sunlight at open and close), the structural efficiency of the script. The Brian Cox / Anthony Hopkins comparison is a specific cross-film argument. This is textbook `reasoned_take`. The low confidence (0.52) shows the model was genuinely pulled in both directions.

**The real failure**: The model is over-weighting the **register of the opening and closing sentences** over the analytical substance of the body. Personal openers ("I generally avoid...") are common in hot takes, and this post starts with one. The model likely learned this correlation from training data and is applying it here, but this post uses the personal opener as a framing device for what is fundamentally a craft analysis.

**What would fix it**: Training examples that explicitly show the opener-as-framing pattern — posts where a personal reaction sentence introduces a structured analytical argument. The model needs to learn that a personal first sentence does not define the label; the dominant mode of the body does.

#### Post 2 -- Predicted hot_take, True question
*Post Text*:
"A clockwork orange and conversion therpay

I've lately found some connection between the movie ""A clockwork orange"" and conversion therapy. Conversion therapy is a method to try and convert an LGBTQ person into a heterosexual, cisgender person. This method is often used in conservative communities where being gay is frowned upon, or even in countries where being gay is illegal. This method has been proven time and time again to cause serious mental damage and lead to alcoholism, drug abuse, and suicide.
In Kubrick's ""a clockwork orange"" we see a sadistic violent person that is forced to undergo inhumane therapy to make him a non-violent person. This therapy makes him a person that can ""blend"" into society and be normal, but eliminates his free will and makes his life a living hell. (This is a very simplistic description of the events)
Conservative societies think of gay people as badly as they think of people like Alex, they think gay practices and (and mainly homosexuality) are violent as the bad things alex do. those societies convert them, turning them into something mechanical that's not normal and organic for them, making them a clockwork orange if you may. Making them blend into society but making their life an actual living hell, but for those conservative communities they did a good thing and making a horrible person into something normal.
(Sorry for any mistakes, English is not my first language)
What do you all think about this connection?"

**Why the model is wrong**: The body is almost entirely analytical — it identifies the parallel between Ludovico conditioning and conversion therapy, maps the structural logic across both (unwanted behavior → inhumane suppression → mechanical conformity → destroyed inner life), and builds to a comparative conclusion. This is the structure of a `reasoned_take`. The single closing sentence ("What do you all think about this connection?") is a solicitation, not the substance of the post.

**The real failure**: The model was trained on examples where a question anywhere in the post is a strong signal for the `question` label. Here the closing sentence triggered that signal at high confidence (0.96) despite the body being 95% argument. This may also expose a labeling inconsistency: by the annotation rule that "the label follows the dominant body mode," this post arguably should have been labeled `reasoned_take`, and the model's prediction — while the wrong label by ground truth — is defensible on the evidence.

**What would fix it**: Two things. First, refine the annotation rule to distinguish "argument + solicitation" from genuine inquiry; a post that answers its own question and then asks for reactions is a `reasoned_take`, not a `question`. Second, add training examples of argument-heavy posts that end with a community-facing question so the model learns to weight body substance over closing register.

#### Post 3 -- Predicted question, True hot_take
*Post Text*:
"Box of Moonlight (1996) Young Sam Rockwell shows you his impressive penis and acting skills

This movie is about Al Fountain played very well by our respected John Turturro. He is Al Fountain to a tee a great actor. He plays a stuck up dude who is probably a dick but then he meets the Kid.
This movie is a perfect film to watch on a lazy afternoon and will leave you feeling better after watching it. This movie is the definition of a underrated gem of a movie. Rural America is a star I believe it was filmed in Tennessee.
Sam Rockwell is the star though he plays it his all in the character the kid. He shows you his impressive penis many times. A young Catherine Keener is a star ad well.
By the end of the film you go on an adventure with Al and you find out what your box of moonlight really is.
I love you guys if you want a feel good film to pick you up, I recommend Box Of Moonlight. It’s worth it to see young Sam Rockwell and Catherine Keener. Plus naked sam rockwell"

**Why the model is wrong**: This post makes no claim worth arguing for or against. It is an informal enthusiastic film recommendation — it describes the plot loosely, names what it liked (the performances, the setting, the vibe), and closes with a direct community address ("I love you guys"). There is no question, no analytical argument, and no invitation to discuss. The correct label is `hot_take`: an opinion grounded in personal emotional response without supporting evidence.

**The real failure**: The model has never seen this sub-type of `hot_take`. The informal register, the direct community address ("I love you guys"), and the recommendation framing ("I recommend") are surface features the model has learned to associate with posts that solicit responses — i.e., `question`. It has collapsed the "enthusiastic recommendation" pattern into the question class at very high confidence (0.98), which means it is not uncertain; it has simply learned the wrong correlation.

**What would fix it**: More training examples of the recommendation/enthusiasm sub-type of `hot_take` — posts where a film is praised or pushed without formal argument, in an informal community-facing voice. This is the same failure mode visible in samples 37, 43, 107, and 116 identified during annotation, which were noted as a "review cluster" that lacks its own label. The model’s confusion here is a downstream consequence of absorbing these posts into `hot_take` without providing enough of them to establish the sub-type’s signature features.


---

### Sample Classifications
| Text | True | Predicted (confidence) | Explanation
|---|---|---|---|
| "What’s an original 2020s movie that you think will be remembered past the 2020s? I’ll start; Weapons.Memorable editing style, memorable opening scene, memorable cast, memorable villain, memorable plot. I could go on. Weapons is just another example of the fact that horror is definitely at its peak currently. If I had to give a second and third placement, I’d go Sinners and the Terrifier films. One also has a lot of memorable scenes and is the longest since we’ve all watched a good big budget original movie, and Art the Clown has cemented himself into the Horror Hall of Fame." | question | question (1.00) | This makes sense because the post title is a question where the body is an answer that then invites discussion. 
| "The Apartment For such a funny movie it’s a sad tale. It’s about those who take and those who get took and we spend a lot of time watching our leads get took. The writing is wonderful in the way it circles an idea instead of looking directly at it, like detecting a thing by the effect it has on its surroundings. The best example is the whole sequence with the pocket mirror. Wilder and Diamond could’ve had Buddy find out in any number of ways but there’s a wit to the way they do it with the broken mirror. What other filmmaker’s would’ve chosen to show, these two leave up to your imagination. We don’t really need to see the secretary talking to Sheldrake‘s wife or their fight later. It’s more fun to see its consequences when the boss talks to Buddy about being free to live the single life. Buddy tells Fran that he’s got a date with a woman (who is standing across the hall). We know it’s probably not true but the film leaves room for doubt so we think maybe it’s true. After Fran leaves Buddy simply walks past that girl as she leaves with another man. The film never calls attention to it, never tries to make it a joke but it’s funny (and sad). Something I love about these older films is that even though the dialogue and performances are a little theatrical compared to modern films they feel real in a way a lot of modern films don’t. I think it’s the cinematography and editing. Actors are left to occupy a space and interact with theirs rooms and offices without their performances being chopped up into single shots and close ups. It’s a wonderful film." | reasoned_take | reasoned_take (0.82) | --
| "Why do some people claim that only liberals can create great art when history seems to show otherwise? I don’t buy the idea that only liberals can create great art. I strongly disagree with the ideology behind The Birth of a Nation and Triumph of the Will, but they still had a major impact on film history. And Tolkien’s The Lord of the Rings is widely seen as great literature even though his views weren’t really liberal Also idea that  that only empathetic people can create great art is ridiculous." | hot_take | hot_take (0.67) | --

---

### Reflection: What the Model Captured vs. What Was Intended

The taxonomy was designed around **semantic intent** — the kind of epistemic work a post is doing. A `reasoned_take` is a post that deploys evidence; a `hot_take` is one that doesn't; a `question` genuinely solicits rather than asserts. These distinctions require understanding argument structure, evidentiary support, and the difference between framing and substance.

What the model actually learned was **surface form**.

The three error cases expose the same underlying pattern from different angles. The model over-weighted the register of opening and closing sentences (personal opener → `hot_take`; community-facing closer → `question`), question marks in titles (→ `question`), and informal vocabulary (→ `question`). These are all lexical and syntactic features that loosely correlate with the intended labels in the training data, but they are not the features the labels were defined on. The label definitions ask: *what is the dominant mode of reasoning in the body?* The model learned to ask: *what does the first sentence sound like?*

This gap is partly a data problem and partly a definitional one. With 160 training examples and a genuinely ambiguous `reasoned_take`/`hot_take` boundary, there were not enough examples to force the model past surface correlates toward body-level semantic analysis. But the annotation process also introduced inconsistencies at exactly the boundary cases where surface form and semantic intent diverge — posts with analytical bodies but personal openers, argument-heavy posts that close with a solicitation, and informal recommendation posts that were absorbed into `hot_take` without enough companions to define the sub-type.

The result is a model that performs adequately on canonical examples (a formal film essay → `reasoned_take`; a weekly thread → `moderator`) but collapses at the edges the taxonomy was specifically designed to distinguish. The zero-shot baseline outperforms it precisely because a large language model already has an implicit model of argument structure — it doesn't need labeled examples to know the difference between evidence and assertion. Fine-tuning on 160 noisy examples gave the small model enough signal to overfit to surface proxies while overwriting whatever general linguistic knowledge `distilbert-base-uncased` had to offer.

---

## Spec Reflection

**Where the spec helped**: The six-question planning spec required defining success criteria — specific, measurable thresholds — before any model was trained. Writing out macro F1 ≥ 0.65 as the minimum bar and macro F1 ≥ 0.75 as the target forced a concrete decision about what "good enough" meant independent of whatever results actually came back. When the fine-tuned model returned a macro F1 of 0.61, the minimum bar made it immediately clear the model had not cleared the deployment threshold — there was no ambiguity about how to interpret the result. Without the pre-specified thresholds, it would have been easy to rationalize 0.61 as acceptable.

**Where the implementation diverged**: The spec called for 2–4 labels, and the initial taxonomy had 3 (`reasoned_take`, `hot_take`, `question`). During annotation, a fourth label (`moderator`) was added mid-stream. Moderator posts — weekly megathreads, event announcements, community housekeeping — appeared immediately in the dataset and could not be cleanly absorbed into any of the three discourse labels without corrupting those classes. The spec did not anticipate label additions after annotation had begun, and in a cleaner workflow the full label set would have been defined before any sample was labeled. The divergence was justified by the data: forcing moderator posts into `hot_take` or labeling them as off-topic `question` would have introduced systematic noise at a label boundary the model was already struggling with. Acknowledging the label gap mid-stream and handling it explicitly was better than papering over it.

---

## AI Usage

**Instance 1 — Baseline system prompt**: I directed Claude to write the zero-shot classification prompt for the Groq API baseline. The task was to produce a system prompt that defined all four labels, included one example per label, and included disambiguation rules for the hard edge cases identified during annotation. Claude produced a complete prompt covering all four labels with examples drawn from the r/TrueFilm corpus and three disambiguation rules targeting the `question`/`hot_take` title-vs-body ambiguity, the `reasoned_take` self-answering question structure, and the `hot_take` weak-evidence case. I used this prompt without modification for the baseline evaluation. The prompt's example for `moderator` ("What Have You Been Watching? (Week of June 21, 2026)") was updated to reflect the actual date of data collection.

**Instance 2 — 200-sample annotation sanity check**: After completing all 200 labels, I directed Claude to read every title and label pair and flag suspicious cases — posts where the label seemed inconsistent with the title based on a first pass, without reading the body. Claude flagged 29 cases across three concern levels (likely mislabeled, borderline, needs body review) with specific notes on each. I then used that flag list to prioritize which full post bodies to review. Of the 5 cases Claude flagged as "likely mislabeled," I relabeled some and kept others after reading the body — in several instances the body resolved the ambiguity in favor of the original label, which Claude couldn't see at flag time. The final ground truth reflects my judgments after reading the body, not Claude's title-only flags. Claude's output was used as a triage tool, not as a source of label decisions.

**Instance 3 — Error analysis**: After running both models, I provided Claude with the full text of 3 misclassified posts along with true labels, predicted labels, and confidence scores, and asked it to analyze why each failed across four dimensions: what label confusion is happening, why the boundary is hard, whether this is a labeling or data problem, and what would fix it. Claude produced a structured analysis for all three. I reviewed the analysis for Post 2 (question → hot_take) and flagged that Claude had correctly identified the annotation inconsistency — the post body was 95% argument and the `question` label was arguably wrong. I kept Claude's framing on this case because it was accurate and the more honest reading of the evidence.

**Annotation disclosure**: All 200 samples were labeled manually using a terminal annotation tool (`annotate.py`) with single-keypress input. No LLM was used to pre-label or suggest labels during annotation. Claude was consulted only after all labels were finalized, for the purpose of sanity-checking consistency — not for generating labels.