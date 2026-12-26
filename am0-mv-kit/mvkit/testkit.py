#!/usr/bin/env python3
"""testkit.py - builds synthetic "songs" with known line timings for testing align.py.

There is no real Japanese song with ground-truth line times in this sandbox, so this
module builds proxies:

  * each lyric line is synthesised with Open JTalk (Ubuntu packages open-jtalk,
    open-jtalk-mecab-naist-jdic, hts-voice-nitech-jp-atr503-m001); leading/trailing
    silence is cut using the phoneme trace, so the true voice onset is known exactly;
  * lines are placed at known times, optionally time-stretched / pitch-shifted /
    given vibrato+echo (ffmpeg rubberband) to imitate sustained singing;
  * a numpy "band" (drums + bass + chord pad + arpeggio in the vocal range) is mixed
    underneath with the vocal a few dB above the bed;
  * "hsing" variants are actually SUNG by the HMM voice: the phoneme durations are forced
    onto a note grid (short consonants, vowels sustained, last note of the line held) with
    hts_engine -vp, the generated F0 is replaced by a melody (pentatonic random walk with
    portamento and vibrato) and the result is vocoded with SPTK (excite | mlsadf).
    Needs the Ubuntu packages htsengine and sptk in addition to open-jtalk.

Nothing here is used by align.py itself.

CLI:  python3 testkit.py OUTDIR [--variants clean,music,sung,...]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import wave

import numpy as np

SR = 44100
OJT_DIC = "/var/lib/mecab/dic/open-jtalk/naist-jdic"
OJT_VOICE = "/usr/share/hts-voice/nitech-jp-atr503-m001/nitech_jp_atr503_m001.htsvoice"

# --- original test lyric (plain everyday Japanese, written for this test) ----------
CHORUS = [
    "走れ 走れ 風より速く",
    "君の待つ場所まで",
    "笑って泣いてまた笑って",
    "明日を迎えに行こう",
]
SONG = [
    ("Intro", []),
    ("Verse 1", [
        "朝の光が窓をたたく",
        "眠い目をこすって歩き出す",
        "駅までの道はいつもと同じ",
        "だけど今日は少し違う気がした",
    ]),
    ("Pre-Chorus", [
        "ポケットの中の小さな約束",
        "忘れないように握りしめた",
    ]),
    ("Chorus", CHORUS),
    ("Verse 2", [
        "夕暮れの町に灯りがともる",
        "帰り道の猫があくびをする",
        "言えなかった言葉を数えて",
        "空に浮かぶ月を見上げた",
    ]),
    ("Chorus", CHORUS),
    ("Bridge", [
        "遠回りしてもいいよ",
        "ゆっくりでもかまわない",
    ]),
    ("Chorus", CHORUS),
    ("Outro", [
        "ラララ 明日も晴れるかな",
    ]),
]


def have_open_jtalk() -> bool:
    return bool(shutil.which("open_jtalk")) and os.path.isdir(OJT_DIC) and os.path.isfile(OJT_VOICE)


def read_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        raw = w.readframes(w.getnframes())
    assert sw == 2, sw
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch)
    return x, sr


def write_wav(path, x, sr=SR):
    x = np.asarray(x, dtype=np.float32)
    x = np.clip(x, -1.0, 1.0)
    pcm = (x * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1 if pcm.ndim == 1 else pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def tts_line(text: str, rate: float = 1.0, halftone: float = 0.0, workdir: str | None = None):
    """Synthesise one line.  Returns (mono float32 @48k with silences trimmed, sr)."""
    own = workdir is None
    workdir = workdir or tempfile.mkdtemp(prefix="ojt_")
    try:
        txt = os.path.join(workdir, "in.txt")
        wav = os.path.join(workdir, "out.wav")
        trace = os.path.join(workdir, "out.trace")
        with open(txt, "w", encoding="utf-8") as f:
            f.write(text.replace(" ", "、") + "\n")
        cmd = ["open_jtalk", "-x", OJT_DIC, "-m", OJT_VOICE, "-ow", wav, "-ot", trace,
               "-r", f"{rate:.3f}", "-fm", f"{halftone:.2f}", txt]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, sr = read_wav(wav)
        # phoneme trace: "<start> <end> a^b-PH+c=d/..." in 100 ns units
        first = last = None
        in_lab = False
        with open(trace, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if ln.startswith("[Output label]"):
                    in_lab = True
                    continue
                if in_lab:
                    m = re.match(r"^(\d+) (\d+) [^-]*-([^+]+)\+", ln)
                    if not m:
                        if ln.strip() == "":
                            in_lab = False
                        continue
                    s, e, ph = int(m.group(1)) * 1e-7, int(m.group(2)) * 1e-7, m.group(3)
                    if ph not in ("sil",):
                        if first is None:
                            first = s
                        last = e
        if first is None:
            first, last = 0.0, len(x) / sr
        a = max(0, int((first - 0.005) * sr))
        b = min(len(x), int((last + 0.03) * sr))
        return x[a:b].copy(), sr
    finally:
        if own:
            shutil.rmtree(workdir, ignore_errors=True)


def ffmpeg_fx(x, sr, af: str, out_sr: int = SR):
    """Run a mono signal through an ffmpeg audio filter chain; returns float32 @out_sr."""
    cmd = ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
           "-af", af, "-f", "f32le", "-ar", str(out_sr), "-ac", "1", "pipe:1"]
    p = subprocess.run(cmd, input=np.asarray(x, dtype="<f4").tobytes(), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, check=True)
    return np.frombuffer(p.stdout, dtype="<f4").copy()


def onset_of(x, sr, thresh_db=-35.0):
    """First sample where the short-time level exceeds thresh (relative to peak RMS)."""
    hop = int(sr * 0.005)
    n = len(x) // hop
    if n <= 0:
        return 0.0
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    ref = np.max(rms)
    idx = np.nonzero(20 * np.log10(rms / ref + 1e-9) > thresh_db)[0]
    return float(idx[0] * hop / sr) if len(idx) else 0.0


def end_of(x, sr, thresh_db=-35.0):
    hop = int(sr * 0.005)
    n = len(x) // hop
    if n <= 0:
        return len(x) / sr
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    ref = np.max(rms)
    idx = np.nonzero(20 * np.log10(rms / ref + 1e-9) > thresh_db)[0]
    return float((idx[-1] + 1) * hop / sr) if len(idx) else len(x) / sr



# --- HMM "singing": forced durations + imposed melody -----------------------------------

SPTK_BIN = "/usr/libexec/sptk/bin"
_VOWELS = set("aiueoAIUEO")
_SCALE = [0, 2, 4, 7, 9]          # major pentatonic


def have_hsing() -> bool:
    return (have_open_jtalk() and bool(shutil.which("hts_engine"))
            and os.path.isfile(os.path.join(SPTK_BIN, "mlsadf")) and os.path.isfile(os.path.join(SPTK_BIN, "excite")))


def ojt_labels(text: str, workdir: str):
    """Full-context labels with phoneme times from Open JTalk: [(start_s, end_s, label, phone)]."""
    txt = os.path.join(workdir, "lab_in.txt")
    wav = os.path.join(workdir, "lab_out.wav")
    trace = os.path.join(workdir, "lab_out.trace")
    with open(txt, "w", encoding="utf-8") as f:
        f.write(text.replace(" ", "、") + "\n")
    subprocess.run(["open_jtalk", "-x", OJT_DIC, "-m", OJT_VOICE, "-ow", wav, "-ot", trace, txt],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    labs = []
    in_lab = False
    with open(trace, encoding="utf-8", errors="replace") as f:
        for ln in f:
            if ln.startswith("[Output label]"):
                in_lab = True
                continue
            if in_lab:
                m = re.match(r"^(\d+) (\d+) (\S+)", ln)
                if not m:
                    if ln.strip() == "":
                        in_lab = False
                    continue
                ph = re.search(r"-([^+]+)\+", m.group(3)).group(1)
                labs.append((int(m.group(1)) * 1e-7, int(m.group(2)) * 1e-7, m.group(3), ph))
    return labs


def _pick_scale_note(rng, cur, lo, hi):
    """Random walk on the pentatonic scale between MIDI lo..hi."""
    notes = [n for n in range(lo, hi + 1) if (n % 12) in _SCALE]
    if cur is None:
        return int(rng.choice(notes[len(notes) // 3: 2 * len(notes) // 3 + 1]))
    k = int(np.argmin([abs(n - cur) for n in notes]))
    k = int(np.clip(k + rng.choice([-2, -1, -1, 0, 0, 1, 1, 2]), 0, len(notes) - 1))
    return notes[k]


def hsing_line(text: str, sing_dur: float, rng, midi_lo: int = 52, midi_hi: int = 64,
               warp: float = 1.0, workdir: str | None = None, hold_last: float = 3.0):
    """Sing one line with the HMM voice.  Returns (mono float32 @SR, info dict).

    sing_dur  target duration of the sung line in seconds (after warp)
    warp      >1 raises formants+pitch together (resampling), e.g. 1.18 for a female-like voice
    """
    own = workdir is None
    workdir = workdir or tempfile.mkdtemp(prefix="hs_")
    try:
        labs = ojt_labels(text, workdir)
        body = [l for l in labs if l[3] != "sil"]
        # group phonemes into notes
        notes = []          # each: {"ph": [indices into body], "kind": note|cl|pau}
        pend = []
        for k, (_s, _e, _lab, ph) in enumerate(body):
            if ph == "pau":
                if pend:
                    notes.append({"ph": pend, "kind": "cl"})
                    pend = []
                notes.append({"ph": [k], "kind": "pau"})
            elif ph == "cl":
                if pend:
                    notes.append({"ph": pend, "kind": "cl"})
                    pend = []
                notes.append({"ph": [k], "kind": "cl"})
            elif ph in _VOWELS or ph == "N":
                notes.append({"ph": pend + [k], "kind": "note"})
                pend = []
            else:
                pend.append(k)
        if pend:
            notes.append({"ph": pend, "kind": "cl"})
        sung = [n for n in notes if n["kind"] == "note"]
        if not sung:
            raise RuntimeError("no singable mora in %r" % text)
        # durations (in pre-warp seconds = final seconds * warp)
        tgt = sing_dur * warp
        fixed = 0.0
        for n in notes:
            if n["kind"] == "pau":
                n["dur"] = float(rng.uniform(0.12, 0.25)) * warp
                fixed += n["dur"]
            elif n["kind"] == "cl":
                n["dur"] = float(np.clip(sum(body[k][1] - body[k][0] for k in n["ph"]), 0.05, 0.12)) * warp
                fixed += n["dur"]
        w = np.array([float(rng.choice([1.0, 1.0, 1.0, 1.0, 2.0])) for _ in sung])
        w[-1] = hold_last * float(rng.uniform(0.8, 1.2))
        for q, n in enumerate(notes):                  # a note before a pause is held a bit
            if n["kind"] == "pau" and q > 0 and notes[q - 1]["kind"] == "note":
                w[sung.index(notes[q - 1])] = max(w[sung.index(notes[q - 1])], 1.8)
        nd = np.maximum(0.13 * warp, w / w.sum() * max(tgt - fixed, 0.16 * len(sung) * warp))
        for n, d in zip(sung, nd):
            n["dur"] = float(d)
        # label timing
        lead = 0.25 * warp
        t = lead
        lab_out = [(0.0, lead, labs[0][2])]
        pitch_ev = []       # (start_time, midi or None)
        cur = None
        for n in notes:
            ks = n["ph"]
            if n["kind"] == "note":
                cons = ks[:-1]
                cd = [float(np.clip(body[k][1] - body[k][0], 0.03, 0.11)) * warp for k in cons]
                vd = max(0.07 * warp, n["dur"] - sum(cd))
                cur = _pick_scale_note(rng, cur, midi_lo, midi_hi)
                pitch_ev.append((t, cur, n["dur"]))
                for k, d in zip(cons, cd):
                    lab_out.append((t, t + d, body[k][2]))
                    t += d
                lab_out.append((t, t + vd, body[ks[-1]][2]))
                t += vd
            else:
                per = n["dur"] / len(ks)
                for k in ks:
                    lab_out.append((t, t + per, body[k][2]))
                    t += per
        total_voiced_end = t
        lab_out.append((t, t + 0.3 * warp, labs[-1][2]))
        lab_path = os.path.join(workdir, "sing.lab")
        with open(lab_path, "w") as f:
            for s_, e_, lab in lab_out:
                f.write("%d %d %s\n" % (round(s_ * 1e7 / 50000) * 50000, round(e_ * 1e7 / 50000) * 50000, lab))
        mgc_p = os.path.join(workdir, "sing.mgc")
        lf0_p = os.path.join(workdir, "sing.lf0")
        subprocess.run(["hts_engine", "-m", OJT_VOICE, "-vp", "-om", mgc_p, "-of", lf0_p, lab_path],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        lf0 = np.fromfile(lf0_p, dtype=np.float32)
        nfr = len(lf0)
        ft = np.arange(nfr) * 0.005
        voiced = lf0 > 0
        # melody contour (semitones), portamento + vibrato
        st = np.zeros(nfr)
        vib = np.zeros(nfr)
        first = pitch_ev[0][1]
        st[:] = first
        for (ts, midi, nd_) in pitch_ev:
            a = int(ts / 0.005)
            st[a:] = midi
            b = min(nfr, int((ts + nd_) / 0.005))
            if nd_ > 0.32 * warp and b > a:
                tt = ft[a:b] - ts
                depth = np.clip((tt - 0.16 * warp) / (0.25 * warp), 0.0, 1.0) * float(rng.uniform(0.35, 0.7))
                vib[a:b] = depth * np.sin(2 * np.pi * (5.6 / warp) * tt + float(rng.uniform(0, 6.28)))
        # one-pole smoothing (tau ~ 35 ms) for note transitions
        alpha = 1.0 - math.exp(-0.005 / (0.035 * warp))
        sm = np.empty(nfr)
        acc = st[0]
        for k in range(nfr):
            acc += alpha * (st[k] - acc)
            sm[k] = acc
        semis = sm + vib + 0.08 * np.sin(2 * np.pi * 0.7 * ft)
        f0 = 440.0 * 2.0 ** ((semis - 69.0) / 12.0) / warp
        pitch = np.where(voiced, 48000.0 / f0, 0.0).astype(np.float32)
        pit_p = os.path.join(workdir, "sing.pitch")
        pitch.tofile(pit_p)
        raw_p = os.path.join(workdir, "sing.f32")
        with open(raw_p, "wb") as fo:
            p1 = subprocess.Popen([os.path.join(SPTK_BIN, "excite"), "-p", "240", pit_p], stdout=subprocess.PIPE)
            p2 = subprocess.Popen([os.path.join(SPTK_BIN, "mlsadf"), "-m", "34", "-a", "0.55", "-p", "240", mgc_p],
                                  stdin=p1.stdout, stdout=fo)
            p1.stdout.close()
            p2.communicate()
            p1.wait()
        y = np.fromfile(raw_p, dtype=np.float32) / 32768.0
        y = y[int(max(0.0, lead - 0.05 * warp) * 48000): int((total_voiced_end + 0.12 * warp) * 48000)]
        af = "asetrate=%d,aresample=%d" % (int(round(48000 * warp)), SR) if abs(warp - 1.0) > 1e-3 else "aresample=%d" % SR
        y = ffmpeg_fx(y, 48000, af + ",aecho=0.8:0.7:70|140:0.2|0.1")
        info = {"n_notes": len(sung), "midi": [m for _t, m, _d in pitch_ev], "dur": len(y) / SR}
        return y, info
    finally:
        if own:
            shutil.rmtree(workdir, ignore_errors=True)


# --- synthetic band -------------------------------------------------------------------

def _env_exp(n, sr, tau):
    return np.exp(-np.arange(n) / (tau * sr)).astype(np.float32)


def _onepole_lp(x, sr, fc):
    # simple one-pole low-pass (vectorised with lfilter-free recursion via cumulative trick is
    # unstable; a short python loop over blocks would be slow) -> use FFT brickwall-ish filter
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / sr)
    H = 1.0 / np.sqrt(1.0 + (f / fc) ** 4)
    return np.fft.irfft(X * H, n=len(x)).astype(np.float32)


def make_band(duration: float, sr: int = SR, bpm: float = 120.0, seed: int = 0):
    """Drums + bass + chord pad + arpeggio.  Returns stereo float32 (n, 2), un-normalised."""
    rng = np.random.default_rng(seed)
    n = int(duration * sr)
    beat = 60.0 / bpm
    t = np.arange(n) / sr
    L = np.zeros(n, np.float32)
    R = np.zeros(n, np.float32)

    def add(buf, start, sig, gain=1.0):
        a = int(start * sr)
        if a >= n:
            return
        b = min(n, a + len(sig))
        buf[a:b] += gain * sig[: b - a]

    # drums
    kick_n = int(0.25 * sr)
    kt = np.arange(kick_n) / sr
    kick = (np.sin(2 * np.pi * (45 * kt + 60 * 0.05 * (1 - np.exp(-kt / 0.05)))) * np.exp(-kt / 0.09)).astype(np.float32)
    sn_n = int(0.2 * sr)
    snare = (rng.standard_normal(sn_n).astype(np.float32) * _env_exp(sn_n, sr, 0.05) * 0.7
             + np.sin(2 * np.pi * 190 * np.arange(sn_n) / sr).astype(np.float32) * _env_exp(sn_n, sr, 0.03) * 0.5)
    hh_n = int(0.05 * sr)
    hh = rng.standard_normal(hh_n).astype(np.float32) * _env_exp(hh_n, sr, 0.012)
    hh = hh - _onepole_lp(hh, sr, 6000)
    nbeats = int(duration / beat) + 1
    for b in range(nbeats):
        bt = b * beat
        if b % 4 in (0, 2):
            add(L, bt, kick, 0.9); add(R, bt, kick, 0.9)
        if b % 4 == 2 and (b // 4) % 2 == 1:
            add(L, bt + beat * 0.5, kick, 0.6); add(R, bt + beat * 0.5, kick, 0.6)
        if b % 4 in (1, 3):
            add(L, bt, snare, 0.55); add(R, bt, snare, 0.55)
        for k in range(2):
            add(L, bt + k * beat / 2, hh, 0.22); add(R, bt + k * beat / 2, hh, 0.30)

    # chords: 4-bar loop  (C  G  Am  F) with a variant every other loop
    prog = [(0, [0, 4, 7]), (7, [0, 4, 7]), (9, [0, 3, 7]), (5, [0, 4, 7]),
            (0, [0, 4, 7]), (4, [0, 3, 7]), (5, [0, 4, 7]), (7, [0, 4, 7])]
    bar = 4 * beat
    nbars = int(duration / bar) + 1
    pad = np.zeros(n, np.float32)
    pad2 = np.zeros(n, np.float32)
    bass = np.zeros(n, np.float32)
    arp = np.zeros(n, np.float32)
    for bi in range(nbars):
        root, ivs = prog[bi % len(prog)]
        a = int(bi * bar * sr)
        b = min(n, int((bi + 1) * bar * sr))
        if a >= n:
            break
        tt = np.arange(b - a) / sr
        env = np.minimum(1.0, tt / 0.08) * np.minimum(1.0, (tt[-1] - tt) / 0.1 + 0.05)
        for iv in ivs:
            f0 = 261.63 * 2 ** ((root + iv) / 12.0)
            if f0 > 390:
                f0 /= 2
            for det, buf in ((0.997, pad), (1.004, pad2)):
                ph = 2 * np.pi * f0 * det * tt
                s = np.zeros_like(tt)
                for h in range(1, 9):       # saw-ish, rolled-off
                    s += np.sin(h * ph + h) / (h ** 1.3)
                buf[a:b] += (s * env).astype(np.float32) * 0.12
        # bass: root eighth notes
        fb = 65.41 * 2 ** (root / 12.0)
        for k in range(8):
            ns = int(k * beat / 2 * sr)
            ne = min(b - a, ns + int(beat / 2 * 0.9 * sr))
            if ns >= b - a:
                break
            bt_ = np.arange(ne - ns) / sr
            note = (np.sin(2 * np.pi * fb * bt_) + 0.4 * np.sin(4 * np.pi * fb * bt_) + 0.2 * np.sin(6 * np.pi * fb * bt_))
            note *= np.minimum(1.0, bt_ / 0.005) * np.exp(-bt_ / 0.35)
            bass[a + ns:a + ne] += note.astype(np.float32) * 0.5
        # arpeggio in the vocal range (plucky), 16ths on some bars
        if (bi // 2) % 2 == 1 or bi % 8 >= 6:
            seq = [0, 1, 2, 1, 0, 2, 1, 2] * 2
            for k, ci in enumerate(seq):
                f0 = 523.25 * 2 ** ((root + ivs[ci]) / 12.0)
                ns = int(k * beat / 4 * sr)
                ne = min(b - a, ns + int(0.22 * sr))
                if ns >= b - a:
                    break
                at = np.arange(ne - ns) / sr
                note = (np.sin(2 * np.pi * f0 * at) + 0.5 * np.sin(4 * np.pi * f0 * at) + 0.25 * np.sin(6 * np.pi * f0 * at))
                note *= np.minimum(1.0, at / 0.003) * np.exp(-at / 0.09)
                arp[a + ns:a + ne] += note.astype(np.float32) * 0.16
    L += pad * 1.0 + pad2 * 0.35 + bass * 0.8 + arp * 0.6
    R += pad2 * 1.0 + pad * 0.35 + bass * 0.8 + arp * 1.0
    # gentle master envelope: fade in/out
    fade = np.minimum(1.0, np.minimum(t / 0.5, (duration - t) / 1.5)).clip(0, 1).astype(np.float32)
    return np.stack([L * fade, R * fade], axis=1)


# --- song assembly ----------------------------------------------------------------------

def lyric_lines(song=SONG):
    """Flat list of (section, text)."""
    out = []
    for sec, lines in song:
        for t in lines:
            out.append((sec, t))
    return out


def lyrics_text(song=SONG, with_cues=True, drop=()):
    """Lyrics file text.  drop = set of flat line indices to leave out (ad-lib test)."""
    parts = []
    i = 0
    for si, (sec, lines) in enumerate(song):
        blk = [f"[{sec}]"]
        if with_cues and sec == "Bridge":
            blk.append("(breath)")
        for t in lines:
            if i not in drop:
                if with_cues and i == 0:
                    blk.append(t + " (softly)")
                else:
                    blk.append(t)
            i += 1
        if with_cues and sec == "Outro":
            blk.append("(soft laugh)")
        parts.append("\n".join(blk))
    return "\n\n".join(parts) + "\n"


def build_song(outdir: str, variant: str = "music", seed: int = 0, vocal_db: float = 4.5,
               skip_audio=(), bpm: float = 120.0, name: str | None = None, extra_audio=()):
    """Build one test song.

    variant:
      clean        natural-rate TTS only, no music
      music        natural-rate TTS + band
      sung         TTS stretched to fill the bar, pitch-shifted per line, vibrato + echo, + band
      sung_clean   same as sung without band
      hsing        HMM voice actually singing a melody (forced durations, imposed F0), + band
      hsing_clean  same without band
      hsing_f      like hsing, female-like (formants and pitch raised 18 %), A3-A4, + band
      hsing_hi     like hsing_f but higher (E4-E5) - hard for recognisers, + band
      inst         band only (no vocals)
    skip_audio:  flat line indices that are in the lyrics but NOT sung.
    extra_audio: list of (after_line_index, text) ad-libs that are sung but are not in the lyrics.

    Writes <name>.wav, <name>.vocals.wav, <name>.gt.json (name defaults to variant).
    """
    os.makedirs(outdir, exist_ok=True)
    name = name or variant
    rng = np.random.default_rng(seed + 17)
    beat = 60.0 / bpm
    bar = 4 * beat
    kind = variant.replace("_clean", "")
    with_band = not variant.endswith("_clean") and variant != "clean"
    # schedule: 2 bars per line, section gaps of 1-2 bars, 4 bar intro, break before last chorus
    t = 4 * bar
    sched = []
    li = 0
    chorus_count = 0
    extra = {}
    for after, text in extra_audio:
        extra.setdefault(after, []).append(text)
    for sec, lines in SONG:
        if not lines:
            continue
        if sec == "Chorus":
            chorus_count += 1
            if chorus_count == 3:
                t += 3 * bar
        for text in lines:
            slot = 2 * bar
            jit = float(rng.uniform(-0.25, 0.35))
            sched.append({"i": li, "section": sec, "text": text, "slot_start": t, "slot": slot, "jit": jit})
            t += slot
            for tx in extra.get(li, []):
                sched.append({"i": None, "section": sec, "text": tx, "slot_start": t, "slot": slot,
                              "jit": float(rng.uniform(-0.2, 0.3))})
                t += slot
            li += 1
        t += bar if sec in ("Verse 1", "Verse 2", "Bridge") else 2 * bar
    total = t + 2 * bar
    n = int(total * SR)
    voc = np.zeros(n, np.float32)
    gt_lines = []
    adlibs = []
    tmp = tempfile.mkdtemp(prefix="ojt_")
    prev_end = 0.0
    try:
        cache = {}
        for s in sched:
            if kind == "inst" or (s["i"] is not None and s["i"] in skip_audio):
                gt_lines.append({"i": s["i"], "section": s["section"], "text": s["text"], "start": None, "end": None})
                continue
            if kind.startswith("hsing"):
                chorus = s["section"] == "Chorus"
                if kind == "hsing":
                    lo, hi, warp = 50, 62, 1.0
                elif kind == "hsing_f":
                    lo, hi, warp = 57, 69, 1.18
                else:
                    lo, hi, warp = 64, 76, 1.22
                if chorus:
                    lo, hi = lo + 3, hi + 3
                y, _info = hsing_line(s["text"], s["slot"] * float(rng.uniform(0.72, 0.92)), rng,
                                      midi_lo=lo, midi_hi=hi, warp=warp, workdir=tmp)
            elif kind == "sung":
                # different key / speed per line; chorus repeats differ from each other
                semis = float(rng.choice([2.0, 3.0, 4.0, 5.0, 7.0]))
                key = (s["text"], 0.85)
                if key not in cache:
                    cache[key] = tts_line(s["text"], rate=0.85, workdir=tmp)
                x, sr = cache[key]
                dur = len(x) / sr
                target = s["slot"] * float(rng.uniform(0.72, 0.9))
                stretch = float(np.clip(target / dur, 1.15, 2.3))
                af = (f"rubberband=tempo={1.0 / stretch:.4f}:pitch={2 ** (semis / 12.0):.4f},"
                      f"vibrato=f=5.6:d=0.35,aecho=0.8:0.7:70|140:0.22|0.12")
                y = ffmpeg_fx(x, sr, af)
            else:
                key = (s["text"], 1.0)
                if key not in cache:
                    cache[key] = tts_line(s["text"], rate=1.0, workdir=tmp)
                x, sr = cache[key]
                y = ffmpeg_fx(x, sr, "anull")
            on = onset_of(y, SR)
            en = end_of(y, SR, thresh_db=-30.0)
            y = y[int(on * SR):]
            pk = float(np.max(np.abs(y))) if len(y) else 0.0
            if pk > 0:
                y = y / pk * 0.5
            start = max(s["slot_start"] + s["jit"], prev_end + 0.25)
            a = int(start * SR)
            b = min(n, a + len(y))
            voc[a:b] += y[: b - a]
            prev_end = start + (en - on)
            rec = {"i": s["i"], "section": s["section"], "text": s["text"],
                   "start": round(start, 3), "end": round(prev_end, 3)}
            if s["i"] is None:
                adlibs.append(rec)
            else:
                gt_lines.append(rec)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # levels
    act = np.abs(voc) > 1e-4
    vrms = float(np.sqrt(np.mean(voc[act] ** 2))) if act.any() else 0.0
    if vrms > 0:
        voc *= 0.12 / vrms
    stereo_v = np.stack([voc, voc], axis=1)
    if not with_band:
        mix = stereo_v
    else:
        band = make_band(total, SR, bpm=bpm, seed=seed)
        brms = float(np.sqrt(np.mean(band ** 2)))
        band *= (0.12 / 10 ** (vocal_db / 20.0)) / brms
        mix = band if kind == "inst" else band + stereo_v
    peak = float(np.max(np.abs(mix))) if mix.size else 1.0
    if peak > 0.98:
        mix = mix * (0.98 / peak)
    wav_path = os.path.join(outdir, f"{name}.wav")
    write_wav(wav_path, mix)
    write_wav(os.path.join(outdir, f"{name}.vocals.wav"), voc)
    gt = {"variant": variant, "name": name, "duration": total, "wav": wav_path, "lines": gt_lines,
          "adlibs": adlibs, "vocal_db": vocal_db, "seed": seed}
    with open(os.path.join(outdir, f"{name}.gt.json"), "w", encoding="utf-8") as f:
        json.dump(gt, f, ensure_ascii=False, indent=1)
    return gt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--variants", default="clean,music,sung,sung_clean,hsing,hsing_clean,hsing_f,hsing_hi,inst")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--vocal-db", type=float, default=4.5)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    with open(os.path.join(a.outdir, "lyrics.txt"), "w", encoding="utf-8") as f:
        f.write(lyrics_text())
    for v in a.variants.split(","):
        gt = build_song(a.outdir, v, seed=a.seed, vocal_db=a.vocal_db)
        print(v, "duration %.1f" % gt["duration"], "lines", sum(1 for l in gt["lines"] if l["start"] is not None))


if __name__ == "__main__":
    main()
