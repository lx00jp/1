#!/usr/bin/env python3
"""Kling 登録用の画像と、MV 用の透過素材の SVG を書き出す。"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rei

out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
(out / "ref").mkdir(parents=True, exist_ok=True)
(out / "sprite").mkdir(parents=True, exist_ok=True)
BG = "#8E94B8"
jobs = []

def w(path, svg, width, height, transparent=False):
    path.write_text(svg, encoding="utf-8")
    jobs.append({"svg": str(path), "png": str(path.with_suffix(".png")), "w": width, "h": height, "transparent": transparent})

# --- Kling 登録用（無地の背景。白いふちあり）---
w(out / "ref" / "rei_01_front.svg", rei.doc(rei.front(), bg=BG, w=1536, h=2048, view="-10 -30 1000 1333"), 1536, 2048)
w(out / "ref" / "rei_02_side.svg", rei.doc(rei.side(), bg=BG, w=1536, h=2048, view="20 -30 1000 1333"), 1536, 2048)
w(out / "ref" / "rei_03_back.svg", rei.doc(rei.back(), bg=BG, w=1536, h=2048, view="10 -30 1000 1333"), 1536, 2048)
w(out / "ref" / "rei_04_face.svg", rei.doc(rei.front(), bg=BG, w=1536, h=1536, view="150 -60 700 700"), 1536, 1536)
# ふちなし・白背景（Kling が白いふちをうまく扱えないときの予備）
w(out / "ref" / "rei_11_front_plain.svg", rei.doc(rei.front(), bg="#FFFFFF", diecut=False, w=1536, h=2048, view="-10 -30 1000 1333"), 1536, 2048)
w(out / "ref" / "rei_12_side_plain.svg", rei.doc(rei.side(), bg="#FFFFFF", diecut=False, w=1536, h=2048, view="20 -30 1000 1333"), 1536, 2048)
w(out / "ref" / "rei_13_back_plain.svg", rei.doc(rei.back(), bg="#FFFFFF", diecut=False, w=1536, h=2048, view="10 -30 1000 1333"), 1536, 2048)

# --- MV 用の透過素材（白いふちあり）---
VIEW = "-40 -60 1080 1400"   # ふちが切れない余白つき
SP = {
    "front_idle":   dict(fn="front", kw=dict()),
    "front_blink":  dict(fn="front", kw=dict(eyes="closed")),
    "front_smile":  dict(fn="front", kw=dict(eyes="happy", mouth="smile", brows="up")),
    "front_wide":   dict(fn="front", kw=dict(eyes="wide", mouth="o", brows="up")),
    "front_sing_a": dict(fn="front", kw=dict(eyes="closed", mouth="sing", brows="up")),
    "front_sing_b": dict(fn="front", kw=dict(eyes="half", mouth="sing", brows="up")),
    "front_sing_c": dict(fn="front", kw=dict(eyes="half", mouth="o", brows="flat")),
    "front_yawn":   dict(fn="front", kw=dict(eyes="closed", mouth="yawn", brows="sad")),
    "front_sad":    dict(fn="front", kw=dict(eyes="half", mouth="wavy", brows="sad")),
    "front_wave":   dict(fn="front", kw=dict(head=-5, arm_r=128, eyes="half", mouth="smile", leg_l=3)),
    "front_wave2":  dict(fn="front", kw=dict(head=-3, arm_r=146, eyes="happy", mouth="smile", brows="up", leg_l=3)),
    "front_yay":    dict(fn="front", kw=dict(arm_l=116, arm_r=116, eyes="happy", mouth="sing", brows="up")),
    "side_idle":    dict(fn="side", kw=dict()),
    "side_blink":   dict(fn="side", kw=dict(eyes="closed")),
    "side_step_a":  dict(fn="side", kw=dict(leg_n=-16, leg_f=14, arm=14)),
    "side_step_b":  dict(fn="side", kw=dict(leg_n=14, leg_f=-16, arm=-10)),
    "side_sing":    dict(fn="side", kw=dict(mouth="sing")),
    "back_idle":    dict(fn="back", kw=dict()),
}
for name, sp in SP.items():
    inner = getattr(rei, sp["fn"])(**sp["kw"])
    w(out / "sprite" / f"{name}.svg", rei.doc(inner, w=810, h=1050, view=VIEW), 810, 1050, transparent=True)

(out / "jobs.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(jobs), "svgs")
