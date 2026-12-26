#!/usr/bin/env python3
"""音源がまだ無いときの試し用。歌詞から、それらしい時刻（100 bpm）を作る。
使い方: python3 fake_timing.py LYRICS.txt OUTDIR [bpm] [1行あたりの小節数]
本番では analyze.py と align.py が同じ形の JSON を作る。"""
import json, re, sys
from pathlib import Path
lyr = Path(sys.argv[1]).read_text(encoding="utf-8")
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 100.0
beat = 60.0 / bpm; bar = beat * 4
per = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0   # 1 行に使う小節数
t = bar * 4                      # 前奏 4 小節
lines, sections = [], []
sec = None
for raw in lyr.splitlines():
    s = raw.strip()
    m = re.fullmatch(r"\[(.+?)\]", s)
    if m:
        if sec and sec["first_line"] is not None:
            t += bar            # 段の間に 1 小節
        sec = {"name": m.group(1), "index": len(sections), "start": t, "end": t, "first_line": None, "last_line": None}
        sections.append(sec); continue
    s = re.sub(r"\([^)]*\)", "", s).strip()
    if not s:
        continue
    if sec is None:
        sec = {"name": "Verse 1", "index": 0, "start": t, "end": t, "first_line": None, "last_line": None}; sections.append(sec)
    i = len(lines)
    lines.append({"i": i, "section": sec["name"], "section_index": sec["index"], "text": s, "start": round(t + 0.12, 3), "end": round(t + bar * per - 0.4, 3), "conf": 1.0, "method": "fake"})
    if sec["first_line"] is None:
        sec["first_line"] = i; sec["start"] = round(t + 0.12, 3)
    sec["last_line"] = i; sec["end"] = round(t + bar * per, 3)
    t += bar * per
dur = t + bar * 4
sections[0]["start"] = 0.0
nb = int(dur / beat)
beats = [round(k * beat, 4) for k in range(nb)]
bars = [{"start": round(k * bar, 4), "end": round((k + 1) * bar, 4), "energy": 0.5} for k in range(int(dur / bar))]
ch = next((s for s in sections if "chorus" in s["name"].lower() and "pre" not in s["name"].lower()), sections[0])
(out / "timing.json").write_text(json.dumps({"duration": dur, "lines": lines, "sections": sections, "vocal_segments": [], "quality": {"mode": "fake", "matched_ratio": 1, "mean_conf": 1, "notes": ["試し用の作りものの時刻"]}}, ensure_ascii=False, indent=1), encoding="utf-8")
(out / "analysis.json").write_text(json.dumps({"duration": dur, "sr": 22050, "bpm": bpm, "beat_period": beat, "beats": beats, "downbeats": beats[::4], "bars": bars, "sections": [], "first_sound": 0.0, "last_sound": dur - 1, "hook": {"start": ch["start"], "end": ch["start"] + 24}, "confident": True}, ensure_ascii=False), encoding="utf-8")
print("lines", len(lines), "duration", round(dur, 1))
