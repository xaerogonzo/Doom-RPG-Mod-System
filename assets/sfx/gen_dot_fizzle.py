"""Damage-over-time fizzle cue (dot/fizzle), round 2 (longer, breathy, no tone or thump): a quiet hiss when a burning/poisoned/etc. target turns out to be immune.

Run:  python assets/sfx/gen_dot_fizzle.py
Then: python -m doomcreator audition assets/sfx/dot_fizzle_candidates.json -o audition_dot_fizzle.html

Played once from the affected enemy when the dot's particles grey out (TFLV_Upgrade_Dot.DrawVFX), near-only, gated by the
element's bonsai_sfx_* setting. One shared sound for all elements: a short soft 'pssht' (band-limited noise that thins out)
with a faint falling tone underneath, so it reads as "that went out" and never as an attack. About -32 dBFS, 0.3-0.5 s.
"""
import json
import os
import random

RATE = 44100


def env(a, d, r=0.04):
    return {"a": a, "d": d, "s": 0.0, "r": r}


def noisy(dur, a, d, cutoff, r=0.06, kind="lp", q=0.8):
    return {"duration": dur, "pitch": 440, "operators": [{"level": 0.0, "env": env(0, 0.01)}], "carriers": [0],
            "noise": {"level": 1.0, "env": {"a": a, "d": d, "s": 0.0, "r": r}},
            "filter": {"type": kind, "cutoff": cutoff, "q": q}}


def sag(hz, dur, decay, drop=0.6):
    """A faint tone that sags downward, the 'it died' part."""
    return {"duration": dur, "pitch": hz, "operators": [{"level": 1.0, "env": env(0.01, decay, 0.05)}], "carriers": [0],
            "pitch_env": {"start": 1.0, "end": drop, "time": dur * 0.8, "curve": 2.5},
            "filter": {"type": "lp", "cutoff": 1200, "q": 0.7}}


def L(off, level, patch):
    return {"offset": round(off, 4), "level": round(level, 4), "patch": patch}


def hiss(sid, seed, dur, cut, hp, tone_hz=0):
    """Round 2: longer and breathy, nothing drum-like. A slowly swelling band of noise that thins into a long soft tail,
    a second airy high layer slightly later, and (optionally) a very faint high whistle instead of the low sagging tone."""
    rng = random.Random(seed)
    layers = [
        L(0.0, 1.0, noisy(dur, dur * 0.18, dur * 0.7, cut, r=dur * 0.25, kind="lp", q=0.7)),
        L(rng.uniform(0.03, 0.08), 0.6, noisy(dur * 0.85, dur * 0.22, dur * 0.6, hp * 1.0, r=dur * 0.2, kind="hp", q=0.7)),
    ]
    if tone_hz:
        layers.append(L(0.05, 0.08, {"duration": dur, "pitch": tone_hz,
                                     "operators": [{"level": 1.0, "env": env(dur * 0.2, dur * 0.6, dur * 0.2)}], "carriers": [0],
                                     "pitch_env": {"start": 1.0, "end": 0.9, "time": dur, "curve": 1.5},
                                     "filter": {"type": "lp", "cutoff": 4000, "q": 0.7}}))
    return {"id": sid, "alias": "cand12/" + sid.replace("__", "/"),
            "fm": {"duration": dur, "sample_rate": RATE, "gain": 0.9, "target_rms_dbfs": -32, "layers": layers}}


sounds = [
    hiss("dot_fizzle__h1", 1, 0.95, 5200, 2600),
    hiss("dot_fizzle__h2", 2, 1.2, 4200, 2200),
    hiss("dot_fizzle__h3", 3, 0.8, 6500, 3200, tone_hz=2400),
    hiss("dot_fizzle__h4", 4, 1.05, 4800, 3000),
]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dot_fizzle_candidates.json")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    json.dump({"schema_version": 1, "seed": 2050, "sounds": sounds}, f, indent=1)
print("wrote", out, len(sounds), "sounds")
