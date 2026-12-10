# Engine test kit

This folder is the kit for timing the Town Story Engine on the shareholder's graphics card. The brief is `company/ENGINE-TEST.md`.
It holds our own material only: hash-pinned Python package lists for Windows, our taster script and plan, our Kokoro narration for both clips (the demo narration is our reading of the engine's three-sentence demo text, MIT licence, which the PC copies from the engine itself), and Linux alignment files to use only if pocketsphinx fails (`fallback-if-pocketsphinx-fails/`).
It holds no engine code or text, no engine assets, no `story.py`, and no rendered picture, video or mixed audio. Keep it that way.
`RESULTS-TEMPLATE.md` is the form the contractor fills in as `RESULTS.md` on the `engine-test` branch. Renders made with the engine's bundled characters stay on the PC and are never committed.
