# What performs, by numbers

> **Read with the fifth verdict (added in review, 10 December 2026, night).** This note was written before the shareholder asked for the one-rule form. Its advice on villains, cheats, rigged props, public showdowns, false heroes and "The [Thing]" titles serves the adventure shape, which is now in the drawer. Its word counts (650 to 800) are dead: clips are 500 to 550 words, 2:30 to 2:45, hard limit 2:59. The playbook (`.claude/skills/story-room/SKILL.md`) wins wherever they differ. Corrections from the skeptic's review are listed in `review.md`.

Study for Marlow, writer. Loose Change Island, 10 December 2026.

This note extends `research/story-shorts-study-2026-12-10.md`. That study could not read YouTube pages and had no view counts beyond one channel. This one reads YouTube search pages and YouTube's own help pages directly. It does not repeat the field table, the business numbers or the "butter blox" title list.

## Labels used

- **MEASURED**: numbers we collected today. Says how many videos and which searches.
- **FIRST-PARTY**: YouTube's own page, read today. URL given.
- **RESEARCH (recalled)**: a published study known from training, not opened today.
- **CRAFT LORE**: widely repeated, not tied to a result.

No label is ever upgraded. A pattern in our sample is MEASURED, but that does not make it a cause.

## The short version

1. **Age explains views more than anything in a title.** Across 658 Shorts, older Shorts have far more views (rank correlation 0.75). Any "the top videos do X" claim that ignores age is wrong. MEASURED.
2. **Once age is allowed for, feeling words help and power words hurt.** Titles with sad, cry, love, heart or broken get about 2 times the views their age predicts compared with titles without them (p = 0.03). Titles about power, heroes, kings, swords or "chosen" get about half (p = 0.004). MEASURED, with a search bias, explained below.
3. **Our exact lane is crowded with small new uploads.** 26 Shorts in the sample mention a sword (median 27,500 views) and 33 mention a king or kingdom (median 2,000 views, 23 of them under a week old). 74 open with "In this town" or "In this world", and 46 of those are under a week old. MEASURED.
4. **"In this town" gives no reliable lift once age is allowed for** (48 Shorts opening "In this town / world / ...", x1.24, p about 0.47). The broader "world rule" feature (in this town, everyone, nobody, if you) also shows none (75 Shorts, x1.08, p = 0.77). The format looks like a supply glut, as the first study suspected. MEASURED. (Corrected in review: the x1.08 figure was first given for the opener alone.)
5. **YouTube counts a Short's view the moment it starts to play.** What it pays on and what it shows creators is "engaged views" and "stayed to watch past the initial seconds". So public view counts measure reach, not enjoyment. FIRST-PARTY.
6. **YouTube says its recommendations use what people watch and don't watch, how long they watch, likes, dislikes, "not interested" and satisfaction surveys.** Bait that the story does not pay off works against us, not only against our conscience. FIRST-PARTY.
7. **The reference script drops its secret at 6.5% of its length, hurts someone loved at 50%, starts the showdown at 67%, pays off the opening at 87%, and lands its last line at 97%.** Its sentences get shorter as it goes: median 9 words in the first quarter, 6 in the last. MEASURED (one script).

---

## 1. The data set

**File:** `research/story-craft/data/youtube-story-shorts-2026-12-10.csv`

**How it was made.** 30 YouTube search result pages, fetched signed out with `hl=en&gl=US` on 10 December 2026, two seconds apart. From each page's `ytInitialData` JSON I pulled every `videoRenderer` (ordinary results), `reelItemRenderer` and `shortsLockupViewModel` (Shorts shelves). No page needed a login.

**Size.** 960 unique videos: 658 Shorts and 302 ordinary videos (most of those are long compilations; only 18 are 3 minutes or under). The analysis below uses the 617 Shorts whose title has at least one story-lane word (story, roblox, animation, revenge, bully, noob, king, hero, secret, "in this town", "the boy who" and similar). 41 Shorts with no such word (beauty tips, edits) were left out.

**The 30 searches**, with how many new unique Shorts each added and their median views:

| Search | New Shorts | Median views | Max |
|---|---|---|---|
| roblox story | 38 | 38K | 7.7M |
| roblox story shorts | 23 | 30K | 9.7M |
| roblox sad story | 32 | 424K | 66.0M |
| roblox animation story | 27 | 438K | 64.0M |
| in this town roblox | 24 | 10K | 717K |
| roblox bully story | 26 | 30K | 59.0M |
| roblox glow up story | 25 | 21K | 21.0M |
| minecraft story shorts | 25 | 787K | 57.0M |
| narrated story shorts | 25 | 40K | 20.0M |
| reddit story animation | 25 | 2K | 1.5M |
| animated story time shorts | 17 | 4.6M | 276.5M |
| fairy tale but | 4 | 412K | 8.3M |
| the boy who | 25 | 140K | 565.0M |
| the girl who | 23 | 36K | 148.0M |
| nobody knew that | 25 | 2K | 8.4M |
| underdog story animation | 25 | 541 | 10K |
| revenge story animation | 24 | 1.4M | 145.0M |
| pov story roblox | 21 | 34K | 28.0M |
| roblox story animation shorts | 6 | 3.5M | 16.2M |
| the sword roblox story | 25 | 28K | 7.7M |
| roblox kingdom story | 23 | 2K | 2.8M |
| roblox secret power story | 25 | 9K | 6.2M |
| roblox hero story | 24 | 166K | 3.2M |
| roblox villain story | 25 | 46K | 74.0M |
| animated short story twist | 5 | 43K | 12.2M |
| roblox noob to pro story | 25 | 3.5M | 126.0M |
| story time animation shorts | 17 | 1K | 5.1M |
| roblox family story | 26 | 208K | 66.0M |
| what if story animation | 1 | 453K | 453K |
| roblox king story shorts | 22 | 1K | 7.0M |

"New" means not already found by an earlier search. Two things stand out. "underdog story animation" returns almost nothing anyone watches (median 541 views): nobody searches for the word "underdog", even though the shareholder loves underdog stories. And the searches closest to our own lane (sword, kingdom, king, secret power) have some of the lowest medians. MEASURED.

**Columns.** `video_id, kind (short/video), title, channel, views_text, views, length_text, length_s, published_text, age_days, first_search, rank_in_search, searches`.

**Conversions.** "1.1M" and "1.1 million" become 1,100,000; "2.8K" becomes 2,800; "No views" becomes 0. Age text becomes days: minutes and hours as fractions of a day, 1 week = 7, 1 month = 30.4, 1 year = 365. Length "39:10" becomes 2,350 seconds.

**Gaps in the columns.** The Shorts shelf does not show the channel name or the length, so those cells are empty for Shorts. Ordinary videos have both.

## 2. What a search-page sample cannot tell us

Read every table below with these in mind.

- **It is ranked by YouTube.** These are the videos YouTube chose to show a signed-out American viewer for 30 searches today. They are not a random sample of what was uploaded.
- **Survivors only.** Deleted, hidden and never-surfaced videos are missing. Old videos that still show up are the ones that did well.
- **Views count starts, not enjoyment.** Since 31 March 2025 a Shorts view counts "the number of times a Short starts to play or replay, with no minimum watch time requirement" (FIRST-PARTY, https://support.google.com/youtube/answer/10059070). A Short that people swipe away after one second can still have a big view count.
- **No retention data.** We cannot see how long anyone watched, or where they left.
- **Titles are not stories.** A title tells us what was promised, not how the story was told or whether it paid off. Many top Shorts here are not narrated stories at all: "Noob vs Pro" game skits, Minecraft animation series, music edits.
- **No channel size.** A big channel's weakest Short beats a new channel's best. The Shorts shelf hides channel names, so I could not adjust for this. It is probably the biggest hidden factor.
- **Age text is coarse.** "1y ago" covers anything from 12 to 23 months.
- **The searches shape the features.** A title feature can look good or bad because of the search that found it. I show which search each feature mostly came from.
- **Many tests.** I tested about 20 title features. At p < 0.05, about one of them could show up by chance.
- **Tagging is by keyword.** A regular expression decides whether a title is "sad" or "about a king". It will misread some titles.

## 3. Views and age

MEASURED, all 658 Shorts:

| Age (from "x ago" text) | Count | Median views | 90th percentile | Max |
|---|---|---|---|---|
| under 1 day | 179 | 1K | 16K | 289K |
| 1 to 7 days | 107 | 23K | 198K | 15.0M |
| 1 week to 1 month | 141 | 63K | 3.1M | 13.3M |
| 1 to 6 months | 106 | 911K | 8.7M | 64.0M |
| 6 to 12 months | 87 | 2.0M | 28.0M | 204.0M |
| over 1 year | 38 | 10.5M | 66.0M | 565.0M |

- Rank correlation between age and views: **0.75** for Shorts, 0.58 for long videos.
- 179 of 658 Shorts (27%) were under a day old. Search pages show a lot of brand-new uploads, mostly with a few hundred to a few thousand views.
- A straight-line fit on the 451 story-lane Shorts at least a day old: log10(views) = 3.76 + 0.95 x log10(age in days), R squared 0.31. Put simply, a Short in these results has about 5,800 views per day of age, on a typical path, and age alone explains about a third of the spread. The rest is the story, the title, the channel and luck.

**What this means for reading "top tenth versus bottom half".** On raw views, the top tenth of story-lane Shorts has a median age of 365 days and the bottom half a median age of under 1 day. A raw comparison mostly compares old with new. So the main comparison below (table C) uses each Short's views divided by what its age predicts: "x2" means twice the views expected for its age.

## 4. What the top has in its titles

### Table C. Age-adjusted: top tenth (45 Shorts) against bottom half (226 Shorts)

451 story-lane Shorts at least one day old. MEASURED.

| Title feature | Top tenth | Bottom half | Count with it | Median "times expected", with | without |
|---|---|---|---|---|---|
| world rule ("In this town/world", "if you", "everyone", "nobody") | 4/45 (9%) | 37/226 (16%) | 75 | x1.69 | x1.56 |
| "In this town / world / ..." as the first words | 2/45 (4%) | 22/226 (10%) | 48 | x1.94 | x1.56 |
| "The boy / girl / kid who" or "a boy / a girl" | 7/45 (16%) | 13/226 (6%) | 35 | x2.86 | x1.47 |
| a number | 5/45 (11%) | 52/226 (23%) | 92 | x1.19 | x1.66 |
| a question mark | 2/45 (4%) | 12/226 (5%) | 22 | x0.84 | x1.58 |
| secret / hidden / nobody knew | 2/45 (4%) | 15/226 (7%) | 26 | x0.78 | x1.60 |
| revenge / karma / bully | 3/45 (7%) | 24/226 (11%) | 42 | x1.36 | x1.60 |
| twist promise (twist, but, until, ending, actually) | 2/45 (4%) | 15/226 (7%) | 26 | x1.07 | x1.60 |
| emotion word (sad, cry, love, heart, broken, emotional, crying emojis) | 10/45 (22%) | 34/226 (15%) | 79 | x2.82 | x1.44 |
| power / hero / chosen / king / sword / legend | 3/45 (7%) | 61/226 (27%) | 99 | x0.83 | x1.76 |
| family (mom, dad, sister, brother, rich, poor) | 4/45 (9%) | 23/226 (10%) | 42 | x0.90 | x1.60 |
| noob / pro / hacker | 7/45 (16%) | 4/226 (2%) | 23 | x8.67 | x1.44 |
| names a current game or brand character | 7/45 (16%) | 5/226 (2%) | 25 | x9.94 | x1.44 |
| mocked, then rises ("laughed at", "underestimated", "until") | 0/45 (0%) | 12/226 (5%) | 17 | x0.85 | x1.61 |
| glow up | 0/45 (0%) | 13/226 (6%) | 18 | x0.25 | x1.61 |
| POV | 0/45 (0%) | 4/226 (2%) | 6 | x1.42 | x1.58 |
| an emoji | 29/45 (64%) | 106/226 (47%) | 225 | x1.77 | x1.42 |
| an ALL-CAPS word | 9/45 (20%) | 59/226 (26%) | 111 | x1.47 | x1.62 |
| "The [Thing]" (2 or 3 words starting "The") | 0/45 (0%) | 5/226 (2%) | 8 | x1.49 | x1.58 |

### Which of these hold up

A shuffle test (2,000 shuffles) asks how often a gap this big appears by chance. The last two columns show how much of each feature came from one search. MEASURED.

| Feature | n | With / without | p | Searches it came from | Biggest single source |
|---|---|---|---|---|---|
| names a current game or brand character | 25 | x6.88 | 0.002 | 7 | roblox noob to pro story (9) |
| power / hero / chosen / king | 99 | x0.47 | 0.004 | 16 | the sword roblox story (21) |
| noob / pro / hacker | 23 | x6.00 | 0.009 | 2 | roblox noob to pro story (22) |
| glow up | 18 | x0.16 | 0.011 | 1 | roblox glow up story (18) |
| emotion word | 79 | x1.95 | 0.033 | 23 | roblox sad story (24) |
| "The boy / girl / kid who" | 35 | x1.95 | 0.136 | 7 | the boy who (15) |
| secret / hidden / nobody knew | 26 | x0.49 | 0.177 | 9 | roblox secret power story (10) |
| a number | 92 | x0.72 | 0.196 | 27 | the sword roblox story (8) |
| an emoji | 225 | x1.25 | 0.232 | 29 | roblox sad story (22) |
| revenge / karma / bully | 42 | x0.85 | 0.603 | 8 | revenge story animation (21) |
| world rule | 75 | x1.08 | 0.773 | 15 | nobody knew that (12) |

How to read this honestly:

- **Emotion words** are the most trustworthy result: spread across 23 searches, a two-fold gap, p = 0.03. Still only a correlation, and with about 20 features tested a p of 0.03 would not survive a correction for many tests (0.05 / 20 = 0.0025). Treat it as a lead, not a finding. (Added in review.)
- **Power, hero, king** titles do badly. Review note: the keyword match had no word edges, so "king" also caught "parking", "asking" and "taking", and "power" caught "superpower". Matched as whole words the group is 78 Shorts, still x0.47, p about 0.01 (recomputed in review, 5,000 shuffles). Also, 21 of the 99 came from our own "sword" search and many from "kingdom" and "king" searches, where small new uploads dominate. Two readings fit: (a) titles that announce power do worse, or (b) our lane is full of small makers. Both say the same thing to us: a story that sells itself on "a nobody gets a power or a crown" lands in a crowded, low-view pile.
- **Noob / pro and named games** do very well, but almost all came from one search and ride famous games (Steal a Brainrot, Dead Rails, Grow a Garden) and existing series. We cannot use real games or brands (house limit). What could transfer is the shape: a visible contest between an underdog and a show-off. That transfer is a guess, not a measurement.
- **Glow up** does badly, from one search only. Weak evidence; we were not going to use it anyway.
- **"The boy who / The girl who"** looks good (x1.95, top tenth 16% against 6%) but is not significant (p = 0.14). Weak.
- **"Secret" in the title** gives no lift (x0.49, p = 0.18). Weak. It suggests the secret belongs inside the story, not on the label.
- **Title length:** the top tenth's median is 7 words and 40 to 45 characters, hashtags removed; the bottom half's is 8 words and 43 to 45 characters. Both have a median of 2 hashtags. No real difference.

### Raw comparison, for the record (not age-adjusted)

All 617 story-lane Shorts. Top tenth = 61 Shorts at 8.4M views or more; bottom half = 309 at 37K or fewer. The top tenth's median age is 365 days and the bottom half's is under 1 day, so this mostly shows old against new. Biggest gaps: "In this town" openers make up 2% of the top tenth and 16% of the bottom half, because the trend is recent; noob/pro is 11% against 2%; emotion words are 18% against 10%. The commonest first two words in the bottom half are "in this" (50 of 309). MEASURED.

### Story types by title keyword

Age-adjusted median "times expected", 451 Shorts at least a day old. MEASURED.

| Type | Count | Median "times expected" |
|---|---|---|
| the boy / girl who | 28 | x5.09 |
| sad / emotional | 61 | x3.06 |
| noob / pro / hacker, glow-up, transformation | 44 | x2.74 |
| world rule (in this town, everyone, nobody, if you) | 74 | x1.62 |
| bully / revenge / karma | 41 | x1.49 |
| horror / monster | 14 | x1.46 |
| family (mom, dad, sibling, rich/poor) | 45 | x0.87 |
| power / hero / king / chosen | 97 | x0.85 |
| fairy tale | 5 | x0.23 |
| reddit / storytime / true story | 12 | x0.12 |

Small groups (under 20) are noise. The pattern agrees with the table above: titles about a person and a feeling beat titles about power.

### Settings and types at the very top

Of the 25 most-viewed story-lane Shorts (20M to 277M views, almost all one to five years old), counting by title, with overlaps: 9 are tied to a famous game or series (Minecraft characters, Rainbow Friends, Doors, Dead Rails, Steal a Brainrot, Grow a Garden); 5 are noob-against-pro or "they laughed at the noob" pieces; 4 are revenge or bullying pieces; 3 are sad, loss or love pieces; 2 are "the boy / kid who" titles; none is a kingdom, sword or chosen-one story; none is an "In this town" story. One counterexample to "power titles do badly": a 4-month-old "the kid who could [do an impossible thing]" Short has 21M views. Settings are everyday: school, home, a town street, a game map. MEASURED from titles only; 25 videos is a small group.

## 5. What YouTube itself says (read today)

All FIRST-PARTY. Quotes are exact.

**What it counts.**

- Shorts views: "Views will count the number of times a Short starts to play or replay, with no minimum watch time requirement." The old metric is kept as "Engaged views" "so you can see how many viewers chose to continue watching your video." Payment and Partner Program eligibility "will both be based on 'Engaged Shorts views.'" (https://support.google.com/youtube/answer/10059070)
- Engaged views: "How many times viewers stayed to watch past the initial seconds, not including any loops." Stayed to watch: "The percentage of times viewers stayed to watch past the initial seconds of a Short." Average percentage viewed: "Average percentage of a video watched among those who stayed to watch." (https://support.google.com/youtube/answer/12220281)
- From November 2026, public view counts also "incorporate co-views by estimating the number of individual viewers watching together on TV screens." (https://support.google.com/youtube/answer/12220281 and https://support.google.com/youtube/answer/2991785)
- YouTube may "temporarily slow down, freeze, or change your metric count, and discard low-quality playbacks." (https://support.google.com/youtube/answer/2991785)

**What keeps people watching, in YouTube's words.**

- The retention report reads like this: flat means "viewers are watching that part of your video from start to finish"; "Gradual declines mean that viewers are losing interest over time"; "Spikes appear when more viewers are watching, rewatching, or sharing those parts"; "Dips mean that viewers are abandoning or skipping at that specific part." (https://support.google.com/youtube/answer/9314415)
- A high intro percentage "could mean: The content in the first 30 seconds matched the viewer's expectation of the video's thumbnail and title." (same page)
- "If the top moments are occurring in a later portion in the video, consider introducing the compelling content earlier in the video—audience sizes typically decrease over the length of the video." (same page)
- A spike can also mean "Your content isn't clear and your audience had to rewatch a section." (same page)
- Note from the same page: key moments are only shown when a video is "at least 60 seconds long and have at least 100 views." Our clips qualify on length.

**What the recommendation system uses.**

- "We recommend videos based on things such as: What your audience watches and doesn't watch; How much time they spend watching; What they like and dislike; If they mark a video as 'not interested'." And: "rather than trying to find a secret code to these systems, focus instead on making videos that you think will resonate with your audience." (https://www.youtube.com/creators/grow/understand-your-audience/)
- "Understanding a user's viewing behaviour, likes, dislikes, subscriptions and feedback, including from satisfaction surveys, helps us do this most effectively." YouTube also uses "external evaluators to help us understand how an average viewer might perceive the content." (https://www.youtube.com/howyoutubeworks/product-features/recommendations/)

**Titles.**

- "Make sure titles accurately reflect your video and get to the point quickly. Use important keywords early, avoid overusing caps or emojis, and choose between searchable titles or curiosity-driven ones based on how viewers might discover your content." (https://www.youtube.com/creators/grow/optimize-your-content/)
- "Your thumbnail grabs attention, and your title tells viewers what to expect. Keep both clear and accurate." (https://www.youtube.com/creators/grow/understand-your-audience/)
- YouTube can test several titles and thumbnails: "Upload multiple thumbnail and title options, and let YouTube test what grabs attention and drives watch time." (https://www.youtube.com/creators/grow/optimize-your-content/)

**Shorts format facts that affect a three-minute story.**

- Shorts can be up to three minutes: "This gives you more time to tell your stories." (https://support.google.com/youtube/answer/15424877)
- "Any Short that is over one minute in duration with an active copyright claim of any type, including manual claims, will be blocked globally on YouTube." (same page). Our clips are over a minute, so every sound must be our own or cleared.
- The upload screen has a "Get feedback" button "to get an analysis of your video's hook, pacing, and more." (https://support.google.com/youtube/answer/10059070). Free, and worth trying on each clip before it goes public.
- YouTube's general Shorts advice: "Consider universal appeal ... common topics anyone can relate to." It also suggests asking viewers to like and comment. (https://support.google.com/youtube/answer/13363900)
- YouTube's creator page says Shorts are "No scripts, no pressure, just pure creativity" (https://www.youtube.com/creators/shorts/). That is marketing for casual makers and does not apply to narrated stories.

**Pages read today.** https://www.youtube.com/creators/ ; https://www.youtube.com/creators/shorts/ ; https://www.youtube.com/creators/create/shorts/ (same content as the previous page) ; https://www.youtube.com/creators/grow/optimize-your-content/ ; https://www.youtube.com/creators/grow/understand-your-audience/ ; https://www.youtube.com/howyoutubeworks/product-features/recommendations/ ; https://support.google.com/youtube/answer/9314415 ; https://support.google.com/youtube/answer/12220281 ; https://support.google.com/youtube/answer/10059070 ; https://support.google.com/youtube/answer/15424877 ; https://support.google.com/youtube/answer/2991785 ; https://support.google.com/youtube/answer/12340301 ; https://support.google.com/youtube/answer/13363900 ; https://support.google.com/youtube/answer/12921536. The Help Center search pages (`/youtube/search?q=...`) returned an empty shell without results, so I followed links from the article pages instead.

**What YouTube does not say.** None of these pages gives a number for a good "stayed to watch" rate, a good average percentage viewed, or an ideal length. None says what kind of story works. I found no first-party page on hooks beyond the retention notes above.

## 6. The reference script in numbers

MEASURED on the private transcript (one script, about 8.8 million views). Shape only. Nothing quoted.

| Measure | Value |
|---|---|
| Words | 797 |
| Sentences | 95 |
| Words per sentence | mean 8.4, median 7, longest 25 |
| Sentences of 6 words or fewer | 43 of 95 (45%) |
| Median sentence length by quarter | 9, 8, 6.5, 6 words |
| Sentences per quarter | 22, 24, 24, 25 |
| Quoted spoken lines | 10 |
| First-person words (I, me, my) | 52 |
| Sentences ending in a question mark | 1 (the second sentence, a question put to the viewer) |
| Speed | 797 words in 2:45 is about 290 words a minute: a fast read |

Where the beats fall, as a share of the words (and the second they would land at 2:45):

| Beat | Share of length | About |
|---|---|---|
| World rule with stakes | 0% | 0 s |
| The catch, played as a joke | 2% | 3 s |
| The secret | 6.5% | 11 s |
| Hero named, lowly job | 10% | 16 s |
| How the secret began (a memory) | 11% | 19 s |
| The motto the story will overturn | 24% | 39 s |
| Villain arrives | 30% | 49 s |
| The cheat is glimpsed | 37% | 61 s |
| The cheat wins in public | 42% | 70 s |
| Villain's cruelty begins | 46% | 76 s |
| Someone loved is hurt | 50% | 83 s |
| Hero protests and is humiliated | 55% | 90 s |
| Hero finds proof | 60% | 99 s |
| The choice, said plainly | 66% | 109 s |
| Showdown begins | 67% | 111 s |
| Cheat exposed | 71% | 117 s |
| The dare, then the villain fails | 79% | 131 s |
| Hero succeeds; the opening pays off | 87% | 143 s |
| Villain's fate, then what changed in the hero | 93% | 153 s |
| Last line (25 words, the longest stretch at the end) | 97% | 160 s |

What the numbers show:

- A new turn arrives about every 6% of the length, or about every 10 seconds. The longest gap between beats is the 12% stretch from the origin memory to the motto, and that stretch is filled with jokes.
- The story asks only one question with a question mark. Every other open question is raised by a fact (a secret, a cheat, a hurt), not by asking.
- The hurt comes at the midpoint. The story becomes personal at exactly half way, which is the "who cares" answer the shareholder found missing in "The Tag".

The script is one example, so these are a template, not a law.

## 7. Ten writing moves the numbers support

Each move names its evidence and its label. Where the evidence is weak, it says so.

**1. Make the first 30 seconds deliver what the title promised.**
YouTube says a high intro percentage could mean the first 30 seconds "matched the viewer's expectation of the video's thumbnail and title", and Shorts are paid on views that "stayed to watch past the initial seconds". FIRST-PARTY (9314415, 12220281, 10059070). The reference states its world rule in the first words and its secret by 11 seconds. MEASURED (one script).
*In practice:* rule in sentence one, secret by the tenth second (under 8% of the words), no warm-up.

**2. Put the best material earlier than feels natural.**
"Consider introducing the compelling content earlier in the video—audience sizes typically decrease over the length of the video." FIRST-PARTY (9314415). The reference has a new turn about every 10 seconds and reaches the hurt by half way. MEASURED.
*In practice:* write a beat sheet with seconds on it. If any gap is over 15 seconds with no new fact, joke or threat, cut or move something.

**3. Lead with a person and a feeling, not with a power.**
Titles with feeling words get about 2 times the views their age predicts (p = 0.03, 79 Shorts from 23 searches). Titles about power, heroes, kings or swords get about half (p = 0.004, 99 Shorts). MEASURED, correlation only, and the power group leans on our own lane's searches.
*In practice:* the stakes the viewer feels are the loved one who gets hurt, not the crown. The premise card should say who could lose what. The power is the means.

**4. Do not sell the story as "a nobody gets a crown, a sword or a secret power".**
In our sample, 26 Shorts mention a sword (median 27,500 views), 33 mention a king or kingdom (median 2,000, 23 of them under a week old), and "roblox secret power story" has a median of 9,000. MEASURED. The pile is full of new, small uploads.
*In practice:* keep the underdog engine the shareholder loves, but change the costume. Find a setting and an object no one in these searches uses. Check it with the originality search in the playbook before pitching.

**5. Do not open with "In this town".**
74 Shorts in the sample open with "In this town" or "In this world"; 46 are under a week old. After allowing for age, the opener shows no reliable lift (48 Shorts at least a day old, x1.24, p about 0.47). MEASURED. The first study reached the same view from channel numbers.
*In practice:* keep the habit underneath it (state the world's rule first), but write the rule in our own words and our own setting.

**6. Put the secret inside the story, not in the title.**
Titles saying "secret", "hidden" or "nobody knew" did no better and maybe worse (x0.49, p = 0.18, 26 Shorts). Weak, MEASURED. The reference's title names an object, and its secret arrives at 6.5% of the story. MEASURED. The pull of a held-back fact is the "information gap" idea: curiosity rises when people know there is a gap and how big it is. RESEARCH (recalled): George Loewenstein, 1994, "The psychology of curiosity", Psychological Bulletin. I did not open it today.
*In practice (drawer only; see the banner):* title names the object ("The [Thing]"). Note our own table: "The [Thing]" titles were 0 of the top tenth (8 Shorts), so this rests on one script, not on the sample. Sentence one names the rule. The secret is told plainly early, so the viewer waits for it to come out, not for it to be explained.

**7. Make the contest visible: an underdog against a show-off, with a test anyone can judge.**
"Noob vs pro" titles get about 6 times their expected views. MEASURED, but 22 of 23 come from one search and most ride famous games, which we cannot use. The reference's showdown is a public test with a prop, a dare and a clear fail-then-succeed. MEASURED (one script). Which part does the work is a guess.
*In practice:* a duel in front of a crowd, with an object the camera can show and a yes-or-no result. No real games or brands.

**8. Short sentences, getting shorter towards the end.**
The reference has a median of 7 words, 45% of sentences at 6 words or fewer, and falls from 9 words in the first quarter to 6 in the last. MEASURED (one script). Why it works is CRAFT LORE: faster lines make the climax feel faster.
*In practice:* after drafting, count. Aim for a median of 7 or 8 words, and make the showdown section the shortest-sentenced part.

**9. Make the reversal easy to see, so any rewatch is for joy and not for confusion.**
YouTube says a spike can mean "Your content isn't clear and your audience had to rewatch a section." FIRST-PARTY (9314415). The shareholder said some earlier twists were "difficult to understand". In the reference, the cheat is shown at 37%, used at 42% and exposed with an object at 71%: three looks at the same prop before it matters. MEASURED.
*In practice:* show the cheat's object at least twice before the reveal, and let the reveal be something the crowd sees, not something the viewer works out.

**10. Fit the clock and keep the sound clean.**
The reference reads about 797 words in 2:45 (about 290 words a minute). Our 650 to 750 words in up to 3:00 is about 220 to 250 words a minute: slower, so every line has to earn its seconds. MEASURED. Any Short over one minute with a copyright claim of any type "will be blocked globally". FIRST-PARTY (15424877).
*In practice:* stay under 750 words. Use only our own or cleared music and sound effects. Run YouTube's free "Get feedback" check on hook and pacing before publishing (10059070).

## 8. Tactics we reject

Each of these shows up in the sample or in YouTube's own advice, and each fails the house limits.

- **Riding real games, brands or other creators' characters.** Strong in our numbers (x6.88). Rejected: house limit on real brands, plus claim and copyright risk.
- **Titles that promise a twist or a "Part 1" the story does not pay off.** This cheats the viewer. YouTube also says it uses "not interested" and satisfaction surveys (FIRST-PARTY). Rejected.
- **Rage-bait bullying for its own sake.** Bully and revenge titles show no reliable lift anyway (x0.85, p = 0.60). Cruelty must serve the story and be answered by it.
- **"True story" labels on fiction.** Reddit-style "true story" titles do badly in our sample anyway (12 Shorts, x0.12). Rejected as dishonest.
- **Begging for likes and comments.** YouTube suggests asking (13363900). We keep the first study's rule: end on the payoff line and stop. Unproven either way.
- **Loops built to fake rewatches.** Engaged views exclude loops (FIRST-PARTY, 12220281), so it would not help payment. Rejected as a trick.

## 9. What I could not check

- Retention for any video. It needs our own uploads and Studio access.
- Channel size for Shorts. The shelf hides it.
- Lengths of Shorts. The shelf hides them, so I cannot say whether 2 to 3 minute Shorts do better or worse than 30-second ones.
- Whether any of these Shorts are narrated. That needs watching or transcripts.
- TikTok. Not reachable from here.
- Personalised or non-US results. The pages were fetched signed out with US English settings.

Next step that would turn this into real evidence: publish two or three of our own clips and read "Stayed to watch", "Average percentage viewed" and the key-moments dips in Studio. Then compare those numbers with the beat sheet in section 6.

## Reproducing this

Scripts (kept outside the download folder): `/tmp/claude-0/s/029038839925/scratchpad/scripts-perform/` (`fetch.sh`, `extract.py`, `analyse.py`, `resid.py`, `shape.py`). Raw pages: `/tmp/claude-0/s/029038839925/scratchpad/study/perform-yt/` (search pages) and `.../study/perform-guide/` (help pages). The scratchpad can be cleared; the CSV in `research/story-craft/data/` is the durable copy.
