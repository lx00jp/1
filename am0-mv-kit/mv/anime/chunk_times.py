#!/usr/bin/env python3
"""歌詞の区切り（かたまり）ごとの時刻を、歌の 1 音ごとの時刻から決める。

    python3 chunk_times.py --timing timing_auto.json --chunks ../../song/chunks_xxx.json --out ../../song/timing_xxx.json

timing_auto.json は mvkit/align.py の出力（行ごとの時刻と、1 音ごとの時刻 marks）。
chunks のファイルは、大きい文字で出す行の区切り方（人が決める。文字は歌詞のまま）。
出力には、行ごとに chunks（かたまり）、chunk_t（出す時刻）、sung_end（歌い終わりの目安）、big（静かな所でも大きく出す）、
hold（その行が出てから、この秒数は切り替えない）、slot（その行で使う人物の枠）が加わる。
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "mvkit"))
from align import get_reader, text_to_morae  # noqa: E402

LEAD = 0.15   # 文字は、音の印（母音のあたり）より少し早く出す


def at(marks, k):
    """k 番めの音の時刻。印が無い音は、前後の印の間をまっすぐ結んで決める。"""
    for i, (ki, ti) in enumerate(marks):
        if ki == k:
            return ti
        if ki > k:
            if i == 0:
                step = (marks[1][1] - ti) / max(1, marks[1][0] - ki) if len(marks) > 1 else 0.2
                return ti - (ki - k) * min(step, 0.35)
            k0, t0 = marks[i - 1]
            return t0 + (ti - t0) * (k - k0) / (ki - k0)
    k0, t0 = marks[-1]
    return t0 + (k - k0) * 0.2


def first_times(lines, chunks):
    """区切りのある行ごとに、最初のかたまりを出す時刻。

    ふつうは、行の歌い出し（align.py が声の立ち上がりに合わせた時刻）。
    前の行の終わりに押されて歌い出しが遅くなっている行は、同じ言葉で始まるほかの行の
    「歌い出しから最初の音の印までの間」（まん中の値）を使って、最初の音の印から決め直す。
    ほかの行は、区切り（サビなど）の 1 行目どうし、2 行目以降どうしで比べる。"""
    info = []
    for j, l in enumerate(lines):
        marks, prev = l.get("marks") or [], (lines[j - 1] if j else None)
        pushed = bool(prev and l["start"] - prev["end"] < 0.05 and prev.get("sung_end", prev["end"]) < prev["end"] - 0.5)
        head = prev is None or prev.get("section_index") != l.get("section_index")
        info.append((pushed, (marks[0][1] - l["start"]) if (marks and marks[0][0] == 0) else None, head))
    out = {}
    for j, l in enumerate(lines):
        ch = chunks.get(l["text"])
        if not ch:
            continue
        pushed, lag, head = info[j]
        if pushed and lag is not None:
            cand = [q for q, m in enumerate(lines)
                    if q != j and not info[q][0] and info[q][1] is not None and (chunks.get(m["text"]) or [None])[0] == ch[0]]
            same = [info[q][1] for q in cand if info[q][2] == head] or [info[q][1] for q in cand]
            floor = lines[j - 1].get("sung_end", lines[j - 1]["end"]) + 0.1
            out[j] = round(max(floor, l["marks"][0][1] - (statistics.median(same) if same else 0.3)), 3)
        else:
            out[j] = l["start"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timing", required=True)
    ap.add_argument("--chunks", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T = json.loads(Path(a.timing).read_text(encoding="utf-8"))
    C = json.loads(Path(a.chunks).read_text(encoding="utf-8"))
    reader, used = get_reader(), set()
    for l in T["lines"]:
        if l.get("marks"):
            l["sung_end"] = round(min(l["end"], l["marks"][-1][1] + 0.45), 3)
    first = first_times(T["lines"], C["chunks"])
    for j, l in enumerate(T["lines"]):
        marks = l.get("marks") or []
        if l["text"] in C.get("big", []):
            l["big"] = True
        if l["text"] in C.get("hold", {}):
            l["hold"] = C["hold"][l["text"]]
        if l["text"] in C.get("slot", {}):
            l["slot"] = C["slot"][l["text"]]
        ch = C["chunks"].get(l["text"])
        if not ch:
            continue
        used.add(l["text"])
        plain = [c.replace("|", "") for c in ch]
        if "".join(plain) != re.sub(r"[\s\u3000]+", "", l["text"]):
            raise SystemExit(f"区切りをつなぐと歌詞と違います: {l['text']} / {ch}")
        n = [len(text_to_morae(c, reader)) for c in plain]
        total, ts, acc = sum(n) or 1, [], 0
        for i, c in enumerate(plain):
            if marks and i > 0:
                k = acc if total == l.get("n_morae") else acc * l.get("n_morae", total) / total
                t = at(marks, k) - LEAD
            elif marks:
                t = first[j]
            else:
                t = l["start"] + (l["end"] - l["start"]) * 0.94 * acc / total
            ts.append(round(max(t, (ts[-1] + 0.12) if ts else 0.0), 3))
            acc += n[i]
        l["chunks"], l["chunk_t"] = ch, ts
    missing = [t for t in C["chunks"] if t not in used]
    if missing:
        raise SystemExit("区切りのファイルにあるのに、歌詞に無い行: " + " / ".join(missing))
    T["manual"] = dict(T.get("manual") or {}, chunks=Path(a.chunks).name)
    Path(a.out).write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf-8")
    n_ch = sum(1 for l in T["lines"] if l.get("chunks"))
    print(f"書きました: {a.out}  区切りのある行 {n_ch} / {len(T['lines'])}")


if __name__ == "__main__":
    main()
