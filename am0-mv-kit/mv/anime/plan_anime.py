#!/usr/bin/env python3
"""アニメ調の MV のカット表（plan.json）を作る。

    python3 plan_anime.py --analysis analysis.json --song ../../song/xxx.json --cutouts CUT/index.json --out plan.json [--timing timing.json]

決めること: どこで切り替えるか（拍と、歌詞のかたまりの頭）、だれを映すか、背景、文字、効果。描くのは anime.js。

切り替えの速さは、小節ごとに 3 段階で決める。
    0 静かな所: 1 小節に 1〜2 回
    1 A メロ:   1 拍か 2 拍に 1 回
    2 サビ:     半拍か 1 拍に 1 回。歌詞があれば、歌詞のかたまり（1〜4 文字）の頭でも切り替える
歌詞の時刻（--timing）が無いときは、音の大きさだけで段階を決め、歌詞の文字は入れない。
だれを映すかは、曲の設定の parts、歌詞の区切りの名前（Male / Female）、の順に見る。どちらも無ければ 8 小節ごとに交代する。
"""
import argparse
import copy
import json
import math
import random
import re
from pathlib import Path

FPS = 30
PATC = {"yellow": "white", "pink": "white", "mint": "white", "navy": "lav", "cream": "yellow", "lav": "white", "red": "cream"}   # 背景の色 → 模様の色
BGS = {"boy": ["yellow", "navy", "cream"], "girl": ["pink", "mint", "cream"]}
HOLD = {1: 0.3, 2: 0.3, 3: 0.3, 4: 0.42, 5: 0.6}   # 大きい文字を出しておく最短の秒数（文字数ごと。5 は 5 文字以上）。これより早い切り替えでは、文字を出したまま背景だけ替える
FULL_BG = {"boy": ["yellow", "cream"], "girl": ["pink", "cream"]}   # 全身では、服と同じ色（紺、ミント）の背景を使わない
PATTERNS = {   # 1 小節（4 拍）の割り方
    0: [[2, 2], [2, 2], [2, 1, 1]],   # 静かな所でも、10 秒に 5 回より少なくならないようにする
    1: [[1, 1, 2], [2, 1, 1], [1, 1, 1, 1], [2, 2], [1, 1, 2], [1, 1, 1, 1]],
    2: [[.5, .5, 1, .5, .5, 1], [1, .5, .5, .5, .5, 1], [.5, .5, .5, .5, 1, .5, .5], [1, 1, .5, .5, .5, .5]],
}
ORDER = {   # カットの種類の順番
    ("both", 2): ["split", "duo", "faceB", "faceG", "strip", "duo2", "trioB", "split", "trioG", "stillB", "duo", "faceG", "faceB", "strip", "duo2", "stillG"],
    ("both", 1): ["duo", "split", "faceB", "faceG", "strip", "duo2"],
    ("both", 0): ["duo", "split", "duo2"],
    ("solo", 2): ["face", "full", "echo", "trio", "face", "strip", "still", "full"],
    ("solo", 1): ["face", "full", "echo", "face", "strip", "trio", "full", "face"],
    ("solo", 0): ["full", "face", "echo"],
}
G = 0.007   # コマのすき間（画面の幅に対する割合の半分）
SPLIT2 = [[[0, 0], [0.56 - G, 0], [0.44 - G, 1], [0, 1]], [[0.56 + G, 0], [1, 0], [1, 1], [0.44 + G, 1]]]
STRIP3 = [[[0, 0], [0.37 - G, 0], [0.30 - G, 1], [0, 1]], [[0.37 + G, 0], [0.70 - G, 0], [0.63 - G, 1], [0.30 + G, 1]], [[0.70 + G, 0], [1, 0], [1, 1], [0.63 + G, 1]]]
TAIL = "？！?!…〜"


def fr(t):
    return round(t * FPS) / FPS


def bar_grid(A):
    """小節ごとの拍の時刻（4 拍 + 小節の終わり）。"""
    out = []
    for b in A["bars"]:
        bt = [t for t in A["beats"] if b["start"] - 0.05 <= t < b["end"] - 0.05]
        if len(bt) != 4:
            bt = [b["start"] + k * (b["end"] - b["start"]) / 4 for k in range(4)]
        out.append(bt + [b["end"]])
    return out


def bar_index(grid, t):
    for i, g in enumerate(grid):
        if t < g[4]:
            return i
    return len(grid) - 1


def section_spans(timing):
    """[(名前, 印の全文, 始まり, 終わり)]。印の全文には「Verse 1: Male」のように、だれが歌うかが入っている。"""
    secs = [x for x in timing.get("sections") or [] if x.get("start") is not None and x.get("end") is not None]
    if secs:
        return [(x["name"], x.get("tag") or x["name"], x["start"], x["end"]) for x in secs]
    spans = {}
    for l in timing["lines"]:
        s = spans.setdefault((l.get("section_index"), l.get("section") or ""), [l["start"], l["end"]])
        s[0], s[1] = min(s[0], l["start"]), max(s[1], l["end"])
    return [(name, name, a, b) for (_, name), (a, b) in spans.items()]


def sec_kind(name):
    """区切りの名前から種類を決める（verse / chorus / bridge / solo）。分からなければ None。"""
    n = (name or "").lower()
    if n.startswith("pre") or "verse" in n or "メロ" in n:
        return "verse"
    if "chorus" in n or "hook" in n or "サビ" in n:
        return "chorus"
    if "bridge" in n:
        return "bridge"
    if "solo" in n or "inst" in n or "interlude" in n:
        return "solo"
    return None


def who_in(tag):
    n = tag.lower()
    return "both" if ("male and female" in n or "harmony" in n or "duet" in n or "both" in n) else "girl" if "female" in n else "boy" if "male" in n else None


def tiers_of(A, timing):
    def level(t):
        return next((s["level"] for s in A["sections"] if s["start"] <= t < s["end"]), "mid")
    out = []
    for b in A["bars"]:
        e, lv = b["energy"], level(b["start"] + 0.01)
        out.append(2 if e >= 0.74 else 0 if (e < 0.56 or (lv == "low" and e < 0.72)) else 1)
    if timing:
        for i, b in enumerate(A["bars"]):
            mid, e = (b["start"] + b["end"]) / 2, b["energy"]
            for name, _tag, s0, s1 in section_spans(timing):
                if s0 - 0.3 <= mid < s1 + 0.3:
                    kind = sec_kind(name)
                    if kind == "verse":
                        out[i] = 0 if e < 0.56 else 1
                    elif kind == "chorus":
                        out[i] = 2
                    elif kind == "bridge":
                        out[i] = 2 if e >= 0.74 else 0
                    elif kind == "solo":
                        out[i] = 2 if e >= 0.74 else 1
                    break
        for i in range(1, len(out) - 1):   # 1 小節だけ速くなる所は、ならす
            if out[i] == 2 and out[i - 1] < 2 and out[i + 1] < 2:
                out[i] = 1
    return out


def who_of(A, song, timing, tiers):
    parts = song.get("parts") or []
    spans = [(s0, s1, who_in(tag)) for _name, tag, s0, s1 in (section_spans(timing) if timing else []) if who_in(tag)]
    out = []
    for i, b in enumerate(A["bars"]):
        mid = (b["start"] + b["end"]) / 2
        w = next((p["who"] for p in parts if p["from"] <= mid < p["to"]), None) or next((w for s0, s1, w in spans if s0 - 0.4 <= mid < s1 + 0.4), None)
        if not w and not spans:   # 区切りの印が無い曲では、8 小節ごとに交代する
            w = "both" if (tiers[i] == 2 or i < 4) else ["boy", "girl", "both"][((i - 4) // 8) % 3]
        out.append(w)
    for i, w in enumerate(out):   # 同じ人の区切りにはさまれた 1〜2 小節は、その人にする。ほかの歌の無い所は 2 人
        if not w:
            before = next((x for x in reversed(out[max(0, i - 2):i]) if x), None)
            after = next((x for x in out[i + 1:i + 3] if x), None)
            out[i] = before if (before and before == after) else "both"
    return out


def line_who(timing, l, fallback):
    return next((who_in(tag) for _n, tag, s0, s1 in section_spans(timing) if s0 - 0.05 <= l["start"] < s1 + 0.05 and who_in(tag)), None) or fallback


def kind_of(ch):
    return "kanji" if "\u4e00" <= ch <= "\u9fff" else "kata" if "\u30a1" <= ch <= "\u30fa" else "other"


def split_long(core):
    """4 文字より長い語を分ける。かなのあとに漢字やカタカナが始まる所を優先し、無ければ等分する。"""
    k = math.ceil(len(core) / 4)
    if k == 2:
        cand = [i for i in range(2, len(core) - 1) if kind_of(core[i]) != "other" and kind_of(core[i - 1]) == "other" and max(i, len(core) - i) <= 4]
        if cand:
            i = min(cand, key=lambda i: abs(i - len(core) / 2))
            return [core[:i], core[i:]]
    size = math.ceil(len(core) / k)
    return [core[i:i + size] for i in range(0, len(core), size)]


def chunk_text(text):
    """歌詞の 1 行を、1〜4 文字のかたまりに分ける。空白と「・」で分け、長い語はさらに分ける。
    語の切れ目は機械では決めきれないので、時刻のファイルの行に "chunks": ["返して", "あげない"] と書けば、そちらを使う。"""
    out = []
    for tok in re.split(r"[\s\u3000・、。,.]+", text):
        tok = tok.strip("「」『』（）()")
        if not tok:
            continue
        core = tok.rstrip(TAIL)
        tail = tok[len(core):][:1]
        if not core:
            if out and out[-1][-1] not in TAIL:
                out[-1] += tail
            continue
        parts = split_long(core) if len(core) > 4 else [core]
        parts[-1] += tail
        out += parts
    return out


def two_columns(text, cap):
    """縦書きの 1 列に入らない行は、言葉の切れ目（歌詞の空白）で 2 列に分ける。分ける所は改行にする。"""
    if len(text) <= cap:
        return text
    cands = [i for i, ch in enumerate(text) if ch == "　" and i <= cap and len(text) - i - 1 <= cap]
    if not cands:
        return text
    i = min(cands, key=lambda i: abs(i - (len(text) - i - 1)))
    return text[:i] + "\n" + text[i + 1:]


def is_big(l, tiers, grid):
    """大きい文字で出す行か。サビの行と、big の印を付けた行。区切りの名前から決められない行は、速く切り替える小節にあるとき。"""
    if l.get("big"):
        return True
    kind = sec_kind(l.get("section"))
    if kind:
        return kind == "chorus"
    return tiers[bar_index(grid, (l["start"] + l["end"]) / 2)] == 2   # 歌い出しは小節より少し早いことがあるので、行のまん中で見る


def cut_points(A, grid, tiers, timing):
    pts = []
    for i, g in enumerate(grid):
        pat, pos = PATTERNS[tiers[i]][(i * 5 + tiers[i]) % len(PATTERNS[tiers[i]])], 0.0
        for d in pat:
            k = int(pos)
            pts.append({"t": g[k] + (pos - k) * (g[k + 1] - g[k]), "bar": i, "down": pos == 0})
            pos += d
    texts, holds = [], []
    if timing:
        half = sorted({x for g in grid for j in range(4) for x in (g[j], (g[j] + g[j + 1]) / 2)})
        for l in timing["lines"]:
            if not is_big(l, tiers, grid):
                continue
            ch = l.get("chunks") or chunk_text(l["text"])
            total, acc = sum(len(c) for c in ch) or 1, 0
            for k, c in enumerate(ch):
                if l.get("chunk_t"):
                    t, snap = l["chunk_t"][k], (0.12 if k == 0 else 0.07)    # 歌から決めた時刻。行の頭は声の立ち上がりなので、拍に寄せる幅を少し広くする
                else:
                    t, snap = l["start"] + (l["end"] - l["start"]) * 0.94 * acc / total, 0.1   # 文字数で割った目安
                near = min(half, key=lambda x: abs(x - t))
                t = near if abs(near - t) <= snap else t
                texts.append({"t": t, "bar": bar_index(grid, t), "down": False, "text": c, "who": line_who(timing, l, None), "slot": l.get("slot")})
                acc += len(c)
            if l.get("hold"):
                holds.append((l["start"], l["start"] + l["hold"]))
    keep = sorted([p for p in pts if not any(abs(p["t"] - x["t"]) < 0.22 for x in texts) and not any(h0 < p["t"] < h1 for h0, h1 in holds)] + texts, key=lambda p: p["t"])
    out = []
    for p in keep:
        p["t"] = fr(p["t"])
        if out and p["t"] - out[-1]["t"] < 0.19:   # 近すぎる切り替えはまとめる。歌詞の頭を優先する
            if "text" in p and "text" in out[-1]:
                out[-1]["text"] += p["text"]
            elif "text" in p:
                p["t"] = out[-1]["t"]
                out[-1] = p
            continue
        out.append(p)
    last = None   # 直前の歌詞のかたまり。出してすぐの切り替えでは、文字を出したまま背景だけ替える（読める長さにするため）
    for p in out:
        if "carry" in p:
            continue
        if "text" in p:
            last = p
        elif last is not None and p["t"] - last["t"] < HOLD[min(len(last["text"].replace("|", "")), 5)]:
            p["carry"], p["text"], p["who"] = last["t"], last["text"], last.get("who")
    return out


class Maker:
    """カット 1 つ分の絵の決まりを作る。順番に回して、同じ絵が続かないようにする。"""

    def __init__(self, cut, song, seed):
        self.cut, self.song, self.rnd, self.n, self.last_bg = cut, song, random.Random(seed), {}, None
        self.last_text = None   # 直前の文字のカット（文字を出したまま背景だけ替えるときに使う）
        self.used = set()       # 実際に使った枠
        # Kling の動画が 1 本でもある人は、その動画だけを使う（仮の絵と Kling の絵を、同じ人で混ぜない）
        self.pool = {w: {n: s for n, s in cut.items() if s["who"] == w and not (s["ph"] and any(not x["ph"] for x in cut.values() if x["who"] == w))} for w in {s["who"] for s in cut.values()}}

    def cyc(self, key, seq):
        i = self.n.get(key, 0)
        self.n[key] = i + 1
        return seq[i % len(seq)]

    def co(self, who, framing, length, slot=None, **kw):
        """切り抜きを 1 つ置く。slot で枠を名指しできる（無い名前や、使わない仮の絵なら、順番で選ぶ）。"""
        pool = self.pool[who]
        names = sorted(n for n, s in pool.items() if s["framing"] == framing) or sorted(pool)
        name = slot if slot in pool else self.cyc(("slot", who, framing), names)
        self.used.add(name)
        return dict({"k": "co", "slot": name, "ct": self.ct(name, length)}, **kw)

    def ct(self, name, length):
        s = self.cut[name]
        return 0 if s["n"] <= 1 else round(self.rnd.uniform(0, max(0.0, s["n"] / s["fps"] - length - 0.15)), 2)

    def bg(self, colors, pats):
        c = self.cyc(("bg", tuple(colors)), colors)
        if c == self.last_bg and len(colors) > 1:
            c = self.cyc(("bg", tuple(colors)), colors)
        self.last_bg = c
        return {"c": c, "pat": self.cyc(("pat", tuple(pats)), pats), "pc": PATC[c], "dir": self.rnd.randrange(8)}

    def ghost(self, bgc):
        return {"k": "type", "style": "ghost", "text": self.song["title"], "c": PATC[bgc], "y": self.cyc("gy", [0.5, 0.36, 0.62]), "size": 0.6, "off": round(self.rnd.uniform(0, 2.5), 2)}

    def imp(self, text, x, y, length, fill="white", sh="ink", max_w=0.92, br=None, rows=None):
        """大きい文字。br は行を変える位置（歌詞の区切りの「|」）。"""
        n = len(text)
        if br is not None:
            rows, per = 2, max(br, n - br)
        else:
            rows = rows or (1 if (n <= 3 or (max_w > 0.8 and n <= 6)) else 2)
            if rows == 2 and n == 4 and text[2] in "っゃゅょぁぃぅぇぉッャュョー":
                rows = 1   # 小さい「っ」などで行が始まらないようにする
            per = math.ceil(n / rows)
        size = min(0.74, 0.86 / rows / 1.06, max_w * 1920 / 1080 / (per * 1.03))
        d = {"k": "type", "style": "impact", "text": text, "x": x, "y": y, "rows": rows, "size": round(size, 3), "rot": self.cyc("rot", [-4, 3, -2, 5, 0]),
             "c": fill, "sh": sh, "stagger": 0.045 if (length > 0.42 and n > 1) else 0}
        return dict(d, br=br) if br is not None else d

    def face(self, who, L):
        bg, x = self.bg(BGS[who], ["dots"]), self.cyc(("fx", who), [0.5, 0.38, 0.62, 0.5])
        return {"bg": bg, "els": ([self.ghost(bg["c"])] if x != 0.5 else []) + [self.co(who, "face", L, x=x, shadow=True)]}

    def full(self, who, L):
        bg = self.bg(FULL_BG[who], ["lines", "stripes"])
        return {"bg": bg, "els": [self.ghost(bg["c"]), self.co(who, "full", L, x=self.cyc(("ux", who), [0.5, 0.3, 0.7]), h=0.92, shadow=True)]}

    def echo(self, who, L):
        framing = self.cyc(("ef", who), ["face", "full"])
        bg = self.bg(BGS[who] if framing == "face" else FULL_BG[who], ["dots", "stripes"])
        cols = [c for c in ["pink", "yellow", "mint", "lav"] if c != bg["c"]]
        self.rnd.shuffle(cols)
        return {"bg": bg, "els": [self.co(who, framing, L, echo=cols[:2], **({"h": 0.9} if framing == "full" else {}))]}

    def trio(self, who, L):
        bg, one = self.bg(FULL_BG[who], ["dots", "lines"]), self.co(who, "full", L)
        mk = lambda x, h, **kw: dict(one, ct=self.ct(one["slot"], L), x=x, h=h, **kw)
        return {"bg": bg, "els": [mk(0.17, 0.62, b=0.99, notag=True), mk(0.83, 0.62, b=0.99, notag=True), mk(0.5, 0.94, shadow=True)]}

    def still(self, who, L):
        self.last_bg = "red"
        return {"bg": {"c": "red", "pat": "lines", "pc": "cream", "hole": 0.72, "po": 0.9}, "fx": "rgb",
                "els": [self.co(who, "face", L, freeze=True, push=0.0, duo=self.cyc("duo", [["ink", "cream"], ["navy", "yellow"], ["ink", "pink"]]))]}

    def split(self, L):
        cb, cg = self.cyc("split", [("yellow", "pink"), ("navy", "mint")])
        P = lambda who, c, i: {"poly": SPLIT2[i], "bg": {"c": c, "pat": "dots", "pc": PATC[c], "dir": (1, 3)[i]}, "els": [self.co(who, "face", L, x=(0.46, 0.54)[i])]}
        self.last_bg = "white"
        return {"bg": {"c": "white"}, "panels": [P("boy", cb, 0), P("girl", cg, 1)]}

    def strip(self, who, L):
        if who == "both":
            seq = self.cyc("strip2", [[("boy", "face", "yellow"), ("girl", "face", "pink"), ("boy", "full", "cream")], [("girl", "face", "mint"), ("boy", "face", "navy"), ("girl", "full", "cream")]])
        else:
            seq = [(who, "face", BGS[who][0]), (who, "full", "cream"), (who, "face", BGS[who][1])]
        self.last_bg = "white"
        return {"bg": {"c": "white"}, "panels": [{"poly": STRIP3[i], "bg": {"c": c, "pat": ("dots", "stripes", "dots")[i], "pc": PATC[c], "dir": (0, 2, 4)[i]},
                                                  "els": [self.co(w, f, L, **({"h": 0.86} if f == "full" else {}))]} for i, (w, f, c) in enumerate(seq)]}

    def duo(self, L, faces=False):
        if faces:
            return {"bg": self.bg(["pink", "yellow", "mint"], ["dots"]), "els": [self.co("boy", "face", L, x=0.27, h=0.9), self.co("girl", "face", L, x=0.73, h=0.9)]}
        self.last_bg = "cream"
        return {"bg": {"c": "cream", "pat": "burst", "pc": self.cyc("burst", ["yellow", "pink", "mint"]), "po": 0.75},
                "els": [self.ghost("cream"), self.co("boy", "full", L, x=0.31, h=0.88, shadow=True), self.co("girl", "full", L, x=0.69, h=0.88, shadow=True)]}

    def card(self, text, L, br=None):
        c = self.cyc("card", ["navy", "yellow", "pink", "cream", "mint"])
        self.last_bg = c
        fill, sh = {"navy": ("cream", "pink"), "yellow": ("white", "ink"), "pink": ("white", "ink"), "cream": ("pink", "yellow"), "mint": ("white", "ink")}[c]
        return {"bg": {"c": c, "pat": self.cyc("cardpat", ["dots", "burst", "stripes", "lines"]), "pc": PATC[c], "dir": self.rnd.randrange(8), "po": 0.6},
                "els": [self.imp(text, 0.5, 0.5, L, fill=fill, sh=sh, br=br)]}

    def say(self, who, text, L, br=None, slot=None):
        """人物の顔と、その横の文字。slot は、使う枠の名指し。"""
        who = self.cut[slot]["who"] if slot in self.cut else self.cyc("saywho", ["boy", "girl"]) if who == "both" else who   # 名指しの枠が仮の絵で使えないときも、その枠の人を映す
        side = self.cyc(("say", who), [0, 1])
        return {"bg": self.bg(BGS[who], ["dots", "stripes"]),
                "els": [self.co(who, "face", L, slot=slot, x=(0.22, 0.78)[side] if br is None else (0.19, 0.81)[side], shadow=True),
                        self.imp(text, (0.66, 0.34)[side], 0.5, L, max_w=0.5 if br is None else 0.58, br=br)]}

    def say2(self, text, L):
        """2 人の顔の間に、1〜2 文字をたてに積む（2 人で歌う所）。"""
        bg = self.bg(["cream", "yellow", "pink"], ["dots", "burst"])
        return {"bg": bg, "els": [self.co("boy", "face", L, x=0.17), self.co("girl", "face", L, x=0.83),
                                  self.imp(text, 0.5, 0.5, L, max_w=0.25, rows=len(text), **({"fill": "pink", "sh": "yellow"} if bg["c"] == "cream" else {}))]}

    def title(self, a, b, intro):
        t = self.song["title"]
        rows = 1 if len(t) <= 6 else 2   # 長い題名は 2 行にして、両わきの人物に重ならないようにする
        els = [self.co("boy", "full", b - a, x=0.115, h=0.8, notag=True), self.co("girl", "full", b - a, x=0.885, h=0.8, notag=True),
               {"k": "type", "style": "label", "text": self.song.get("artist", "am0."), "font": "dot", "x": 0.5, "y": 0.22, "size": 0.085, "c": "ink"},
               {"k": "type", "style": "impact", "text": t, "x": 0.5, "y": 0.47, "rows": rows, "size": round(min(0.3, 0.56 * 1920 / 1080 / math.ceil(len(t) / rows)), 3), "c": "white", "sh": "pink",
                "stagger": 0.11 if intro else 0, "a": a + (0.15 if intro else 0)}]
        if self.song.get("version"):
            els.append({"k": "type", "style": "label", "text": self.song["version"], "font": "dot", "x": 0.5, "y": 0.71, "size": 0.05, "c": "ink"})
        return {"a": a, "b": b, "kind": "title", "who": "both", "tier": 0, "seed": 5, "bg": {"c": "cream", "pat": "burst", "pc": "yellow", "po": 0.7}, "els": els}

    def carry(self, prev, t0):
        """前の文字のカットの続き。文字と人物はそのままで、背景の色と模様だけ替える。t0 は文字が出た時刻。"""
        r = copy.deepcopy({k: v for k, v in prev.items() if k in ("bg", "els")})
        fill = next((e.get("c") for e in r["els"] if e.get("k") == "type"), None)
        old = r["bg"]["c"]
        c = next(x for x in self.cyc("carrycol", [["yellow", "pink", "mint", "navy", "cream"], ["mint", "navy", "yellow", "cream", "pink"], ["pink", "cream", "navy", "mint", "yellow"]])
                 if x not in (old, fill))
        r["bg"] = {"c": c, "pat": next(x for x in ["burst", "stripes", "dots", "lines"] if x != r["bg"].get("pat")), "pc": PATC[c], "dir": self.rnd.randrange(8), "po": r["bg"].get("po", 0.6)}
        self.last_bg = c
        for e in r["els"]:
            if e.get("k") == "type":
                e["a"], e["stagger"] = t0, 0   # 文字の出る動きは、最初のカットの時刻から数える（ここでは動かさない）
                if fill in ("cream", "white"):   # 明るい背景では白い字に紺の影、紺の背景ではクリーム色の字にピンクの影
                    e["c"], e["sh"] = ("cream", "pink") if c == "navy" else ("white", "ink")
        return r

    def make(self, s):
        L, who, tier = s["b"] - s["a"], s["who"], s["tier"]
        if s.get("text") and s.get("carry") is not None and self.last_text:
            kind, r = "carry", self.carry(self.last_text, s["carry"])
        elif s.get("text"):
            raw = s["text"]
            text, br = raw.replace("|", ""), (raw.index("|") if "|" in raw else None)
            n = len(text)
            if br is not None or s.get("slot"):
                kind = "say"
            elif n >= 5:
                kind = "card"   # 長いかたまりは、文字だけの面にする
            elif who == "both":
                kind = self.cyc("t2", ["say2", "card"]) if n <= 2 else self.cyc("t3", ["say", "card", "say"])
            else:
                kind = self.cyc(("t1", who), ["say", "card", "say"])
            r = self.card(text, L) if kind == "card" else self.say2(text, L) if kind == "say2" else self.say(who, text, L, br, s.get("slot"))
            self.last_text = r
        else:
            kind = self.cyc((who, tier), ORDER[("both" if who == "both" else "solo", tier)])
            w = {"B": "boy", "G": "girl"}.get(kind[-1], who)
            base = kind.rstrip("BG") if kind[-1] in "BG" else kind
            r = {"split": lambda: self.split(L), "duo": lambda: self.duo(L), "duo2": lambda: self.duo(L, True), "strip": lambda: self.strip(who, L),
                 "face": lambda: self.face(w, L), "full": lambda: self.full(w, L), "echo": lambda: self.echo(w, L), "trio": lambda: self.trio(w, L), "still": lambda: self.still(w, L)}[base]()
        r.update(a=s["a"], b=s["b"], kind=kind, who=who, tier=tier, seed=self.rnd.randrange(1, 9999))
        if tier >= 1 and kind != "carry":
            r["pop"] = True
        if tier == 2 and s["down"] and "fx" not in r:
            r["fx"] = "rgb"
        return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--analysis", required=True)
    ap.add_argument("--song", required=True)
    ap.add_argument("--cutouts", required=True)
    ap.add_argument("--timing", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    A = json.loads(Path(a.analysis).read_text(encoding="utf-8"))
    song = json.loads(Path(a.song).read_text(encoding="utf-8"))
    cut = json.loads(Path(a.cutouts).read_text(encoding="utf-8"))["slots"]
    timing = json.loads(Path(a.timing).read_text(encoding="utf-8")) if a.timing else None
    dur, grid = A["duration"], bar_grid(A)
    tiers = tiers_of(A, timing)
    who = who_of(A, song, timing, tiers)
    pts = cut_points(A, grid, tiers, timing)
    last = len(grid) - 1
    pts = [p for p in pts if not (p["bar"] == last and not p["down"]) and not (p["bar"] == 0 and not p["down"])]   # 最初と最後の小節は、題名の 1 カットにする
    mk, shots = Maker(cut, song, sum(map(ord, song["title"]))), []
    for j, p in enumerate(pts):
        s = {"a": 0.0 if j == 0 else p["t"], "b": pts[j + 1]["t"] if j + 1 < len(pts) else round(dur + 1 / FPS, 3), "tier": tiers[p["bar"]], "who": p.get("who") or who[p["bar"]], "down": p["down"], "text": p.get("text"), "carry": p.get("carry"), "slot": p.get("slot")}
        shots.append(mk.title(s["a"], s["b"], j == 0) if j in (0, len(pts) - 1) else mk.make(s))
    overlays = []
    if timing:
        lines = timing["lines"]
        bigs = sorted(l["start"] for l in lines if is_big(l, tiers, grid))
        for j, l in enumerate(lines):
            if is_big(l, tiers, grid):
                continue   # サビの歌詞は、カットの大きい文字で出す
            tier, a0, sung = tiers[bar_index(grid, l["start"])], fr(l["start"]), l.get("sung_end", l["end"])
            end = min([sung + 1.2] + [t - 0.05 for t in bigs if t > a0])   # 歌い終わってから 1.2 秒残す。大きい文字の行が始まる前には消す
            size = 0.058 if tier == 0 else 0.066   # 枠に入れるので、少し小さめにする
            ov = {"id": f"l{j}", "a": a0, "b": fr(max(end, a0 + 0.4)), "r": round(max(0.3, (sung - a0) * 0.85), 2), "k": "type", "style": "vert",
                  "text": two_columns(re.sub(r"[\s\u3000]+", "　", l["text"].strip()), int(0.81 / (size * 1.04))), "x": 0.955 if len(overlays) % 2 == 0 else 0.045, "size": size}
            for prev in reversed(overlays):   # 同じ側の前の行は、次の行が出る前に消す
                if prev["x"] == ov["x"]:
                    prev["b"] = min(prev["b"], a0 - 1 / FPS)
                    break
            overlays.append(ov)
    ph_used = sorted(n for n in mk.used if cut[n]["ph"])   # 画面に出る仮の絵（Kling の動画がある人では、仮の絵の枠は使わない）
    notes = (["人物は仮の絵（シール調）"] if ph_used else []) + ([] if timing else ["歌詞は未入力"])
    plan = {"fps": FPS, "duration": dur, "title": song["title"], "beat": A["beat_period"], "beat0": A["beats"][0], "cutouts": cut, "shots": shots, "overlays": overlays,
            "rough": ("ラフ：" + "／".join(notes)) if notes else None, "tiers": tiers, "who": who}
    Path(a.out).write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    per10 = [sum(1 for s in shots if t0 <= s["a"] < t0 + 10) for t0 in range(0, int(dur), 10)]
    print(f"カット {len(shots)} 個（{dur / len(shots):.2f} 秒に 1 回）  10 秒ごと: {per10}")
    print("段階（小節ごと）:", "".join(map(str, tiers)))
    print("だれ（小節ごと）:", "".join({"boy": "男", "girl": "女", "both": "2"}[w] for w in who))
    print("歌詞:", f"{len(timing['lines'])} 行" if timing else "なし", " 使う枠:", len(mk.used), "/", len(cut), " そのうち仮の絵:", len(ph_used), " Kling:", len(mk.used) - len(ph_used))


if __name__ == "__main__":
    main()
