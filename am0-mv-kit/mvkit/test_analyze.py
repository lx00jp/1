#!/usr/bin/env python3
"""Tests for analyze.py (standard library + numpy + the ffmpeg binary).

    python3 test_analyze.py              # everything, well under a minute
    python3 test_analyze.py -k synth     # only tests whose name contains "synth"

What is tested
  1. synthetic click + bass + noise-pad tracks at 96 and 128 BPM with a loud
     "chorus" in bars 17-24 and 33-40 and a 2 s silent lead-in: tempo, beat
     positions, downbeats, sections, levels, hook
  2. one real music file, sanity only (see "Real file" below)
  3. edge cases: 5 s files, silence, long silent intro, tiny inputs, bad input
  4. extras: 4-minute track with tempo drift (grid stays locked, speed),
     tempo sweep (octave behaviour), pop-like song structures, hook near the
     end of a track, mp3 / m4a / ogg / stereo 44.1 kHz input, the CLI

Real file
  The test looks for outfoxing.mp3 in the directory "mvkit_testaudio" next to
  this file's directory (override: MVKIT_TEST_AUDIO_DIR) and tries to download
  it there with curl when it is missing.  MVKIT_TEST_AUDIO=/path/to/song.mp3
  uses your own file instead.  Without a file the test is reported as SKIP.
  The file is only ever read by a separate isolated interpreter (python -I).

Temporary WAV files are written to a new directory next to this file (or to
MVKIT_TEST_TMP) which is removed afterwards.
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import numpy as np          # noqa: E402

import analyze as A         # noqa: E402

SR = 22050
ANALYZE_PY = os.path.join(HERE, "analyze.py")
AUDIO_DIR = os.environ.get("MVKIT_TEST_AUDIO_DIR") or os.path.join(
    os.path.dirname(HERE), "mvkit_testaudio")
REAL_NAME = "outfoxing.mp3"
REAL_URLS = (
    "https://github.com/mdn/webaudio-examples/raw/main/audio-basics/outfoxing.mp3",
    "https://raw.githubusercontent.com/mdn/webaudio-examples/main/audio-basics/outfoxing.mp3",
)
# "Outfoxing the Fox" (Kevin MacLeod); its ID3 tag gives 160 BPM
REAL_SHA256 = "7f00803ccfb5be334f83e570aa58a1f7860e1fed9a5d8cec07b12d0e480c9fe7"
REAL_TAG_BPM = 160.0

MAX_BPM_ERROR = 1.5         # percent
MAX_BEAT_ERROR = 45.0       # ms (median)


class Skip(Exception):
    pass


def say(text):
    """print() that cannot fail on a console with a narrow code page."""
    enc = getattr(sys.stdout, "encoding", None) or "ascii"
    print(text.encode(enc, "backslashreplace").decode(enc))
    sys.stdout.flush()


def note(text):
    say("      " + text)


# ----------------------------------------------------------------------------
# synthetic audio
# ----------------------------------------------------------------------------

def write_wav(path, y, sr=SR, stereo=False):
    pcm = np.clip(np.round(np.asarray(y, dtype=np.float64) * 32767.0), -32768, 32767)
    pcm = pcm.astype("<i2")
    if stereo:
        pcm = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2 if stereo else 1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def _add(y, t, sig, sr):
    i = int(round(t * sr))
    if 0 <= i < len(y):
        j = min(len(y), i + len(sig))
        y[i:j] += sig[:j - i]


def _boxcar(x, n):
    """Centred moving average of odd length n (zeros outside)."""
    h = n // 2
    c = np.concatenate([[0.0], np.cumsum(np.concatenate([np.zeros(h), x, np.zeros(h)]))])
    return (c[n:] - c[:-n]) / n


class _Kit(object):
    """Tiny drum / bass sound generator."""

    def __init__(self, sr, seed):
        self.sr = sr
        self.rng = np.random.default_rng(seed)

    def burst(self, ms, decay_ms, hp=True):
        n = int(self.sr * ms / 1000.0)
        t = np.arange(n) / self.sr
        s = self.rng.standard_normal(n)
        if hp:
            s = np.diff(s, prepend=0.0)
        return s * np.exp(-t / (decay_ms / 1000.0))

    def kick(self):
        n = int(self.sr * 0.16)
        t = np.arange(n) / self.sr
        f = 45.0 + 75.0 * np.exp(-t / 0.03)
        return np.sin(2 * np.pi * np.cumsum(f) / self.sr) * np.exp(-t / 0.06)

    def tone(self, freq, length, harmonics=(1.0, 0.5, 0.25), attack=0.008, decay=0.9):
        n = int(self.sr * length)
        t = np.arange(n) / self.sr
        s = sum(a * np.sin(2 * np.pi * freq * (h + 1) * t) for h, a in enumerate(harmonics))
        return s * np.minimum(1.0, t / attack) * np.exp(-t / (length * decay))


def click_track(bpm, n_bars, loud=((17, 24), (33, 40)), lead_in=2.0, tail=0.0,
                seed=1, beat_times=None, sr=SR):
    """Click + kick/snare + bass + noise-pad track in 4/4.

    Every beat has a click (beat 1 accented), kick on 1 (strong) and 3, a
    noise "snare" on 2 and 4, a bass note per bar on 1 (softer on 3) and a
    low-passed noise pad.  The bars listed in ``loud`` (1-based, inclusive)
    are 3x louder, have extra off-beat / 16th hats and a much louder pad.
    Returns (samples, beat_times, bar_starts); both time lists include the
    end of the last bar.
    """
    kit = _Kit(sr, seed)
    T = 60.0 / bpm
    n_beats = n_bars * 4
    if beat_times is None:
        beat_times = lead_in + np.arange(n_beats + 1) * T
    beat_times = np.asarray(beat_times, dtype=np.float64)
    y = np.zeros(int(round((beat_times[-1] + tail) * sr)), dtype=np.float64)
    roots = [55.0, 43.65, 65.41, 49.0]
    is_loud = np.zeros(n_bars, dtype=bool)
    for a, b in loud:
        is_loud[a - 1:b] = True
    for bar in range(n_bars):
        g = 3.0 if is_loud[bar] else 1.0
        for q in range(4):
            k = bar * 4 + q
            t0 = beat_times[k]
            Tk = beat_times[k + 1] - beat_times[k]
            _add(y, t0, 0.10 * (1.5 if q == 0 else 1.0) * g * kit.burst(40, 8), sr)
            if q == 0:
                _add(y, t0, 0.24 * g * kit.kick(), sr)
                _add(y, t0, 0.10 * g * kit.tone(roots[bar % 4], 2 * Tk), sr)
            elif q == 2:
                _add(y, t0, 0.14 * g * kit.kick(), sr)
                _add(y, t0, 0.06 * g * kit.tone(roots[bar % 4], 2 * Tk), sr)
            else:
                _add(y, t0, 0.07 * g * kit.burst(120, 35, hp=False), sr)
            if is_loud[bar]:
                _add(y, t0 + Tk / 2, 0.06 * g * kit.burst(30, 6), sr)
                _add(y, t0 + Tk / 4, 0.025 * g * kit.burst(20, 5), sr)
                _add(y, t0 + 3 * Tk / 4, 0.025 * g * kit.burst(20, 5), sr)
    pad = kit.rng.standard_normal(len(y))
    k = np.hanning(31)
    pad = np.convolve(pad, k / k.sum(), mode="same")
    gain = np.zeros(len(y))
    for bar in range(n_bars):
        a = int(round(beat_times[bar * 4] * sr))
        b = int(round(beat_times[bar * 4 + 4] * sr))
        gain[a:b] = 0.09 if is_loud[bar] else 0.02
    y += pad * _boxcar(gain, 441)
    peak = np.abs(y).max()
    if peak > 0.95:
        y *= 0.95 / peak
    return y.astype(np.float32), beat_times, beat_times[0:n_beats + 1:4]


def pop_track(bpm, plan, lead_in=0.5, seed=2, sr=SR):
    """Pop-like arrangement.  plan = [(name, n_bars, gain_db, density)].

    density 0: bass + chords only (no drums), 1: plus kick / snare / hats,
    2: plus 16th hats and a brighter chord layer.
    Returns (samples, [first bar index of each part], bar length in s).
    """
    kit = _Kit(sr, seed)
    T = 60.0 / bpm
    n_bars = sum(p[1] for p in plan)
    y = np.zeros(int((lead_in + n_bars * 4 * T + 1.5) * sr))
    chords = [(110.0, 220.0, 277.2, 329.6), (87.3, 174.6, 220.0, 261.6),
              (130.8, 261.6, 329.6, 392.0), (98.0, 196.0, 246.9, 293.7)]
    harm = (1.0, 0.5, 0.33, 0.25)
    bar = 0
    first_bars = []
    for _, nb, gain_db, dens in plan:
        g = 10.0 ** (gain_db / 20.0)
        first_bars.append(bar)
        for _ in range(nb):
            ch = chords[bar % 4]
            for q in range(4):
                t0 = lead_in + (bar * 4 + q) * T
                if dens >= 1:
                    if q in (0, 2):
                        _add(y, t0, 0.30 * g * kit.kick(), sr)
                    else:
                        _add(y, t0, 0.10 * g * kit.burst(120, 35, hp=False), sr)
                    _add(y, t0, 0.02 * g * kit.burst(30, 6), sr)
                    _add(y, t0 + T / 2, 0.015 * g * kit.burst(30, 6), sr)
                if q == 0:
                    _add(y, t0, 0.12 * g * kit.tone(ch[0] / 2, 4 * T, harm, 0.01, 0.7), sr)
                    for f in ch[1:]:
                        _add(y, t0, 0.04 * g * kit.tone(f, 4 * T, harm, 0.01, 0.7), sr)
                if dens >= 2:
                    _add(y, t0 + T / 4, 0.01 * g * kit.burst(20, 5), sr)
                    _add(y, t0 + 3 * T / 4, 0.01 * g * kit.burst(20, 5), sr)
                    for f in ch[1:]:
                        _add(y, t0, 0.03 * g * kit.tone(f * 2, T, harm, 0.01, 0.7), sr)
            bar += 1
    y += 0.001 * kit.rng.standard_normal(len(y))
    y *= 0.9 / np.abs(y).max()
    return y.astype(np.float32), first_bars, 4 * T


def drifting_grid(bpm_at, n_beats, lead_in=2.0):
    """Beat times for a time-varying tempo bpm_at(t)."""
    t = [lead_in]
    for _ in range(n_beats):
        t.append(t[-1] + 60.0 / bpm_at(t[-1]))
    return np.array(t)


# ----------------------------------------------------------------------------
# measuring and checking
# ----------------------------------------------------------------------------

def beat_errors(beats, true_beats, extend=True):
    """Signed error (s) of each detected beat to the nearest true beat.

    With ``extend`` the true grid is continued on both sides with its median
    interval, so beats extrapolated through a silent lead-in are judged too:
    this is "the true grid modulo a constant phase of whole beats".  Without
    it only detected beats inside the true range are used (drifting tempo).
    """
    tb = np.asarray(true_beats, dtype=np.float64)
    b = np.asarray(beats, dtype=np.float64)
    if extend:
        T = float(np.median(np.diff(tb)))
        lo = tb[0] - np.arange(int(tb[0] / T) + 2, 0, -1) * T
        hi = tb[-1] + np.arange(1, int(max(0.0, b[-1] - tb[-1]) / T) + 3) * T
        tb = np.concatenate([lo, tb, hi])
    else:
        b = b[(b >= tb[0] - 1e-9) & (b <= tb[-1] + 1e-9)]
    idx = np.clip(np.searchsorted(tb, b), 1, len(tb) - 1)
    e1 = b - tb[idx - 1]
    e2 = b - tb[idx]
    return np.where(np.abs(e1) < np.abs(e2), e1, e2)


def error_text(err):
    ms = 1000.0 * np.asarray(err)
    return "median |err| %.1f ms, mean %+.1f ms, max |err| %.1f ms (%d beats)" % (
        np.median(np.abs(ms)), ms.mean(), np.abs(ms).max(), len(ms))


def sections_text(r):
    return " | ".join("%.2f-%.2f %s(%d)" % (s["start"], s["end"], s["level"], s["n_bars"])
                      for s in r["sections"])


def level_at(r, t):
    for s in r["sections"]:
        if s["start"] <= t < s["end"]:
            return s["level"]
    return r["sections"][-1]["level"]


KEYS = ("duration", "sr", "bpm", "beat_period", "confident", "confidence", "first_sound",
        "last_sound", "silent", "beats", "downbeats", "bars", "sections", "hook")


def check_result(r, hinted=False):
    """Invariants that must hold for every analysis result."""
    for k in KEYS:
        assert k in r, "missing key %r" % k
    dur = r["duration"]
    assert isinstance(dur, float) and dur > 0.0
    assert r["sr"] == 22050
    assert isinstance(r["confident"], bool) and isinstance(r["silent"], bool)
    assert 0.0 <= r["confidence"] <= 1.0
    period = r["beat_period"]
    if r["confident"]:
        assert hinted or 70.0 * 0.95 <= r["bpm"] <= 180.0 * 1.05, "bpm %r out of range" % r["bpm"]
        assert not r["silent"]
    else:
        assert r["bpm"] == 100.0 and abs(period - 0.6) < 1e-9, "fallback must be 100 BPM"
    assert abs(period - 60.0 / r["bpm"]) < 1e-4
    assert 0.0 <= r["first_sound"] <= r["last_sound"] <= dur

    b = r["beats"]
    assert len(b) >= 1 and all(isinstance(t, float) for t in b)
    assert all(t1 > t0 for t0, t1 in zip(b, b[1:])), "beats are not strictly increasing"
    assert b[0] >= 0.0 and b[-1] <= dur, "beat outside the track"
    assert b[0] < 1.1 * period + 1e-6, "beats do not start at the beginning of the track"
    assert dur - b[-1] < 1.1 * period + 1e-6, "beats do not reach the end of the track"
    assert all(0.75 * period < t1 - t0 < 1.25 * period for t0, t1 in zip(b, b[1:])), \
        "irregular beat grid"

    d = r["downbeats"]
    assert len(d) >= 1
    pos = {t: i for i, t in enumerate(b)}
    idx = [pos[t] for t in d]                       # KeyError: downbeat is not a beat
    assert idx[0] < 4 and idx == list(range(idx[0], len(b), 4)), "downbeats are not every 4th beat"

    bars = r["bars"]
    assert len(bars) == len(d) - 1
    for i, bar in enumerate(bars):
        assert bar["start"] == d[i] and bar["end"] == d[i + 1]
        assert 0.0 <= bar["energy"] <= 1.0
    if any(bar["energy"] > 0 for bar in bars):
        assert max(bar["energy"] for bar in bars) == 1.0

    s = r["sections"]
    bar_starts = set(bar["start"] for bar in bars)
    assert len(s) >= 1 and s[0]["start"] == 0.0 and s[-1]["end"] == dur, \
        "sections do not cover the track"
    for i, sec in enumerate(s):
        assert sec["end"] > sec["start"]
        assert sec["level"] in ("low", "mid", "high")
        assert sec["n_bars"] == sum(1 for bar in bars if sec["start"] <= bar["start"] < sec["end"])
        if i:
            assert sec["start"] == s[i - 1]["end"], "gap or overlap between sections"
            assert sec["start"] in bar_starts, "section boundary is not a bar start"
        if 0 < i < len(s) - 1:
            assert sec["n_bars"] >= 4, "inner section shorter than 4 bars"
    assert sum(sec["n_bars"] for sec in s) == len(bars)

    h = r["hook"]
    assert 0.0 <= h["start"] < h["end"] <= dur, "hook outside the track"
    assert abs((h["end"] - h["start"]) - min(24.0, dur)) < 1e-3, "hook is not 24 s long"
    if dur > 24.0 and any(bar["start"] + 24.0 <= dur for bar in bars):
        assert h["start"] in bar_starts, "hook does not start on a bar start"

    assert json.loads(A.dumps(r)) == r, "JSON round trip changed the result"


def run_cli(args, isolated=False, timeout=300):
    cmd = [sys.executable] + (["-I"] if isolated else []) + [ANALYZE_PY] + list(args)
    p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


# ----------------------------------------------------------------------------
# 1. synthetic tracks
# ----------------------------------------------------------------------------

def _synthetic(tmp, bpm, n_bars):
    loud = ((17, 24), (33, 40))
    y, true_beats, bar_starts = click_track(bpm, n_bars, loud=loud, lead_in=2.0)
    path = os.path.join(tmp, "synth_%d.wav" % bpm)
    write_wav(path, y)
    t0 = time.perf_counter()
    r = A.analyze(path)
    dt = time.perf_counter() - t0
    check_result(r)
    bar = 4 * 60.0 / bpm
    bpm_err = 100.0 * (r["bpm"] / bpm - 1.0)
    err = beat_errors(r["beats"], true_beats)
    note("%.2f s of audio, %d bars; decode + analysis %.2f s" % (r["duration"], n_bars, dt))
    note("bpm %.3f (true %.3f, error %+.3f %%), confidence %.2f" % (
        r["bpm"], bpm, bpm_err, r["confidence"]))
    note("beats: " + error_text(err))
    note("downbeats: first %.3f s, true bar starts %.3f + k * %.3f s" % (
        r["downbeats"][0], bar_starts[0], bar))
    note("sections: " + sections_text(r))
    note("hook %.3f-%.3f s; loud blocks start at %.3f and %.3f s" % (
        r["hook"]["start"], r["hook"]["end"], bar_starts[16], bar_starts[32]))

    assert r["confident"]
    assert abs(bpm_err) < MAX_BPM_ERROR, "bpm error %.3f %%" % bpm_err
    assert 1000 * np.median(np.abs(err)) < MAX_BEAT_ERROR, "median beat error too large"
    assert abs(r["duration"] - len(y) / float(SR)) < 1e-3
    assert abs(r["first_sound"] - 2.0) < 0.05, "first_sound %.3f" % r["first_sound"]
    assert abs(r["last_sound"] - r["duration"]) < 0.5
    inside = [t for t in r["beats"] if true_beats[0] - 0.1 <= t <= true_beats[-1] + 0.1]
    assert abs(len(inside) - len(true_beats)) <= 1, "missing or extra beats"
    derr = beat_errors(r["downbeats"], bar_starts)
    assert 1000 * np.median(np.abs(derr)) < MAX_BEAT_ERROR, "downbeats are not on the bar starts"

    for a, b in loud:
        lo, hi = bar_starts[a - 1], bar_starts[b]
        overlap = sum(max(0.0, min(s["end"], hi) - max(s["start"], lo))
                      for s in r["sections"] if s["level"] == "high")
        assert overlap > 0, "no 'high' section overlaps the loud block at %.1f s" % lo
        assert overlap >= 0.5 * (hi - lo), "loud block at %.1f s is mostly not 'high'" % lo
    for a, b in ((1, 16), (25, 32)):                 # the quiet stretches are not "high"
        mid = 0.5 * (bar_starts[a - 1] + bar_starts[b])
        assert level_at(r, mid) != "high", "quiet bars %d-%d are labelled 'high'" % (a, b)
    energy = np.array([bb["energy"] for bb in r["bars"]])
    mids = np.array([0.5 * (bb["start"] + bb["end"]) for bb in r["bars"]])
    in_loud = np.zeros(len(mids), dtype=bool)
    for a, b in loud:
        in_loud |= (mids > bar_starts[a - 1]) & (mids < bar_starts[b])
    assert energy[in_loud].mean() > 2.0 * energy[~in_loud].mean(), "bar energy does not follow"
    dist = min(abs(r["hook"]["start"] - bar_starts[a - 1]) for a, _ in loud)
    assert dist <= bar, "hook starts %.2f s away from a loud block" % dist
    return {"bpm_err": bpm_err, "median_ms": 1000 * float(np.median(np.abs(err))),
            "max_ms": 1000 * float(np.abs(err).max())}


def test_synthetic_96bpm(tmp):
    # 42 bars = 107 s: bars 33-40 do not fit into 90 s at 96 BPM
    return _synthetic(tmp, 96.0, 42)


def test_synthetic_128bpm(tmp):
    return _synthetic(tmp, 128.0, 46)


# ----------------------------------------------------------------------------
# 2. real music file (sanity only)
# ----------------------------------------------------------------------------

def _download(curl, url, dest):
    part = dest + ".part"
    cmd = [curl, "-fsSL", "--proto", "=https", "--proto-redir", "=https",
           "--max-time", "120", "-o", part, url]
    why = ""
    try:
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=150)
        if p.returncode != 0:
            last = p.stderr.decode("utf-8", "replace").strip().splitlines()[-1:]
            why = "curl exit code %d %s" % (p.returncode, " ".join(last))
        elif not os.path.isfile(part) or os.path.getsize(part) < 100000:
            why = "download is too small to be the song"
    except (OSError, subprocess.TimeoutExpired) as exc:
        why = str(exc)
    if why:
        try:
            os.remove(part)
        except OSError:
            pass
        return False, why
    os.replace(part, dest)
    return True, ""


def _find_real_file():
    given = os.environ.get("MVKIT_TEST_AUDIO")
    if given:
        if not os.path.isfile(given):
            raise Skip("MVKIT_TEST_AUDIO does not point to a file")
        return given, "given with MVKIT_TEST_AUDIO"
    path = os.path.join(AUDIO_DIR, REAL_NAME)
    if os.path.isfile(path) and os.path.getsize(path) >= 100000:
        return path, "found in " + AUDIO_DIR
    curl = shutil.which("curl")
    if curl is None:
        raise Skip("no real music file in %s and curl is not installed" % AUDIO_DIR)
    os.makedirs(AUDIO_DIR, exist_ok=True)
    reasons = []
    for url in REAL_URLS:
        ok, why = _download(curl, url, path)
        if ok:
            return path, "downloaded from " + url
        reasons.append("%s: %s" % (url, why))
    raise Skip("no real music file could be downloaded (" + "; ".join(reasons) + ")")


_TIMING = r"""
import hashlib, json, sys, time
sys.path.insert(0, sys.argv[1])
import analyze
with open(sys.argv[2], "rb") as fh:
    digest = hashlib.sha256(fh.read()).hexdigest()
best = None
for _ in range(3):
    t0 = time.perf_counter(); y = analyze.decode(sys.argv[2])
    t1 = time.perf_counter(); r = analyze.analyze_samples(y)
    t2 = time.perf_counter()
    if best is None or t2 - t0 < best[0] + best[1]:
        best = (t1 - t0, t2 - t1)
print(json.dumps({"sha256": digest, "decode": best[0], "analysis": best[1]}))
"""


def test_real_file(tmp):
    path, origin = _find_real_file()
    note("file: %s (%s)" % (os.path.basename(path), origin))
    out = os.path.join(tmp, "real.json")
    t0 = time.perf_counter()
    code, _, err = run_cli([path, "--out", out], isolated=True)
    wall = time.perf_counter() - t0
    if code != 0 and "No module named" in err and "numpy" in err:
        raise Skip("numpy cannot be imported by an isolated interpreter (python -I)")
    assert code == 0, "analyze.py failed with exit code %d: %s" % (code, err.strip()[-400:])
    with open(out, encoding="utf-8") as fh:
        r = json.load(fh)
    check_result(r)

    p = subprocess.run([sys.executable, "-I", "-c", _TIMING, HERE, path],
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       timeout=600)
    assert p.returncode == 0, p.stderr.decode("utf-8", "replace")[-400:]
    timing = json.loads(p.stdout.decode("utf-8"))
    note("%.2f s of audio; CLI wall time %.2f s (python start + decode + analysis + JSON);"
         % (r["duration"], wall))
    note("in-process best of 3: ffmpeg decode %.2f s + analysis %.2f s" % (
        timing["decode"], timing["analysis"]))
    ibi = np.diff(r["beats"])
    note("bpm %.3f, beat_period %.5f s, confident %s (confidence %.2f)" % (
        r["bpm"], r["beat_period"], r["confident"], r["confidence"]))
    note("%d beats %.3f ... %.3f s, intervals %.3f-%.3f s; first downbeat %.3f s; %d bars" % (
        len(r["beats"]), r["beats"][0], r["beats"][-1], ibi.min(), ibi.max(),
        r["downbeats"][0], len(r["bars"])))
    note("first_sound %.3f s, last_sound %.3f s" % (r["first_sound"], r["last_sound"]))
    note("sections: " + sections_text(r))
    note("hook %.3f-%.3f s" % (r["hook"]["start"], r["hook"]["end"]))

    assert 70.0 <= r["bpm"] <= 180.0, "implausible bpm %r" % r["bpm"]
    assert wall < 20.0
    known = timing["sha256"] == REAL_SHA256
    if known:
        # sanity against the file's own BPM tag, octave errors allowed
        ratio = r["bpm"] / REAL_TAG_BPM
        note("the file's ID3 tag says %.0f BPM -> detected / tag = %.3f" % (REAL_TAG_BPM, ratio))
        assert r["confident"], "a real song with drums should give a confident tempo"
        assert min(abs(ratio / k - 1.0) for k in (0.5, 1.0)) < 0.02, \
            "bpm %.2f is neither the tagged tempo nor half of it" % r["bpm"]
        assert abs(r["duration"] - 97.44) < 0.2

        # the same file with the tagged tempo as a hint: twice as many beats on the same grid
        out2 = os.path.join(tmp, "real_hint.json")
        code, _, err = run_cli([path, "--out", out2, "--bpm-hint", "%g" % REAL_TAG_BPM],
                               isolated=True)
        assert code == 0, "analyze.py --bpm-hint failed: %s" % err.strip()[-400:]
        with open(out2, encoding="utf-8") as fh:
            r2 = json.load(fh)
        check_result(r2, hinted=True)
        slow, fast = sorted((np.array(r["beats"]), np.array(r2["beats"])), key=len)
        gap = np.array([np.abs(fast - t).min() for t in slow])
        note("with --bpm-hint %g: bpm %.3f, %d beats; the two grids differ by median %.1f ms, "
             "90th percentile %.1f ms, max %.1f ms" % (
                 REAL_TAG_BPM, r2["bpm"], len(r2["beats"]), 1000 * np.median(gap),
                 1000 * np.percentile(gap, 90), 1000 * gap.max()))
        note("  sections: " + sections_text(r2))
        note("  hook %.3f-%.3f s, first downbeat %.3f s" % (
            r2["hook"]["start"], r2["hook"]["end"], r2["downbeats"][0]))
        assert abs(r2["bpm"] / REAL_TAG_BPM - 1.0) < 0.02
        assert 1000 * np.median(gap) < 20.0, "half- and full-tempo grids disagree"
    return {"bpm": r["bpm"], "wall": wall, "decode": timing["decode"],
            "analysis": timing["analysis"], "known": known}


# ----------------------------------------------------------------------------
# 3. edge cases
# ----------------------------------------------------------------------------

def test_edge_short_5s(tmp):
    # 5 s of music
    y, true_beats, _ = click_track(120.0, 3, loud=(), lead_in=0.0)
    y = y[:5 * SR]
    path = os.path.join(tmp, "short_music.wav")
    write_wav(path, y)
    r = A.analyze(path)
    check_result(r)
    note("5 s of 120 BPM music: bpm %.2f, confident %s (confidence %.2f), %d beats, %d bars, "
         "sections: %s" % (r["bpm"], r["confident"], r["confidence"], len(r["beats"]),
                           len(r["bars"]), sections_text(r)))
    assert abs(r["duration"] - 5.0) < 1e-3
    assert r["hook"] == {"start": 0.0, "end": r["duration"]}
    if r["confident"]:
        assert abs(r["bpm"] / 120.0 - 1.0) < 0.03
        err = beat_errors(r["beats"], true_beats[true_beats <= 5.0])
        note("beats: " + error_text(err))
        assert 1000 * np.median(np.abs(err)) < MAX_BEAT_ERROR

    # 5 s without any rhythm: a steady tone with a fade in / out
    t = np.arange(5 * SR) / float(SR)
    tone = 0.3 * np.sin(2 * np.pi * 440.0 * t) * np.minimum(1.0, np.minimum(t, 5.0 - t) / 0.5)
    path = os.path.join(tmp, "short_tone.wav")
    write_wav(path, tone)
    r = A.analyze(path)
    check_result(r)
    note("5 s steady tone: bpm %.2f, confident %s, beats %s ..." % (
        r["bpm"], r["confident"], r["beats"][:3]))
    assert not r["confident"] and r["bpm"] == 100.0, "a steady tone has no tempo"
    assert not r["silent"]


def test_edge_silence_10s(tmp):
    hiss = 1e-4 * np.random.default_rng(5).standard_normal(10 * SR)
    for name, y in (("digital silence", np.zeros(10 * SR)), ("noise at -80 dBFS", hiss)):
        path = os.path.join(tmp, "silence.wav")
        write_wav(path, y)
        r = A.analyze(path)
        check_result(r)
        note("10 s %s: bpm %.1f, confident %s, silent %s, %d beats, sections: %s, hook %s" % (
            name, r["bpm"], r["confident"], r["silent"], len(r["beats"]), sections_text(r),
            r["hook"]))
        assert r["silent"] and not r["confident"]
        assert r["bpm"] == 100.0 and r["beat_period"] == 0.6
        assert r["duration"] == 10.0
        assert r["first_sound"] == 0.0 and r["last_sound"] == 10.0
        assert np.allclose(r["beats"], np.arange(17) * 0.6, atol=1e-6), "expected a plain grid"
        assert r["downbeats"] == r["beats"][0::4]
        if name == "digital silence":
            assert all(bar["energy"] == 0.0 for bar in r["bars"])
        assert len(r["sections"]) == 1 and r["sections"][0]["level"] == "low"
        assert r["hook"] == {"start": 0.0, "end": 10.0}


def test_edge_long_silent_intro(tmp):
    bpm = 92.0
    y, true_beats, bar_starts = click_track(bpm, 24, loud=((9, 16),), lead_in=14.0)
    path = os.path.join(tmp, "intro.wav")
    write_wav(path, y)
    r = A.analyze(path)
    check_result(r)
    err = beat_errors(r["beats"], true_beats)
    note("14 s of silence, then 24 bars at 92 BPM: bpm %.3f, first_sound %.3f s" % (
        r["bpm"], r["first_sound"]))
    note("beats: " + error_text(err))
    note("sections: " + sections_text(r))
    note("hook %.3f-%.3f s (loud block starts at %.3f s)" % (
        r["hook"]["start"], r["hook"]["end"], bar_starts[8]))
    assert r["confident"] and abs(r["bpm"] / bpm - 1.0) < MAX_BPM_ERROR / 100.0
    assert abs(r["first_sound"] - 14.0) < 0.05
    assert 1000 * np.median(np.abs(err)) < MAX_BEAT_ERROR
    assert r["beats"][0] < r["beat_period"], "the grid must be extrapolated back to the start"
    bar = 4 * 60.0 / bpm
    assert any(abs(s["start"] - 14.0) <= bar for s in r["sections"][1:]), \
        "no section boundary where the music starts"
    assert level_at(r, 7.0) == "low"
    assert abs(r["hook"]["start"] - bar_starts[8]) <= bar


def test_edge_tiny_inputs(tmp):
    rng = np.random.default_rng(3)
    for n in (256, 257, 1000, SR // 2, int(1.5 * SR), int(2.5 * SR), 3 * SR):
        y = (0.1 * rng.standard_normal(n)).astype(np.float32)
        r = A.analyze_samples(y)
        check_result(r)
        assert abs(r["duration"] - n / float(SR)) < 1e-4
        assert r["hook"] == {"start": 0.0, "end": r["duration"]}
    note("256 samples (12 ms) ... 3 s of noise via analyze_samples(): results well formed")
    for n in (1, 31, 255):
        try:
            A.analyze_samples(np.zeros(n, dtype=np.float32))
        except ValueError:
            pass
        else:
            raise AssertionError("%d samples were accepted" % n)
    note("fewer than 256 samples -> ValueError (the CLI exits with status 2)")
    y = (0.1 * rng.standard_normal(SR // 2)).astype(np.float32)
    path = os.path.join(tmp, "half_second.wav")
    write_wav(path, y)
    r = A.analyze(path)
    check_result(r)
    note("0.5 s WAV through ffmpeg: duration %.3f s, bpm %.1f, confident %s, beats %s" % (
        r["duration"], r["bpm"], r["confident"], r["beats"]))
    assert not r["confident"]

    # a single loud click in otherwise silent audio, and 20 s of white noise
    y = np.zeros(8 * SR, dtype=np.float32)
    y[3 * SR:3 * SR + 50] = 0.8
    r = A.analyze_samples(y)
    check_result(r)
    note("one click in 8 s of silence: confident %s, first_sound %.3f, last_sound %.3f" % (
        r["confident"], r["first_sound"], r["last_sound"]))
    assert not r["confident"] and abs(r["first_sound"] - 3.0) < 0.03
    r = A.analyze_samples((0.1 * rng.standard_normal(20 * SR)).astype(np.float32))
    check_result(r)
    note("20 s of white noise: confident %s (confidence %.3f), bpm %.1f  [informational]" % (
        r["confident"], r["confidence"], r["bpm"]))


def test_edge_bad_input(tmp):
    for bad in ((), "song.mp3"):
        try:
            A.analyze_samples(np.zeros(0, dtype=np.float32)) if bad == () else \
                A.analyze(os.path.join(tmp, "does_not_exist.mp3"))
        except (ValueError, FileNotFoundError):
            pass
        else:
            raise AssertionError("bad input was accepted")
    path = os.path.join(tmp, "not_audio.mp3")
    with open(path, "w") as fh:
        fh.write("this is not an audio file\n" * 50)
    try:
        A.analyze(path)
    except RuntimeError as exc:
        note("text file named .mp3 -> RuntimeError: %s" % str(exc)[:90].replace(tmp, "<tmp>"))
    else:
        raise AssertionError("a text file was accepted as audio")
    note("empty array -> ValueError, missing file -> FileNotFoundError")


# ----------------------------------------------------------------------------
# 4. extras
# ----------------------------------------------------------------------------

def test_four_minutes_drift(tmp):
    """Four minutes with a slow +-0.8 % tempo drift: the grid must stay locked."""
    def bpm_at(t):
        return 117.3 * (1.0 + 0.008 * math.sin(2 * math.pi * t / 60.0))

    true_beats = drifting_grid(bpm_at, 468)
    y, true_beats, _ = click_track(117.3, 117, loud=((17, 32), (49, 64), (81, 96)),
                                   beat_times=true_beats)
    path = os.path.join(tmp, "four_minutes.wav")
    write_wav(path, y)
    t0 = time.perf_counter()
    r = A.analyze(path)
    dt = time.perf_counter() - t0
    check_result(r)
    err = beat_errors(r["beats"], true_beats, extend=False)
    inside = [t for t in r["beats"] if true_beats[0] - 0.1 <= t <= true_beats[-1] + 0.1]
    note("%.1f s of audio with tempo 117.3 BPM +-0.8 %% (period 60 s): decode + analysis %.2f s"
         % (r["duration"], dt))
    note("bpm %.3f (mean true tempo %.3f)" % (
        r["bpm"], 60.0 * (len(true_beats) - 1) / (true_beats[-1] - true_beats[0])))
    note("beats: " + error_text(err))
    assert r["confident"]
    assert len(inside) == len(true_beats), "the grid lost or gained a beat (%d vs %d)" % (
        len(inside), len(true_beats))
    assert 1000 * np.abs(err).max() < MAX_BEAT_ERROR, "the grid does not stay locked"
    assert dt < 20.0, "too slow: %.1f s" % dt
    return {"seconds": dt, "audio": r["duration"], "max_ms": 1000 * float(np.abs(err).max())}


def test_tempo_sweep(tmp):
    """Constant tempi over the search range; fast tempi may come out halved."""
    rows = []
    for bpm in (72.0, 84.0, 100.0, 112.0, 124.0, 138.0, 150.0, 165.0, 178.0):
        n_bars = int(45.0 * bpm / 240.0)
        y, true_beats, _ = click_track(bpm, n_bars, loud=((9, 12),), lead_in=1.0)
        r = A.analyze_samples(y)
        check_result(r)
        ratio = r["bpm"] / bpm
        err = beat_errors(r["beats"], true_beats)
        rows.append("%.0f->%.2f" % (bpm, r["bpm"]))
        assert r["confident"]
        allowed = (1.0,) if bpm < 145.0 else (1.0, 0.5)
        assert min(abs(ratio / k - 1.0) for k in allowed) < MAX_BPM_ERROR / 100.0, \
            "true %.1f BPM detected as %.2f" % (bpm, r["bpm"])
        assert 1000 * np.median(np.abs(err)) < MAX_BEAT_ERROR, \
            "beats are off the grid at %.0f BPM" % bpm
    note("true -> detected BPM: " + ", ".join(rows))
    note("(above about 155 BPM the 110-BPM prior makes half tempo the expected answer)")

    rows = []
    for bpm, hint in ((165.0, 165.0), (178.0, 172.0), (190.0, 190.0), (60.0, 62.0)):
        n_bars = int(45.0 * bpm / 240.0)
        y, true_beats, _ = click_track(bpm, n_bars, loud=((9, 12),), lead_in=1.0)
        r = A.analyze_samples(y, bpm_hint=hint)
        check_result(r, hinted=True)
        err = beat_errors(r["beats"], true_beats)
        rows.append("%.0f (hint %.0f)->%.2f" % (bpm, hint, r["bpm"]))
        assert r["confident"] and abs(r["bpm"] / bpm - 1.0) < MAX_BPM_ERROR / 100.0, \
            "true %.1f BPM with hint %.0f detected as %.2f" % (bpm, hint, r["bpm"])
        assert 1000 * np.median(np.abs(err)) < MAX_BEAT_ERROR
    note("with bpm_hint: " + ", ".join(rows))
    try:
        A.analyze_samples(y, bpm_hint=1000.0)
    except ValueError:
        pass
    else:
        raise AssertionError("an absurd bpm_hint was accepted")


def _pop(tmp, name, bpm, plan):
    y, first_bars, bar = pop_track(bpm, plan)
    r = A.analyze_samples(y)
    check_result(r)
    lead = 0.5
    truth = [lead + b * bar for b in first_bars]
    names = [p[0] for p in plan]
    found = [s["start"] for s in r["sections"][1:]]
    note("%s, %.0f BPM, parts: %s" % (name, bpm, ", ".join(
        "%s %.1f s (%+d dB)" % (p[0], t, p[2]) for p, t in zip(plan, truth))))
    note("bpm %.2f; sections: %s" % (r["bpm"], sections_text(r)))
    note("hook %.2f-%.2f s" % (r["hook"]["start"], r["hook"]["end"]))
    assert abs(r["bpm"] / bpm - 1.0) < MAX_BPM_ERROR / 100.0
    derr = beat_errors(r["downbeats"], lead + np.arange(sum(p[1] for p in plan) + 1) * bar)
    assert 1000 * np.median(np.abs(derr)) < MAX_BEAT_ERROR, "downbeats are not on the bar starts"
    for t, part in zip(truth[1:], names[1:]):
        assert any(abs(t - f) <= bar + 0.05 for f in found), \
            "no section boundary within one bar of the %s at %.1f s" % (part, t)
    assert len(found) <= len(truth) - 1 + 2, "too many sections"
    for i, (part, nb, _, _) in enumerate(plan):
        level = level_at(r, truth[i] + 0.5 * nb * bar)
        if part == "chorus":
            assert level == "high", "chorus at %.1f s is '%s'" % (truth[i], level)
        else:
            assert level != "high", "%s at %.1f s is 'high'" % (part, truth[i])
    chorus = [t for t, part in zip(truth, names) if part == "chorus"]
    assert min(abs(r["hook"]["start"] - t) for t in chorus) <= bar, "hook is not at a chorus"


def test_pop_structure(tmp):
    """Verse / chorus arrangements with moderate level differences."""
    _pop(tmp, "clear contrast", 124.0, [
        ("intro", 4, -10, 0), ("verse", 8, -4, 1), ("chorus", 8, 0, 2), ("verse", 8, -4, 1),
        ("chorus", 8, 0, 2), ("bridge", 4, -7, 0), ("chorus", 8, 0, 2), ("outro", 4, -9, 0)])
    _pop(tmp, "same instruments, chorus only 3 dB louder", 110.0, [
        ("intro", 4, -6, 1), ("verse", 8, -3, 1), ("chorus", 8, 0, 1), ("verse", 8, -3, 1),
        ("chorus", 8, 0, 1), ("outro", 4, -6, 1)])


def test_hook_near_end(tmp):
    """The loudest part is the last 15 s: the hook must still fit into the track."""
    bpm = 128.0
    y, _, bar_starts = click_track(bpm, 32, loud=((25, 32),), lead_in=1.0)
    r = A.analyze_samples(y)
    check_result(r)
    h = r["hook"]
    overlap = min(h["end"], bar_starts[32]) - max(h["start"], bar_starts[24])
    note("track %.2f s, loud block %.2f-%.2f s; sections: %s" % (
        r["duration"], bar_starts[24], bar_starts[32], sections_text(r)))
    note("hook %.3f-%.3f s (covers %.1f s of the loud block)" % (h["start"], h["end"], overlap))
    assert h["end"] <= r["duration"] and abs(h["end"] - h["start"] - 24.0) < 1e-3
    assert overlap >= bar_starts[32] - bar_starts[24] - 2 * 240.0 / bpm, \
        "hook misses most of the loud ending"


def test_formats(tmp):
    """mp3 / m4a / ogg and stereo 44.1 kHz WAV decode to the same beats."""
    bpm = 104.0
    y, true_beats, _ = click_track(bpm, 12, loud=((5, 8),), lead_in=1.0, sr=44100)
    wav = os.path.join(tmp, "stereo44.wav")
    write_wav(wav, y, sr=44100, stereo=True)
    ffmpeg = shutil.which(os.environ.get("FFMPEG_BINARY") or "ffmpeg")
    variants = [("wav 44.1 kHz stereo", wav)]
    for ext, codec in (("mp3", ["-c:a", "libmp3lame", "-b:a", "160k"]),
                       ("m4a", ["-c:a", "aac", "-b:a", "160k"]),
                       ("ogg", ["-c:a", "libvorbis", "-q:a", "5"])):
        out = os.path.join(tmp, "enc." + ext)
        p = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                            "-i", wav] + codec + [out],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if p.returncode == 0 and os.path.isfile(out):
            variants.append((ext, out))
        else:
            note("%s: this ffmpeg cannot encode it - not tested" % ext)
    for name, path in variants:
        r = A.analyze(path)
        check_result(r)
        err = beat_errors(r["beats"], true_beats)
        note("%-19s bpm %.3f, duration %.3f s, %s" % (name + ":", r["bpm"], r["duration"],
                                                      error_text(err)))
        assert abs(r["bpm"] / bpm - 1.0) < MAX_BPM_ERROR / 100.0
        assert 1000 * np.median(np.abs(err)) < MAX_BEAT_ERROR


def test_cli(tmp):
    y, _, _ = click_track(100.0, 12, loud=((5, 8),), lead_in=0.5)
    name = "cli song.wav"
    try:                                   # non-ASCII file names must work too
        with open(os.path.join(tmp, "\u30c6\u30b9\u30c8 \u66f2.txt"), "w"):
            pass
        name = "\u30c6\u30b9\u30c8 \u66f2.wav"
    except (OSError, UnicodeError):
        note("this file system cannot store non-ASCII names - using an ASCII name")
    path = os.path.join(tmp, name)
    write_wav(path, y)
    out = os.path.join(tmp, "cli out.json")

    code, stdout, stderr = run_cli([path, "--out", out])
    assert code == 0, "exit code %d: %s" % (code, stderr[-300:])
    assert stdout == "" and "bpm" in stderr, "with --out only a summary line goes to stderr"
    with open(out, encoding="utf-8") as fh:
        text = fh.read()
    r = json.loads(text)
    check_result(r)
    assert list(r.keys()) == list(KEYS)
    assert abs(r["bpm"] - 100.0) < 1.5
    note("python analyze.py SONG --out FILE -> exit 0, stderr: " + stderr.strip())

    code, stdout, stderr = run_cli([path])
    assert code == 0 and json.loads(stdout) == r, "JSON on stdout differs from --out"
    assert r == A.analyze(path), "CLI and analyze() disagree"
    note("without --out the same JSON is printed to stdout (%d bytes)" % len(stdout))

    missing = os.path.join(tmp, "nope.mp3")
    code, stdout, stderr = run_cli([missing, "--out", os.path.join(tmp, "nope.json")])
    assert code == 2 and "Traceback" not in stderr and "error" in stderr
    assert not os.path.exists(os.path.join(tmp, "nope.json"))
    code, stdout, stderr = run_cli([ANALYZE_PY])            # a Python file is not audio
    assert code == 2 and "Traceback" not in stderr and stdout == ""
    code, stdout, stderr = run_cli([path, "--out", os.path.join(tmp, "no", "such", "dir.json")])
    assert code == 2 and "Traceback" not in stderr
    code, stdout, stderr = run_cli([])
    assert code == 2 and "usage" in stderr.lower()
    note("missing file / not audio / unwritable --out / no arguments -> exit 2, no traceback")


# ----------------------------------------------------------------------------

TESTS = [
    ("synthetic_96bpm", test_synthetic_96bpm),
    ("synthetic_128bpm", test_synthetic_128bpm),
    ("real_file", test_real_file),
    ("edge_short_5s", test_edge_short_5s),
    ("edge_silence_10s", test_edge_silence_10s),
    ("edge_long_silent_intro", test_edge_long_silent_intro),
    ("edge_tiny_inputs", test_edge_tiny_inputs),
    ("edge_bad_input", test_edge_bad_input),
    ("four_minutes_drift", test_four_minutes_drift),
    ("tempo_sweep", test_tempo_sweep),
    ("pop_structure", test_pop_structure),
    ("hook_near_end", test_hook_near_end),
    ("formats", test_formats),
    ("cli", test_cli),
]


def _make_tmp():
    given = os.environ.get("MVKIT_TEST_TMP")
    if given:
        os.makedirs(given, exist_ok=True)
        return tempfile.mkdtemp(prefix="test_analyze_", dir=given)
    try:
        return tempfile.mkdtemp(prefix="_test_analyze_tmp_", dir=HERE)
    except OSError:
        return tempfile.mkdtemp(prefix="test_analyze_")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tests for analyze.py")
    ap.add_argument("-k", metavar="TEXT", default="",
                    help="only run tests whose name contains TEXT")
    args = ap.parse_args(argv)
    ffmpeg = shutil.which(os.environ.get("FFMPEG_BINARY") or "ffmpeg")
    if ffmpeg is None:
        print("ffmpeg was not found on PATH - the tests need it")
        return 2
    banner = subprocess.run([ffmpeg, "-version"], stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
    say("python %s, numpy %s, %s" % (
        sys.version.split()[0], np.__version__,
        " ".join(banner.decode("ascii", "replace").splitlines()[:1])[:60]))
    tmp = _make_tmp()
    passed, failed, skipped, info = [], [], [], {}
    t_all = time.perf_counter()
    try:
        for name, fn in TESTS:
            if args.k not in name:
                continue
            say(name)
            t0 = time.perf_counter()
            try:
                info[name] = fn(tmp)
            except Skip as exc:
                skipped.append(name)
                say("  SKIP  %s: %s" % (name, exc))
                continue
            except AssertionError as exc:
                failed.append(name)
                where = traceback.extract_tb(sys.exc_info()[2])[-1]
                say("  FAIL  %s: %s (line %d: %s)" % (name, exc, where.lineno, where.line))
                continue
            except Exception as exc:                # a crash is a failure, keep going
                failed.append(name)
                say(traceback.format_exc())
                say("  FAIL  %s: %s: %s" % (name, type(exc).__name__, exc))
                continue
            passed.append(name)
            say("  ok    %s (%.1f s)" % (name, time.perf_counter() - t0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("-" * 72)
    for name in ("synthetic_96bpm", "synthetic_128bpm"):
        if info.get(name):
            print("%-17s bpm error %+.3f %%, median beat error %.1f ms, max %.1f ms" % (
                name, info[name]["bpm_err"], info[name]["median_ms"], info[name]["max_ms"]))
    if info.get("real_file"):
        i = info["real_file"]
        print("%-17s bpm %.3f, CLI %.2f s (decode %.2f s + analysis %.2f s in-process)" % (
            "real_file", i["bpm"], i["wall"], i["decode"], i["analysis"]))
    if info.get("four_minutes_drift"):
        i = info["four_minutes_drift"]
        print("%-17s %.0f s of audio in %.2f s, max beat error %.1f ms" % (
            "four_minutes", i["audio"], i["seconds"], i["max_ms"]))
    print("%d passed, %d failed, %d skipped in %.1f s" % (
        len(passed), len(failed), len(skipped), time.perf_counter() - t_all))
    if skipped:
        print("skipped: " + ", ".join(skipped))
    if failed:
        print("FAILED: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
