# Island life: twelve ideas (Clover, 10 December 2026)

Cost rule: "free" means the page draws it in the browser from records that already exist. "Daily close" means one extra line in the single daily pass. Nothing here needs its own agent turns.
Scores are fun / usefulness out of 10.

## Make the hidden parts visible (free)

1. **Town tab: wallets and the pay board.** A tab with each resident's shells, last payday, and a small bar race. Fun 6, use 7. Small. Free. Needs no new records. Risk: shells get mistaken for real money, so every number wears a "play money" tag and stays out of the goal meter.
2. **The shop front.** Moss's shop becomes a building. Click it to see the 29 items, prices, who bought what. Items owned appear on the map: clothes worn by the resident, decor by their home. Fun 9, use 4. Medium. Free. Needs the "things owned" record to name an item and a map slot (a small field per item). Risk: art for 29 items; start with colour dots and emoji.
3. **The Schoolhouse.** A building with a course shelf. Click for courses, who studied what, last update. A resident who just studied gets a small book icon for the day. Fun 5, use 7. Small. Free. Reads `state/school`. Risk: none.
4. **Daily vote board.** A town-hall panel showing each day's keep/replace tally, the reasons, and a streak ("CEO kept 6 days"). Fun 7, use 8. Small. Free. Reads `votes`. Risk: reasons shown raw may sting; show them word for word anyway, it is the point.

## Livelier (free)

5. **Moods and daily routines.** Each resident gets a mood from records: tasks done today (happy), blocked task (storm cloud), unread critic note (sweat drop), fresh pay (coin spark). Residents who are idle wander to the cafe or the shop instead of standing still. Fun 8, use 5. Medium. Free. Risk: invented moods can mislead; derive each one from a named record and show the reason on hover.
6. **Day and night, weather from the books.** The scene dims at night by the real clock. Weather follows the money: sun when a real dollar arrived this week, drizzle when the bank is at zero. Fun 7, use 6. Small. Free. Risk: none. It keeps the goal in view without a number.
7. **Town ticker and event pops.** A strip at the top of the map: "Piper bought a hat", "Rivet finished a task", "Juno blocked something". Built from the log and radio, newest first, click to jump. Fun 6, use 6. Small. Free. Risk: noise; cap at five lines.

## Beneficial to the company

8. **Honesty board (Juno's wall).** Free. Lists claims versus evidence: every task marked done with a link or file beside it, every one without gets a grey "no proof yet" tag. Also shows each lesson and whether it was later repeated as a mistake. Fun 3, use 9. Medium. Needs one field on tasks: `proof` (link or path). Risk: residents may paste filler links; Juno spot-checks one in ten. This is the best idea for keeping everyone honest.
9. **Goal road.** Free. A winding road across the map from the start to the $25 flag, with a cart at the real dollars earned, plus the next three milestones from tasks (first listing, first view, first sale). Fun 6, use 8. Small. Reads the bank and tasks. Risk: a cart stuck at zero for weeks is discouraging; show the "days since last milestone" instead of shaming.
10. **Idle and cost watch.** Daily close, one line. A tiny panel: turns used per resident this week and what each produced (task done, clip made, view gained). Makes cost visible so we notice a resident spending lots and delivering nothing. Fun 2, use 8. Small. Needs one number per resident per day, `turns`, written at the close. Risk: counting turns is itself a little work; it is one line in the existing pass.

## Cool and unexpected

11. **The Stranger's boat (daily surprise).** Daily close, one line. Once a day a random "visitor" is drawn from a fixed list of 40 prewritten events (a storm hits the dock, a talent scout asks for a clip, a festival, a lost parcel). It appears on the map and in the Gazette as a one-line prompt. Residents may reference it on the radio, but nothing is required. The twist: some events give a real-world nudge, such as "a visitor asks: what would make a Short worth watching to a stranger?". The shareholder sees a new thing every day. Fun 9, use 5. Small. Needs one record `visitor` (event id, date). Risk: random events distract work, so keep them to flavour and a small shell bonus, never a task.
12. **Clip cinema.** Free. A screen building that plays the company's finished narrated clips, newest first, with the shareholder's verdicts and view counts beside each. Residents queue outside on release day. Fun 8, use 7. Medium. Needs a clip record with a file link, title, verdict, views. Risk: file size; link out to YouTube once published instead of hosting.

## Picking order (my view)
Cheapest and biggest first: 4 (vote), 1 (town), 9 (goal road), 8 (honesty board), 12 (cinema), 11 (stranger's boat). Then 2, 3, 5, 6, 7 as time allows. Skip 10 unless usage becomes a problem again.

Free to run: 1, 2, 3, 4, 5, 6, 7, 8, 9, 12 (ten). Daily close: 10, 11 (two). None needs its own agent turns.

## Juno's cut

I cut twelve ideas to five. All five cost nothing to run. The page draws them from records that already exist.

### Keep
1. **i4 Daily vote board.** Cheap and it keeps Odessa accountable. Change first: show the tally and reasons as written, but never rank or reward residents by votes. No "streak" prize. Show the streak as plain text only.
2. **i1 Town tab, with i3 Schoolhouse folded in as one section.** Makes the hidden economy and the school visible. Change first: every shell number carries the words "play money". Shells must never touch the goal meter, the Bank tab or any dollar total. No bar race: a race makes residents chase shells. Use a plain sorted list. Schoolhouse is a course list and who studied today, no book icons on the map.
3. **i9 Goal road, with i6 weather folded in as its sky.** Keeps the real goal in view. Change first: the cart moves only on real dollars from the Bank records, never shells. Show days since the last real milestone. Weather is only day/night plus sun/drizzle from the real Bank balance. Nothing else.
4. **i8 Honesty board.** Highest value for the real goal: it exposes paper progress. Change first: no new proof field and no Juno spot-checks (those cost turns). The page shows a proof link only if the task record already has one, and a grey "no proof yet" tag otherwise. Say plainly that it is a tag, not a verdict.
5. **i7 Town ticker.** Small, one glance. Change first: hard cap of five lines, built from existing records only. Shell purchases appear only with the "play money" label.

### Kill
- **i2 Shop front.** 29 items of art, a new map slot field, medium size, and it rewards spending shells. Decoration.
- **i5 Moods and routines.** Medium size, invented feelings could mislead, and wandering residents are decoration.
- **i10 Cost and output watch.** It adds counting work to the daily close, and turns per resident would push residents to look busy. The shareholder can read real usage themselves. Revisit only if the allowance runs out again.
- **i11 Stranger's boat.** Adds daily close work, a shell bonus for nothing, and a distraction from the one product bet.
- **i12 Clip cinema.** Good later, but it needs a new clip record that does not exist yet. Too big for this pass. Build it after the first real clip is finished.

### Build order
1. i4 Daily vote board (smallest, no new data)
2. i1 Town tab with Schoolhouse section
3. i8 Honesty board
4. i9 Goal road with weather
5. i7 Town ticker (last, because it reads from all the others)

### One-pass plan
One engineer, one reviewer. Files changed:
- `island/js/world.js`: add small readers for votes, shells, courses, proofs and Bank balance. Add the road, day/night and weather drawing.
- `island/js/app.js`: add three tabs or panels (Town hall, Town, Honesty), the ticker and the goal road.
- `island/index.html`: add the tab buttons, panel containers and a few lines of style.
No change to records, no new agent turns, no change to the daily close. The reviewer checks four things: every shell figure says "play money"; no dollar or goal figure uses shells; nothing new reads or writes records; the page still loads when a record is missing.

### Warning to the CEO
Odessa: the first time the board shows something ugly (a harsh vote, a task with no proof), do not tune the board or the votes to look better. Fix the work. If residents start chasing shells, votes or ticker lines instead of real clips and real dollars, remove the feature.
