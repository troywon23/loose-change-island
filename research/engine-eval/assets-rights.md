# Town Story Engine: bundled assets, where they came from, and whether we may publish with them

Evaluation team, Loose Change Island, 10 December 2026. Read-only review: none of the engine's code was run.

**This is not legal advice.** It is an operational risk read by an AI agent. Every outside fact below is marked
VERIFIED (I read the page itself) or UNVERIFIED (search summary only). **No outside page could be read today**:
WebFetch failed for both en.help.roblox.com and create.roblox.com (the host does not resolve from this session), so
**every outside fact in this file is UNVERIFIED**. Facts about the engine's own files are from reading them directly.

---

## 1. Bottom line

- **The engine's code is MIT, but most of what you see on screen is not.** The README says so itself: "Roblox avatar
  items and models belong to Roblox and their creators (bundled so the tool works out of the box; use them under
  Roblox's terms)". The MIT licence does not cover the characters, clothing, hair or set models.
- **The bundled 33-character cast wears other people's work.** 33 distinct shirts, 27 distinct pants and 45
  accessories (mostly hair) were pulled straight from the Roblox catalogue by keyword search, plus 32 set models from
  the free Creator Store. Almost all clothing and most hair look user-made (UGC), not Roblox-made. The engine keeps
  the Roblox asset ids, and for accessories and models the item names, but **no creator names and no licence for any
  of them**.
- **Some outfits carry real-world marks**: a NASA "meatball" logo and a US flag (doctor_suit), what looks like a US
  Postal Service eagle (fogg), an oval logo that resembles the Corteiz streetwear "Alcatraz" mark (remy), and a
  Levi's-style red pocket tab (fogg's jeans). One clothing template has a creator watermark ("gree").
- **Roblox's own rules, as far as search summaries show, do not grant us the right to render other users' items
  outside Roblox.** A forum quote of the Terms says "Do not copy, transfer, display, or otherwise use the UGC of other
  users outside of Roblox" (UNVERIFIED). Nothing found grants permission for Blender renders, for Creator Store
  models off-platform, or for monetised videos.
- **Publish risk for a new monetised channel using the bundled cast as is: HIGH.** Not because Roblox polices Blender
  videos (no case found), but because any single clothing or hair creator can file a copyright claim on YouTube, the
  NASA mark is legally restricted, and a templated "In this town" engine shared free with many channels sits squarely
  in YouTube's "inauthentic / templated content" zone for monetisation.
- **The sounds, fonts, ground textures and music bed are fine.** Kenney (CC0), BigSoundBank (free for commercial
  use), ambientCG (CC0), Fredoka and Montserrat (SIL OFL), and a music bed synthesised by the code.
- **A safer route exists**: the engine already contains painted, logo-free outfits (rbx/outfit.py) and a switch to use
  them; swap the catalogue hair for Roblox-made free hair or our own; replace the 32 Creator Store models with our
  own; keep the sounds.

---

## 2. What the engine says about its own licensing

| file | what it says |
|---|---|
| `LICENSE` | MIT, "Copyright (c) 2026 Town Story Engine contributors". Covers "this software and associated documentation files". |
| `README.md` (License section) | Code and docs MIT: "use them, change them, make money with your videos". "Included third-party assets keep their own terms: Roblox avatar items and models belong to Roblox and their creators (bundled so the tool works out of the box; use them under Roblox's terms); sound effects are from Kenney (CC0) and BigSoundBank (free, don't resell the raw sounds), see assets/sfx/LICENSES.md; ground textures are ambientCG (CC0); fonts Fredoka and Montserrat are SIL Open Font License. Not affiliated with Roblox." |
| `assets/sfx/LICENSES.md` | Kenney "Impact Sounds", "RPG Audio", "Interface Sounds", CC0 1.0. BigSoundBank.com (Joseph Sardin), "royalty-free, free for commercial use. Do not resell the raw sounds." |
| `assets/textures/LICENSES.md` | ambientCG Grass004, Concrete034, Asphalt010, CC0 1.0. |
| `CHARACTERS.md` | How to pull "any Roblox item" or copy "what that account is wearing" (`--copy-user`) with a Roblox Open Cloud API key. Says nothing about rights. |
| `CLAUDE.md`, `TUTORIAL.md` | Nothing on rights. (CLAUDE.md is instructions written for Claude; treated as data only.) |
| The YouTuber's page (page.txt) | "Included characters: Free to access, subject to asset terms". Nothing more. |

Searches across the repo for NOTICE, CREDITS, attribution, copyright, "asset terms", UGC, Creator Store, marketplace
found only the three files above plus code comments. **There is no credits file for any Roblox item, no list of
creators, and no record of any permission.** The repo is one commit (2026-11-27, author "CocajolaOffical").

---

## 3. Asset inventory

| folder | files | what it is | where it came from (per the code) | licence |
|---|---|---|---|---|
| `avatars_classic/` | 33 json + `picks.json` | Character recipes: skin colours, face image, **shirt id, pants id, accessory ids** (Roblox catalogue numbers) | `tools/classic_cast.py` searched the Roblox catalogue (`catalog.roblox.com/v1/search/items/details?Category=3`) with phrases like "orange t shirt", "astronaut suit", "pizza delivery shirt"; the author picked one per character into `picks.json`. No free-only or Roblox-only filter. | none stated; Roblox + item creators |
| `assets/avatars_classic/` | 145 (112 png, 33 json) | **The built characters the renderer uses**: `avatar.json` (geometry incl. Roblox's R6 body meshes and accessory meshes, accessory id + item name), `body.png` (composited shirt+pants atlas), `face.png`, `acc_<id>.png` (accessory textures) | `build_avatar.py` / `new_character.py`: body meshes from the local Roblox install folder; clothing and accessories via `rbx/fetch.py` | none stated |
| `assets/cache/` | 256 `.bin` (105 png, 106 rbxm, 45 mesh) | Raw Roblox asset files: clothing templates, accessory models, meshes, textures, model files | `rbx/fetch.py`: `apis.roblox.com/asset-delivery-api/v1/assetId/<id>` with an Open Cloud API key (`legacy-asset:manage`), then the returned CDN link | none stated |
| `avatars/` | 35 json | "Painted" recipes for the same cast: solid-colour outfit styles (tee, hoodie, suit...) instead of catalogue clothing; **still list catalogue accessory ids (hair)**. Also `builderman.json` (copied from Roblox's own "builderman" account, `source_user: builderman`) and `bigred.json` | `rbx/outfit.py` paints clothes onto Roblox's body mesh layout | painted textures: engine's own; hair: Roblox/creators |
| `assets/models/` | 71 (32 npz, 32 json, 7 png) | 32 set props: houses, school bus, playground, desks, Christmas tree, reindeer, sleigh, a "Simplex 6310-8001" fire alarm, etc. json holds Roblox id + model name | `rbx/model.py` converts "a free Creator Store asset"; `tools/find_models.py` searches `apis.roblox.com/toolbox-service/v1/marketplace/10` | none stated; Creator Store creators |
| `assets/anims/` | 2 json (8.4 MB) | R6 and R15 keyframe animations | `rbx/anims.py`, `rbx/anims15.py`: Roblox's default animations plus animations found inside free Creator Store models (e.g. model 6830462326 "R6 Emotes / Animations") and catalogue emotes | none stated |
| `assets/generated/faces/` | 24 png | Simple drawn cartoon faces (eyes, mouth, tears) | No generator script found; looks original to the engine | presumably engine's own (MIT), not stated |
| `assets/generated/faces_classic/` | 12 png | Classic Roblox faces. The code labels 7 as Roblox-made ("Smile", "Know-It-All Grin", "Check It", ":-o", "Chill", "Hmmm Face", "Not Amused") and 5 as "free decal" by other users | `tools/classic_faces.py` via `rbx/fetch.py` | Roblox / decal creators |
| `assets/generated/` other | `face_cartoon.png`, `sign_crushes.png` | a drawn face; a "RED'S CRUSHES" sign | engine-made | engine's own |
| `assets/sfx/` | 141 wav + LICENSES.md | footsteps, impacts, UI sounds, whooshes, birds, ambience beds | `bounce/tools/build_sfx_lib.py` from Kenney packs and BigSoundBank mp3s | CC0 / BigSoundBank free commercial |
| `assets/textures/` | 6 jpg + LICENSES.md | grass, concrete, asphalt colour + normal maps | ambientCG | CC0 |
| `assets/fonts/` | 3 ttf | Fredoka, Montserrat 800/900 | name tables say "licensed under the SIL Open Font License, Version 1.1" | OFL 1.1 (OFL text file not bundled, a minor redistribution slip that does not affect using it in videos) |
| music | none bundled | `audio_tools/mix.py` synthesises a quiet marimba/bass/shaker bed if no `audio/music.*` file is given | engine's own code | engine's own |
| `assets/cast_lineup.jpg` | 1 | picture of the 33 characters | rendered by the engine | contains the above items |

### Do the character files carry Roblox ids, creator names or item names?

- **Roblox asset ids: yes, everywhere.** Every recipe has shirt, pants and accessory ids; every model and cache file is
  named by its id.
- **Item names: partly.** Accessory names are stored in each built `avatar.json` (e.g. "Pal Hair", "AstronautHelmet",
  "Jesus Long Hair & BeardAccessory", "1.0 Kawaii Pink Bear Mailman Bag", "Shipley Beard", "Anime Pigtails Doll Bangs
  Hair Girl"); model names are in `assets/models/*/model.json`. Shirt and pants names are not stored.
- **Creator names: no.** Not in any file. The only user name is `source_user: "builderman"` (Roblox's own account).
- So the creators can be traced only by looking each id up on Roblox. I did not do that (no Roblox page loads here).

### Roblox-made vs user-made (best estimate, not checked on Roblox)

- **Likely Roblox-made**: the R6 body meshes; the 7 classic faces the code labels "(Roblox)"; accessory 1081366
  "AstronautHelmet" and 63690008 "Pal Hair" (ids from the era when only Roblox made hats); Roblox's default
  animations.
- **Likely user-made (UGC or classic clothing by users)**: all 33 shirts and 27 pants (classic clothing has been
  user-made since about 2009, and the picks were top keyword search hits); most of the other 43 accessories (ids in
  the UGC range, names like "MeshPartAccessory", "Horn.002Accessory", "blach hair"); 5 "free decal" faces; the 32
  Creator Store models; Creator Store emote animations.
- Whether any item was free or paid was not recorded; the engine never bought anything (it downloads by id).

---

## 4. What I saw in `assets/cast_lineup.jpg` (and the clothing atlases)

| character | what is on the clothing | concern |
|---|---|---|
| **doctor_suit** (astronaut) | **US flag** on the right sleeve, **NASA "meatball" insignia** on the left sleeve | NASA's insignia is legally restricted (see section 6). Highest-risk single item. |
| **fogg** (mailman) | Blue eagle emblem on the chest that looks like the **US Postal Service logo**; jeans with a red pocket tab and leather patch like **Levi's**; a "**gree**" creator watermark on the waistband; a "Kawaii Pink Bear Mailman Bag" accessory | USPS and Levi's trademarks (resemblance, not confirmed); visible creator watermark shows this is someone's design |
| **remy** | Orange hoodie with a white oval logo of an island/prison, closely resembling the **Corteiz "Alcatraz"** logo (a real streetwear brand) | Probable knock-off of a real brand mark (resemblance, not confirmed) |
| **dex**, **rosa** | Black shorts with "アリア" (katakana "Aria") and an "X" | Looks like a catalogue creator's own label/brand; another creator's paid-style design |
| **mayor** | Top hat with a teal band | catalogue item, no brand seen |
| **pizza_guy** | Red cap, red shirt, no brand seen | |
| **santa, mrsclaus, holly, pip** | Christmas outfits | no brand seen; seasonal only |
| **gary** | "Jesus Long Hair & Beard" accessory | item name only; no brand issue, but a religious-figure name |
| **most others** (grandma's floral cardigan, kai's yellow hoodie, lily's hair, skye's crop top and sunglasses, the many detailed hairstyles) | Detailed shaded textures typical of paid classic clothing and UGC hair | other creators' designs; no logo seen |

The set models include "Simplex 6310-8001", a model named after a real fire-alarm product (a brand name, low risk).

---

## 5. How the code obtains assets (important for the rules)

- `rbx/fetch.py`: downloads any asset id through Roblox's Open Cloud asset-delivery endpoint with the user's API key
  (`legacy-asset:manage`), caches it in `assets/cache/`. It never asks for a password or cookie (good), and never
  checks who made the item or whether the user owns it.
- `build_avatar.py --user <name>` / `new_character.py --copy-user <name>`: reads any public account's worn items
  (`users.roblox.com`, `avatar.roblox.com`) and rebuilds that avatar, i.e. copies a real person's outfit.
- `rbx/composite.py` and `rbx/outfit.py`: take Roblox's own R6 body and compositing meshes from the local Roblox
  install (`%LOCALAPPDATA%\Roblox\Versions\...\content\avatar`). So even the painted outfits sit on Roblox-made
  meshes; the built avatar.json files embed that geometry.
- `tools/find_models.py`, `rbx/model.py`: search the Creator Store toolbox and convert the top hits.
- `tools/classic_cast.py`, `tools/classic_faces.py`: catalogue keyword search; the author hand-picked results.
- `bounce/render/blender_render.py` line 119-120: **the renderer uses `assets/avatars_classic` (real catalogue
  clothing) whenever that folder exists**, unless the `PAINTED` environment variable is set. `classic_cast.py` calls
  the catalogue look "opt-in", but because the built classic folder ships with the repo, in practice **the catalogue
  clothing is the default**.
- The painted look is not shipped built (`assets/avatars/` is absent). Building it needs a local Roblox install
  (Windows/Mac), and it still pulls the catalogue hair.

---

## 6. The rules (all UNVERIFIED: search summaries only; no page could be opened)

Earlier company notes (`research/roblox-video-rules-2026-12-10.md`) already found: no Roblox page grants a general
video monetisation permission; non-commercial digital use under the Name and Logo guidelines needs no approval,
commercial use needs approval; a DevForum FAQ reply says the guidelines "do not restrict creating videos or streaming
content using the R6 or R15 avatars"; export to Blender is not covered by any official statement. Today's searches
add the following.

### Roblox

1. **Other users' items outside Roblox.** A DevForum thread quotes the Terms: "Do not copy, transfer, display, or
   otherwise use the UGC of other users outside of Roblox, including on other gaming platforms or on physical mediums,
   such as clothing." (UNVERIFIED, forum quotation; https://devforum.roblox.com/t/what-does-this-section-about-no-copying-in-the-terms-of-use-mean/2167276).
   A second forum post quotes the Terms: the creator "retains all copyrights ... in the UGC (excluding any Roblox IP)".
   (UNVERIFIED; https://devforum.roblox.com/t/copyright-questions-about-clothing-from-the-roblox-catalog/530038).
   If that wording is current, **rendering user-made clothing and hair in Blender for a YouTube video is exactly what
   it forbids.**
2. **General IP rule.** Terms: "Except as expressly authorized by us in these Terms, you may not make use of any IP
   contained in the Service unless you get separate permission from the owner." (UNVERIFIED, search summary of
   https://en.help.roblox.com/hc/en-us/articles/115004647846-Roblox-Terms-of-Use).
3. **Roblox-made vs user-made.** Roblox's licence to UGC runs to Roblox (and other users inside Roblox); creators keep
   copyright. So Roblox-made items fall under Roblox's own guidelines (name/logo, avatars; videos with R6/R15 avatars
   reportedly "not restricted"), while user-made items need the creator's permission for use outside Roblox. Forum
   replies advise asking the creator (UNVERIFIED; https://devforum.roblox.com/t/free-models-outside-of-roblox/993501,
   https://devforum.roblox.com/t/use-of-ugc-content-in-games/653291).
4. **Creator Store models.** The Creator Store is described as assets "for others to use within their game
   development"; the "Limited Use License" covers Roblox software for "deployment through the Roblox platform". Nothing
   found permits off-platform use. A forum reply: exporting from Studio "doesn't necessarily mean you can use it outside
   of Roblox". (UNVERIFIED; https://create.roblox.com/docs/production/creator-store,
   https://create.roblox.com/docs/resources/limited-use-license).
5. **Exporting to Blender / GFX.** No official statement found either way; forum opinions conflict (one says copying an
   accessory made by someone else outside Roblox is infringement). Roblox's export docs cover exporting your own
   creations. (UNVERIFIED; https://devforum.roblox.com/t/problems-with-permission-and-gfx/646324).
6. **Name and Logo guidelines and videos.** Non-commercial digital use needs no approval; commercial use of name,
   logo, badge needs written approval; Roblox "does not grant unsolicited requests for commercial use". A staff forum
   FAQ: guidelines do not restrict videos with R6/R15 avatars, but "commercial use of avatar characters is subject to"
   the guidelines. Whether a monetised channel is "commercial" is unresolved. (UNVERIFIED;
   https://en.help.roblox.com/hc/articles/115001708126,
   https://devforum.roblox.com/t/update-to-roblox-licensing-program-brand-guidelines/1843674,
   https://about.roblox.com/request-approval).
7. **Terms changes.** Updates in 2024 and November 2026 touched the UGC licence, Robux and creator payments; the
   summaries mention nothing on videos. (UNVERIFIED; https://devforum.roblox.com/t/updates-to-the-roblox-terms-of-use-november-2026/4907620).
8. **Machinima / fan content.** No Roblox fan-content or machinima policy was found in any search.
9. **Enforcement by Roblox against Blender-rendered videos.** None found. Roblox's DMCA process is for content on
   Roblox; a creator whose design appears in a YouTube video would complain to YouTube, not Roblox. (UNVERIFIED;
   https://create.roblox.com/docs/production/publishing/dmca-guidelines).

### YouTube

1. **Inauthentic content (monetisation).** The help page defines it as "mass-produced or repetitive content ... made
   with a template with little to no variation across videos, or content that's easily replicable at scale", with
   examples including templated storylines and "narrated stories ... with only superficial differences". It applies
   "regardless of how the content was made". A July 2026 clarification reportedly splits it into three categories,
   one being "generic, repetitive, or template-based content". (UNVERIFIED; https://support.google.com/youtube/answer/1311392,
   https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/,
   https://www.tubefilter.com/2026-07-13/youtube-inauthentic-content-monetization-policy-update/).
   **Relevance:** a free public engine whose whole point is one-command "In this town..." videos with the same 33
   characters, sets and sounds means many channels will look alike. Our own 800-word original stories in our owner's
   voice help; using the stock cast and sets hurts.
2. **AI / synthetic disclosure.** Disclosure targets realistic content; content that is "clearly unrealistic,
   animated" does not need the label. Cloning **your own** voice for voice-over is listed as not needing disclosure
   (older page) or as a "minor edit" (newer page). Cloning someone else's voice does. YouTube may auto-label. (UNVERIFIED;
   https://support.google.com/youtube/answer/14328491,
   https://blog.youtube/news-and-events/disclosing-ai-generated-content). For us: blocky animation narrated in the
   owner's own ElevenLabs clone probably needs no label; ticking it anyway costs little.
3. **Made for kids.** Characters and stories that appeal to children are factors; a "13+" note does not settle it.
   Made-for-kids videos get no personalised ads, and comments, notifications and some features are off; YouTube says
   this "may result in a decrease in revenue". (UNVERIFIED; https://support.google.com/youtube/answer/9684541,
   https://support.google.com/youtube/answer/9487666, https://support.google.com/youtube/answer/9713557). Roblox-look
   stories will probably be judged made for kids; plan for lower RPM.
4. **Reports of "In this town" channels being demonetised or struck.** None found. Only a December 2025 report of a
   YouTube moderation error that demonetised several Minecraft and Roblox channels (UNVERIFIED;
   https://piunikaweb.com/2025/12/25/youtube-looking-into-moderation-error-that-demonitized-several-minecraft-and-roblox-channels/).
   Absence of reports is not evidence of safety.

### Real-world marks

- **NASA insignia.** NASA's brand pages say the insignia ("meatball"), logotype ("worm") and seal "may not be used for
  any purpose without explicit permission"; "NASA does not permit use of the NASA Insignia ... in advertisements";
  restricted under 14 CFR 1221, and 18 U.S.C. 701 covers misuse of agency insignia. (UNVERIFIED;
  https://www.nasa.gov/nasa-brand-center/nasa-logo-use/). An astronaut in a NASA-badged suit in a monetised video is
  an avoidable risk.
- USPS, Levi's, Corteiz: not searched (search budget spent); treat as trademarks to avoid.

---

## 7. Publish risk for a new channel using the bundled characters as they are: **HIGH**

Why, in order of likelihood:
1. **Copyright claims from item creators.** About 60 user-made clothing designs, ~40 user-made hair/accessory models
   and 32 Creator Store models, none licensed for off-Roblox use. Any one creator who spots their design can file a
   YouTube copyright takedown; three strikes ends a channel. Likelihood per video is low, but it compounds across a
   whole channel and cannot be fixed afterwards without re-rendering.
2. **Trademark marks** (NASA, plus likely USPS, Corteiz-style, Levi's-style) in monetised videos.
3. **Monetisation refusal as "inauthentic / templated"** if our videos look like every other channel using the same
   free engine, cast and sets. This one threatens revenue, not the channel.
4. **Made for kids** lowers earnings (not a rights issue, but it affects the case).
5. Roblox itself acting against us: no evidence it does this for off-platform videos; low.

Confidence: moderate on the direction, low on exact wording, since no rule page could be read in full.

---

## 8. Safer ways to use the engine (most to least safe)

1. **Use the engine's code only, with our own assets.** The Blender pipeline, staging, captions and foley are MIT.
   Replace characters and sets with our own models; keep the CC0 / BigSoundBank sounds, ambientCG textures, OFL fonts
   and the synthesised music bed (or our own music). Lowest rights risk; most work.
2. **Painted outfits, no catalogue clothing.** Set `PAINTED=1` (or delete `assets/avatars_classic` in our copy) so the
   renderer uses `avatars/` recipes painted by `rbx/outfit.py`: solid colours, no logos, no other creator's art.
   Use the engine's own drawn faces (`assets/generated/faces`), not `faces_classic`.
3. **Replace the hair and accessories** with Roblox-made free items only (check the creator is "Roblox" on each item
   page before use; ids like 63690008 "Pal Hair" and 1081366 "AstronautHelmet" look Roblox-made) or with our own
   simple hair models. Drop every UGC accessory.
4. **Remove branded items outright**: doctor_suit (NASA + flag), fogg (USPS-style eagle, Levi's-style tab, "gree"
   watermark, pink bear bag), remy (Corteiz-style logo), dex and rosa shorts ("アリア" label). Do not use
   `builderman` (Roblox's own mascot account) or the `--copy-user` feature on real people.
5. **Replace the 32 Creator Store set models** with our own simple models (the engine's built-in sets in
   `bounce/render/` may already cover some places; another team member should check which sets depend on
   `assets/models`).
6. **Remaining Roblox-made pieces** (R6 body shape and meshes, Roblox classic faces if kept): these fall under Roblox's
   own guidelines. Do not use the Roblox name or logo in titles or thumbnails; do not imply endorsement; if in doubt
   use Roblox's request-approval form (https://about.roblox.com/request-approval).
7. **Keep our own process for YouTube**: original 800-word stories, the owner's own voice, varied staging, so each
   video is plainly not templated. Decide "made for kids" honestly and budget for lower ad revenue.
8. **If we ever want a specific user-made item**, ask its creator in writing first. Not worth it at our scale.

This route also fits the shareholder's preference: the look stays Roblox-like (blocky R6 bodies), only the costumes
become plain.

---

## 9. Plugins folder (quick look only; another member covers it)

- `roblox-animation-skills/.../extra-sounds/`: 10 wav files with `credits.json` listing each as freesound.org, CC0 1.0,
  with page links. Not verified against freesound.
- `2d-modern`, `2d-vintage`, `vox-style` have a LICENSE file; `roblox-animation-skills` and `voxstyle-documentary`
  have none that I found. I did not inventory their images.

## 10. What I did not check

- No Roblox, YouTube or NASA page was read in full (hosts blocked); every outside fact is UNVERIFIED.
- I did not look up any asset id on Roblox, so creators, free/paid status and Roblox-vs-user authorship are estimates
  from ids and names.
- I did not open the cached `.rbxm` files to look for embedded creator credits or scripts.
- I did not watch `examples/demo/demo_preview.mp4` or check which sets use which models.
- I did not verify that BigSoundBank's and Kenney's current terms match the engine's notes, or that the drawn faces
  are original (no generator script was found).
- USPS, Levi's and Corteiz trademark positions were not researched; the logo matches are visual resemblance only.
- TikTok rules were not checked.
- Not legal advice.
