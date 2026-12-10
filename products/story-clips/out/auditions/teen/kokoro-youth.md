# Kokoro, tuned for youth and energy

Engine: Kokoro-82M via kokoro-onnx (CPU, already installed). Adapter: `studio/tts_kokoro_youth.py`. Working files: `build/teen-voice/kokoro-youth/` (plan.py = the sentence-by-sentence acting plan, make.py, analyze.py, vtl_ratio.py, measure_lib.py).

## Licence
Source: `models/kokoro/MODEL_CARD.md`, front matter, line 2: `license: apache-2.0`. Apache-2.0 allows public, monetised use. kokoro-onnx is MIT. No model was downloaded for this engine (the shared Kokoro files were reused). The only extra installs are PyPI packages in my venv: praat-parselmouth, scipy, pyloudnorm (Praat is only used as a processing tool at render time). No real voice or reference audio was used.

## Variants (each is ONE file: HOOK, 1 s gap, TURN, 1 s gap, END; -16 LUFS, peak under 0.86)
| variant | how made |
|---|---|
| boy_from_male | blend bm_george 50% + am_fenrir 50% (lowest-pitched English voices were chosen only for their short-ish tract after shifting); Praat Change-gender formant ratio 1.35, pitch median 225 Hz |
| boy_from_female | blend af_heart 70% + am_michael 30%; formant ratio 1.28, median 222 Hz |
| young_neutral | blend af_bella 50% + bf_isabella 50% (highest pitch, shortest tract voices); formant 1.20, median 245 Hz |
| control_acting_only | af_heart alone, no formant change (ratio 1.0); acting only (speed, pitch offsets, range, gain, pauses) |

Voice scan of all 12 English voices (median pitch Hz / apparent tract cm): af_bella 203/16.2, af_heart 196/15.6, bf_isabella 203/15.5, bf_emma 180/15.9, af_aoede 175/16.5, am_fenrir 133/17.3, bm_george 138/16.0, bm_fable 118/17.3, am_michael 118/16.9, am_puck 107/17.2. No voice is below 15.5 cm, so every voice is adult-sized and processing is needed.

Acting, per segment (16 to 21 segments; sentences are split at the quote and number so they can be directed separately): Kokoro speed 1.22 to 1.25 on lively hook lines, 1.08 on "two thousand four hundred dollars!" with pitch +16% and range x1.8 and +2.5 dB; "I'm Nico, I'm thirteen..." slower, lower, -3.5 dB; TURN pleading line higher with wide range; "No." slow (0.89), pitch -14%, pitch range x0.12 (near flat) with 0.5 s before and 0.65 s after; last two TURN lines pitch range x0.3 (numb); END at speed ~0.85 and ~0.79, -5 and -7 dB, pitch range x0.35/x0.25, a 0.95 s held beat before the last sentence. Pauses are 0.04 to 0.12 s inside lively runs.

## Measurements (team tool on the mp3s; my own Praat analysis on the wavs)
| variant | WER | wpm speaking / incl. pauses | pitch median Hz (HOOK / TURN / END) | pitch spread st (HOOK / TURN / END) | level dB RMS (HOOK / TURN / END) | "No." spread st | last line wpm, dB |
|---|---|---|---|---|---|---|---|
| boy_from_male | 3.4% | 216 / 176 | 223 / 200 / 188 | 13.7 / 8.5 / 3.7 | -15.0 / -16.7 / -20.7 | 1.2 | 148, -21.3 |
| boy_from_female | 2.7% | 234 / 185 | 223 / 199 / 184 | 11.1 / 6.0 / 2.8 | -15.0 / -17.1 / -21.5 | 0.9 | 150, -22.4 |
| young_neutral | 1.4% | 233 / 183 | 243 / 220 / 205 | 7.9 / 5.4 / 2.4 | -14.8 / -17.1 / -21.7 | 0.7 | 147, -22.6 |
| control_acting_only | 2.1% | 241 / 191 | 200 / 179 / 163 | 10.2 / 6.3 / 2.7 | -15.0 / -17.2 / -21.6 | 1.2 | 155, -22.7 |

Speaking pace per part (words per minute excluding pauses), boy_from_male: HOOK 214, TURN 209, END 182, last sentence 148. Lively lines run about 215 to 240 wpm while speaking; with the pauses the hook averages 202 to 215 wpm (target was 180 to 200, so this is slightly fast; lower the speeds in `plan.py` via `boost` if it sounds rushed).
Contrast check: the END is slower (182 vs 214 wpm), lower (188 vs 223 Hz), quieter (about 5.6 dB below the HOOK) and flatter (3.7 vs 13.7 st) in boy_from_male, and the same pattern holds in the other three, so none failed the acting test. "No." has a pitch spread of 0.7 to 1.2 st against 8 to 14 st in the hook, so it is flat; it is deliberately not quiet (-14 dB, about the level of the hook).
Misheard words: only number formatting and one homophone: "two thousand four hundred dollars" transcribed as "$2,400" (counted as errors), "bored" heard as "board" in boy_from_male. No real mishearing found otherwise. Peak of the wavs is under 0.86 (checked); the tool's clip column read 0 for three files and 1 for boy_from_female in one earlier run whose cause I did not investigate.
Apparent vocal tract (Burg formants F1-F4, crude): boy_from_male 17.5 cm before the shift, 15.0 cm after; boy_from_female 16.3 to 15.1; young_neutral 15.7 to 16.4 (measurement noise: a high-pitched voice gives unreliable formant tracks); control 15.3 unchanged. Only boy_from_male shows a clear drop. A real 13-year-old is roughly 13 to 14.5 cm, so the best here is still at the older end.

## Speed and disk
CLI end to end on 176 s of narration (the story four times, auto-split, boy preset, 4 shared cores with other jobs running): 125 s wall (about 0.7 x real time), so three minutes of narration takes about two minutes. Variant renders: 20 to 45 s for 46 to 49 s of audio. Memory is small. Disk: venv 171 MB, shared model reused (0 MB new), working files 17 MB, four mp3s about 3.8 MB.

## Acting controls available
CLI `python3 -m studio.tts_kokoro_youth --text @file --voice bm_george:0.5,am_fenrir:0.5 --preset boy|neutral|control --speed --pitch-hz --formant --range --gain --pause --lufs --out x.wav`, and `--plan plan.json` giving per-segment `text, speed, pitch (ratio), range (pitch range factor, 0.1 is flat), gain (dB), pause (s after), formant, part_gap (s before)`. Voices may be blended with weights. Nothing in Kokoro itself carries emotion (no emotion tags, no stress marks); the acting is prosody offsets applied around it, plus punctuation ("!", commas, splitting).

## What cannot be judged without ears
Whether the shifted voice sounds like a boy or like a processed adult, whether the formant shift adds a buzzy or chipmunk quality, and whether the acting sounds felt or merely mechanical (all measurements show contrast between parts, none show feeling) can only be judged by listening.
