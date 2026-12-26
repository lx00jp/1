#!/usr/bin/env python3
"""切り抜いた人物のコマを用意する（アニメ調の MV 用）。

    python3 prep_cutouts.py --song ../../song/sanbyou_duet.json --clips ../../clips/sanbyou_no_douga_duet --out WORK/cutouts

曲の設定ファイルの slots にある枠ごとに、
  - clips に同じ名前の動画（g01_face.mp4 など）があれば、背景の色を消し、白いふちを付けて、コマ（WebP）にする
  - なければ、シール調の絵で仮のコマ（PNG 1 枚）を作る
結果を OUT/index.json に書く。plan_anime.py と anime.js がこれを読む。

背景は、緑 1 色（#00FF00）を前提にする。マゼンタ 1 色（#FF00FF）、青 1 色（#0000FF）でも抜ける（緑で服まで抜けるときの代わり）。
白 1 色でも抜けるが、白い服の端が欠けやすい。どれでもないときは抜かずに、四角いコマのまま使う（keyed=false）。
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "char"))
import boy  # noqa: E402
import rei  # noqa: E402

VIEW = {"face": (110, -40, 780, 800), "full": (-60, -40, 1120, 1380)}   # シール調の絵から切り出す範囲（x, y, 幅, 高さ）
FRAME_H = 1080


def outline(im, px):
    """人物のまわりに白いふちを付ける。im は RGBA。"""
    a = im.getchannel("A")
    grown = a.filter(ImageFilter.GaussianBlur(px)).point(lambda v: max(0, min(255, (v - 24) * 12)))
    white = Image.new("RGBA", im.size, (255, 255, 255, 0))
    white.putalpha(grown)
    return Image.alpha_composite(white, im)


def bbox(im):
    b = im.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
    return list(b) if b else [0, 0, im.width, im.height]


TOGGLE = {"sing": "smile", "smile": "sing", "flat": "sing", "line": "flat"}   # 口の形の入れ替え（歌っているように見せる）


def pose_frames(slot):
    """仮の絵のポーズ 4 つ: もとの形、口を変えて首を少しかしげる、まばたき（全身は口だけ変える）、反対へかしげる。"""
    base = dict(slot.get("pose", {}))
    m, e, hd = base.get("mouth", "flat"), base.get("eyes", "half"), base.get("head", 0)
    alt, blink = TOGGLE.get(m, m), ("half" if e == "closed" else "closed")
    if slot["framing"] == "face":
        return [base, dict(base, mouth=alt, head=hd + 3), dict(base, eyes=blink), dict(base, mouth=alt, head=hd - 3)]
    al, ar = base.get("arm_l", 12), base.get("arm_r", 12)
    return [base, dict(base, arm_l=al + 14, arm_r=ar - 6, head=hd + 3, leg_l=3), dict(base, mouth=alt), dict(base, arm_l=al - 6, arm_r=ar + 14, head=hd - 3, leg_r=3)]


def placeholder(slot, d):
    """シール調の絵で、仮のコマを 4 枚作る。anime.js が、拍に合わせてコマを替える。"""
    mod = boy if slot["who"] == "boy" else rei
    x, y, w, h = VIEW[slot["framing"]]
    box = None
    poses = pose_frames(slot)
    for i, pose in enumerate(poses):
        svg = rei.doc(mod.front(**pose), w=w, h=h, diecut=False, view=f"{x} {y} {w} {h}")
        (d / "src.svg").write_text(svg, encoding="utf-8")
        subprocess.run(["node", str(KIT / "char" / "bake.js"), str(d / "src.svg"), str(d / "src.png"), str(w), str(h), "--transparent", "--scale=2"],
                       check=True, stdout=subprocess.DEVNULL)
        im = outline(Image.open(d / "src.png").convert("RGBA"), 15)
        im.save(d / f"{i + 1:05d}.png")
        b = bbox(im)
        box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
    return {"ph": True, "n": len(poses), "fps": 30, "ext": "png", "w": im.width, "h": im.height, "box": box, "keyed": True}


def border(rgb):
    """外側 3% の帯の画素。背景の色を調べるのに使う。"""
    h, w = rgb.shape[:2]
    m = max(4, int(min(h, w) * 0.03))
    return np.concatenate([rgb[:m].reshape(-1, 3), rgb[-m:].reshape(-1, 3), rgb[:, :m].reshape(-1, 3), rgb[:, -m:].reshape(-1, 3)])


# 背景の色ごとの「その色らしさ」。緑が基本。緑で服まで抜けてしまうときのために、マゼンタと青でも抜けるようにしてある。
KEYS = {
    "green": lambda r, g, b: g - np.maximum(r, b),
    "magenta": lambda r, g, b: np.minimum(r, b) - g,
    "blue": lambda r, g, b: b - np.maximum(r, g),
}


def key_mode(rgb):
    """最初のコマの縁から、抜き方を決める。('green' | 'magenta' | 'blue', 色の強さ) / ('white', 0) / (None, 0)

    顔のアップのように人物が縁にかかっていても決められるように、縁の 4 割以上が同じ強い色なら背景とみなす。"""
    b = border(rgb).astype(np.int16)
    best = (None, 0.0, 0.0)
    for name, f in KEYS.items():
        d = f(b[:, 0], b[:, 1], b[:, 2])
        hit = d > 70
        if hit.mean() > max(0.4, best[2]):
            best = (name, float(np.median(d[hit])), float(hit.mean()))
    if best[0]:
        return best[0], best[1]
    if np.mean(b.min(axis=1) > 232) > 0.6:
        return "white", 0.0
    return None, 0.0


def outside_white(white):
    """白い所のうち、画面の縁からつながっている所だけを返す（服の中の白は残す）。1/4 の大きさで調べる。"""
    small = white[::4, ::4]
    seed = np.zeros_like(small)
    seed[0], seed[-1], seed[:, 0], seed[:, -1] = small[0], small[-1], small[:, 0], small[:, -1]
    while True:
        g = seed.copy()
        g[1:] |= seed[:-1]; g[:-1] |= seed[1:]; g[:, 1:] |= seed[:, :-1]; g[:, :-1] |= seed[:, 1:]
        g &= small
        if (g == seed).all():
            break
        seed = g
    big = np.repeat(np.repeat(seed, 4, axis=0), 4, axis=1)[:white.shape[0], :white.shape[1]]
    out = np.zeros_like(white)
    out[:big.shape[0], :big.shape[1]] = big
    return out & white


def cut_frame(rgb, mode, d0):
    """1 コマを抜いて、白いふち付きの RGBA にする。"""
    r, g, b = (rgb[..., i].astype(np.int16) for i in range(3))
    if mode in KEYS:
        d = KEYS[mode](r, g, b)
        lo, hi = 0.42 * d0, 0.72 * d0   # 低めの値までは残す（ミント色のパーカーなど、背景に近い色の服を抜かないため）
        alpha = 1.0 - np.clip((d - lo) / (hi - lo), 0, 1)
    else:
        alpha = 1.0 - outside_white(np.minimum(np.minimum(r, g), b) > 236).astype(np.float32)
    a = Image.fromarray((alpha * 255).astype(np.uint8))
    a = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))   # 小さいごみを消し、縁を 1 画素けずる
    out = rgb.copy()
    if mode in KEYS:   # 縁の近くに残る背景の色かぶりを消す
        fix = (np.asarray(a.filter(ImageFilter.GaussianBlur(3))) < 250) & (d > 0)
        if mode == "green":
            out[..., 1] = np.where(fix, np.maximum(r, b), g).astype(np.uint8)
        elif mode == "blue":
            out[..., 2] = np.where(fix, np.maximum(r, g), b).astype(np.uint8)
        else:
            out[..., 0] = np.where(fix, r - d, r).astype(np.uint8)
            out[..., 2] = np.where(fix, b - d, b).astype(np.uint8)
    im = Image.fromarray(out).convert("RGBA")
    im.putalpha(a)
    return outline(im, 10)


def clip(src, d, fps):
    """Kling の動画をコマにする。"""
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", str(src)],
                                     capture_output=True, text=True, check=True).stdout)["streams"][0]
    w = int(round(info["width"] * FRAME_H / info["height"] / 2)) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"fps={fps},scale={w}:{FRAME_H}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    n, mode, d0, box, size = 0, None, 0.0, None, w * FRAME_H * 3
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        rgb = np.frombuffer(buf, np.uint8).reshape(FRAME_H, w, 3)
        if n == 0:
            mode, d0 = key_mode(rgb)
        n += 1
        if mode:
            im = cut_frame(rgb, mode, d0)
            im.save(d / f"{n:05d}.webp", "WEBP", quality=90, method=2)
            if n % 6 == 1:
                b = bbox(im)
                box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
        else:
            Image.fromarray(rgb).save(d / f"{n:05d}.jpg", quality=92)
    p.wait()
    if not n:
        raise RuntimeError(f"コマを読めませんでした: {src}")
    return {"ph": False, "n": n, "fps": fps, "ext": "webp" if mode else "jpg", "w": w, "h": FRAME_H, "box": box or [0, 0, w, FRAME_H], "keyed": bool(mode), "key": mode}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--song", required=True)
    ap.add_argument("--clips", default=None, help="Kling の動画を置いたフォルダー")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    song = json.loads(Path(a.song).read_text(encoding="utf-8"))
    out = Path(a.out).resolve()
    clips = Path(a.clips) if a.clips else None
    index = {}
    for slot in song["slots"]:
        name = slot["name"]
        src = next((clips / f"{name}{ext}" for ext in (".mp4", ".mov", ".webm") if clips and (clips / f"{name}{ext}").exists()), None)
        d = out / name
        stamp = {"src": str(src), "size": src.stat().st_size, "mtime": int(src.stat().st_mtime), "v": 3} if src else {"src": None, "pose": slot.get("pose", {}), "framing": slot["framing"], "v": 3}
        done = d / "done.json"
        if done.exists() and json.loads(done.read_text())["stamp"] == stamp:
            meta = json.loads(done.read_text())["meta"]
        else:
            if d.exists():
                for f in d.iterdir():
                    f.unlink()
            d.mkdir(parents=True, exist_ok=True)
            meta = clip(src, d, a.fps) if src else placeholder(slot, d)
            done.write_text(json.dumps({"stamp": stamp, "meta": meta}))
        index[name] = dict(meta, who=slot["who"], framing=slot["framing"], dir="file://" + str(d))
        kind = "仮の絵" if meta["ph"] else ("Kling（切り抜き: " + str(meta.get("key")) + "）" if meta["keyed"] else "Kling（切り抜けず、四角のまま）")
        print(f"{name}: {kind}  {meta['n']} コマ  箱 {meta['box']}")
    (out / "index.json").write_text(json.dumps({"slots": index}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("書きました:", out / "index.json")


if __name__ == "__main__":
    main()
