#!/usr/bin/env python3
"""am0. の MV と Short を、音源 1 本から書き出す。

    python3 make_mv.py SONG.mp3 [--lyrics song/lyrics.txt] [--title 曲名] [--clips clips] [--out out]
                                [--only plan|mv|short] [--timing timing.json] [--models DIR]

流れ:
  1. 拍と小節を調べる            (mvkit/analyze.py)
  2. 歌詞が歌われる時刻を調べる  (mvkit/align.py)
  3. 構成表を作る                (mv/plan.js)
  4. 横長の MV と縦の Short を書き出す (mv/render.js)
  5. 確認用の一覧（歌詞の時刻、場面のコマ）と、YouTube に貼る文面を作る

Claude は音を聴けない。歌詞の時刻は推定なので、できた動画は必ず人が通して見る。
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def chapters(plan):
    """場面の切り替わりから、YouTube のチャプター（0:00 始まり、10 秒以上の間隔）を作る。"""
    names = {"intro": "Intro", "verse1": "Verse 1", "pre1": "Pre-Chorus", "cho1a": "Chorus", "verse2": "Verse 2",
             "pre2": "Pre-Chorus", "cho2a": "Chorus", "bridge": "Bridge", "finala": "Last Chorus", "outro": "Outro"}
    out, last = [], -99
    for s in plan["shots"]:
        n = names.get(s.get("slot") or "")
        if not n:
            continue
        t = 0 if not out else s["start"]
        if t - last < 10 and out:
            continue
        out.append(f"{int(t // 60)}:{int(t % 60):02d} {n}")
        last = t
    return out if len(out) >= 3 else []


def youtube_text(plan, lyrics_path, title):
    lyr = []
    for raw in Path(lyrics_path).read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if s.startswith("[") and s.endswith("]"):
            if lyr and lyr[-1] != "":
                lyr.append("")
            continue
        if s.startswith("(") and s.endswith(")"):
            continue
        if s:
            lyr.append(s)
    ch = chapters(plan)
    desc = [
        "忘れものセンターの窓口で、ビニール傘を探す歌です。",
        "持ち手のシールの女の子は「午前れい」。午前0時になると、はがれて歩きだします。",
        "",
        "あなたが取りに行けていない「わすれもの」があれば、コメントで教えてください。",
        "",
        "▼ チャンネル登録",
        "https://www.youtube.com/channel/UC87Yr7R-_6zPUs6kguwkZNw?sub_confirmation=1",
        "",
        "▼ am0. の音楽を聴く",
        "Apple Music: https://music.apple.com/jp/artist/am0/1871802347",
        "Spotify: https://open.spotify.com/intl-ja/artist/5x7OiP5dSWR8PC7AaOniKs",
        "AWA: https://s.awa.fm/artist/297f79a7f2ef6162f704",
        "",
        "▼ 公式サイト / X",
        "https://am0.studio/",
        "https://x.com/prexsis1",
    ]
    if ch:
        desc += ["", "▼ チャプター"] + ch
    desc += ["", "▼ 歌詞"] + lyr + ["", "この作品は、音楽と映像の制作にAIツールを使用しています。", "", f"#am0 #{title} #午前れい"]
    short = [
        f"フルの MV はチャンネルにあります。",
        "",
        "この作品は、音楽と映像の制作にAIツールを使用しています。",
        "",
        f"#Shorts #am0 #{title} #午前れい",
    ]
    hook_line = next((l["text"].replace(" ", "") for l in plan["lines"] if l["start"] >= plan["hook"]["start"] - 0.3 and l.get("kind") == "chorus"), title)
    strong = "用紙に書く欄がないんです" if "わすれものセンター" in title else hook_line
    return "\n".join([
        f"# YouTube に貼る文面（{title}）", "",
        "## MV（横長）", "### タイトル", "```text", f"am0. - {title}【Official Music Video】", "```",
        "### 説明", "```text", *desc, "```",
        "### 設定", "- カテゴリ: 音楽", "- 視聴者: 子ども向けではない", "- 「改変または合成されたコンテンツ」: YouTube の現行の案内を読んで、事実どおりに選ぶ", "",
        "## Short（縦）", "### タイトル", "```text", f"「{strong}」｜am0. - {title} #Shorts", "```",
        "### 説明", "```text", *short, "```",
        "- 関連動画に MV を設定する（MV を先に公開してから）", "",
    ])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song")
    ap.add_argument("--lyrics", default=str(KIT / "song" / "lyrics.txt"))
    ap.add_argument("--title", default="わすれものセンター")
    ap.add_argument("--clips", default=str(KIT / "clips"))
    ap.add_argument("--out", default=str(KIT / "out"))
    ap.add_argument("--only", choices=["plan", "mv", "short"], default=None)
    ap.add_argument("--timing", default=None, help="手で直した timing.json を使う")
    ap.add_argument("--models", default=None)
    ap.add_argument("--workers", default="4")
    a = ap.parse_args()

    song = Path(a.song).resolve()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    analysis, timing, plan_p = out / "analysis.json", out / "timing.json", out / "plan.json"

    run([sys.executable, KIT / "mvkit" / "analyze.py", song, "--out", analysis])
    if a.timing:
        timing = Path(a.timing).resolve()
    else:
        cmd = [sys.executable, KIT / "mvkit" / "align.py", song, a.lyrics, "--out", timing]
        if a.models:
            cmd += ["--models", a.models]
        run(cmd)
    cmd = ["node", KIT / "mv" / "plan.js", "--timing", timing, "--analysis", analysis, "--title", a.title, "--out", plan_p]
    if Path(a.clips).is_dir():
        cmd += ["--clips", a.clips]
    run(cmd)
    plan = json.loads(plan_p.read_text(encoding="utf-8"))
    tj = json.loads(Path(timing).read_text(encoding="utf-8"))

    # 確認用: 歌詞の時刻の一覧
    rep = [f"# 歌詞の時刻（{a.title}）", "", f"- 長さ {mmss(plan['duration'])} / テンポ {plan.get('bpm')} bpm",
           f"- 合わせ方: {tj.get('quality', {}).get('mode')} / 一致率 {tj.get('quality', {}).get('matched_ratio')} / 平均の確からしさ {tj.get('quality', {}).get('mean_conf')}",
           f"- Short に使う範囲: {mmss(plan['hook']['start'])} 〜 {mmss(plan['hook']['end'])}", "",
           "| 開始 | 終了 | 確からしさ | 方法 | 歌詞 |", "|---|---|---|---|---|"]
    for l in tj.get("lines", []):
        rep.append(f"| {mmss(l['start'])} | {mmss(l['end'])} | {l.get('conf', 0):.2f} | {l.get('method', '')} | {l['text']} |")
    for n in tj.get("quality", {}).get("notes", []):
        rep.append(f"- 注: {n}")
    (out / "timing_report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    (out / "youtube.md").write_text(youtube_text(plan, a.lyrics, a.title), encoding="utf-8")
    if a.only == "plan":
        return

    safe = a.title
    if a.only in (None, "mv"):
        run(["node", KIT / "mv" / "render.js", "--plan", plan_p, "--fmt", "wide", "--audio", song, "--out", out / f"am0_{safe}_MV_1080p.mp4", "--workers", a.workers])
    if a.only in (None, "short"):
        run(["node", KIT / "mv" / "render.js", "--plan", plan_p, "--fmt", "tall", "--short", "--audio", song, "--out", out / f"am0_{safe}_Short.mp4", "--workers", a.workers])
    print("できたもの:", *sorted(p.name for p in out.iterdir()), sep="\n  ")


if __name__ == "__main__":
    main()
