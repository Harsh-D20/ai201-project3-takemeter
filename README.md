# ai201-project3-takemeter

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