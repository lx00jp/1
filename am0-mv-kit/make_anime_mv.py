#!/usr/bin/env python3
"""アニメ調の MV を作る。

    python3 make_anime_mv.py "曲.wav" --song song/sanbyou_duet.json
    python3 make_anime_mv.py "曲.wav" --song song/sanbyou_duet.json --from 140 --to 160             一部だけ
    python3 make_anime_mv.py "曲.wav" --song song/sanbyou_duet.json --retime                        歌詞の時刻を作り直す

流れ: 曲の解析 → 歌詞の時刻（曲の設定の "timing" のファイル。無ければ "lyrics" の歌詞を曲に合わせて作る）→
切り抜きの用意（Kling の動画が clips にあれば使い、無い枠はシール調の仮の絵）→ カット表 → 書き出し → 切り替えの速さを測る。
歌詞は ry が渡した正しい歌詞のファイルだけを使う。聞き取りで作らない。
Kling の動画は、曲の設定の "clips" のフォルダーに、枠の名前（g01_face.mp4 など）で置く。
できた動画は out/ に入る。動画と音源はコミットしない。
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent


def run(cmd):
    print("+", " ".join(str(c) for c in cmd[:4]), "...")
    subprocess.run([str(c) for c in cmd], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--song", required=True, help="曲の設定ファイル（JSON）")
    ap.add_argument("--timing", default=None, help="歌詞の時刻（JSON）。既定は曲の設定の timing。それも歌詞も無ければ、歌詞の文字は入れない")
    ap.add_argument("--retime", action="store_true", help="歌詞の時刻を、歌詞と曲から作り直す")
    ap.add_argument("--clips", default=None, help="Kling の動画のフォルダー（既定は曲の設定の clips）")
    ap.add_argument("--out", default=str(KIT / "out"))
    ap.add_argument("--from", dest="t0", default=None)
    ap.add_argument("--to", dest="t1", default=None)
    ap.add_argument("--workers", default="4")
    ap.add_argument("--crf", default="20", help="画質（小さいほどきれいで、ファイルが大きい。ラフは 23、仕上げは 18〜20 が目安）")
    ap.add_argument("--name", default=None, help="書き出すファイルの名前（拡張子なし）")
    ap.add_argument("--tags", action="store_true", help="作業用: 右上の「ラフ」の札と、仮の絵の下の枠の名前を画面に出す（既定は出さない）")
    a = ap.parse_args()
    audio = Path(a.audio).resolve()
    song = json.loads(Path(a.song).read_text(encoding="utf-8"))
    out = Path(a.out).resolve()
    work = out / "work_anime" / song["name"]
    work.mkdir(parents=True, exist_ok=True)

    analysis = work / "analysis.json"
    stamp = work / "analysis.src"
    key = f"{audio}|{audio.stat().st_size}"
    if not (analysis.exists() and stamp.exists() and stamp.read_text() == key):
        run([sys.executable, KIT / "mvkit" / "analyze.py", audio, "--out", analysis])
        stamp.write_text(key)

    timing = Path(a.timing) if a.timing else (KIT / song["timing"]) if song.get("timing") else None
    if song.get("lyrics") and not a.timing and (a.retime or timing is None or not timing.exists()):
        timing = timing or work / "timing.json"
        auto = work / "timing_auto.json"
        run([sys.executable, KIT / "mvkit" / "align.py", audio, KIT / song["lyrics"], "--out", auto])
        if song.get("chunks"):   # 大きい文字の区切りごとの時刻を足す
            run([sys.executable, KIT / "mv" / "anime" / "chunk_times.py", "--timing", auto, "--chunks", KIT / song["chunks"], "--out", timing])
        else:
            timing.write_text(auto.read_text(encoding="utf-8"), encoding="utf-8")
    if timing is not None and not timing.exists():
        timing = None

    clips = Path(a.clips) if a.clips else KIT / song.get("clips", "clips")
    run([sys.executable, KIT / "mv" / "anime" / "prep_cutouts.py", "--song", a.song, "--clips", clips, "--out", work / "cutouts"])

    plan = work / "plan.json"
    cmd = [sys.executable, KIT / "mv" / "anime" / "plan_anime.py", "--analysis", analysis, "--song", a.song, "--cutouts", work / "cutouts" / "index.json", "--out", plan]
    if timing:
        cmd += ["--timing", timing]
    run(cmd)
    rough = json.loads(plan.read_text(encoding="utf-8")).get("rough")

    part = f"_{float(a.t0 or 0):.0f}-{float(a.t1):.0f}s" if a.t1 else ""
    name = a.name or f"am0_{song['title']}_{song.get('version', '').replace(' ', '').replace('.', '')}_MV_{'ラフ' if rough else 'アニメ調'}{part}"
    video = out / f"{name}.mp4"
    cmd = ["node", KIT / "mv" / "render.js", "--stage", "anime/stage.html", "--plan", plan, "--fmt", "wide", "--audio", audio, "--out", video, "--workers", a.workers, "--crf", a.crf]
    if a.t0 is not None:
        cmd += ["--from", a.t0]
    if a.t1 is not None:
        cmd += ["--to", a.t1]
    if a.tags:
        cmd += ["--tags"]
    run(cmd)
    run([sys.executable, KIT / "mvkit" / "mv_pace.py", video])
    print("できました:", video, "（ラフ: " + rough + "）" if rough else "")


if __name__ == "__main__":
    main()
