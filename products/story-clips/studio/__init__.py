"""Loose Change Island story-clip studio.

The contract between everyone who works in this folder is ../STUDIO_SPEC.md. Read it first.
This file holds only the constants every module shares. Do not add logic here.

Run modules from the product folder (the one that holds build.py):

    python3 -m studio.episode validate episodes/<id>.json
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))    # products/story-clips
STUDIO = os.path.join(ROOT, "studio")
EPISODES = os.path.join(ROOT, "episodes")
BUILD = os.path.join(ROOT, "build")          # scratch, never tracked
OUT = os.path.join(ROOT, "out")              # finished .mp4 files, auditions, quality reports
MODELS = os.path.join(ROOT, "models")        # downloaded models, never tracked
VENVS = os.path.join(ROOT, ".venvs")         # per-engine Python environments, never tracked

# The picture
WIDTH, HEIGHT, FPS = 1080, 1920, 30
# The sound: every .wav in build/<id>/ is 48 kHz, and exactly FRAMES * SAMPLES_PER_FRAME samples long
SAMPLE_RATE = 48000
SAMPLES_PER_FRAME = SAMPLE_RATE // FPS       # 1600

SPEC_VERSION = 1


def build_dir(episode_id):
    """build/<id>/, created if missing."""
    d = os.path.join(BUILD, episode_id)
    os.makedirs(d, exist_ok=True)
    return d
