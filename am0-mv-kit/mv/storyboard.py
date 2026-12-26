#!/usr/bin/env python3
"""構成表(plan.json)から、場面ごとの絵を 1 枚に並べた絵コンテを作る。

    python3 storyboard.py plan.json out.png [--fmt wide|tall] [--per 2]

場面ごとに --per 枚（既定 2 枚）を、歌詞が出ている時刻から選んで描く。
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE.parent / "fonts" / "ZenMaruGothic-Bold.ttf"
NAMES = {"intro": "前奏", "verse1": "1番", "pre1": "サビ前", "cho1a": "サビ", "cho1b": "サビ（後半）", "verse2": "2番", "pre2": "サビ前",
         "cho2a": "サビ", "cho2b": "サビ（後半）", "bridge": "ブリッジ", "finala": "最後のサビ", "finalb": "最後のサビ（後半）", "outro": "アウトロ"}


def mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def pick_times(plan, sh, per):
    """歌詞が出ていて動きのある時刻を選ぶ（行の歌い出しから少しあと）。"""
    ls = [l for l in plan["lines"] if sh["start"] - 0.5 <= l["start"] < sh["end"] - 0.01]
    dur = sh["end"] - sh["start"]
    if not ls:
        return [sh["start"] + dur * (k + 1) / (per + 1) for k in range(per)]
    idx = sorted({round(k * (len(ls) - 1) / max(1, per - 1)) for k in range(per)}) if per > 1 else [min(1, len(ls) - 1)]
    out = []
    for i in idx:
        l = ls[i]
        nxt = ls[i + 1]["start"] if i + 1 < len(ls) else sh["end"]
        out.append(min(l["start"] + max(0.9, (nxt - l["start"]) * 0.7), sh["end"] - 0.15))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("out")
    ap.add_argument("--fmt", default="wide")
    ap.add_argument("--per", type=int, default=2)
    ap.add_argument("--cols", type=int, default=0)
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    cells = []
    for sh in plan["shots"]:
        for t in pick_times(plan, sh, a.per):
            cells.append((sh, round(t, 2)))
    times = ",".join(str(t) for _, t in cells)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["node", str(HERE / "still.js"), "--plan", str(Path(a.plan).resolve()), "--fmt", a.fmt, "--t", times, "--out", tmp, "--scale", "0.5"],
                       check=True, stdout=subprocess.DEVNULL)
        wide = a.fmt == "wide"
        cw, ch = (640, 360) if wide else (324, 576)
        cols = a.cols or (4 if wide else 7)
        rows = (len(cells) + cols - 1) // cols
        pad, cap, head = 18, 54, 96
        W = pad + cols * (cw + pad)
        H = head + rows * (ch + cap + pad) + pad
        sheet = Image.new("RGB", (W, H), "#12142F")
        d = ImageDraw.Draw(sheet)
        f1 = ImageFont.truetype(str(FONT), 44)
        f2 = ImageFont.truetype(str(FONT), 26)
        d.text((pad, 22), f"{plan.get('title', '')}　絵コンテ（{'横長' if wide else '縦'}・{mmss(plan['duration'])}）", font=f1, fill="#FFFFFF")
        for k, (sh, t) in enumerate(cells):
            name = f"mv_{a.fmt}_{t:07.2f}.png"
            im = Image.open(Path(tmp) / name).convert("RGB").resize((cw, ch), Image.LANCZOS)
            x = pad + (k % cols) * (cw + pad)
            y = head + (k // cols) * (ch + cap + pad)
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + cw - 1, y + ch - 1], outline="#3A3F86", width=2)
            label = f"{mmss(t)}  {NAMES.get(sh.get('slot') or '', 'エンドカード' if sh['scene'] == 'end' else sh['scene'])}"
            d.text((x + 4, y + ch + 8), label, font=f2, fill="#BDB8FF")
        sheet.save(a.out)
    print("絵コンテ:", a.out, sheet.size, f"{len(cells)} 枚")


if __name__ == "__main__":
    main()
