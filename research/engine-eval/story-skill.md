# What the Town Story Engine teaches about stories, and what the company should take

Read-only study. Nothing from the engine was run, loaded or copied. Files read in full: `town-story-scripts/SKILL.md`, `make-town-video/SKILL.md`, `my-notes/what-works.md`, `bounce/STORY_PIPELINE.md`, `bounce/STYLE.md`, `examples/demo/script.txt`, and (for the safety question) the engine's `CLAUDE.md` and `setup/SKILL.md`. Also read: the script section of the Cocajola page, the company's `story-room/SKILL.md`, and the table plus cards N01, N04, N10, N17 of `premises-002.md`. Only keyword searches (Grep) were done in the rest of the engine's instruction files and in the docstring of `plan_story.py`.

## 1. Bottom line

- The engine's script skill is built for a different product: a 30 to 120 second "In this town, [rule]" Short, written to be easy to animate. The shareholder rejected this kind of short story, and the company's own playbook already says "we do not write these unless the CEO says so".
- Its useful content is craft for the camera, not story. The strongest parts are the checks that tie each sentence to a picture, the "motion in the first second" hook rule, and the word-per-shot arithmetic.
- Its idea method is better than the page's prompt and about equal to ours. It still says nothing about measured results: the file meant to hold results (`my-notes/what-works.md`) is an empty template, and every "what hit videos do" claim is unsourced.
- The two can be combined for staging and checks, but not for the story shape. The 800-word adventure can be planned shot by shot with the engine's rules. Making it in the engine would need new sets, props and creatures that the engine does not have yet (section 6).

## 2. What the engine's skill teaches about scripts

### The numbers it gives (all of them, with the source file)

| Item | Value | Note |
|---|---|---|
| Narration pace | about 4.3 words per second, no pause over 0.8 s | town-story-scripts section 2 |
| Word budget | 30 s = 130 words, 60 s = 260, 90 s = 390, 120 s = 520 | "Count the words; stay within 5%" |
| First sentence | 12 words or fewer, must contain the rule AND its consequence | The example in the skill ("In this town, kids who lie turn to stone.") is 9 words |
| Shots | "a new picture about every second": 28 / 55 / 82 / 110 shots for 30 / 60 / 90 / 120 s | About 4.6 to 4.7 words per shot |
| Sentences | 4 to 12 words; exact numbers ("212 crushes", "one bite") | |
| Cast | at most 4 named characters | |
| Lists | never more than two "list" sentences before something happens | |
| Length advice | first video 45 to 60 s; "longer stories (90 to 140 s) are where this format usually does best once they're comfortable" | Unsourced claim |
| Ending | stop on the last word; a concrete callback or gag, never a moral, no "follow for more" | |
| Titles | 2 to 4 words, at most one word in capitals; offer three; or the rule itself ("In This Town You Are A Chess Piece") | |
| Idea scoring | 11 questions scored 0/1/2, 22 maximum, "write at 15+" | The 15 threshold has no stated basis |
| Kid-safe | cartoon peril only: no gore, blood, realistic weapons on people, or real tragedies | |

### The script shape (a 10-step "what hit videos tend to do" list)

1. The rule plus a "cartoon-deadly or permanent" consequence in sentences 1 and 2.
2. Two to four quick world examples, each a joke with its own picture, done by about 15 s.
3. A second rule (the loophole), said like trivia by about 30 s, which decides the ending.
4. The narrator ("I") is on the losing end of the rule, in exactly the way that wins at the end.
5. Someone loved (mom, dad, best friend) is taken or in danger by 15 to 40 s.
6. A villain with a face (troll, giant, monster teacher, the mayor).
7. Escalation: helpers fail one after another; a counter or clock ticks; something changes every 8 to 10 s.
8. A reveal at about 75 to 80% ("That's when I realized...").
9. An action climax won with the loophole, by action and not by talking.
10. A last line that is a concrete callback or gag echoing the start.

Beat map for about 110 s: hook 0 to 2.5 s; world 2.5 to 15; me 15 to 25; loophole about 25 to 30; loved one 15 to 40; first try 35 to 55; escalation 55 to 80; reveal about 80 to 88; climax 88 to 100; button last.

Compared with the shareholder's reference shape (company playbook), this is very close, which is the useful finding. Both have a world rule with high stakes in sentence one, a narrator with a handicap or secret, a loved one in danger, a face-able villain, a loophole or plant paid off at the climax, and a callback ending. The differences are length (110 s here, 165 s there), the dependence on a "rule" gimmick rather than a kingdom adventure, and the absence in the engine of the shareholder's "nobody with a secret", "the choice, said plainly" and "public showdown with an object" beats. The engine's `loophole` is the nearest cousin of the company's "planted sign".

### How it generates and scores ideas

Method (section 6): brainstorm 30 and throw away the first 15 ("the first ones are what everyone else thought of"); start from a specific kid moment (picked last, substitute teacher, the last pizza slice); ask the user for one from their own life ("those are the best"); collide two unrelated things (a literal bee at a spelling bee); give the narrator a specific weakness; then run the six-test rule check (concrete, deadly-or-forever, visible, status at stake, unfair to me, has a loophole); pitch the top three through a "60-second test" (first sentence, first picture, who is in danger by 40 s, the loophole, the last line).

Already-made check: one line only. "Before pitching, search YouTube for the idea (a few phrasings) if you can, and drop anything already made." No method, no counts, no stated tool. The company's playbook is stronger here: it names a working method (`curl` on a results page, reading `ytInitialData`) and requires saying what was found.

The page's own idea prompt ("Generate 20 highly original story ideas... avoid recycled concepts") is the opposite of the skill's advice. It is a single request to the model, so it will return the same ideas everyone else gets. The skill file is better than the page. The page's example ideas (everyone sees how many times someone lied to them; every apology costs a memory; etc.) are the stale, quiet, moral-puzzle kind the shareholder has already said no to.

### What it says about hooks, titles, endings, retention

- Hook: the first 2.5 s must show the rule happening, understandable with the sound off. Strongest in `STORY_PIPELINE.md` sections 0b and 0c: the first 1 to 2 s must show the rule firing with big motion; design the hook from this story's own premise and never default to "runs at the camera"; medium or close framing, low or wide angle, no establishing wide; sound on frame 1; at least two cuts or one fast move in the first 2.5 s; export frames 1 to 12 as a strip and if any of the first 6 look like a still, restage. This is the only hook advice in either file that is testable.
- Retention: section 5 of the skill says Shorts get pushed when people stay and watch to the end or again; the plan is "personal by 40 s", "a twist every 8 to 10 s", "replay feels seamless" because the last line echoes the first. There is no retention data anywhere (no percentages, no view counts). The only number tied to a real video is in `STYLE.md`: three Shorts by a creator named Potemer, "85M views" in total, were frame-analysed (967 frames at 30 fps). That measures the animation style, not story performance.
- Titles: see the table above. Sensible, tiny, no evidence.
- Endings: callback or gag, never a moral. This matches the company's rule exactly.

### Anything measured

Measured (numbers from real analysis): the animation timing in `STYLE.md` (spring periods, overshoot percentages, shot length 0.5 to 1.8 s with median 1.1 s, camera drift rates). These come from frame measurements of three reference Shorts.

Not measured: every claim about what makes stories succeed. `what-works.md` is an empty placeholder that says "Write what worked on your published videos here." The engine ships with zero performance data of its own. The demo script (`examples/demo/script.txt`) is 33 words (about 8 s) of a "name falls over" gag, so it shows nothing about a long story.

## 3. How it turns a script into shots

Source: `make-town-video/SKILL.md`, `STORY_PIPELINE.md`, `STYLE.md`, and the docstring of `plan_story.py` (read by keyword only).

- Unit of work: a `plan.json` with one "beat" per sentence. Each beat has the set (place), where everyone stands, and actions pinned to words (`"at": "w3"` is the 4th word).
- Shots: automatic unless overridden. The planner makes "a cut every <= 2.2 s", varies size and angle, follows walkers, adds a low "kick" shot 0.35 s before every fall and a "punch" on reactions. Sizes: wide, medium, close, xclose. Hook beat gets a punchy push and follow from frame 1.
- Cut rate: three different numbers appear and they do not agree. Skill: about one shot per second. Pipeline fixed-decisions table: "a cut or camera change at least every 3 s" (and `check` fails any shot over 3 s). Style bible: shots 0.5 to 1.8 s, median 1.1 s. The auto planner: at most 2.2 s. Practically: expect 1.1 to 2.2 s per shot, never above 3 s.
- Camera rules (`STYLE.md` section 4): the camera never stops; every shot starts moving fast and eases out; constant slow push or pull; "beat punch" of 8 to 15% zoom on beats; impact kick on falls; whip pans; shake only on screams; vertical FOV 50 degrees default, 70 to 80 degrees for low-angle hero shots, 30 to 35 degrees for flat group wides; heights: chest, ground (looking up), high (looking down). Character size: wide 15 to 30% of frame height, medium 45 to 60%, close 70 to 100%. Hard cuts, no fades; cut on the action.
- Acting rules (`STYLE.md` sections 1 to 3): pose to pose, each pose held 3 to 7 frames of nearly dead stillness then a 1.5 to 3 frame snap that overshoots 7 to 27% and settles on a spring; face swaps one frame before the body; living characters never hold exactly still; named recipes for walk, jump, fall, collapse, hit reaction, strike, shock, loops; everyone gets "a small always-on drift (no statues)"; a held reaction pose relaxes back after about 1.6 s.
- What makes a shot "read": the pipeline's "picture shows what the line says" rule (2026-11-19). Every object, place and action a line names must be on screen, used as the line says (the controller in his hand, the bike goes down the stairs), and a colored box or a generic fall does not count. `make_video.py check` enforces it with tags: PICTURE (a word from a word list has no staged evidence), BACK (face turned more than 80 degrees from the lens), BLOCK (someone in the way), INSIDE (camera in a body), EDGE/TINY (head cut off, or subject under 12% of frame height), CLIP (crowd passing through someone). Plus: every line plays in the place the script names, backgrounds are never empty, no pop-in mid-shot, line-of-sight check rotating the camera until clear, a collisions check, and a frame-quality check that flags near-flat-color frames (camera in a wall).
- Scale limits worth knowing: follower crowds "40 or fewer per beat (render time)"; hand-written exceptions to the check are allowed per beat (`not_shown`), and every waiver is printed.
- Workflow: voice (aligned word timings) -> check -> preview with contact sheets (Claude looks at them) -> final render. "Roughly 5 to 30 minutes depending on length and your computer" for a final render, by the skill's own words; for a 165 s story on this 4-core, no-graphics machine, that is unverified (I did not test it).

## 4. What is worth adopting (as specific lines for story-room)

Proposed additions to `.claude/skills/story-room/SKILL.md`. None is a change to the shareholder's verdicts.

1. Under "Writing for the camera": "Every sentence must be pictureable. Before a line goes to the shareholder, list its objects, place and action; if the camera cannot show one, reword the line, not the picture." (From the Pictures table and the `check` PICTURE rule.)
2. Same section: "Sentence length: most sentences 4 to 12 words; a sentence of 15 or more needs a reason." (Our reference already has half its sentences at six words or fewer, so this confirms rather than changes us.)
3. Same section: "Give every line one concrete object or action. Exact numbers beat vague ones ('forty-one times')." (Matches what our premises already do.)
4. Hook (new short section): "The first picture must show the world rule firing, readable with the sound off, with motion in it. Design the opening image from this story's own rule; do not reuse the last story's opening image." (STORY_PIPELINE 0b, 0c.)
5. Planning rule: "Planted sign: name the one visible object that pays off at the showdown and show it in the first thirty seconds." Already in our skill; the engine's `loophole` rule says the same, so keep ours. Add the engine's "said like trivia" tone: the plant should sound like a throwaway joke.
6. Idea method: add "Brainstorm 30, discard the first 15; ask the shareholder for one real moment from their own life" to the Originality section. We already say "ask for seeds"; add the "first 15 are everyone's" line.
7. Pitch test: adopt the five-line "60-second test" for every premise card (first sentence, first picture, who is in danger and when, the planted object, the last line). Our N01 card already contains all five; this makes it a checklist.
8. Scorecard: take items 1 to 7 and 10 of the engine's 11-question list (concrete, stakes stated in sentence one, rule visible in frame one, plant and payoff, a villain with a face, loved one at risk, narrator on the losing end, ending is a callback). Do not copy the 15/22 threshold; it has no basis and our judges are not the audience.
9. A "can the camera do it?" row in our judge's scoring, so no premise reaches the shareholder that needs a battle or a city.
10. Keep our rule that the title is an object ("The [Thing]"). The engine's titles are shorter and more rule-like; do not change.
11. Sound-off test: "With the sound off, does the first second make a stranger stop?" is the engine's only testable hook test.

## 5. What conflicts with the shareholder's taste

| Engine says | Shareholder / company says | Verdict |
|---|---|---|
| 45 to 60 s first video; 30 to 120 s range; 130 to 520 words | 800 words, 2:30 to 2:50 | Conflicts. Ignore the budget table; use our own, see the arithmetic in section 6 |
| "In this town / world, [rule]" is the mandatory opening | "In this kingdom, whoever..." with a nobody-with-a-secret second beat ("Well, here's the thing") | Partial. Our reference opens the same way; the engine has no "bombshell secret by 10 s" |
| The narrator wins by using a loophole (a rule trick) | The nobody wins by facing the choice and exposing a cheat with an object in public | Different. Engine has no "choice said plainly" beat and no humiliation beat |
| Reveal at 75 to 80% ("That's when I realized...") | Showdown with a reversal the crowd can see | Mostly compatible; our version is more visual |
| Short premise ideas on kid moments (substitute teacher, group project, last pizza slice) | Underdog adventures in legends, creatures, powers, modern | Conflicts. The engine's example topics are the "predictable school stories" the page itself says to avoid, and the shareholder rejected small stakes |
| Stakes: "deadly or forever (cartoon style); social-only stakes are weaker" | "Who cares about price tags... doesn't have high stakes" | Agree. Same stakes test; the engine is more explicit that social-only is weak |
| Four named characters at most | Our cards use narrator + loved one + villain + crowd + often a fourth helper | Compatible. Keep the cap as a planning limit |
| Aimed at "beginners, often young, may be 12" (setup skill) | Ages 13 and up; "nothing aimed at manipulating children" | Conflict of audience. The engine's tone, simplicity and "never show JSON" are not ours |
| Hook = the rule firing with big motion in 1 to 2 s | Not yet in our playbook | Adopt |
| One-shot "twist" ending is fine; "Ending: callback or gag" | Shareholder disliked twist endings that are hard to understand and "too short to build anything" | Their rule is a callback gag, not a twist. Safe |

The engine's page-level sales line is that the format "constantly gives viewers a reason to continue". That is retention advice for the short, high-volume format that our own playbook already declined. Do not let the engine's tone pull the company back to 60-second twist stories.

## 6. Can the two be combined? Planning the 800-word adventure with the engine's shot rules

Short answer: yes for planning and checking; not yet without work for rendering.

Arithmetic (my calculation from the engine's numbers):

- The company's reference runs 800 words in 165 s, about 4.85 words per second. The engine's pace is 4.3. At 4.3 words per second 800 words would be about 186 s (3:06); at 165 s only about 710 words fit. So the engine's voice step would either slow the story by about 13% or speed up the narration; the company's own ElevenLabs voice is word-timed, so the engine's `vo_raw.mp3` override (it "always wins") plus its own word-aligner is the safest path. Unverified: whether the engine accepts our timing file as is.
- Shots at the engine's own rates: about 1 per second would be about 165 shots; at the auto planner's 2.2 s maximum, a minimum of about 75; our own playbook says the picture changes every 3 to 4 s at the slowest. So a plan of 80 to 150 shots, one beat per sentence (about 100 sentences, so about 100 beats), is realistic.
- Worked example, card N01 "The Golden Spoon" opening: 91 words, about 21 s at 4.3 words per second. At about one shot per second that is about 21 shots, and at no more than 2.2 s about 10 shots. Each sentence becomes a beat: "Sounds like a free dinner, right?" (a king at a banquet, a crowd), "The third didn't finish the soup." (a taster collapsing, face-down in a bowl; a fall verb exists, a bowl and spoon do not). Beat 1 needs a hook with motion: not a still room, a taster mid-fall into a bowl. Each beat names its objects: golden spoon, soup, castle hall.
- What the engine can show today (from the pipeline's lists): school, cafeteria, park, playground, doctor's office, North Pole, a maze (plaza, hall, dead end, exit, aerial), a map room, a dining room (Thanksgiving ham), baseplate. Characters: mayor, teacher, principal, grandma, doctor, mom, dad, plus kids, Santa and elves, a "Gatekeeper" giant, bugs and a Cootie Queen, turkeys. Props: pizza, cookie jar, lamp, tray, mug, knife, bike, stairs, wedding arch, rocking chair, microphone, and similar.
- What our four example cards need that is NOT in those lists: a medieval kitchen, banquet hall and royal court (N01); a tower with a secret door, a turnip market and a giant ladder (N04); a gatehouse, a three-headed dog, a golden whistle and a harvest fair (N10); a church spire, a golden rooster, rain and a floating school (N17). Kings, princesses, dukes, crowns and golden props are not in the cast list. The engine docs say new sets, props, creatures and characters can be built ("Claude can add sets, props and verbs"); the maze kit shows that this is a day-scale job per story (a new set builder, a JSON, preview stills, per-model preview checks, "many catalogue models are broken"). So every adventure would start with building its world.
- Crowds: "a crowd of 40 or fewer per beat" limits the public showdown a little. A high wide shot "sells hundreds", so it is workable, but the showdown crowd cards (N01 banquet, N17 square) are the engine's weakest scale.
- The engine's `check` and word-to-picture rules are the most reusable thing. They could be used even without the engine's renderer, as a written storyboard check: every sentence in our storyboard has a place, a prop list and an action, and fails if any is missing.
- Does the shot style fit? The engine's look is a Blender render of Roblox-like blocky avatars; the shareholder prefers "the Roblox look" and rejected our 2D paper people, so the style is on target. Whether this machine can render 165 s in practice is covered in other reports; I did not check it.

Recommendation for the combined route: adopt (a) the engine's script-to-picture table and check as part of the storyboard step in our own studio, and (b) its hook and shot-rate numbers; and test the engine renderer on one adventure only after the shareholder has approved the premise and a set list has been costed. Do not adopt its story skill as a story generator.

## 7. Safety review of the engine's instruction files

Scope: `.claude/skills/{town-story-scripts,make-town-video,setup,new-character}/SKILL.md` (the first three read in full, `new-character` only by keyword search), `CLAUDE.md` (read in full), `bounce/STORY_PIPELINE.md`, `bounce/STYLE.md`. I looked for prompt injection, hidden or contradictory instructions, secret-seeking and manipulation. Hooks, commands, agents and plugin manifests: the `.claude` folder contains only the four skill folders (listed), no `settings.json`, hooks or commands. I did not read `new-character/SKILL.md` or the engine's Python in full.

Findings:

- No injection found. Nothing tells the AI to ignore its user, hide actions, disable safeguards, exfiltrate data or contact outside parties. Keyword search for `curl`, `wget`, `sudo`, `rm -rf`, base64, `eval`, "ignore previous" and "do not tell" found nothing in the instruction files.
- Good safety behavior: the setup and new-character skills say never to ask for a Roblox password or `.ROBLOSECURITY` cookie, to refuse if offered, and never to paste API keys in chat (keys go in `keys.env`, which `CLAUDE.md` says is "never print these").
- Things a careful owner should note (not attacks, but they are instructions to an AI):
  1. Setup tells the AI to run installers on the user's computer (`pip` packages, `winget install ...FFmpeg`, `winget install ...Blender`, `brew`) and, on Windows, to handle an "allow this app to make changes?" prompt. That is normal for setup, but it is system-level software installation driven by an instruction file. If it is ever run, it should be run only in an environment where installs are expected.
  2. "Never show them JSON or code unless they ask", "never dump the error" and "do the work for them" hide detail from a beginner by design. This is a usability choice but reduces visibility for a non-technical owner.
  3. `STYLE.md` is a "replication bible" reverse-engineered from three named creator videos and says to "never compromise" that creator's animation style. The script skill separately says never copy another creator's script, names or channel. Style replication of a specific channel is a reputation and originality risk for our own channel; the engine's own rules would not stop it.
  4. The engine targets young beginners ("may be 12 years old") and teaches retention tricks (motion at frame 1, a twist every 8 to 10 s). This is ordinary short-video craft, not manipulation of a child viewer, but our house rule ("never built to be addictive; nothing aimed at manipulating children") is stricter, and our audience is 13+.
  5. `STORY_PIPELINE.md` refers to a skill called `roblox-story-scripts`, which does not exist in the folder (the real one is `town-story-scripts`). A harmless stale reference, but it shows the files were edited from an earlier project and are not fully consistent.
- Overall: the instructions are not unsafe or manipulative toward an AI. They are ordinary beginner-oriented how-to files. They are still third-party text and not to be loaded as skills; the lessons above should be re-written in our own words.

## 8. What I did not check

- The engine renders: I did not run or look at any video, the demo, any contact sheet or any still. I did not verify that the engine's "check" actually works or that its numbers match its output.
- The other plugins (LS Studio plugin folders, the Blender route) and the render time on this machine.
- `plan_story.py` and all Python: read by keyword search only; the cut-rate statement "<= 2.2 s" comes from its docstring and a comment in the planner function.
- `new-character/SKILL.md`, `CHARACTERS.md`, `README.md` and `TUTORIAL.md`: keyword search only.
- The company's `premises-002.md` beyond the first four cards, and the transcript of the reference script.
- Any real YouTube result about "In this town" videos; I did not search the web, so every statement about what hit videos do is the engine's own and unverified.
- Whether the engine accepts a voice file made in the company's own studio (the doc says a file at `audio/vo_raw.mp3` wins; I did not test it).
- Whether the engine's code license and its bundled character, model and sound licenses allow commercial use ("subject to asset terms" on the page); I did not read LICENSE files.
