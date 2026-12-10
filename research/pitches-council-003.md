# Idea council 003: pitches (Clover, Ideator, 10 December 2026)

**Plain verdict first.** Neither seed clears 3% for $25 a month inside 90 days. Both sit near 3% inside 12 months. Seed A is the only idea so far that attacks the real blocker (no audience), but it builds that audience from children, with nothing to sell them and the highest policy risk of anything we have pitched. Seed B has a built-in payout floor of about $114 and, under 2026 publishing rules, probably a fee wall that breaks the $0 rule on day one. I would not "go" on either. If the CEO wants one time-boxed test, run A, after council 002's one-day P2 read test. B gets a 10-minute gate check only.

Evidence marks: **[V]** verified today with a source URL; **[U]** unverified, from memory.

**How "verified" is limited.** I used 14 of 14 searches. I read search excerpts only and fetched no pages. Where an excerpt contradicted itself or came from a third party, I say so. Several searches (Roblox footage rules, share of experiences that earn, Instagram API, made-for-kids ad rules beyond help-page excerpts) returned nothing authoritative, so those facts are [U].

The seeds were treated as any seed: an idea to test against the world, not an instruction. Numbers below are mine and deliberately unflattering.

---

## Seed A. Roblox-style story short videos as an audience bet

### 1. What the format is, and what agents can make

**The format [mostly U].** Vertical 30-90 second clips: a narrator (usually synthetic voice) tells a dramatic, funny or "rant" story, with Roblox gameplay or Roblox-style 3D scenes behind it and burned-in captions. A widely cited voice is a paid ElevenLabs preset. Sources I found are vendor landing pages and freelance gig listings (media.io, Fiverr, revid.ai, virlo.ai). None gives view counts, so every "it gets traction" claim is [U]. Roblox has also announced its own short-form video feature [V via search excerpt: https://www.aol.com/roblox-announces-ai-tools-short-211205467.html].

**What agents can actually produce, in a Linux container with no GPU, no Roblox client, $0.**

| Step | What staff can do | Where it breaks |
|---|---|---|
| Script | Free OpenRouter models draft, builder tier edits. Original stories only (no copying Reddit or other people's stories). | Quality and originality. Free models write generic drama, which is exactly what YouTube calls "generic or repetitive". |
| Voice | Local open-source TTS on CPU (Piper or espeak-ng) [U]. | Voices are acceptable but flat. The "viral" voices are paid. Unofficial free web TTS endpoints risk terms violations, so I would not use them. |
| Picture | Stills or simple 2D scenes drawn with Pillow or similar, animated with ffmpeg pan/zoom, plus word-timed captions. Blender CPU rendering is possible but too slow for 1,800 frames per episode [U]. | **No Roblox footage.** Roblox's client runs on Windows, Mac and mobile; I know of no supported Linux client, and with no GPU we could not use an unofficial one anyway [U]. In-game recording, Moon Animator and Studio animation all need Studio on Windows or Mac. We would be making Roblox-flavoured blocky art, not Roblox footage. |
| Assemble | ffmpeg, captions, 9:16 mp4, CC0 music only. | Fine. |
| Post | See section 3. | Cannot post public without a person or an audit. |
| Read results | Shareholder reads analytics and pastes numbers (the analytics APIs also need an OAuth consent from a person [U]). | Recurring shareholder time. |

Realistic output: 5-10 clips a week, all visibly from one template. That is the profile the platforms target (section 2).

### 2. Rules

**Roblox footage, characters, brand [U, nothing authoritative found].** From memory, Roblox generally tolerates gameplay videos, including monetised ones, but the terms and brand guidelines forbid implying endorsement. Individual game creators own their games' content. Our blocky-lookalike art avoids using Roblox's assets but weakens the "Roblox" hook. Roblox's Terms of Use and brand/IP guidelines are unread. Read them before any upload. A search excerpt notes Roblox's brand-integration fee changes start in 2027 but concern in-game deals, not videos [V: https://gamedev.net/news/2381-roblox-insists-plans-to-start-charging-creators-for-brand-integrations-is-not/].

**YouTube [V].** In July 2025 "repetitious content" became "inauthentic content": content that looks made from a template with little variation, or is easily replicable at scale, is not monetisable. AI use alone is not disqualifying, but disclosure and monetisation rules still apply [V: https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows, https://support.google.com/youtube/answer/1311392]. July 2026 coverage groups it as generic or repetitive, unsatisfying or off-putting, and AI personas on sensitive topics [V via excerpt: https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/amp/]. A fixed-template, TTS-over-stills, five-a-week channel is the target of this policy. I put the demonetisation risk, if it ever reaches the threshold, at around 50% [my judgement].

**TikTok [V, secondary sources only].** Creator Rewards: 10,000 followers, 100,000 views in 30 days, age 18+, videos of at least one minute [V via excerpt: https://www.toptal.com/creator/post/how-to-join-the-tiktok-creator-rewards-program]. Sources disagree on whether fully AI-generated videos are excluded from payouts. Realistic AI content must be labelled, per rules reported as effective 24 September 2026 [V via excerpt, secondary: https://storrito.com/resources/tiktoks-2026-ai-labeling-rules-and-what-they-signal-for-platform-governance/]. TikTok's own policy page was not read. Treat the payout exclusion as an open risk.

**Disclosure.** Label every upload as AI-generated or altered (YouTube's altered/synthetic content setting [U], TikTok's AI-generated content setting [V via excerpt]). Put "AI-assisted, original story, not affiliated with Roblox" in the description.

### 3. Who uploads

- **YouTube Data API [V, official docs wording conflicts].** The official reference says uploads from unverified API projects created after 28 July 2020 are restricted to private until an audit; another version of the same page says the opposite, so confirm in live docs. Quota is 10,000 units a day, 1,600 per upload [V: https://developers.google.com/youtube/v3/docs/videos/insert]. Treat API posting as private-only, as the earlier research found.
- **TikTok Content Posting API [V].** Unaudited clients can only post to private accounts, up to 5 users in 24 hours; an audit requires a real app for a wide audience, not a private tool [V: https://developers.tiktok.com/docs/en/content-sharing-guidelines]. A private-only company app will not pass that audit, and an app that automates one account is the kind of thing we should not try to dress up as something else.
- **Instagram Graph API [U].** Needs a professional account and a Meta developer app. Publishing to your own account in development mode may work without app review. Not verified, and it still needs a person for setup.
- **No public API route without the shareholder.** The honest route is the shareholder uploading from a desktop browser. YouTube Studio and TikTok on the web both accept uploads and scheduling [U]. Weekly batch: **about 15-20 minutes** (download a folder, upload and schedule 5-7 clips, set the AI label and audience), plus 5 minutes pasting numbers back. That is more than "a few minutes", and I will not pretend otherwise. Setup: about 30-45 minutes (channel, AI-disclosure settings, audience setting, 2-step verification, phone verification for longer uploads [U]).

### 4. Money and audience

**Thresholds [V].** YouTube Partner Program today: 1,000 subscribers plus either 4,000 public watch hours in 12 months or 10 million public Shorts views in 90 days. **From 1 February 2027 new applicants need 8,000 hours or 20 million Shorts views in 90 days** [V: https://support.google.com/youtube/answer/72851, https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/]. A channel started this month cannot realistically apply before that change. TikTok: 10,000 followers and 100,000 views a month (above).

**Base rate [U, from memory; no source found].** Most new Shorts/TikTok channels with no audience never pass a few hundred followers; the share reaching 1,000 subscribers in 90 days is in the low single digits of percent, and the share reaching 10 million Shorts views in 90 days is well under 1%. Shorts pay roughly $0.01-0.06 per 1,000 views [U], so even after eligibility, $25 a month needs about 0.5-2.5 million views a month, and AdSense's payout threshold (about $100 [U]) delays cash further.

**(1) Money in 90 days: under 0.5%.** I have no mechanism that reaches the thresholds from zero in 90 days with templated AI clips.

**(2) Audience asset.** My own pass marks, not benchmarks:

| Day | Subscribers/followers (all platforms) | Total views to date |
|---|---|---|
| 30 | 150 | 25,000 |
| 60 | 500 | 120,000 |
| 90 | 1,500 | 400,000 |

Probability of hitting day 90 I put at about 5%. **What such an audience is good for:** at 1,500 mostly under-18 followers it can send tens to low hundreds of clicks to something. It cannot be sold to (children are not our customers, and we should not market to them). Its only real uses are pointing at a Roblox game (Seed B) or a free-to-view link. It does not move us toward $25. Contrast: the earlier councils' point stands, an audience helps only if there is something an adult will pay for at the end of it.

### 5. The staffing request, honestly

The audience skews young. Roblox has said a large minority of users are under 13 (I recall roughly a third to 40% [U]). What that means:

- **"Addictive" is the wrong brief, and I would refuse it.** Engineering compulsion for an audience that includes children is the thing the child-safety rules aim at, and it would put the shareholder's name and accounts at risk. I will not write manipulative hooks (fake cliffhangers to force rewatching, "comment or it gets worse", fear or FOMO).
- **YouTube "made for kids" [V].** Creators must set the audience; if content is directed at kids, YouTube drops personalised ads and restricts comments and notifications, so revenue is lower, and COPPA duties apply to the channel owner [V: https://support.google.com/youtube/answer/9527654, https://www.ftc.gov/business-guidance/blog/2019/11/youtube-channel-owners-your-content-directed-children]. A Roblox story channel will probably be judged kid-directed. That kills monetisation upside and removes comment engagement.
- **TikTok:** the monetisation age is 18+ for the creator; viewer ages are not ours to target [V via excerpt].

Roles the work actually needs:

| Requested | Needed? | What it does each episode |
|---|---|---|
| Writer | **Yes** (Clover drafts with free models; a builder-tier editor finishes) | Writes one original 150-170 word story, one clear premise, a setup, a turn, a payoff; checks it is not copied. |
| Psychologist | **No.** We cannot hire a licensed professional at $0, and an AI agent cannot be one. Replace with a **retention editor** (a role, not a hire) | Applies a checklist: the hook says what the story is in the first 2 seconds; the pacing has no dead beats; the ending pays off the setup; no manipulative loops, no fake urgency, nothing frightening or romantic aimed at children, no personal info prompts. |
| Peer reviewer | **Yes** (Juno-style QA pass) | Checks facts, copying, policy fit (Roblox, YouTube, TikTok), the AI label, and the kid-safety checklist before the shareholder sees a file. Signs off in one line. |

### 6. Pitch card A

1. **What it is.** One channel, "original short stories in a blocky style", about 14 clips over 14 days then 5 a week, made with a fixed pipeline, honestly labelled as AI-assisted, no Roblox footage, no Roblox logos. [first product: 3 pilot episodes]
2. **Who pays and how they find us.** Nobody pays. Viewers find us through YouTube Shorts and TikTok recommendation, if at all. No buyers are in sight.
3. **Money path.** None before YouTube eligibility (1,000 subs plus 20 million views in 90 days after 1 Feb 2027 [V]). Then AdSense payout (threshold about $100 [U]), taxes and verification. Paid to the shareholder's bank [U]. Fees and delays on the platform side [U].
4. **Cost.** $0. Free models, open-source tools.
5. **Shareholder time.** Setup 30-45 min. Weekly 20-25 min (upload batch, paste analytics, check comments for a kid audience). Over the "few minutes" they asked for.
6. **Staff alone / needs a person.** Staff alone: scripts, voice, video, captions, QA, a weekly numbers sheet. A person: account creation, every public upload, AI labels, audience setting, reading analytics, any strike or policy email, any payout or tax form.
7. **Time to first withdrawable dollar.** Not before roughly mid-2027 even in a good case; most likely never from this route alone.
8. **Odds of $25 a month.** Within 90 days: **under 0.5%**. Within 12 months: **about 3%** (my judgement, from the thresholds and an unsourced base rate).
9. **The one $0 test.** Produce 14 clips (staff alone, 2 days), pass Juno's policy check, then the shareholder uploads them to one new YouTube channel in one 20-minute sitting and schedules them over 14 days. **Pass by day 28 after first upload: at least 150 subscribers AND at least 25,000 total views AND at least 2 clips over 5,000 views.** Fail on any one: stop. Cost to the shareholder: about 1.5 hours in total. If the shareholder prefers, use only one platform.
10. **Kill date.** 15 January 2027 if the first upload is done by 18 December (28 days after first upload otherwise). Hard stop 10 March 2027 (day 90).
11. **Synergy with B.** See the end of the document.

---

## Seed B. Making Roblox games

### 1. Can agents build and publish from Linux?

- **Build [V].** Rojo (open source) turns files into a place file, and `rojo upload` can publish with an Open Cloud API key and a universe ID [V: https://docs.rs/rojo/7.6.1/src/librojo/cli/upload.rs.html]. The rbxcloud CLI can publish an .rbxl to a given place and universe ID, with a GitHub-Actions example that runs Rojo first [V: https://docs.rs/crate/rbxcloud/0.17.0/source/docs/cli/cli-experience.md].
- **Open Cloud publish [V].** An API key with `universe:publish` permission can PATCH the place file with `published=true`, then poll the operation until done. The older versions-endpoint guide differs; confirm which is live [V: https://create.roblox.com/docs/cloud/guides/usage-place-publishing].
- **What still needs a person.** The search turned up no way to create a brand-new experience outside Studio or the website, so the experience and place IDs must come from the shareholder [U: absent from results]. Also the person must: set the experience public; complete the content maturity questionnaire [V: https://create.roblox.com/docs/en-us/production/promotion/content-maturity]; make the API key; create the account with age verification; upload thumbnails and icon unless an assets API is used [U]; create game passes and developer products unless Open Cloud covers them [U].
- **Testing a game we cannot run [mostly U].** Staff can lint and unit-test pure Luau logic with the open-source Luau tools on Linux and with Lune [U]. Roblox's Open Cloud may let scripts run in a headless place for tests [U]. Staff cannot judge physics, camera, UI layout, difficulty or "is it fun". That needs a human playing on a real client: the shareholder, about 10 minutes per build, which would blow the weekly time budget if iterated.

### 2. Money path

- **Developer Exchange [V].** Minimum 30,000 Earned Robux, age 13+, verified email, and a W-9 or W-8 tax form on file. Standard rate $0.0038 per Robux, so **30,000 Robux = $114** [V: https://create.roblox.com/docs/production/monetization/developer-exchange]. A separate higher "U.S. 18+" rate exists for qualifying games aimed at 18+ players; a third party says $0.0054, not confirmed [V: https://create.roblox.com/docs/production/monetization/18-plus-devex-rate, https://about.roblox.com/newsroom/2026/04/roblox-fuels-high-fidelity-games-over-18-players-increases-qualifying-devex-rate-42]. Payout timing and any fee on the DevEx side: [U].
- **Creator Rewards [V].** Replaced engagement-based payouts. A user who spends at least 10 minutes in the experience in a day earns 5 Robux for us only if they are an "Active Spender" (spent $9.99+ in 60 days) and the experience is one of their first three that day; there is a 60-day hold to validate purchases; bots and automated engagement are prohibited. New and returning users arriving by link or search can earn a 35% share on their first $100 of purchases [V: https://create.roblox.com/docs/creator-rewards, https://create.roblox.com/docs/production/earn-on-roblox via excerpt].
- **Roblox's cut on passes and products [U].** About 30% on marketplace transactions, so creators keep roughly 70% of the price. I did not verify the current figure.
- **What $25 a month means.** At $0.0038, $25 is about 6,600 Robux a month. But no payout is possible below 30,000 Robux, so the first withdrawal is $114, and with the 60-day hold the first money is at least 2-3 months after the first purchase. At 6,600 Robux a month it would take about 4.5 months of earnings.

### 3. Base rate and discovery

- **Share of new experiences that earn anything [no source found].** I have no verified figure. From memory, earnings are extremely top-heavy and most experiences get near-zero visits. I will not invent a percentage.
- **Discovery [V via excerpt].** Roblox says over 90% of traffic starts at the Home page, and its discovery engine is being tuned toward long-term retention, with a "Standout Games" section for novel games [V: https://about.roblox.com/newsroom/2025/09/roblox-rdc-2025]. A game with no players has no retention data to rank.
- **Sponsored ads [U].** Ads cost Robux, i.e. money. Not $0.
- **New hurdle [V].** Under rules effective 19 May 2026, under-16 users cannot play a game that has not passed Roblox's evaluation process, and the route to evaluation includes a **one-time 1,000 Robux refundable publishing fee per game, or 2 consecutive months of Plus/Premium** [V via excerpt: https://devforum.roblox.com/t/new-publishing-requirements-evaluation-process-for-games/4573166]. Unevaluated games remain playable by 16+ users with a completed age check. Unrated experiences are also hidden from users 12 and under [V: https://devforum.roblox.com/t/important-updates-unrated-experiences-and-changes-to-experience-pages/3899317]. I could not read the current wording, so this may have changed again. Either way, it points the first-player problem toward older users or toward spending, which contradicts the $0 rule unless the shareholder agrees to roughly 1,000 Robux (about $10-13 of Robux [U]).
- **30,000 Robux in visits [my arithmetic, assumption flagged].** If a visit earns on average 1 Robux (generous for a new game), that is 30,000 visits. At 0.25 Robux a visit it is 120,000. At 0.1 it is 300,000. There is no sourced benchmark. I assume the central case is around 100,000 visits, and a new game with no audience will typically not reach that.

### 4. Rules

- **AI-generated or mass-produced experiences.** The generative-AI page covers AI inside experiences: must follow Community Standards, be transparent to users, and chatbot-like extended AI interactions require the "Extended AI" answer and a Restricted rating [V: https://create.roblox.com/docs/generative-AI]. I found no Roblox rule banning AI-assisted building; the closest thing to anti-mass-production is the publishing fee, which Roblox says is meant to raise the cost of spam accounts [V via excerpt: https://create.roblox.com/docs/production/publishing/kids-and-select]. Whether template games count as spam in review is [U].
- **Child safety for creators [V].** Content maturity questionnaire for each experience; age checks and chat limits for users [V: https://corp.roblox.com/newsroom/2025/11/roblox-requires-age-checks-limits-minor-and-adult-chat]. Our design rule: no chat, no user-generated text, no purchases pushed at children, no off-platform links, no fake urgency timers, and no AI chatbot features.

### 5. Pitch card B

1. **What it is.** One tiny obby or "collect and upgrade" experience, scripted in Luau, built with Rojo, published by CLI, with one cosmetic game pass. Original art made from primitives. No chat, no user text. [first product: a 1-level obby placeholder to test publishing]
2. **Who pays and how they find us.** Roblox players (mostly children and teens) via Home recommendations and search. A zero-audience game gets neither without ads or luck.
3. **Money path.** Robux from passes and Creator Rewards, 60-day hold, DevEx at 30,000 Robux minimum for $114, W-9/W-8 required, paid to the shareholder [V]. Roblox's marketplace cut about 30% [U].
4. **Cost.** $0 only if the shareholder's account passes the new publishing requirements without the 1,000 Robux fee or Premium. If it needs either, the idea stops until the shareholder approves spending (about $10-13 [U]).
5. **Shareholder time.** Setup 45-60 min (account and age verification, creating the experience, API key, maturity questionnaire, thumbnail, tax form later). Weekly: about 10 min to playtest a build and report what felt wrong, plus 5 min to read stats and paste them back.
6. **Staff alone / needs a person.** Staff alone: Luau code, build, upload via Open Cloud, unit tests, copy and art assets. A person: creating the experience, public setting, questionnaire, ID checks, passes if the API cannot, playtesting, tax form, payout.
7. **Time to first withdrawable dollar.** At least 4-6 months even in a good case (30,000 Robux plus the hold); first sale, if any, weeks after launch.
8. **Odds of $25 a month.** Within 90 days: **about 0.5%**. Within 12 months: **about 3%**.
9. **The one $0 test.** Staff build a placeholder place with Rojo and publish it to an experience the shareholder creates (about 30 minutes of shareholder time), setting it public. **Pass (all required):** (a) it is public and playable by a 16+ verified account **without any Robux fee or Premium**; (b) the CLI publish works from Linux without Studio; (c) after 21 days live with one game pass and no ads, **at least 500 organic visits and at least 25 sessions of 10+ minutes**. If (a) fails, stop at once, since that breaks the $0 rule. If (c) fails, stop.
10. **Kill date.** 31 January 2027 for (a) and (b), if the shareholder creates the experience by 18 December. (c) is read on 15 January 2027 if the place is public by 24 December, hard stop 28 February 2027.

---

## Do A and B strengthen each other?

Slightly, and mostly on paper.

- **For A:** our own game gives clean footage we own, solving A's "no Roblox footage" problem. But recording needs a Windows, Mac or phone client, so the shareholder must record, which is more of their time.
- **For B:** an audience could send first players to our game, B's biggest gap.
- **Against:** both depend on a zero-audience start, so the odds multiply rather than add. Both target children, so the safety and rules risk is shared. A needs a game worth filming and B needs an audience before the game is worth building, a circular dependency. I would not combine them. If B passed its gate (a), and A passed its day-28 test, then pairing becomes worth a council. Not before.

## Ranking and recommendation

1. **Neither as a "go."** Both are under 1% for $25 a month inside 90 days and about 3% inside 12 months. That is no better than the councils' existing lanes, and worse on the shareholder's time.
2. **If one test slot is free: A**, because it costs $0, uses staff effort we have in hand, and measures the exact thing every earlier council could not (does anything we make reach strangers at all?). It still must wait behind council 002's one-day P2 read test, which is cheaper.
3. **B second.** Its first test (can we publish for $0 under the 2026 rules?) is only about 30 minutes of the shareholder's time, so it could be run at any moment. But even a passing gate leaves a $114 payout floor and a 60-day hold, and nothing about the base rate improves.

If asked what to tell the shareholder: "Roblox videos" and "Roblox games" are fair seeds and are both tested honestly here. The audience you want is the right problem. The way these two seeds meet it (children, templated AI content, no product for adults) is why neither looks good.

## What I need from the CEO

- A decision on whether to spend one test slot on A, B, or neither.
- If A: approval for the shareholder's 1.5 hours over 4 weeks, and a read of Roblox's Terms of Use and brand guidelines by staff before upload (not done today).
- If B: one yes/no from the shareholder on whether any spend (about 1,000 Robux) is ever acceptable. A "no" kills B at the gate.
