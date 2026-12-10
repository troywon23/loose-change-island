# Blender on this machine (no graphics card): smoke test

Date: 2026-12-10. Machine: Linux, 4 CPU cores, 15 GB RAM, no GPU. Blender: official 5.2.5 LTS Linux build (trusted). Nothing from the engine or the plugins was run; the test scene is my own.

## Verdict
Blender renders headless here with the EEVEE engine on software OpenGL (llvmpipe). It works out of the box. It is slow: about 6 s per frame at 540x960 and about 12-32 s per frame at 1080x1920. A 165 s clip (3,960 frames at 24 fps) is therefore roughly 7 hours at preview quality and 13-35 hours at final quality on this machine. This is a practical limit, not a failure.

## 1. What made it work
- Packages installed by me: none. These Mesa/EGL packages were already on the machine: libegl1, libegl-mesa0, libgl1, libgl1-mesa-dri, libglx-mesa0, mesa-libgallium (all Mesa 25.2.8), libxkbcommon0, libxkbcommon-x11-0, libxi6, libsm6, libxrender1. If a fresh box lacks them: `apt-get install -y libegl1 libgl1 libgl1-mesa-dri libxkbcommon0 libxi6 libsm6 libxrender1` (not tested from scratch).
- No environment variables or special launch flags were needed (LIBGL_ALWAYS_SOFTWARE and --gpu-backend were not tried because it was not necessary). No DISPLAY is set.
- Working command (Blender path shortened to $B = /tmp/claude-0/s/029038839925/scratchpad/dl/blender/blender-5.2.5-linux-x64/blender):

      $B -b --factory-startup -P scene.py -- 1080 1920 16 EEVEE 0 3 tag

  Plain form: `blender -b --factory-startup -P script.py`, with `scene.render.engine = 'BLENDER_EEVEE'` and `bpy.ops.render.render(write_still=True)` in the script.
- Reported OpenGL renderer (via `gpu.platform.renderer_get()`): `llvmpipe (LLVM 20.1.2, 256 bits)`, OpenGL 4.5 Core, Mesa 25.2.8. So it is the CPU software renderer.
- Harmless noise: `EGL Error (0x3009): EGL_BAD_MATCH` lines print at start-up; renders still complete correctly.

## 2. Test scene and timings
Scene (script: /tmp/claude-0/s/029038839925/scratchpad/blender-smoke/scene.py): 80 m green ground plane, 40 coloured boxes as buildings, 8 figures of 6 boxes each (48 boxes) with 256x256 image textures (nearest-neighbour), a sun with 3 degree angle (soft shadows), sky-blue world, default EEVEE lighting. Figures move a little each frame. Three frames per run in one Blender process; the first frame includes shader compilation, so the figure quoted is the average of frames 2 and 3 ("warm").

"RT" = EEVEE ray tracing on; "no RT" = off. Single process, all 4 cores used by llvmpipe.

| Setup | Frame 1 (cold) | Warm s/frame |
|---|---|---|
| EEVEE 540x960, 16 samples, RT on | 14.3 | 7.3 |
| EEVEE 540x960, 16 samples, RT off | 5.9 | 6.3 |
| EEVEE 1080x1920, 16 samples, RT on | 15.3 | 16.3 |
| EEVEE 1080x1920, 16 samples, RT off | 10.2 | 12.1 |
| EEVEE 1080x1920, 32 samples, RT on | 26.7 | 31.6 |
| EEVEE 1080x1920, 32 samples, RT off | 18.5 | 22.9 |
| Workbench 1080x1920 (studio lighting, textures) | 1.8 | 1.3 |
| Cycles CPU 1080x1920, 16 samples, OpenImageDenoise | 14.0 | 14.2 |

Notes:
- Turning ray tracing off saves about 15-27% at 1080p, and little at 540p.
- Cost scales roughly with pixel count and samples.
- Workbench is fast but is a flat preview look (no real shadows or sky light), not the target style.
- Cycles on CPU with 16 samples plus denoise is about the same speed as EEVEE here, and is physically lit; denoised 16-sample Cycles can show flicker/smearing between frames in animation (not tested).
- Image check: I opened `out_e540rt_2.png` (540x960 EEVEE). It is a real lit picture: blue-grey sky, tall coloured buildings with shaded faces, textured blocky figures with soft sun shadows on the ground. Not black. The colours look washed out (default Filmic/AgX-style view transform); I did not tune the look or the camera framing.

Other outputs are in /tmp/claude-0/s/029038839925/scratchpad/blender-smoke/ (out_*.png, t1.py, mktex.py).

## 3. Running several Blender processes at once
Tested 4 processes at once, each limited to one llvmpipe thread (`LLVMPIPE_NUM_THREADS=1`), 3 frames each:
- 540x960, 16 samples, RT off: each process 22 s per warm frame, so 4 frames per 22 s = 5.5 s/frame effective (single process: 6.3). Peak total memory about 6.6 GB.
- 1080x1920, 16 samples, RT off: each process 45 s per warm frame = 11.3 s/frame effective (single: 12.1). Peak total memory about 7.3 GB.

So 4 processes fit in 15 GB (about 1.7 GB each at this simple scene; a heavy scene would need more), but the gain is only about 8-12% because a single process already keeps all 4 cores busy. More than 4 would not help. Real engine scenes with bigger textures and models may use more memory (not measured).

## 4. Estimate for a 165 s clip: 3,960 frames at 24 fps
Measured on my simple test scene; a real scene may be slower (unknown). Hours = frames x warm seconds / 3600, single process; the 4-process figure is about 10% lower. Process start-up and shader compile (about 6-15 s) is paid once if one process renders the whole sequence.

| Quality | s/frame | Total on this machine |
|---|---|---|
| Preview, 540x960, 16 samples, RT off | 6.3 | about 6.9 h (about 6.1 h with 4 processes) |
| Preview, Workbench 1080x1920 | 1.3 | about 1.4 h (flat look) |
| Final, 1080x1920, 16 samples, RT off | 12.1 | about 13.3 h (about 12 h with 4 processes) |
| Final, 1080x1920, 16 samples, RT on | 16.3 | about 17.9 h |
| Final, 1080x1920, 32 samples, RT off | 22.9 | about 25 h |
| Final, 1080x1920, 32 samples, RT on | 31.6 | about 34.8 h |
| Cycles CPU 1080p, 16 samples + denoise | 14.2 | about 15.6 h |

Rendering at 12 fps and doubling frames would halve these numbers, if the animation tolerates it (not tested).

Computer with a recent graphics card (ESTIMATE, NOT MEASURED; based on general knowledge that EEVEE on a modern GPU renders simple scenes at 1080p in a fraction of a second to about 1-2 s per frame): roughly 0.2-1 s per frame, so about 15 minutes to 1 hour for 3,960 frames, around 10-50 times faster than this machine. The shareholder's Windows computer with Roblox Studio may already have such a card; that is not confirmed here.

## What I did not check
- No GPU rendering (none here). GPU speeds above are an estimate only.
- Not the engine's own scenes, characters, rigs or animation cost; only a stand-in scene.
- Not the colour and look settings, motion blur, video encoding time, or audio muxing.
- Not whether Blender runs as is on a fresh machine without the Mesa packages (they were already present).
- Cycles flicker, and per-frame variation when real animation and camera moves are used, were not tested.
- Timings come from one run each, three frames; expect some noise (a few percent).
