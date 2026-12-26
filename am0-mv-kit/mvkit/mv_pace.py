#!/usr/bin/env python3
"""am0. の MV を測る: 切り替えの速さ、動きの大きさ、点滅の多さ。

使い方: python3 mv_pace.py 動画.mp4 [区切りの秒数=10] [--area=0.25]
出すもの:
  - 切り替え: 絵か文字が大きく変わった回数（全体と、区切りごと）
  - 動きの大きさ: となり合うコマの差の中央値（0〜255 の明るさで平均した値）
  - 点滅の注意: 画面の広い範囲が「明るくなって暗くなる」を 1 秒に 3 回より多くくり返す所
    （目安。正式な検査ではない。出た所は目で見て確かめる）
必要なもの: ffmpeg、ffprobe、numpy
"""
import json, subprocess, sys
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
path = args[0]
step = float(args[1]) if len(args) > 1 else 10.0
AREA = float(opts.get("area", 0.25))     # 画面のこの割合より広く変わったら「明るさの変化」と数える
W, H = 192, 108
CUT, GAP = 14.0, 0.17                    # 差が 14 より大きいコマを切り替えと数え、0.17 秒以内はまとめる

info = json.loads(subprocess.run(
    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
     "stream=r_frame_rate:format=duration", "-of", "json", path],
    stdout=subprocess.PIPE, check=True).stdout)
a, b = info["streams"][0]["r_frame_rate"].split("/")
fps, dur = float(a) / float(b), float(info["format"]["duration"])

proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}:flags=area",
                         "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
K = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
size, i, pg, pl = W * H * 3, 0, None, None
diffs, events = [], []                   # events = (秒, +1 明るくなった / -1 暗くなった)
while True:
    buf = proc.stdout.read(size)
    if len(buf) < size:
        break
    c = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0
    g = (c @ K) * 255.0                                           # 見た目の明るさ（0〜255）
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = lin @ K                                                   # 相対輝度（0〜1）
    if pg is not None:
        diffs.append(float(np.abs(g - pg).mean()))
        d, dark = l - pl, np.minimum(l, pl) < 0.8
        up, down = float(((d >= 0.1) & dark).mean()), float(((d <= -0.1) & dark).mean())
        if max(up, down) >= AREA:
            events.append((i / fps, 1 if up >= down else -1))
    pg, pl, i = g, l, i + 1
proc.wait()
d = np.array(diffs)

cuts = []
for j in np.nonzero(d > CUT)[0]:
    t = (j + 1) / fps
    if not cuts or t - cuts[-1] > GAP:
        cuts.append(t)

print(f"{path}: {dur:.1f} 秒, {fps:g} fps")
print(f"切り替え: {len(cuts)} 回（{dur / max(1, len(cuts)):.2f} 秒に 1 回）  動きの大きさ: {float(np.median(d)):.2f}")
t0 = 0.0
while t0 < dur - 0.5:
    n = sum(1 for t in cuts if t0 <= t < t0 + step)
    print(f"  {t0:5.0f}〜{min(dur, t0 + step):5.0f} 秒: {n:3d} 回  " + "#" * n)
    t0 += step

# 点滅: 1 秒の窓の中で、明るくなる・暗くなるが交互に来た回数を 2 で割ったものを「点滅の回数」とする
spans = []
for j, (t, _) in enumerate(events):
    seq = []
    for t2, s in events[j:]:
        if t2 >= t + 1.0:
            break
        if not seq or seq[-1] != s:
            seq.append(s)
    n = len(seq) // 2
    if n > 3:
        if spans and t <= spans[-1][1]:
            spans[-1][1], spans[-1][2] = t + 1.0, max(spans[-1][2], n)
        else:
            spans.append([t, t + 1.0, n])
if spans:
    print(f"点滅の注意: {len(spans)} か所（1 秒に 3 回より多い。目で見て確かめ、白や赤の全面の点滅なら減らす）")
    for s, e, n in spans:
        print(f"  {s:6.2f}〜{min(dur, e):6.2f} 秒: 1 秒に最大 {n} 回")
else:
    print("点滅の注意: なし（この目安では 1 秒に 3 回以下）")
