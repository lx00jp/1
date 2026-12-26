#!/usr/bin/env python3
"""am0. の MV と Short を、音源 1 本から書き出す。

    python3 make_mv.py SONG.mp3 [--lyrics song/lyrics.txt] [--title 曲名] [--clips clips] [--out out]
                                [--only plan|mv|short] [--timing timing.json] [--models DIR]
    python3 make_mv.py SONG.wav --song song/electro_swing.json      （曲の設定ファイルを使う）

曲の設定ファイル（JSON）には、曲名・歌詞のファイル・手で直した時刻のファイル・YouTube の説明文・
Short のタイトルに使う 1 行・MV の細かい指定を書く。同じ曲名でアレンジのちがう曲を分けるためのもの。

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
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent


def shown(path):
    """キットの中のファイルは、キットからの相対パスで見せる。"""
    try:
        return str(Path(path).resolve().relative_to(KIT))
    except ValueError:
        return str(path)


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def chapters(plan):
    """場面の切り替わりから、YouTube のチャプター（0:00 始まり、10 秒以上の間隔）を作る。"""
    names = {"intro": "Intro", "verse1": "Verse 1", "pre1": "Pre-Chorus", "cho1a": "Chorus", "verse2": "Verse 2",
             "pre2": "Pre-Chorus", "cho2a": "Chorus", "post1": "Post-Chorus", "bridge": "Bridge", "finala": "Last Chorus", "outro": "Outro"}
    cand = []
    for s in plan["shots"]:
        n = names.get(s.get("slot") or "")
        if n:
            cand.append([0 if not cand else s["start"], n])
    out = []
    for t, n in cand:
        if out and t - out[-1][0] < 10:
            # 10 秒より短い章は作れない。そこへサビが来たら、直前の短い章をサビに置きかえる
            if n == "Chorus" and len(out) > 1 and t - out[-2][0] >= 10:
                out[-1] = [t, n]
            continue
        out.append([t, n])
    if out and plan["duration"] - out[-1][0] < 10:
        out.pop()
    return [f"{int(t // 60)}:{int(t % 60):02d} {n}" for t, n in out] if len(out) >= 3 else []


def lyric_lines(lyrics_path):
    """貼りつけ用の歌詞。[Verse] などの見出しと、(soft) などの合図は外す（歌詞の時刻合わせと同じ扱い）。"""
    out = []
    for raw in Path(lyrics_path).read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if s.startswith("[") and s.endswith("]"):
            if out and out[-1] != "":
                out.append("")
            continue
        s = re.sub(r"[(（][^)）]*[)）]", "", s).strip()
        if s:
            out.append(s)
    while out and out[-1] == "":
        out.pop()
    return out


def load_song(path):
    """曲の設定（JSON）を読む。lyrics と timing は、設定ファイルのあるフォルダーからの相対パス。"""
    p = Path(path).resolve()
    meta = json.loads(p.read_text(encoding="utf-8"))
    for k in ("lyrics", "timing"):
        if meta.get(k):
            meta[k] = str((p.parent / meta[k]).resolve())
    return meta


def youtube_text(plan, lyrics_path, title, meta=None):
    meta = meta or {}
    lyr = lyric_lines(lyrics_path)
    ch = chapters(plan)
    tags = "".join(f" #{t}" for t in meta.get("tags", []))   # ジャンルなど、曲の設定にあるタグ
    about = meta.get("description") or [
        "忘れものセンターの窓口で、ビニール傘を探す歌です。",
        "持ち手のシールの女の子は「午前れい」。午前0時になると、はがれて歩きだします。",
    ]
    desc = [
        *about,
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
    desc += ["", "▼ 歌詞"] + lyr + ["", "この作品は、音楽と映像の制作にAIツールを使用しています。", "", f"#am0 #{title} #午前れい{tags}"]
    short = [
        f"フルの MV はチャンネルにあります。",
        "",
        "この作品は、音楽と映像の制作にAIツールを使用しています。",
        "",
        f"#Shorts #am0 #{title} #午前れい{tags}",
    ]
    hook_line = next((l["text"].replace(" ", "") for l in plan["lines"] if l["start"] >= plan["hook"]["start"] - 0.3 and l.get("kind") == "chorus"), title)
    # Short のタイトルの 1 行: 曲の設定にあればそれ。無ければ、最初の曲（傘を探す歌）の 1 行か、サビの頭
    strong = meta.get("short_line") or ("用紙に書く欄がないんです" if "わすれものセンター" in title and not meta else hook_line)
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
    ap.add_argument("--song", dest="song_meta", default=None, help="曲の設定ファイル（JSON）")
    ap.add_argument("--lyrics", default=None)
    ap.add_argument("--title", default=None)
    ap.add_argument("--clips", default=str(KIT / "clips"))
    ap.add_argument("--out", default=str(KIT / "out"))
    ap.add_argument("--only", choices=["plan", "mv", "short"], default=None)
    ap.add_argument("--timing", default=None, help="手で直した timing.json を使う")
    ap.add_argument("--models", default=None)
    ap.add_argument("--workers", default="4")
    a = ap.parse_args()
    meta = load_song(a.song_meta) if a.song_meta else {}
    a.lyrics = a.lyrics or meta.get("lyrics") or str(KIT / "song" / "lyrics.txt")
    a.title = a.title or meta.get("title") or "わすれものセンター"

    song = Path(a.song).resolve()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    analysis, timing, plan_p = out / "analysis.json", out / "timing.json", out / "plan.json"

    run([sys.executable, KIT / "mvkit" / "analyze.py", song, "--out", analysis])
    saved = None
    if not a.timing and meta.get("timing") and Path(meta["timing"]).is_file():
        # 曲の設定にある時刻は、その音源（テイク）だけのもの。長さがちがう音源には使わない
        d_song = json.loads(analysis.read_text(encoding="utf-8")).get("duration", 0)
        d_saved = json.loads(Path(meta["timing"]).read_text(encoding="utf-8")).get("duration", -1)
        if abs(d_song - d_saved) <= 0.3:
            saved = meta["timing"]
        else:
            print(f"保存してある時刻（{d_saved:.2f} 秒の音源用）は、この音源（{d_song:.2f} 秒）には使いません。時刻を調べ直します。", flush=True)
    if a.timing or saved:
        timing = Path(a.timing or saved).resolve()
    else:
        cmd = [sys.executable, KIT / "mvkit" / "align.py", song, a.lyrics, "--out", timing]
        if a.models:
            cmd += ["--models", a.models]
        run(cmd)
    cmd = ["node", KIT / "mv" / "plan.js", "--timing", timing, "--analysis", analysis, "--title", a.title, "--out", plan_p]
    if Path(a.clips).is_dir():
        cmd += ["--clips", a.clips]
    if a.song_meta:
        cmd += ["--song", Path(a.song_meta).resolve()]
    run(cmd)
    plan = json.loads(plan_p.read_text(encoding="utf-8"))
    tj = json.loads(Path(timing).read_text(encoding="utf-8"))

    # 確認用: 歌詞の時刻の一覧
    rep = [f"# 歌詞の時刻（{a.title}）", "", f"- 長さ {mmss(plan['duration'])} / テンポ {plan.get('bpm')} bpm",
           f"- 合わせ方: {tj.get('quality', {}).get('mode')} / 一致率 {tj.get('quality', {}).get('matched_ratio')} / 平均の確からしさ {tj.get('quality', {}).get('mean_conf')}",
           f"- Short に使う範囲: {mmss(plan['hook']['start'])} 〜 {mmss(plan['hook']['end'])}",
           f"- 使った時刻のファイル: {shown(timing)}（ずれた行は、このファイルの時刻を直す）", "",
           "| 開始 | 終了 | 確からしさ | 方法 | 歌詞 |", "|---|---|---|---|---|"]
    for l in tj.get("lines", []):
        rep.append(f"| {mmss(l['start'])} | {mmss(l['end'])} | {l.get('conf', 0):.2f} | {l.get('method', '')} | {l['text']} |")
    for n in tj.get("quality", {}).get("notes", []):
        rep.append(f"- 注: {n}")
    (out / "timing_report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    (out / "youtube.md").write_text(youtube_text(plan, a.lyrics, a.title, meta), encoding="utf-8")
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
