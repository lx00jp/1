#!/usr/bin/env python3
"""align.py - find WHEN each line of known Japanese lyrics is sung in a song.

    python3 align.py SONG LYRICS.txt --out timing.json [--models DIR]

    from align import align
    result = align("song.mp3", "lyrics.txt", "/path/to/mvkit_models")

Pipeline (all offline, CPU only):
  1. ffmpeg decodes the song (any container/codec) to PCM.
  2. Vocals are separated from the accompaniment (sherpa-onnx source separation,
     UVR MDX-Net or Spleeter); without a model a band-limited centre channel is used.
  3. Vocal-activity segments are taken from the level envelope of the vocal stem.
  4. SenseVoice (CTC, run directly with onnxruntime in overlapping windows over the
     whole vocal stem) gives a character stream with a time for every character.
  5. Lyrics and recognised text are both turned into mora sequences (kanji readings
     via SudachiPy, or pykakasi) and aligned with ONE global monotonic DP over the whole
     song - repeated choruses are resolved by order, not by first match.
  6. Line starts are taken from the first aligned mora, moved back to the vocal onset
     when the line begins after a pause; lines the recogniser missed are interpolated
     inside the vocal activity between their matched neighbours ("interp").
  7. If no recogniser is available or (almost) nothing matched, lines are spread over
     the vocal segments in proportion to their length ("estimate").

The tool never raises on a decodable audio file: every stage degrades to the next
simpler one and the reason is written to quality.notes.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
import unicodedata

import numpy as np

__all__ = ["align", "parse_lyrics", "text_to_morae", "main"]

SR_ASR = 16000
SR_SEP = 44100
FRAME = 0.06            # SenseVoice output frame shift (LFR 6 x 10 ms)

DEFAULT_MODELS = os.environ.get("MVKIT_MODELS") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mvkit_models")

SENSEVOICE_DIR = "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17"
SEP_MODELS = {                       # name -> (kind, relative paths)
    "uvr": ("uvr", ["UVR_MDXNET_9482/UVR_MDXNET_9482.onnx"]),
    "uvr_ft": ("uvr", ["UVR-MDX-NET-Voc_FT/UVR-MDX-NET-Voc_FT.onnx"]),
    "spleeter": ("spleeter", ["sherpa-onnx-spleeter-2stems-fp16/vocals.fp16.onnx",
                              "sherpa-onnx-spleeter-2stems-fp16/accompaniment.fp16.onnx"]),
}
SEP_ORDER = ["uvr", "spleeter", "uvr_ft"]


# =====================================================================================
# small helpers
# =====================================================================================

class Log:
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.t0 = time.time()
        self.notes = []
        self.timing = {}

    def note(self, msg):
        self.notes.append(msg)
        if self.verbose:
            print(f"[align {time.time() - self.t0:6.1f}s] NOTE {msg}", file=sys.stderr)

    def info(self, msg):
        if self.verbose:
            print(f"[align {time.time() - self.t0:6.1f}s] {msg}", file=sys.stderr)


def _r(x, nd=3):
    return round(float(x), nd)


# =====================================================================================
# audio
# =====================================================================================

def ffmpeg_decode(path, sr, channels):
    """Decode any audio/video file to float32 PCM, shape (channels, n)."""
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vn", "-sn", "-dn",
           "-map", "0:a:0", "-f", "f32le", "-acodec", "pcm_f32le",
           "-ac", str(channels), "-ar", str(sr), "pipe:1"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0 or len(p.stdout) < 4 * channels:
        raise RuntimeError("ffmpeg could not decode %r: %s" % (path, p.stderr.decode("utf-8", "replace")[-300:]))
    x = np.frombuffer(p.stdout, dtype="<f4")
    x = x[: (len(x) // channels) * channels].reshape(-1, channels).T
    return np.ascontiguousarray(x, dtype=np.float32)


def resample(x, sr_in, sr_out):
    """Mono float32 resampling through ffmpeg (soxr/swr quality, no extra deps)."""
    if sr_in == sr_out:
        return np.asarray(x, dtype=np.float32)
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-f", "f32le", "-ar", str(sr_in), "-ac", "1",
           "-i", "pipe:0", "-f", "f32le", "-ar", str(sr_out), "-ac", "1", "pipe:1"]
    p = subprocess.run(cmd, input=np.asarray(x, dtype="<f4").tobytes(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError("ffmpeg resample failed: " + p.stderr.decode("utf-8", "replace")[-200:])
    return np.frombuffer(p.stdout, dtype="<f4").copy()


def frame_db(x, sr, hop=0.01, win=0.03):
    """Short-time level in dBFS, one value per hop."""
    h = int(round(hop * sr))
    w = int(round(win * sr))
    n = max(0, (len(x) - w) // h + 1)
    if n <= 0:
        return np.full(1, -120.0, np.float32)
    c = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    idx = np.arange(n) * h
    e = (c[idx + w] - c[idx]) / w
    return (10.0 * np.log10(np.maximum(e, 1e-12))).astype(np.float32)


def bandlimited_centre(stereo, sr):
    """Fallback 'vocal' signal without a separation model: mid channel minus the part
    explained by the side channel, band-passed to 250-3800 Hz (FFT domain)."""
    L, R = (stereo[0], stereo[1]) if stereo.shape[0] > 1 else (stereo[0], stereo[0])
    mid = 0.5 * (L + R)
    n = len(mid)
    out = np.zeros(n, np.float32)
    blk = 1 << 16
    hopb = blk // 2
    win = np.hanning(blk).astype(np.float32)
    f = np.fft.rfftfreq(blk, 1.0 / sr)
    H = ((f > 250) & (f < 3800)).astype(np.float32)
    side = 0.5 * (L - R)
    for a in range(0, max(1, n - hopb), hopb):
        seg = np.zeros(blk, np.float32)
        s2 = np.zeros(blk, np.float32)
        m = min(blk, n - a)
        seg[:m] = mid[a:a + m]
        s2[:m] = side[a:a + m]
        M = np.fft.rfft(seg * win)
        S = np.fft.rfft(s2 * win)
        mag = np.maximum(np.abs(M) - np.abs(S), 0.0)
        Y = M / np.maximum(np.abs(M), 1e-9) * mag * H
        y = np.fft.irfft(Y, n=blk).astype(np.float32)
        out[a:a + m] += (y * 1.0)[:m]
    return out


# =====================================================================================
# lyrics
# =====================================================================================

_TAG_RE = re.compile(r"^\s*[\[\uFF3B\u3010]\s*(.*?)\s*[\]\uFF3D\u3011]\s*$")
_CUE_RE = re.compile(r"[\(\uFF08][^\(\)\uFF08\uFF09]*[\)\uFF09]")


def parse_lyrics(text):
    """Returns (lines, sections).

    lines:    [{"i", "section", "section_index", "stanza", "text"}]
    sections: [{"name", "tag", "index", "first_line", "last_line"}] in file order,
              including sections without sung lines (e.g. an instrumental [Intro]).
    """
    lines, sections = [], []
    cur = None
    stanza = 0
    blank_pending = False
    implicit_n = 0

    def new_section(name, tag, implicit):
        sec = {"name": name, "tag": tag, "index": len(sections), "first_line": None,
               "last_line": None, "_implicit": implicit}
        sections.append(sec)
        return sec

    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        s = unicodedata.normalize("NFC", raw).replace("\ufeff", "").strip()
        if not s:
            blank_pending = True
            continue
        m = _TAG_RE.match(s)
        if m and m.group(1):
            tag = m.group(1)
            name = re.split(r"\s*[:\uFF1A|]\s*|\s+[-\u2013\u2014]\s+", tag, maxsplit=1)[0].strip() or tag
            cur = new_section(name, tag, False)
            if lines:
                blank_pending = True
            continue
        t = s
        for _ in range(3):                      # nested cues
            t2 = _CUE_RE.sub(" ", t)
            if t2 == t:
                break
            t = t2
        t = re.sub(r"[ \t\u3000]+", " ", t).strip()
        if not t:
            continue                            # cue-only line: dropped
        if cur is None or (cur["_implicit"] and blank_pending and cur["first_line"] is not None):
            implicit_n += 1
            cur = new_section("Part %d" % implicit_n, "", True)
        if blank_pending and lines:
            stanza += 1
        blank_pending = False
        i = len(lines)
        lines.append({"i": i, "section": cur["name"], "section_index": cur["index"],
                      "stanza": stanza, "text": t})
        if cur["first_line"] is None:
            cur["first_line"] = i
        cur["last_line"] = i
    for sec in sections:
        sec.pop("_implicit", None)
    return lines, sections


# =====================================================================================
# text -> morae
# =====================================================================================

def _build_kana_table():
    t = {}
    for v, ch in zip("aiueo", "あいうえお"):
        t[ch] = ("", v)
    rows = {"k": "かきくけこ", "g": "がぎぐげご", "s": "さしすせそ", "z": "ざじずぜぞ",
            "t": "たちつてと", "d": "だぢづでど", "n": "なにぬねの", "h": "はひふへほ",
            "b": "ばびぶべぼ", "p": "ぱぴぷぺぽ", "m": "まみむめも", "r": "らりるれろ"}
    for c, chars in rows.items():
        for v, ch in zip("aiueo", chars):
            t[ch] = (c, v)
    t.update({"し": ("sh", "i"), "ち": ("ch", "i"), "つ": ("ts", "u"), "ふ": ("f", "u"),
              "じ": ("j", "i"), "ぢ": ("j", "i"), "づ": ("z", "u"),
              "や": ("y", "a"), "ゆ": ("y", "u"), "よ": ("y", "o"),
              "わ": ("w", "a"), "ゐ": ("", "i"), "ゑ": ("", "e"), "を": ("", "o"),
              "ん": ("N", ""), "ゔ": ("b", "u"), "ゎ": ("w", "a")})
    return t


_KANA = _build_kana_table()
_SMALL_Y = {"ゃ": "a", "ゅ": "u", "ょ": "o"}
_SMALL_V = {"ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o"}
_PALATAL = {"k": "ky", "g": "gy", "n": "ny", "h": "hy", "b": "by", "p": "py", "m": "my",
            "r": "ry", "sh": "sh", "ch": "ch", "j": "j", "t": "ty", "d": "dy", "f": "fy",
            "z": "j", "s": "sh", "ts": "ch", "": "y", "w": "y", "y": "y"}

_PLACE = {"": 0, "y": 5, "w": 1, "h": 6, "f": 1, "hy": 5,
          "k": 4, "g": 4, "ky": 4, "gy": 4,
          "s": 2, "z": 2, "t": 2, "d": 2, "n": 2, "r": 2, "ts": 2, "ty": 2, "dy": 2,
          "sh": 3, "j": 3, "ch": 3, "ny": 3, "ry": 3,
          "p": 1, "b": 1, "m": 1, "py": 1, "by": 1, "my": 1, "fy": 1}

_WORDS = {  # frequent non-Japanese song words -> hiragana reading
    "la": "ら", "na": "な", "da": "だ", "ha": "は", "ah": "あ", "oh": "お", "uh": "あ", "ooh": "う",
    "woo": "う", "wow": "わお", "wo": "を", "yeah": "いぇ", "yea": "いぇ", "hey": "へい", "hi": "はい",
    "baby": "べいびー", "love": "らぶ", "you": "ゆー", "i": "あい", "my": "まい", "me": "みー",
    "we": "うぃー", "go": "ごー", "no": "のー", "yes": "いぇす", "so": "そー", "to": "とぅー",
    "the": "ざ", "a": "あ", "and": "あんど", "is": "いず", "it": "いっと", "in": "いん", "on": "おん",
    "of": "おぶ", "for": "ふぉー", "be": "びー", "do": "どぅー", "up": "あっぷ", "now": "なう",
    "dream": "どりーむ", "night": "ないと", "tonight": "とぅないと", "day": "でい", "time": "たいむ",
    "heart": "はーと", "sky": "すかい", "star": "すたー", "light": "らいと", "world": "わーるど",
    "life": "らいふ", "one": "わん", "two": "つー", "ok": "おーけー", "okay": "おーけー",
    "mm": "ん", "mmm": "ん", "hmm": "ん", "hm": "ん", "nn": "ん", "lalala": "ららら", "nanana": "ななな",
    "don't": "どんと", "dont": "どんと", "can't": "きゃんと", "let's": "れっつ", "lets": "れっつ",
    "i'm": "あいむ", "im": "あいむ", "it's": "いっつ", "your": "ゆあ", "are": "あー", "this": "でぃす",
    "that": "ざっと", "with": "うぃず", "will": "うぃる", "never": "ねばー", "ever": "えばー",
    "forever": "ふぉーえばー", "again": "あげいん", "say": "せい", "stay": "すてい", "way": "うぇい",
    "more": "もあ", "just": "じゃすと", "like": "らいく", "know": "のー", "want": "うぉんと",
    "feel": "ふぃーる", "shine": "しゃいん", "fly": "ふらい", "smile": "すまいる", "kiss": "きす",
}
_DIGITS = {"0": "ぜろ", "1": "いち", "2": "に", "3": "さん", "4": "よん", "5": "ご",
           "6": "ろく", "7": "なな", "8": "はち", "9": "きゅう"}
_LETTER_NAMES = {"a": "えー", "b": "びー", "c": "しー", "d": "でぃー", "e": "いー", "f": "えふ",
                 "g": "じー", "h": "えいち", "i": "あい", "j": "じぇー", "k": "けー", "l": "える",
                 "m": "えむ", "n": "えぬ", "o": "おー", "p": "ぴー", "q": "きゅー", "r": "あーる",
                 "s": "えす", "t": "てぃー", "u": "ゆー", "v": "ぶい", "w": "だぶりゅー",
                 "x": "えっくす", "y": "わい", "z": "ぜっと"}


def _kata_to_hira(s):
    out = []
    for ch in s:
        o = ord(ch)
        if 0x30A1 <= o <= 0x30F6:
            out.append(chr(o - 0x60))
        elif ch in "ヷヸヹヺ":
            out.append("ば")
        else:
            out.append(ch)
    return "".join(out)


def _is_kana(ch):
    o = ord(ch)
    return 0x3041 <= o <= 0x3096 or ch in "ーゝゞ〜~"


def _is_kanji(ch):
    o = ord(ch)
    return 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or ch in "々〆ヶ"


def _latin_to_hira(word):
    """Very rough reading of a Latin-script word (enough to match it against itself and
    against a katakana transcription of simple syllables)."""
    w = word.lower().strip("'")
    if w in _WORDS:
        return _WORDS[w]
    # repeated simple syllables: lalala, nanana, dadada ...
    m = re.fullmatch(r"((?:[bcdfghjklmnprstvwyz]{0,2})[aiueo]+)+", w)
    out = []
    i = 0
    cons_map = {"l": "r", "c": "k", "q": "k", "v": "b", "x": "s", "ph": "f", "th": "s",
                "ck": "k", "wh": "w", "dh": "d", "kh": "k", "gh": "g", "rh": "r"}
    rom = {("", v): h for v, h in zip("aiueo", "あいうえお")}
    for h, (c, v) in _KANA.items():
        if v and (c, v) not in rom:
            rom[(c, v)] = h
    rom.update({("ky", "a"): "きゃ", ("ky", "u"): "きゅ", ("ky", "o"): "きょ",
                ("sh", "a"): "しゃ", ("sh", "u"): "しゅ", ("sh", "o"): "しょ", ("sh", "e"): "しぇ",
                ("ch", "a"): "ちゃ", ("ch", "u"): "ちゅ", ("ch", "o"): "ちょ", ("ch", "e"): "ちぇ",
                ("j", "a"): "じゃ", ("j", "u"): "じゅ", ("j", "o"): "じょ", ("j", "e"): "じぇ",
                ("f", "a"): "ふぁ", ("f", "i"): "ふぃ", ("f", "e"): "ふぇ", ("f", "o"): "ふぉ",
                ("w", "i"): "うぃ", ("w", "e"): "うぇ", ("w", "o"): "うぉ", ("y", "e"): "いぇ",
                ("t", "i"): "てぃ", ("d", "i"): "でぃ", ("t", "u"): "とぅ", ("d", "u"): "どぅ",
                ("ts", "u"): "つ", ("s", "i"): "し", ("z", "i"): "じ", ("h", "u"): "ふ"})
    while i < len(w):
        ch = w[i]
        if ch in "aiueo":
            out.append(rom[("", ch)])
            i += 1
            continue
        if not ch.isalpha():
            i += 1
            continue
        j = i
        while j < len(w) and w[j].isalpha() and w[j] not in "aiueo":
            j += 1
        cl = w[i:j]
        if j >= len(w) or w[j] not in "aiueo":      # consonants without a vowel
            if "n" in cl or "m" in cl:
                out.append("ん")
            i = j
            continue
        v = w[j]
        c = cl[-2:] if cl[-2:] in ("sh", "ch", "ts", "ky", "ph", "th", "ck", "wh") else cl[-1:]
        c = cons_map.get(c, c)
        if len(cl) >= 2 and cl[-1] == "y" and cl[-2] in "kgnhbpmr":
            c = cl[-2] + "y"
        if c == "y" and v in "ie":
            c = ""
        if c == "w" and v == "u":
            c = ""
        key = (c, v)
        if key in rom:
            out.append(rom[key])
        elif (c[:1], v) in rom:
            out.append(rom[(c[:1], v)])
        else:
            out.append(rom[("", v)])
        i = j + 1
    del m
    return "".join(out)


class Reader:
    """Kanji/kana/latin text -> hiragana reading with a char-offset map.

    Backends, best first: SudachiPy (+sudachidict_core), pykakasi, kana-only."""

    def __init__(self):
        self.backend = "kana-only"
        self._sudachi = None
        self._kks = None
        try:
            import warnings
            from sudachipy import dictionary, tokenizer  # type: ignore
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                d = dictionary.Dictionary()
                self._sudachi = d.create() if hasattr(d, "create") else d.tokenizer()
            self._mode = tokenizer.Tokenizer.SplitMode.C
            self._sudachi.tokenize("テスト", self._mode)
            self.backend = "sudachi"
        except Exception:
            self._sudachi = None
        try:
            import pykakasi  # type: ignore
            self._kks = pykakasi.kakasi()
            if self.backend == "kana-only":
                self.backend = "pykakasi"
        except Exception:
            self._kks = None

    # -- returns list of (hira_string, begin_char, end_char) chunks covering the text
    def chunks(self, text):
        out = []
        if self._sudachi is not None:
            try:
                for m in self._sudachi.tokenize(text, self._mode):
                    surf = m.surface()
                    b, e = m.begin(), m.end()
                    pos = m.part_of_speech()[0]
                    if pos in ("空白",) or not surf.strip():
                        continue
                    out.append((self._read_surface(surf, m.reading_form(), pos), b, e))
                return out
            except Exception:
                out = []
        if self._kks is not None:
            try:
                p = 0
                for it in self._kks.convert(text):
                    surf = it["orig"]
                    b, e = p, p + len(surf)
                    p = e
                    if not surf.strip():
                        continue
                    out.append((self._read_surface(surf, it.get("hira", surf), ""), b, e))
                if p == len(text):
                    return out
            except Exception:
                pass
            out = []
        for k, ch in enumerate(text):
            if ch.strip():
                out.append((self._read_surface(ch, ch, ""), k, k + 1))
        return out

    def _read_surface(self, surf, reading, pos):
        s = unicodedata.normalize("NFKC", surf)
        if re.fullmatch(r"[A-Za-z'’]+", s):
            return _latin_to_hira(s.replace("’", "'"))
        if re.fullmatch(r"[0-9]+", s) and not any(_is_kana(c) for c in _kata_to_hira(reading)):
            return "".join(_DIGITS[c] for c in s)
        h = _kata_to_hira(unicodedata.normalize("NFKC", reading))
        if all(_is_kana(c) for c in h) and h:
            return h
        # reading still has kanji / symbols: per-character rescue
        res = []
        for ch in _kata_to_hira(s):
            if _is_kana(ch):
                res.append(ch)
            elif _is_kanji(ch) and self._kks is not None:
                try:
                    r = "".join(it.get("hira", "") for it in self._kks.convert(ch))
                    res.append("".join(c for c in r if _is_kana(c)))
                except Exception:
                    res.append("?")
            elif _is_kanji(ch):
                res.append("?")              # unknown reading: one wildcard mora
            elif ch.isalpha() and ord(ch) < 128:
                res.append(_LETTER_NAMES.get(ch.lower(), ""))
            elif ch.isdigit():
                res.append(_DIGITS.get(ch, ""))
        return "".join(res)


    # ---- lyric bias: read kanji in recognised text the way the lyrics read them --------
    def learn_bias(self, texts):
        """Collect kanji-run -> reading from the (context-aware) analysis of the lyric lines.
        Recognised text often drops particles, which glues kanji into pseudo-compounds
        ("朝の光" -> "朝光") that a dictionary would read differently."""
        bias = {}
        for text in texts:
            for hira, b, e in self.chunks(text):
                surf = _kata_to_hira(unicodedata.normalize("NFKC", text[b:e]))
                if not any(_is_kanji(c) for c in surf) or not hira or "?" in hira:
                    continue
                # regex: kanji runs become groups, kana stay literal
                pat = ""
                runs = []
                k = 0
                while k < len(surf):
                    if _is_kanji(surf[k]):
                        j = k
                        while j < len(surf) and _is_kanji(surf[j]):
                            j += 1
                        runs.append(surf[k:j])
                        pat += "(.+?)"
                        k = j
                    else:
                        pat += re.escape(surf[k])
                        k += 1
                m = re.fullmatch(pat, hira)
                if m:
                    for run, rd in zip(runs, m.groups()):
                        bias.setdefault(run, rd)
                elif len(runs) == 1 and surf == runs[0]:
                    bias.setdefault(surf, hira)
        self.bias = bias
        self._bias_max = max((len(k) for k in bias), default=0)
        return bias

    def rewrite_with_bias(self, text):
        """Replace kanji runs known from the lyrics by their readings.
        Returns (new_text, src) with src[k] = index in `text` of new_text[k]."""
        bias = getattr(self, "bias", None)
        if not bias:
            return text, list(range(len(text)))
        out = []
        src = []
        k = 0
        n = len(text)
        while k < n:
            ch = text[k]
            if _is_kanji(ch):
                hit = None
                for L in range(min(self._bias_max, n - k), 0, -1):
                    key = text[k:k + L]
                    if key in bias:
                        hit = (L, bias[key])
                        break
                if hit:
                    L, rd = hit
                    for q, c in enumerate(rd):
                        out.append(c)
                        src.append(k + L * q / len(rd))
                    k += L
                    continue
            out.append(ch)
            src.append(k)
            k += 1
        return "".join(out), src


_READER = None


def get_reader():
    global _READER
    if _READER is None:
        _READER = Reader()
    return _READER


def hira_to_morae(h):
    """Hiragana string -> list of (consonant, vowel, src_index).  Long-vowel marks, small
    tsu and vowel-lengthening kana are dropped (they are unreliable in sung speech)."""
    out = []
    for k, ch in enumerate(h):
        if ch in _SMALL_Y:
            if out and out[-1][1] in ("i", "u", "e") and out[-1][0] != "N":
                c = _PALATAL.get(out[-1][0], out[-1][0])
                out[-1] = (c, _SMALL_Y[ch], out[-1][2])
            else:
                out.append(("y", _SMALL_Y[ch], k))
        elif ch in _SMALL_V:
            if out and out[-1][0] not in ("N",) and out[-1][1]:
                c = out[-1][0]
                if c == "" and out[-1][1] == "u":
                    c = "w"
                out[-1] = (c, _SMALL_V[ch], out[-1][2])
            else:
                out.append(("", _SMALL_V[ch], k))
        elif ch == "?":
            out.append(("?", "?", k))
        elif ch in _KANA:
            out.append(_KANA[ch] + (k,))
        # っ, ー, punctuation: dropped
    res = []
    for c, v, k in out:
        if res and c == "" and v:
            pv = res[-1][1]
            if pv == v or (pv == "o" and v == "u") or (pv == "e" and v == "i"):
                continue                    # long vowel
        res.append((c, v, k))
    return res


def text_to_morae(text, reader=None):
    """Text -> list of (consonant, vowel, char_index_in_text)."""
    reader = reader or get_reader()
    out = []
    for hira, b, e in reader.chunks(text):
        ms = hira_to_morae(hira)
        n = len(ms)
        for q, (c, v, _k) in enumerate(ms):
            pos = b + (e - b) * q / max(1, n)       # fractional char position
            out.append((c, v, pos))
    # long vowels across chunk borders
    res = []
    for c, v, pos in out:
        if res and c == "" and v:
            pv = res[-1][1]
            if pv == v or (pv == "o" and v == "u") or (pv == "e" and v == "i"):
                continue
        res.append((c, v, pos))
    return res


def mora_sim(a, b):
    """Similarity of two morae in [0, 1]."""
    if a[0] == "?" or b[0] == "?":
        return 0.5
    if a[0] == b[0] and a[1] == b[1]:
        return 1.0
    if a[0] == "N" or b[0] == "N":
        # ん against a nasal-initial mora is a common confusion
        o = b if a[0] == "N" else a
        return 0.3 if o[0] in ("n", "m", "ny", "my") else 0.0
    ca, cb = a[0], b[0]
    if a[1] == b[1]:
        if _PLACE.get(ca, 9) == _PLACE.get(cb, 8):
            return 0.6
        if ca == "" or cb == "":
            return 0.4
        return 0.35
    if ca == cb and ca != "":
        return 0.45 if (a[1] in "iu" and b[1] in "iu") else 0.25
    return 0.0


# =====================================================================================
# vocal separation / activity
# =====================================================================================

def find_sep_model(models_dir, prefer=None):
    order = ([prefer] if prefer else []) + [m for m in SEP_ORDER if m != prefer]
    for name in order:
        if name not in SEP_MODELS:
            continue
        kind, rels = SEP_MODELS[name]
        paths = [os.path.join(models_dir, r) for r in rels]
        if all(os.path.isfile(p) and os.path.getsize(p) > 1_000_000 for p in paths):
            return name, kind, paths
    return None, None, None


def separate_vocals(stereo, sr, models_dir, prefer, threads, log):
    """Returns (vocals mono float32 @sr, model name) or (None, None)."""
    name, kind, paths = find_sep_model(models_dir, prefer)
    if name is None:
        log.note("no source-separation model found in %s; using band-limited centre channel" % models_dir)
        return None, None
    try:
        import sherpa_onnx  # type: ignore
    except Exception as e:
        log.note("sherpa_onnx not importable (%s); no vocal separation" % type(e).__name__)
        return None, None
    try:
        if kind == "spleeter":
            mc = sherpa_onnx.OfflineSourceSeparationModelConfig(
                spleeter=sherpa_onnx.OfflineSourceSeparationSpleeterModelConfig(
                    vocals=paths[0], accompaniment=paths[1]), num_threads=threads)
        else:
            mc = sherpa_onnx.OfflineSourceSeparationModelConfig(
                uvr=sherpa_onnx.OfflineSourceSeparationUvrModelConfig(model=paths[0]),
                num_threads=threads)
        cfg = sherpa_onnx.OfflineSourceSeparationConfig(model=mc)
        if not cfg.validate():
            raise RuntimeError("invalid separation config")
        sp = sherpa_onnx.OfflineSourceSeparation(cfg)
        x = stereo if stereo.shape[0] == 2 else np.repeat(stereo[:1], 2, axis=0)
        out = sp.process(sample_rate=sr, samples=np.ascontiguousarray(x, dtype=np.float32))
        v = np.asarray(out.stems[0].data, dtype=np.float32)
        v = v.mean(axis=0) if v.ndim == 2 else v
        if out.sample_rate != sr:
            v = resample(v, out.sample_rate, sr)
        n = stereo.shape[1]
        if len(v) < n:
            v = np.concatenate([v, np.zeros(n - len(v), np.float32)])
        return v[:n].astype(np.float32), name
    except Exception as e:  # pragma: no cover - defensive
        log.note("vocal separation failed (%s: %s); using band-limited centre channel"
                 % (type(e).__name__, str(e)[:120]))
        return None, None


def activity_segments(db, hop, thr_db, min_gap=0.25, min_len=0.15, pad=0.0):
    """Runs where db > thr_db; gaps < min_gap are closed, runs < min_len dropped."""
    act = db > thr_db
    if not act.any():
        return []
    d = np.diff(np.concatenate([[0], act.astype(np.int8), [0]]))
    st = np.nonzero(d == 1)[0]
    en = np.nonzero(d == -1)[0]
    segs = []
    for a, b in zip(st, en):
        if segs and (a - segs[-1][1]) * hop < min_gap:
            segs[-1][1] = b
        else:
            segs.append([a, b])
    out = []
    for a, b in segs:
        if (b - a) * hop >= min_len:
            # a frame is labelled with the start of its 30 ms window, so a rising edge is
            # seen ~20 ms early
            out.append([max(0.0, a * hop + 0.02 - pad), b * hop + pad])
    return out


class VocalEnvelope:
    """Level envelope of the (separated) vocal signal + derived activity runs."""

    def __init__(self, voc, sr, mix_db_ref=None, separated=True):
        self.hop = 0.01
        self.db = frame_db(voc, sr, self.hop, 0.03)
        self.duration = len(voc) / sr
        loud = float(np.percentile(self.db, 95)) if len(self.db) else -120.0
        self.loud = loud
        self.separated = separated
        # how far below the loud vocal level counts as "singing"
        self.thr = loud - (30.0 if separated else 14.0)
        self.thr = max(self.thr, -62.0)
        self.silent = loud < -58.0 or (mix_db_ref is not None and loud < mix_db_ref - 32.0)
        if self.silent:
            self.segments = []
            self.phrases = []
        else:
            self.segments = activity_segments(self.db, self.hop, self.thr, 0.35, 0.25)
            # finer runs, used for onset snapping (breath-sized gaps split phrases)
            self.phrases = activity_segments(self.db, self.hop, self.thr + 4.0, 0.12, 0.08)

    def level(self, t0, t1):
        a = max(0, int(t0 / self.hop))
        b = min(len(self.db), max(a + 1, int(t1 / self.hop)))
        return float(np.max(self.db[a:b])) if b > a else -120.0

    def active_time(self, t0, t1):
        tot = 0.0
        for a, b in self.segments:
            lo, hi = max(a, t0), min(b, t1)
            if hi > lo:
                tot += hi - lo
        return tot

    def phrase_start_before(self, t, max_back, not_before):
        """Start of the phrase that contains t (or begins up to 0.25 s after t) if it lies
        within max_back before t and after not_before; else None."""
        best = None
        for a, b in self.phrases:
            if a > t + 0.25:
                break
            if b < t - 0.05:
                continue
            if a >= not_before and t - a <= max_back:
                best = a if best is None else min(best, a)
        return best

    def phrase_end_after(self, t, max_fwd, not_after):
        for a, b in self.phrases:
            if a - 0.05 <= t <= b + 0.15:
                e = min(b, not_after)
                if e - t <= max_fwd:
                    return e
                return None
        return None


# =====================================================================================
# SenseVoice (CTC) via onnxruntime
# =====================================================================================

def _mel_banks(num_bins=80, n_fft=512, sr=16000, low=20.0, high=0.0):
    nyq = sr / 2.0
    if high <= 0:
        high = nyq + high

    def mel(f):
        return 1127.0 * np.log(1.0 + f / 700.0)

    ml, mh = mel(low), mel(high)
    d = (mh - ml) / (num_bins + 1)
    nb = n_fft // 2
    fm = mel(np.arange(nb) * sr / n_fft)
    W = np.zeros((num_bins, nb + 1), np.float32)
    for b in range(num_bins):
        left = ml + b * d
        c = left + d
        r = c + d
        w = np.where(fm <= c, (fm - left) / (c - left), (r - fm) / (r - c))
        w[(fm <= left) | (fm >= r)] = 0
        W[b, :nb] = w
    return W


_MEL = None


def kaldi_fbank(x):
    """80-dim Kaldi-compatible log-mel fbank (hamming, 25/10 ms, snip_edges, preemph 0.97,
    int16 sample scale) - matches what sherpa-onnx feeds SenseVoice."""
    global _MEL
    if _MEL is None:
        _MEL = _mel_banks()
    fl, fs, nfft = 400, 160, 512
    if len(x) < fl:
        x = np.concatenate([x, np.zeros(fl - len(x), np.float32)])
    n = 1 + (len(x) - fl) // fs
    win = (0.54 - 0.46 * np.cos(2 * np.pi * np.arange(fl) / (fl - 1))).astype(np.float32)
    out = np.empty((n, 80), np.float32)
    step = 4000
    for a in range(0, n, step):
        b = min(n, a + step)
        idx = np.arange(fl)[None, :] + fs * np.arange(a, b)[:, None]
        fr = x[idx].astype(np.float32) * 32768.0
        fr -= fr.mean(axis=1, keepdims=True)
        pre = np.empty_like(fr)
        pre[:, 1:] = fr[:, 1:] - 0.97 * fr[:, :-1]
        pre[:, 0] = fr[:, 0] - 0.97 * fr[:, 0]
        pre *= win
        spec = np.fft.rfft(pre, n=nfft, axis=1)
        pw = (spec.real ** 2 + spec.imag ** 2).astype(np.float32)
        out[a:b] = np.log(np.maximum(pw @ _MEL.T, np.finfo(np.float32).eps))
    return out


def _lfr(f, m=7, n=6):
    T = f.shape[0]
    To = 1 + (T - 1) // n
    idx = np.arange(To)[:, None] * n + np.arange(m)[None, :] - (m - 1) // 2
    return f[np.clip(idx, 0, T - 1)].reshape(To, -1)


class SenseVoice:
    def __init__(self, model_dir, threads=4):
        import onnxruntime as ort  # type: ignore
        model = None
        for cand in ("model.int8.onnx", "model.onnx"):
            p = os.path.join(model_dir, cand)
            if os.path.isfile(p):
                model = p
                break
        tok = os.path.join(model_dir, "tokens.txt")
        if model is None or not os.path.isfile(tok):
            raise FileNotFoundError("SenseVoice model not found in " + model_dir)
        so = ort.SessionOptions()
        so.intra_op_num_threads = int(threads)
        so.inter_op_num_threads = 1
        so.log_severity_level = 3
        self.sess = ort.InferenceSession(model, so, providers=["CPUExecutionProvider"])
        meta = self.sess.get_modelmeta().custom_metadata_map
        self.neg_mean = np.array([float(v) for v in meta["neg_mean"].split(",")], np.float32)
        self.inv_std = np.array([float(v) for v in meta["inv_stddev"].split(",")], np.float32)
        self.m = int(meta.get("lfr_window_size", 7))
        self.n = int(meta.get("lfr_window_shift", 6))
        self.lang = int(meta.get("lang_ja", 11))
        self.woitn = int(meta.get("without_itn", 15))
        self.blank = 0
        self.tokens = {}
        with open(tok, encoding="utf-8") as f:
            for ln in f:
                p = ln.rstrip("\n").rsplit(" ", 1)
                if len(p) == 2 and p[1].isdigit():
                    self.tokens[int(p[1])] = p[0]
        self.tok2id = {}
        for i, s in self.tokens.items():
            self.tok2id.setdefault(s, i)
        self.model_path = model

    def _forward(self, x):
        f = kaldi_fbank(x)
        g = (_lfr(f, self.m, self.n) + self.neg_mean) * self.inv_std
        out = self.sess.run(None, {
            "x": g[None].astype(np.float32),
            "x_length": np.array([g.shape[0]], np.int32),
            "language": np.array([self.lang], np.int32),
            "text_norm": np.array([self.woitn], np.int32)})[0][0]
        return out[4:4 + g.shape[0]]            # drop the 4 prompt frames

    def run(self, x, keep_ids=(), win=24.0, overlap=6.0, skip=None, topk=4):
        """Overlapping windows over the whole signal, stitched where both neighbours are
        confident of blank.  Returns dict with per-frame arrays:
          top (T,k) int32, topp (T,k) float32 [probabilities], pblank (T,), sub (T,len(keep_ids)) log-probs
        skip: optional callable(t0, t1) -> True if a window has no vocal activity."""
        n = len(x)
        T = 1 + (max(1, (n - 400) // 160 + 1) - 1) // self.n
        keep_ids = list(keep_ids)
        top = np.zeros((T, topk), np.int32)
        topp = np.zeros((T, topk), np.float32)
        topp[:, 0] = 1.0
        pblank = np.ones(T, np.float32)
        sub = np.full((T, len(keep_ids)), -30.0, np.float32)
        W = int(win * SR_ASR)
        H = int((win - overlap) * SR_ASR)
        ov_frames = int(round(overlap / FRAME))
        starts = list(range(0, max(1, n - int(overlap * SR_ASR)), H)) or [0]
        prev = None          # (frame_offset, logp of previous window) for stitching
        cut_from = 0
        nwin = 0
        for a in starts:
            b = min(n, a + W)
            f0 = int(round(a / (160 * self.n)))
            if skip is not None and skip(a / SR_ASR, b / SR_ASR):
                if prev is not None:
                    self._commit(prev, cut_from, None, top, topp, pblank, sub, keep_ids, topk)
                prev = None
                cut_from = f0 + ov_frames // 2
                continue
            seg = x[a:b]
            if len(seg) < 4800:
                continue
            logits = self._forward(seg)
            nwin += 1
            mx = logits.max(axis=1, keepdims=True)
            lse = mx + np.log(np.exp(logits - mx).sum(axis=1, keepdims=True))
            logp = logits - lse
            cur = (f0, logp)
            if prev is None:
                prev = cur
                cut_from = max(cut_from, f0) if cut_from > f0 else f0
                continue
            # choose the seam inside the overlap: frame where both are most surely blank
            pf0, plogp = prev
            lo = f0 + 2
            hi = min(pf0 + plogp.shape[0], f0 + logp.shape[0]) - 2
            if hi <= lo:
                seam = f0
            else:
                pa = plogp[lo - pf0:hi - pf0, self.blank]
                pb = logp[lo - f0:hi - f0, self.blank]
                sc = np.minimum(pa, pb)
                k = np.ones(5, np.float32) / 5.0
                sc = np.convolve(sc, k, mode="same")
                centre = (lo + hi) / 2.0
                sc = sc - 0.02 * np.abs(np.arange(lo, hi) - centre)
                seam = lo + int(np.argmax(sc))
            self._commit(prev, cut_from, seam, top, topp, pblank, sub, keep_ids, topk)
            cut_from = seam
            prev = cur
        if prev is not None:
            self._commit(prev, cut_from, None, top, topp, pblank, sub, keep_ids, topk)
        return {"top": top, "topp": topp, "pblank": pblank, "sub": sub, "keep_ids": keep_ids,
                "frames": T, "windows": nwin}

    def _commit(self, win, a, b, top, topp, pblank, sub, keep_ids, topk):
        f0, logp = win
        T = top.shape[0]
        lo = max(a, f0)
        hi = min(T, f0 + logp.shape[0]) if b is None else min(T, b, f0 + logp.shape[0])
        if hi <= lo:
            return
        part = logp[lo - f0:hi - f0]
        idx = np.argpartition(-part, topk - 1, axis=1)[:, :topk]
        val = np.take_along_axis(part, idx, axis=1)
        order = np.argsort(-val, axis=1)
        top[lo:hi] = np.take_along_axis(idx, order, axis=1)
        topp[lo:hi] = np.exp(np.take_along_axis(val, order, axis=1))
        pblank[lo:hi] = np.exp(part[:, self.blank])
        if keep_ids:
            sub[lo:hi] = part[:, keep_ids]

    def greedy(self, res):
        """Collapse the best path -> list of (token_string, time_s, prob)."""
        best = res["top"][:, 0]
        p = res["topp"][:, 0]
        out = []
        prev = -1
        for t in range(len(best)):
            i = int(best[t])
            if i != prev and i != self.blank:
                s = self.tokens.get(i, "")
                if s and not s.startswith("<|") and s not in ("<unk>", "<s>", "</s>"):
                    out.append((s.replace("\u2581", " "), t * FRAME + 0.0125, float(p[t])))
            prev = i
        return out


def asr_units(tokens, reader):
    """Greedy tokens -> mora list [(c, v, time, prob, token_index)] in time order."""
    text = ""
    spans = []                       # per token: (start_char, end_char)
    for s, _t, _p in tokens:
        spans.append((len(text), len(text) + len(s)))
        text += s
    if not text:
        return [], text
    text2, src = reader.rewrite_with_bias(text)
    src = np.array(src + [len(text)], np.float64)
    tb = np.array([a for a, _ in spans], np.float64)
    tt = np.array([t for _, t, _ in tokens], np.float64)
    out = []
    for c, v, pos2 in text_to_morae(text2, reader):
        i0 = int(math.floor(pos2))
        i0 = max(0, min(len(src) - 2, i0))
        pos = src[i0] + (pos2 - i0) * max(0.0, src[i0 + 1] - src[i0])
        k = int(np.searchsorted(tb, pos + 1e-9, side="right") - 1)
        k = max(0, min(len(tokens) - 1, k))
        a, b = spans[k]
        t0 = tt[k]
        t1 = tt[k + 1] if k + 1 < len(tokens) else t0 + 0.25
        t1 = min(t1, t0 + 0.6)
        frac = min(1.0, max(0.0, (pos - a) / max(1, b - a)))
        out.append((c, v, float(t0 + frac * (t1 - t0)), tokens[k][2], k))
    # times must be non-decreasing
    last = -1.0
    res = []
    for c, v, t, p, k in out:
        t = max(t, last)
        last = t
        res.append((c, v, t, p, k))
    return res, text


# =====================================================================================
# global alignment (lyrics morae  x  recognised morae)
# =====================================================================================

P_DEL = 0.6          # lyric mora without a partner
P_INS_IN = 0.5       # recognised mora skipped inside a line
P_INS_B = 0.04       # recognised mora skipped between lines
GAP_FREE = 1.2       # s of silence inside a line that costs nothing
GAP_RATE = 0.8       # cost per extra second of silence inside a line
GAP_CAP = 6.0


def global_align(lyr, asr):
    """lyr: list of (c, v, line_idx, k_in_line);  asr: list of (c, v, t, p, tok).
    Returns list of (lyric_index, asr_index, sim) pairs on the best monotonic path."""
    m, n = len(lyr), len(asr)
    if m == 0 or n == 0:
        return []
    # mora type ids + similarity table
    types = {}

    def tid(c, v):
        key = (c, v)
        if key not in types:
            types[key] = len(types)
        return types[key]

    li = np.array([tid(c, v) for c, v, _l, _k in lyr], np.int32)
    ai = np.array([tid(c, v) for c, v, _t, _p, _k in asr], np.int32)
    keys = list(types.keys())
    S = np.zeros((len(keys), len(keys)), np.float32)
    for x, a in enumerate(keys):
        for y, b in enumerate(keys):
            S[x, y] = mora_sim(a, b)
    SC = 2.0 * S - 1.0                                # score in [-1, 1]
    t = np.array([u[2] for u in asr], np.float64)
    gap = np.zeros(n, np.float64)
    gap[1:] = np.clip((np.diff(t) - GAP_FREE) * GAP_RATE, 0.0, GAP_CAP)
    c_in = np.concatenate([[0.0], np.cumsum(P_INS_IN + gap)])     # prefix sums, len n+1
    c_b = np.concatenate([[0.0], np.cumsum(np.full(n, P_INS_B))])
    first_of_line = np.array([k == 0 for _c, _v, _l, k in lyr], bool)
    H = np.empty((m + 1, n + 1), np.float32)
    B = np.zeros((m + 1, n + 1), np.uint8)             # 0 diag, 1 up, 2 left
    H[0] = -c_b
    B[0, 1:] = 2
    SC64 = SC.astype(np.float64)
    for i in range(1, m + 1):
        prev = H[i - 1].astype(np.float64)
        diag = prev[:-1] + SC64[li[i - 1], ai]
        if not first_of_line[i - 1]:
            diag = diag - gap                          # silence inside a line is expensive
        up = prev - P_DEL
        cand = up.copy()
        cand[1:] = np.maximum(up[1:], diag)
        choice = np.ones(n + 1, np.uint8)
        choice[1:][diag >= up[1:]] = 0
        boundary = (i == m) or first_of_line[i]        # row i sits between two lines
        C = c_b if boundary else c_in
        v = cand + C
        run = np.maximum.accumulate(v)
        choice[v < run] = 2                            # best predecessor is to the left
        H[i] = run - C
        B[i] = choice
    pairs = []
    i, j = m, n
    while i > 0 or j > 0:
        if i == 0:
            j -= 1
            continue
        b = B[i, j] if j > 0 else 1
        if b == 0:
            pairs.append((i - 1, j - 1, float(S[li[i - 1], ai[j - 1]])))
            i -= 1
            j -= 1
        elif b == 1:
            i -= 1
        else:
            j -= 1
    pairs.reverse()
    return pairs


# =====================================================================================
# timing
# =====================================================================================

GOOD_SIM = 0.55
SPIKE_LEAD = 0.10     # typical delay of the CTC spike after the true onset of a syllable


def _line_weight(n_morae, text):
    return max(1.0, float(n_morae)) + 1.5


def derive_line_times(lines, lyr, asr, pairs, view=""):
    """Per line: a timing candidate from the alignment path, or None.

    A candidate is "strong" when at least half of the line's morae found a good partner
    (3/4 for very short lines); "weak" candidates (>= 30 %, at least 3 exact morae) are only
    used when no view has a strong one - they still beat blind interpolation because the
    global path keeps them in order between their neighbours."""
    by_line = {}
    for li_, aj, sim in pairs:
        by_line.setdefault(lyr[li_][2], []).append((lyr[li_][3], aj, sim))
    res = [None] * len(lines)
    for ln in lines:
        i = ln["i"]
        nm = ln["n_morae"]
        ps = by_line.get(i, [])
        good = [(k, j, s) for k, j, s in ps if s >= GOOD_SIM]
        if nm == 0 or not good:
            continue
        # temporal compactness: drop outlier pairs far from the main cluster
        tg = np.array([asr[j][2] for _k, j, _s in good])
        med = float(np.median(tg))
        span_ok = max(4.0, nm * 0.9)
        good = [(k, j, s) for (k, j, s), tt_ in zip(good, tg) if abs(tt_ - med) <= span_ok]
        if not good:
            continue
        score = sum(s for _k, _j, s in good) / nm
        exact = sum(1 for _k, _j, s in good if s >= 0.99)
        need = 0.5 if nm >= 5 else 0.75
        strong = score >= need and ((nm >= 3 and exact >= 2) or (nm < 3 and exact >= nm))
        if not strong and not (score >= 0.3 and exact >= 3):
            continue
        k0, j0, _s0 = good[0]
        k1, j1, _s1 = good[-1]
        t0, t1 = asr[j0][2], asr[j1][2]
        if k1 > k0 and t1 > t0:
            dur = float(np.clip((t1 - t0) / (k1 - k0), 0.07, 0.6))
        else:
            dur = 0.22
        # first aligned (even if weak) partner before the first good one
        t_first = t0
        k_first = k0
        for k, j, s in ps:
            if k >= k0:
                break
            tj = asr[j][2]
            if t0 - tj <= (k0 - k) * 0.6 + 0.3:
                t_first, k_first = tj, k
                break
        start = t_first - k_first * min(dur, 0.35)
        end = t1 + (nm - 1 - k1) * min(dur, 0.35) + min(max(dur, 0.15), 0.5)
        pmean = float(np.mean([asr[j][3] for _k, j, _s in good]))
        conf = float(np.clip(score, 0, 1)) * (0.6 + 0.4 * pmean)
        if nm < 4:
            conf *= 0.7
        if not strong:
            conf = min(conf, 0.45)
        res[i] = {"start": start, "end": end, "conf": conf, "t_first_good": t0, "t_last_good": t1,
                  "k_first": k_first, "k_good": k0, "dur": dur, "n_good": len(good), "score": score,
                  "strong": strong, "view": view,
                  "pairs": [(k, _r(asr[j][2], 2), _r(sm, 2)) for k, j, sm in ps]}
    return res


def combine_views(cands):
    """Per line, pick one candidate from the views, then drop candidates that break the
    time order (weak before strong, lowest score first)."""
    if not cands:
        return []
    n = len(cands[0])
    out = [None] * n
    for i in range(n):
        cs = [c[i] for c in cands if c[i] is not None]
        if not cs:
            continue
        strong = [c for c in cs if c["strong"]]
        pool = strong or cs
        best = max(pool, key=lambda c: c["score"])
        for c in pool:
            if c is best:
                continue
            same = abs(0.5 * (c["t_first_good"] + c["t_last_good"])
                       - 0.5 * (best["t_first_good"] + best["t_last_good"])) < 2.5
            if same and c["k_first"] < best["k_first"] and c["score"] >= best["score"] - 0.25:
                best = c                         # same sung instance, more complete beginning
        best = dict(best)
        if len(pool) > 1 and all(abs(c["start"] - best["start"]) <= 0.6 for c in pool):
            best["conf"] = min(1.0, max(c["conf"] for c in pool) + 0.03)
        out[i] = best
    while True:
        idx = [i for i in range(n) if out[i] is not None]
        bad = None
        for a, b in zip(idx, idx[1:]):
            if out[b]["t_first_good"] <= out[a]["t_last_good"] - 0.05:
                ka = (out[a]["strong"], out[a]["score"])
                kb = (out[b]["strong"], out[b]["score"])
                bad = a if ka < kb else b
                break
        if bad is None:
            break
        out[bad] = None
    return out


def refine_starts(lines, lt, env):
    """Move matched line starts back to the vocal onset when the line begins after a pause."""
    prev_last = 0.0
    for ln in lines:
        r = lt[ln["i"]]
        if r is None:
            continue
        raw = r["start"]
        cand = None
        if env is not None and env.phrases:
            back = 0.7 + 0.45 * r["k_first"]
            cand = env.phrase_start_before(r["t_first_good"] if r["k_first"] == 0 else raw,
                                           back, prev_last + 0.05)
        if cand is not None:
            r["start"] = cand
            r["snapped"] = True
        else:
            r["start"] = max(prev_last + 0.02, raw - SPIKE_LEAD)
            r["snapped"] = False
        prev_last = r["t_last_good"]
    return lt


def spread_over_activity(n_weights, t0, t1, segs):
    """Place len(n_weights) items in [t0, t1] proportionally to their weights along the
    'voiced timeline' given by segs (list of [a, b]).  Returns list of (start, end)."""
    k = len(n_weights)
    if k == 0:
        return []
    t1 = max(t1, t0 + 0.2 * k)
    iv = []
    for a, b in segs:
        lo, hi = max(a, t0), min(b, t1)
        if hi - lo > 0.05:
            iv.append((lo, hi))
    if sum(b - a for a, b in iv) < 0.4 * k:
        iv = [(t0, t1)]                           # (almost) no detected singing: use window
    tot = sum(b - a for a, b in iv)
    w = np.array(n_weights, np.float64)
    cum = np.concatenate([[0.0], np.cumsum(w)]) / w.sum() * tot

    def at(u, right=False):
        acc = 0.0
        for a, b in iv:
            d = b - a
            if u < acc + d - 1e-9 or (right and u <= acc + d + 1e-9):
                return a + (u - acc)
            acc += d
        return iv[-1][1]

    out = []
    for q in range(k):
        s = at(cum[q])
        e = at(cum[q + 1], right=True)
        out.append((s, max(e, s + 0.05)))
    return out


def finalize(lines, sections, lt, env, duration, mode, log):
    """Fill unmatched lines, enforce ordering, build the output structures."""
    n = len(lines)
    segs = env.segments if env is not None else []
    weights = [_line_weight(ln["n_morae"], ln["text"]) for ln in lines]
    out = [None] * n
    if mode == "asr":
        matched = [i for i in range(n) if lt[i] is not None]
        for i in matched:
            out[i] = {"start": lt[i]["start"], "end": lt[i]["end"], "conf": lt[i]["conf"], "method": "asr"}
        # make matched lines consistent first
        prev_end = 0.0
        prev_start = -1.0
        for i in matched:
            o = out[i]
            o["start"] = max(o["start"], prev_start + 0.05, 0.0)
            o["end"] = max(o["end"], o["start"] + 0.2)
            prev_start = o["start"]
        for a, b in zip(matched, matched[1:]):
            if out[a]["end"] > out[b]["start"]:
                out[a]["end"] = max(out[a]["start"] + 0.05, out[b]["start"])
        # extend ends to the end of the sung phrase (bounded by the next matched start)
        for q, i in enumerate(matched):
            nxt = out[matched[q + 1]]["start"] if q + 1 < len(matched) else duration
            if env is not None and env.phrases:
                e = env.phrase_end_after(out[i]["end"], 3.0, nxt - 0.02)
                if e is not None and e > out[i]["end"]:
                    out[i]["end"] = e
            out[i]["end"] = min(out[i]["end"], max(out[i]["start"] + 0.05, nxt))
        # runs of unmatched lines
        i = 0
        while i < n:
            if out[i] is not None:
                i += 1
                continue
            j = i
            while j < n and out[j] is None:
                j += 1
            lo = out[i - 1]["end"] if i > 0 else 0.0
            if j < n:
                hi = out[j]["start"]
            else:
                hi = duration
            if i == 0 and segs:
                lo = max(lo, min(segs[0][0], hi))
            need = sum(weights[i:j]) * 0.22
            win = max(0.0, hi - lo)
            placed = spread_over_activity(weights[i:j], lo, hi, segs)
            if j >= n and i > 0 and win > 3.0 * need and not any(a < hi and b > lo for a, b in segs):
                # trailing lines with no singing detected: keep them near the last match
                placed = spread_over_activity(weights[i:j], lo, min(hi, lo + 2.0 * need), [])
            tight = win <= 2.5 * need + 1.0
            for q, (s, e) in enumerate(placed):
                out[i + q] = {"start": s, "end": e, "conf": 0.3 if tight else 0.15, "method": "interp"}
            i = j
    else:
        lo = segs[0][0] if segs else 0.04 * duration
        hi = segs[-1][1] if segs else 0.96 * duration
        placed = spread_over_activity(weights, lo, hi, segs)
        for i, (s, e) in enumerate(placed):
            out[i] = {"start": s, "end": e, "conf": 0.12 if segs else 0.03, "method": "estimate"}
    # global ordering / non-overlap / bounds
    dur = max(duration, 0.1)
    eps = 0.01
    prev_start = -1.0
    for i in range(n):
        o = out[i]
        s = min(max(o["start"], 0.0), dur)
        if s <= prev_start:
            s = prev_start + 0.05
        o["start"] = s
        prev_start = s
    if n and out[-1]["start"] > dur - eps:              # squeezed past the end: compress
        k = n - 1
        lim = dur - eps
        while k >= 0 and out[k]["start"] > lim:
            out[k]["start"] = lim
            lim -= 0.05
            k -= 1
        for i in range(1, n):
            if out[i]["start"] <= out[i - 1]["start"]:
                out[i]["start"] = out[i - 1]["start"] + 1e-3
    for i in range(n):
        nxt = out[i + 1]["start"] if i + 1 < n else dur
        e = max(out[i]["end"], out[i]["start"] + 0.05)
        out[i]["end"] = max(out[i]["start"], min(e, nxt, max(dur, out[i]["start"])))
    res_lines = []
    for ln, o in zip(lines, out):
        res_lines.append({"i": ln["i"], "section": ln["section"], "section_index": ln["section_index"],
                          "stanza": ln["stanza"], "text": ln["text"],
                          "start": _r(o["start"]), "end": _r(max(o["end"], o["start"])),
                          "conf": _r(min(1.0, max(0.0, o["conf"])), 3), "method": o["method"]})
        # per-mora times for kinetic lyrics: [mora index in the line, time of the recogniser's spike]
        # (the spike comes about SPIKE_LEAD after the true onset of the syllable)
        c = lt[ln["i"]] if ln["i"] < len(lt) else None
        if o["method"] == "asr" and c and c.get("pairs"):
            res_lines[-1]["n_morae"] = ln.get("n_morae", 0)
            res_lines[-1]["marks"] = [[int(k), float(t)] for k, t, sm in c["pairs"] if sm >= GOOD_SIM]
    # sections
    res_secs = []
    for sec in sections:
        d = {"name": sec["name"], "index": sec["index"], "start": None, "end": None,
             "first_line": sec["first_line"], "last_line": sec["last_line"]}
        if sec.get("tag") and sec["tag"] != sec["name"]:
            d["tag"] = sec["tag"]
        if sec["first_line"] is not None:
            d["start"] = res_lines[sec["first_line"]]["start"]
            d["end"] = res_lines[sec["last_line"]]["end"]
        res_secs.append(d)
    for q, d in enumerate(res_secs):                     # sections without sung lines
        if d["start"] is None:
            prev_end = 0.0
            for p in range(q - 1, -1, -1):
                if res_secs[p]["end"] is not None:
                    prev_end = res_secs[p]["end"]
                    break
            nxt_start = _r(dur)
            for p in range(q + 1, len(res_secs)):
                if res_secs[p]["start"] is not None:
                    nxt_start = res_secs[p]["start"]
                    break
            d["start"] = _r(prev_end)
            d["end"] = _r(max(prev_end, nxt_start))
    return res_lines, res_secs


# =====================================================================================
# main entry
# =====================================================================================

def align(song_path, lyrics_path, models_dir=None, *, sep_model=None, separation=True,
          use_asr=True, threads=None, verbose=False, debug=None, vocals_path=None,
          views="stem,mix"):
    """Align the lyric lines of lyrics_path to song_path.  Returns the timing dict
    (see module docstring / README).  Never raises for a decodable audio file."""
    log = Log(verbose)
    models_dir = models_dir or DEFAULT_MODELS
    view_set = set(v.strip() for v in str(views).split(",") if v.strip())
    threads = int(threads or min(4, os.cpu_count() or 1))
    t_all = time.time()

    with open(lyrics_path, encoding="utf-8-sig", errors="replace") as f:
        lines, sections = parse_lyrics(f.read())
    reader = get_reader()
    if reader.backend != "sudachi":
        log.note("kanji readings from backend '%s' (SudachiPy not available)" % reader.backend)
    lyr = []
    for ln in lines:
        ms = text_to_morae(ln["text"], reader)
        ln["n_morae"] = len(ms)
        for k, (c, v, _pos) in enumerate(ms):
            lyr.append((c, v, ln["i"], k))

    # ---- audio ---------------------------------------------------------------------
    t0 = time.time()
    stereo = ffmpeg_decode(song_path, SR_SEP, 2)
    duration = stereo.shape[1] / SR_SEP
    log.timing["decode"] = time.time() - t0
    log.info("decoded %.1f s" % duration)
    mix_db = frame_db(stereo.mean(axis=0), SR_SEP)
    mix_ref = float(np.percentile(mix_db, 95))

    # ---- vocals --------------------------------------------------------------------
    t0 = time.time()
    voc = None
    sep_name = None
    if vocals_path:
        try:
            voc = ffmpeg_decode(vocals_path, SR_SEP, 1)[0]
            sep_name = "external"
        except Exception as e:
            log.note("could not read vocals file (%s)" % type(e).__name__)
    if voc is None and separation:
        voc, sep_name = separate_vocals(stereo, SR_SEP, models_dir, sep_model, threads, log)
    separated = voc is not None
    if voc is None:
        try:
            voc = bandlimited_centre(stereo, SR_SEP)
        except Exception as e:  # pragma: no cover
            log.note("band-limiting failed (%s)" % type(e).__name__)
            voc = stereo.mean(axis=0)
    log.timing["separation"] = time.time() - t0
    log.info("vocals ready (%s) in %.1f s" % (sep_name or "band-limited", log.timing["separation"]))
    try:
        voc16 = resample(voc, SR_SEP, SR_ASR)
    except Exception as e:  # pragma: no cover
        log.note("resample failed (%s)" % type(e).__name__)
        voc16 = voc[:: int(round(SR_SEP / SR_ASR))].copy()
    env = VocalEnvelope(voc16, SR_ASR, mix_db_ref=mix_ref if separated else None, separated=separated)
    if env.silent:
        log.note("no vocals detected (vocal stem level %.0f dBFS, mix %.0f dBFS)" % (env.loud, mix_ref))

    # ---- recognition ---------------------------------------------------------------
    mode = "estimate"
    lt = [None] * len(lines)
    dbg_views = {}
    t0 = time.time()
    if not lines:
        log.note("lyrics file has no sung lines")
    elif not use_asr:
        log.note("ASR disabled by caller")
    else:
        try:
            sv = SenseVoice(os.path.join(models_dir, SENSEVOICE_DIR), threads)
        except Exception as e:
            sv = None
            log.note("no ASR model available (%s: %s)" % (type(e).__name__, str(e)[:100]))
        if sv is not None:
            try:
                reader.learn_bias([ln["text"] for ln in lines])
                # two views of the same performance: the separated stem (cleaner, but the
                # separator can eat or distort syllables) and the full mix (complete, but
                # with the band on top).  Each line takes the view that matches it better.
                views = []
                if separated and not env.silent:
                    views.append(("stem", voc16))
                if not separated or "mix" in view_set or env.silent:
                    views.append(("mix", None))
                cands = []
                for vname, x in views:
                    if x is None:
                        x = resample(stereo.mean(axis=0), SR_SEP, SR_ASR)
                    peak = float(np.max(np.abs(x))) if len(x) else 0.0
                    if peak > 1e-4:
                        x = x * min(20.0, 0.7 / peak)
                    skip = None
                    if separated and not env.silent:
                        skip = (lambda a_, b_: env.active_time(a_ - 0.5, b_ + 0.5) < 0.2)
                    res = sv.run(x, skip=skip)
                    toks = sv.greedy(res)
                    asr, asr_text = asr_units(toks, reader)
                    pairs = global_align(lyr, asr)
                    ltv = derive_line_times(lines, lyr, asr, pairs, vname)
                    nm_ = sum(1 for r in ltv if r is not None and r["strong"])
                    log.info("view %-4s: %d chars, %d morae, %d windows, %d/%d lines matched"
                             % (vname, len(toks), len(asr), res["windows"], nm_, len(lines)))
                    cands.append(ltv)
                    dbg_views[vname] = {"text": asr_text, "asr": asr, "lt": ltv}
                lt = combine_views(cands)
                lt = refine_starts(lines, lt, env if (separated and not env.silent) else None)
                matched = sum(1 for r in lt if r is not None and r["strong"])
                need = max(2, int(math.ceil(0.12 * len(lines))))
                if env.silent and separated:
                    need = max(3, int(math.ceil(0.3 * len(lines))))   # stem says "no singer"
                if matched >= need or (len(lines) <= 2 and matched >= 1 and not env.silent):
                    mode = "asr"
                else:
                    log.note("recognition hopeless: only %d of %d lines matched -> estimate mode"
                             % (matched, len(lines)))
                    lt = [None] * len(lines)
            except Exception as e:
                log.note("recognition/alignment failed (%s: %s) -> estimate mode"
                         % (type(e).__name__, str(e)[:120]))
                lt = [None] * len(lines)
                mode = "estimate"
    log.timing["asr_align"] = time.time() - t0

    res_lines, res_secs = finalize(lines, sections, lt, env, duration, mode, log)
    n_asr = sum(1 for l in res_lines if l["method"] == "asr")
    if mode == "asr" and n_asr < len(res_lines):
        log.note("%d of %d lines were not recognised and are interpolated" % (len(res_lines) - n_asr, len(res_lines)))
    if not separated and mode == "asr":
        log.note("no vocal separation: starts are not snapped to vocal onsets")
    result = {
        "duration": _r(duration),
        "lines": res_lines,
        "sections": res_secs,
        "vocal_segments": [[_r(a), _r(min(b, duration))] for a, b in env.segments],
        "quality": {
            "matched_ratio": _r(n_asr / len(res_lines), 3) if res_lines else 0.0,
            "mean_conf": _r(float(np.mean([l["conf"] for l in res_lines])), 3) if res_lines else 0.0,
            "mode": mode,
            "notes": log.notes,
            "separation": sep_name or "none",
            "reading_backend": reader.backend,
            "runtime_s": _r(time.time() - t_all, 1),
            "stage_s": {k: _r(v, 1) for k, v in log.timing.items()},
        },
    }
    if debug is not None:
        debug["views"] = dbg_views
        debug["asr_text"] = " | ".join("%s: %s" % (k, v["text"]) for k, v in dbg_views.items())
        debug["line_times"] = lt
        debug["phrases"] = env.phrases
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description="Align known Japanese lyric lines to a song (offline).")
    ap.add_argument("song")
    ap.add_argument("lyrics")
    ap.add_argument("--out", required=True, help="output JSON path")
    ap.add_argument("--models", default=None, help="models directory (default: %s)" % DEFAULT_MODELS)
    ap.add_argument("--sep", default=None, choices=sorted(SEP_MODELS), help="preferred separation model")
    ap.add_argument("--no-separation", action="store_true")
    ap.add_argument("--no-asr", action="store_true", help="force estimate mode")
    ap.add_argument("--threads", type=int, default=None)
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args(argv)
    try:
        res = align(a.song, a.lyrics, a.models, sep_model=a.sep, separation=not a.no_separation,
                    use_asr=not a.no_asr, threads=a.threads, verbose=a.verbose)
    except Exception as e:
        # last resort: still write a usable file
        dur = 0.0
        try:
            p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "default=nw=1:nk=1", a.song], stdout=subprocess.PIPE)
            dur = float(p.stdout.decode().strip() or 0.0)
        except Exception:
            pass
        try:
            with open(a.lyrics, encoding="utf-8-sig", errors="replace") as f:
                lines, sections = parse_lyrics(f.read())
        except Exception:
            lines, sections = [], []
        for ln in lines:
            ln["n_morae"] = max(1, len(ln["text"]))
        log = Log()
        log.note("FAILED (%s: %s) - timings are a blind spread" % (type(e).__name__, str(e)[:160]))
        rl, rs = finalize(lines, sections, [None] * len(lines), None, max(dur, 1.0), "estimate", log)
        res = {"duration": _r(dur), "lines": rl, "sections": rs, "vocal_segments": [],
               "quality": {"matched_ratio": 0.0, "mean_conf": 0.0, "mode": "estimate", "notes": log.notes}}
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print("align.py: " + log.notes[0], file=sys.stderr)
        return 2
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    q = res["quality"]
    print("align.py: %d lines, mode=%s, matched=%.0f%%, mean_conf=%.2f, %.1fs -> %s"
          % (len(res["lines"]), q["mode"], 100 * q["matched_ratio"], q["mean_conf"], q.get("runtime_s", 0), a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
