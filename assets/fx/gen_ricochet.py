"""Ricochet Shots visuals and sound (Doom Creator Toolkit).

Run:  python assets/fx/gen_ricochet.py
Then: python -m doomcreator build assets/fx/ricochet_fx.json -o out/ricochet_fx.pk3 --loose out/ricochet_loose --manifest out/ricochet_fx.manifest.json
      python -m doomcreator preview assets/fx/ricochet_fx.json -o out/ricochet_sheet.png

Sprites:
  RCSP A-C  the flying spark: a small yellow ball with a thin four-point star, three frames that twist a little.
  RCIM A-D  the flash where a bounce lands: bright core, a burst of eight rays, thinner orange rays, a few embers.
Sounds (3 variants, picked at random by SNDINFO): a short metallic ping with a falling whine, like a bullet glancing off steel.
"""
import json
import math
import os

CORE = "#fff6b0"
MID = "#ffe65e"
EDGE = "#ffc02e"
EMBER = "#ff5a1a"


def ell(box, color):
    return {"type": "ellipse", "box": box, "color": color}


def poly(points, color):
    return {"type": "polygon", "points": points, "color": color}


def line(points, color, width):
    return {"type": "line", "points": points, "color": color, "width": width}


def star(cx, cy, r, w, color, turn=0.0):
    """Two thin diamonds crossing at (cx, cy), turned by `turn` degrees."""
    out = []
    for base in (0.0, 90.0):
        a = math.radians(base + turn)
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -uy, ux
        pts = [[round(cx - ux * r, 1), round(cy - uy * r, 1)], [round(cx + vx * w, 1), round(cy + vy * w, 1)],
               [round(cx + ux * r, 1), round(cy + uy * r, 1)], [round(cx - vx * w, 1), round(cy - vy * w, 1)]]
        out.append(poly(pts, color))
    return out


def rays(cx, cy, r0, r1, n, color, width, turn=0.0):
    out = []
    for i in range(n):
        a = math.radians(turn + i * 360.0 / n)
        out.append(line([[round(cx + math.cos(a) * r0, 1), round(cy + math.sin(a) * r0, 1)],
                         [round(cx + math.cos(a) * r1, 1), round(cy + math.sin(a) * r1, 1)]], color, width))
    return out


def fly(frame, size_r, turn):
    layers = [ell([8 - size_r, 8 - size_r, 8 + size_r, 8 + size_r], EDGE),
              ell([8 - size_r + 1.5, 8 - size_r + 1.5, 8 + size_r - 1.5, 8 + size_r - 1.5], MID)]
    layers += star(8, 8, 7.5, 0.9, CORE, turn)
    layers.append(ell([6, 6, 10, 10], CORE))
    return {"frame": frame, "rotation_mode": "single", "size": [16, 16], "offset": [8, 8], "layers": layers}


def burst(frame, layers):
    return {"frame": frame, "rotation_mode": "single", "size": [24, 24], "offset": [12, 12], "layers": layers}


def build():
    sprites = [
        {"prefix": "RCSP", "frames": [fly("A", 4.0, 0.0), fly("B", 4.5, 22.5), fly("C", 3.5, 45.0)]},
        {"prefix": "RCIM", "frames": [
            burst("A", [ell([5, 5, 19, 19], EDGE), ell([7, 7, 17, 17], MID), ell([9, 9, 15, 15], CORE)]),
            burst("B", rays(12, 12, 3, 11, 8, MID, 2.0) + [ell([7, 7, 17, 17], CORE)]),
            burst("C", rays(12, 12, 6, 11.5, 8, EDGE, 1.0, 22.5) + [ell([10, 10, 14, 14], MID)]),
            burst("D", [ell([x - 1, y - 1, x + 1, y + 1], EMBER) for x, y in
                        ((5, 8), (18, 6), (20, 15), (8, 19), (14, 20), (3, 14))]),
        ]},
    ]

    def ping(hz0, hz1, decay, whine, comb):
        return {"fm": {"duration": 0.24, "sample_rate": 44100, "gain": 0.9, "layers": [
            {"kind": "transient", "offset": 0.0, "level": 0.9,
             "params": {"duration": 0.005, "color": "blue", "cutoff": 3200.0, "decay": 0.007}},
            {"kind": "comb", "offset": 0.0, "level": comb,
             "params": {"delay_ms": 1.3, "feedback": 0.5, "damping": 0.25, "excitation": "impulse"}},
            {"kind": "sweep", "offset": 0.0, "level": whine,
             "params": {"start_hz": hz0, "end_hz": hz1, "curve": "exp", "excitation": "tone", "decay": decay}},
        ]}}

    variants = [("rcz1", ping(3300.0, 700.0, 0.09, 0.42, 0.35)),
                ("rcz2", ping(3900.0, 1000.0, 0.07, 0.38, 0.3)),
                ("rcz3", ping(2900.0, 520.0, 0.11, 0.46, 0.4))]
    sounds = []
    for i, (sid, spec) in enumerate(variants, 1):
        s = {"id": sid, "alias": f"bonsai/ricochet{i}"}
        s.update(spec)
        sounds.append(s)
    return {"schema_version": 1, "seed": 2051, "sprites": sprites, "sounds": sounds}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "ricochet_fx.json"), "w") as f:
        json.dump(build(), f, indent=1)
    print("wrote ricochet_fx.json")
