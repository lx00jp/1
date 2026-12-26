#!/usr/bin/env python3
"""mvkit/analyze.py - small audio analysis for a music-video renderer.

Standard library + numpy only.  Decoding is done by the ``ffmpeg`` binary on
PATH (piped mono float32 PCM at 22050 Hz), so mp3 / wav / m4a / ogg all work.

    python3 analyze.py SONG --out analysis.json [--bpm-hint 172] [--ffmpeg PATH]

    from analyze import analyze
    info = analyze("song.mp3")        # -> dict, same content as the JSON

Fast songs (above roughly 155 BPM) are normally reported at half tempo,
because the tempo prior is centred on 110 BPM.  If the tempo is known
approximately, pass it as --bpm-hint / analyze(path, bpm_hint=172).

Output keys
    duration, sr            seconds / analysis sample rate (22050)
    bpm, beat_period        global tempo and its period in seconds
    confident               False -> tempo not trusted: bpm=100, plain grid
    confidence              0..1, strength of the beat periodicity
    first_sound, last_sound where audio rises above / finally falls below
                            about -45 dBFS (0 and duration if it never does)
    silent                  True when nothing ever rises above -45 dBFS
    beats                   beat times (s) covering the whole track
    downbeats               every 4th beat (4/4 assumed, phase is a best guess)
    bars                    [{start, end, energy}] full bars only; energy is
                            the bar RMS divided by the loudest bar's RMS
    sections                [{start, end, n_bars, level}] tiling [0, duration],
                            level is "low" / "mid" / "high"
    hook                    {start, end} best 24 s window for a vertical short

How it works (frame based, 86 frames per second)
    onset envelope   log-compressed mel spectral flux
    tempo            comb over the autocorrelation, 70-180 BPM, mild
                     log-normal prior centred on 110 BPM
    beats            one global period; the phase of the grid is followed with
                     a Viterbi pass that pays for every phase change, so the
                     grid is rigid through quiet passages and drifts slowly
                     with the music elsewhere
    downbeats        low-frequency onset / level and bar-to-bar spectral change
    sections         peaks of bar-to-bar novelty (spectrum and level), >= 4
                     bars apart
    hook             loudest 24 s that start on the first bar of a "high"
                     section (else on any bar)

Errors: FileNotFoundError (no such file), RuntimeError (ffmpeg missing or
unable to decode), ValueError (less than 12 ms of audio).  The command line
prints the message and exits with status 2.
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np

__all__ = ["analyze", "analyze_samples", "decode", "dumps", "main"]

SR = 22050                 # analysis sample rate
N_FFT = 1024               # 46 ms window
HOP = 256                  # 11.6 ms hop -> 86.13 frames per second
FPS = SR / float(HOP)
N_MELS = 40
MEL_FMIN = 30.0
N_LOW_BANDS = 3            # mel bands below ~250 Hz (kick / bass)
LOG_GAMMA = 1000.0         # log compression: knee 60 dB below the loud level
FLUX_LAG = 2               # frames between the two spectra that are compared
POWER_BLOCK = 32           # samples per block of the energy curve (1.5 ms)

BPM_MIN = 70.0
BPM_MAX = 180.0
PRIOR_BPM = 110.0          # centre of the mild log-normal tempo prior
PRIOR_OCTAVES = 0.7        # its width (standard deviation) in octaves
HINT_OCTAVES = 0.15        # width of the prior around a tempo hint from the caller
FALLBACK_BPM = 100.0
MIN_CONFIDENCE = 0.10      # comb strength needed to trust the tempo ...
MIN_CONFIDENCE_SHORT = 5.0  # ... or this / sqrt(frames with sound), if larger

PHASE_BINS = 64            # phase resolution of the beat tracker (per beat)
MAX_DRIFT_BEATS = 8        # how far the grid may slide against a rigid grid
MAX_STEP_BINS = 3          # largest phase move per beat (3/64 = 4.7 %)
STIFFNESS = 0.35           # cost of moving the phase by one bin in one beat

BEATS_PER_BAR = 4
SILENCE_DB = -45.0
HOOK_SECONDS = 24.0
MIN_SECTION_BARS = 4
MIN_EDGE_SECTION_BARS = 2  # the first / last section may be this short
N_COARSE_BANDS = 8         # section novelty works on 8 broad bands
NOVELTY_MIN = 2.0          # dB, smallest change that can make a section boundary
NOVELTY_RATIO = 2.0        # ... and it must be this many times the 25th percentile
LEVEL_RANGE_DB = 40.0      # bar levels are compared down to this far below the top


# ----------------------------------------------------------------------------
# decoding
# ----------------------------------------------------------------------------

def decode(path, sr=SR, ffmpeg=None):
    """Decode any audio file to mono float32 at ``sr`` Hz with ffmpeg."""
    path = os.fspath(path)
    if not os.path.isfile(path):
        raise FileNotFoundError("audio file not found: %s" % path)
    exe = ffmpeg or os.environ.get("FFMPEG_BINARY") or "ffmpeg"
    found = shutil.which(exe)
    if found is None:
        raise RuntimeError("ffmpeg binary not found (looked for %r on PATH)" % exe)
    cmd = [
        found, "-nostdin", "-hide_banner", "-loglevel", "error",
        "-i", os.path.abspath(path),
        "-map", "0:a:0", "-vn", "-sn", "-dn",
        "-ac", "1", "-ar", str(int(sr)),
        "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1",
    ]
    proc = subprocess.run(cmd, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        tail = proc.stderr.decode("utf-8", "replace").strip().splitlines()[-3:]
        raise RuntimeError("ffmpeg could not decode %s: %s"
                           % (path, " | ".join(tail) or "exit code %d" % proc.returncode))
    raw = proc.stdout
    y = np.frombuffer(raw, dtype="<f4", count=len(raw) // 4).astype(np.float32, copy=False)
    if y.size == 0:
        raise RuntimeError("ffmpeg decoded no audio samples from %s" % path)
    if not np.all(np.isfinite(y)):
        y = np.nan_to_num(y, nan=0.0, posinf=0.0, neginf=0.0)
    return y


# ----------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------

def _movavg(x, width):
    """Centred moving average (edge values repeated)."""
    width = int(width) | 1
    if width <= 1 or len(x) == 0:
        return np.array(x, dtype=np.float64)
    half = width // 2
    xp = np.concatenate([np.full(half, x[0]), x, np.full(half, x[-1])])
    c = np.concatenate([[0.0], np.cumsum(xp, dtype=np.float64)])
    return (c[width:] - c[:-width]) / width


def _smooth(x, kernel):
    """Convolve with a normalised odd-length kernel (edge values repeated)."""
    kernel = np.asarray(kernel, dtype=np.float64)
    kernel = kernel / kernel.sum()
    half = len(kernel) // 2
    if len(x) == 0 or half == 0:
        return np.array(x, dtype=np.float64)
    xp = np.concatenate([np.full(half, x[0]), x, np.full(half, x[-1])])
    return np.convolve(xp, kernel, mode="valid")[:len(x)]


def _gauss(sigma):
    r = max(1, int(math.ceil(3 * sigma)))
    return np.exp(-0.5 * (np.arange(-r, r + 1) / float(sigma)) ** 2)


def _running_max(x, half):
    """Maximum of x over [i - half, i + half] for every i."""
    out = np.array(x, dtype=np.float64)
    for d in range(1, int(half) + 1):
        if d >= len(out):
            break
        np.maximum(out[d:], x[:-d], out=out[d:])
        np.maximum(out[:-d], x[d:], out=out[:-d])
    return out


def _db(x):
    return 20.0 * math.log10(max(float(x), 1e-10))


class _Energy(object):
    """RMS of any time interval, from a cumulative sum of block powers."""

    def __init__(self, y, sr):
        n_blk = len(y) // POWER_BLOCK
        blocks = y[:n_blk * POWER_BLOCK].reshape(n_blk, POWER_BLOCK)
        self.rate = sr / float(POWER_BLOCK)
        self.power = np.einsum("ij,ij->i", blocks, blocks, dtype=np.float64) / POWER_BLOCK
        self.cum = np.concatenate([[0.0], np.cumsum(self.power)])

    def rms(self, t0, t1):
        last = len(self.cum) - 1
        a = int(min(max(round(t0 * self.rate), 0), last))
        b = int(min(max(round(t1 * self.rate), 0), last))
        if b <= a:
            return 0.0
        return math.sqrt(max(0.0, (self.cum[b] - self.cum[a]) / (b - a)))


# ----------------------------------------------------------------------------
# features
# ----------------------------------------------------------------------------

def _mel_filterbank():
    def hz2mel(f):
        return 2595.0 * np.log10(1.0 + np.asarray(f, dtype=np.float64) / 700.0)

    def mel2hz(m):
        return 700.0 * (10.0 ** (np.asarray(m, dtype=np.float64) / 2595.0) - 1.0)

    freqs = np.fft.rfftfreq(N_FFT, 1.0 / SR)
    pts = mel2hz(np.linspace(hz2mel(MEL_FMIN), hz2mel(SR / 2.0), N_MELS + 2))
    fb = np.zeros((N_MELS, len(freqs)), dtype=np.float32)
    for m in range(N_MELS):
        lo, ce, hi = pts[m], pts[m + 1], pts[m + 2]
        fb[m] = np.maximum(0.0, np.minimum((freqs - lo) / (ce - lo), (hi - freqs) / (hi - ce)))
    return fb


def _mel_spectrogram(y):
    """Mel-band magnitudes; frame i is centred on sample i * HOP."""
    n = len(y)
    n_frames = 1 + n // HOP
    ypad = np.zeros(n_frames * HOP + N_FFT, dtype=np.float32)
    ypad[N_FFT // 2:N_FFT // 2 + n] = y
    win = (0.5 - 0.5 * np.cos(2.0 * np.pi * np.arange(N_FFT) / N_FFT)).astype(np.float32)
    fb_t = np.ascontiguousarray(_mel_filterbank().T)
    mel = np.empty((n_frames, N_MELS), dtype=np.float32)
    step = ypad.strides[0]
    block = 2048                                   # frames per FFT batch
    for s in range(0, n_frames, block):
        e = min(n_frames, s + block)
        frames = np.lib.stride_tricks.as_strided(
            ypad[s * HOP:], shape=(e - s, N_FFT), strides=(HOP * step, step),
            writeable=False)
        spec = np.abs(np.fft.rfft(frames * win, axis=1)).astype(np.float32)
        mel[s:e] = spec @ fb_t
    return mel


def _log_flux(mel):
    """Log-compressed mel spectrum and its positive time difference.

    Returns (L, flux, flux_low).  L is in natural-log units above a knee that
    sits 60 dB under the loud level of the track; flux is the summed positive
    change over all bands, flux_low the same for the lowest bands only.
    """
    n_frames = mel.shape[0]
    frame_max = mel.max(axis=1)
    # 0.8 is roughly a -50 dBFS sine: anything quieter is not boosted
    ref = max(float(np.percentile(frame_max, 99.5)), 0.1 * float(frame_max.max()), 0.8)
    L = np.log1p(mel * np.float32(LOG_GAMMA / ref))
    flux = np.zeros(n_frames, dtype=np.float64)
    flux_low = np.zeros(n_frames, dtype=np.float64)
    if n_frames > FLUX_LAG:
        d = L[FLUX_LAG:] - L[:-FLUX_LAG]
        np.maximum(d, 0.0, out=d)
        flux[FLUX_LAG:] = d.sum(axis=1, dtype=np.float64)
        flux_low[FLUX_LAG:] = d[:, :N_LOW_BANDS].sum(axis=1, dtype=np.float64)
    return L, flux, flux_low


def _onset_envelope(flux):
    """Spectral flux with the local average removed, half-wave rectified."""
    env = np.maximum(flux - _movavg(flux, round(1.0 * FPS)), 0.0)
    return _smooth(env, _gauss(1.0))


def _sound_bounds(energy, duration):
    """(first_sound, last_sound, silent) for a threshold of SILENCE_DB dBFS."""
    group = HOP // POWER_BLOCK                      # 11.6 ms resolution
    n = len(energy.power) // group
    level = energy.power[:n * group].reshape(n, group).mean(axis=1)
    seconds = group / energy.rate
    above = np.flatnonzero(level > 10.0 ** (SILENCE_DB / 10.0))
    if above.size == 0:
        return 0.0, duration, True
    first = min(duration, above[0] * seconds)
    last = duration if above[-1] == len(level) - 1 else min(duration, (above[-1] + 1) * seconds)
    return first, last, False


# ----------------------------------------------------------------------------
# tempo
# ----------------------------------------------------------------------------

def _estimate_tempo(env, bpm_hint=None):
    """Global beat period (in frames) from the autocorrelation of ``env``.

    A comb with teeth at 1, 2, 3 and 4 beat periods (weights 1, 1/2, 1/3,
    1/4) is slid over the normalised autocorrelation; a mild log-normal prior
    centred on PRIOR_BPM settles octave ambiguities.  With ``bpm_hint`` the
    prior is narrow and centred on the hint instead, and the search range is
    widened to include it.
    Returns (period_frames, comb_strength) or None when nothing can be found.
    """
    n = len(env)
    lo, hi, centre, width = BPM_MIN, BPM_MAX, PRIOR_BPM, PRIOR_OCTAVES
    if bpm_hint:
        centre, width = float(bpm_hint), HINT_OCTAVES
        lo, hi = min(lo, centre / 1.25), max(hi, centre * 1.25)
    p_min = FPS * 60.0 / hi
    p_max = FPS * 60.0 / lo
    if n < 3 * p_max:                               # shorter than ~2.6 s
        return None
    x = env - env.mean()
    if float(np.dot(x, x)) <= 1e-12:
        return None
    max_lag = int(min(n - 1, math.ceil(4 * p_max) + 2))
    nfft = 1 << int(math.ceil(math.log2(n + max_lag + 1)))
    spec = np.fft.rfft(x, nfft)
    ac = np.fft.irfft(spec * np.conj(spec), nfft)[:max_lag + 1]
    ac = ac / (n - np.arange(max_lag + 1))          # unbiased estimate
    if ac[0] <= 0:
        return None
    ac = ac / ac[0]
    lags = np.arange(max_lag + 1, dtype=np.float64)

    periods = np.arange(p_min, p_max + 1e-9, 0.05)
    usable = min(max_lag, 0.6 * n)                  # ignore badly supported lags
    num = np.zeros_like(periods)
    den = np.zeros_like(periods)
    for k in range(1, 5):
        lag = k * periods
        ok = lag <= usable
        num += np.where(ok, np.interp(lag, lags, ac) / k, 0.0)
        den += np.where(ok, 1.0 / k, 0.0)
    comb = num / np.maximum(den, 1e-9)
    bpm = 60.0 * FPS / periods
    prior = np.exp(-0.5 * (np.log2(bpm / centre) / width) ** 2)
    score = np.maximum(comb, 0.0) * prior
    i = int(np.argmax(score))
    if score[i] <= 0:
        return None
    return float(periods[i]), float(comb[i])


# ----------------------------------------------------------------------------
# beat tracking: one global period, slowly drifting phase
# ----------------------------------------------------------------------------

def _phase_path(env, period):
    """Best slowly-moving beat phase for a grid of the given period.

    The envelope is resampled to PHASE_BINS samples per beat.  Row k of the
    resulting raster holds the envelope around beat k for every phase offset
    (offsets may run up to MAX_DRIFT_BEATS beats away from a rigid grid).  A
    Viterbi pass picks one offset per beat and pays STIFFNESS * step^2 for
    moving it, so the grid stays rigid where there is nothing to hear and
    follows the music where there are onsets.
    Returns (offsets in bins (float, smoothed), evidence on the path).
    """
    n = len(env)
    B = PHASE_BINS
    D = MAX_DRIFT_BEATS * B
    K = int(math.ceil(n / period)) + 1
    S = B + 2 * D
    # g[j] = envelope at (j - D) * period / B frames; R[k, s] = g[k * B + s]
    j = np.arange(K * B + S, dtype=np.float64)
    g = np.interp((j - D) * (period / B), np.arange(n, dtype=np.float64), env,
                  left=0.0, right=0.0)
    step = g.strides[0]
    R = np.lib.stride_tricks.as_strided(g, shape=(K, S), strides=(B * step, step),
                                        writeable=False)
    beat_max = R[:, D:D + B].max(axis=1)
    top = float(beat_max.max())
    if top <= 0:
        return None
    # typical strength of a clear beat (quiet stretches do not count)
    scale = float(np.percentile(beat_max[beat_max > 0.1 * top], 75))

    M = MAX_STEP_BINS
    pen = STIFFNESS * (np.arange(-M, M + 1, dtype=np.float64) ** 2)
    score = R[0] / scale
    back = np.zeros((K, S), dtype=np.int8)
    padded = np.full(S + 2 * M, -np.inf)
    cand = np.empty((2 * M + 1, S))
    cols = np.arange(S)
    for k in range(1, K):
        padded[M:M + S] = score
        for m in range(2 * M + 1):
            cand[m] = padded[m:m + S] - pen[m]
        best = cand.argmax(axis=0)
        back[k] = best - M                          # previous offset = this + back
        score = cand[best, cols] + R[k] / scale
    path = np.empty(K, dtype=np.int64)
    path[-1] = int(np.argmax(score))
    for k in range(K - 1, 0, -1):
        path[k - 1] = path[k] + back[k, path[k]]
    rows = np.arange(K)
    evidence = R[rows, path] / scale

    # sub-bin refinement: parabola through the local phase profile on the path
    prof = np.empty((K, 5))
    for c in range(5):
        prof[:, c] = _smooth(R[rows, np.clip(path + c - 2, 0, S - 1)], np.hanning(19)[1:-1])
    i = 1 + np.argmax(prof[:, 1:4], axis=1)
    a, b, c = prof[rows, i - 1], prof[rows, i], prof[rows, i + 1]
    den = a - 2.0 * b + c
    valid = (den < -1e-9 * scale) & (b > 0.02 * scale)
    delta = np.zeros(K)
    delta[valid] = np.clip(0.5 * (a[valid] - c[valid]) / den[valid], -0.5, 0.5) + (i[valid] - 2)
    if valid.any() and not valid.all():
        delta = np.interp(rows, rows[valid], delta[valid])
    offs = _smooth((path - D) + delta, np.hanning(11)[1:-1])
    return offs, evidence


def _track_beats(env, period):
    """Beat positions in frames (float) and the refined global period.

    The phase path is computed up to three times; after each pass the average
    slope of the path (evidence-weighted) is folded back into the period, so
    the final grid has no systematic drift left and quiet passages are
    extrapolated with the right tempo.
    """
    offs = None
    for _ in range(3):
        result = _phase_path(env, period)
        if result is None:
            return None
        offs, evidence = result
        k = np.arange(len(offs), dtype=np.float64)
        w = np.maximum(evidence, 0.0)
        if w.sum() <= 0 or len(offs) < 8:
            break
        km = np.average(k, weights=w)
        om = np.average(offs, weights=w)
        var = np.average((k - km) ** 2, weights=w)
        if var <= 0:
            break
        slope = np.average((k - km) * (offs - om), weights=w) / var   # bins / beat
        if abs(slope) / PHASE_BINS < 2e-4:
            break
        period = period * (1.0 + slope / PHASE_BINS)
    beats = (np.arange(len(offs)) + offs / PHASE_BINS) * period
    return beats, period


def _prefer_low_end_stream(beat_frames, env, flux_low, lo_frame, hi_frame):
    """Move the grid by half a beat when the low end clearly sits in between.

    The tracker locks onto the positions with the strongest onsets overall.
    When a fast song is followed at half tempo those are often the snare
    hits (2 and 4) while kick and bass (1 and 3) fall half-way between the
    beats.  If the in-between positions carry at least twice the
    low-frequency onset strength (and are a real pulse), use them instead.
    """
    if len(beat_frames) < 9 or len(env) == 0:
        return beat_frames
    half = max(1, int(round(float(np.median(np.diff(beat_frames))) / 16.0)))
    mids = 0.5 * (beat_frames[:-1] + beat_frames[1:])

    def strength(curve, pos):
        pos = pos[(pos >= lo_frame) & (pos <= hi_frame)]
        if pos.size == 0:
            return 0.0
        idx = np.clip(np.round(pos).astype(np.int64), 0, len(curve) - 1)
        return float(curve[idx].mean())

    env_max = _running_max(env, half)
    low_max = _running_max(flux_low, half)
    e_on, e_mid = strength(env_max, beat_frames), strength(env_max, mids)
    l_on, l_mid = strength(low_max, beat_frames), strength(low_max, mids)
    if l_mid > 0 and l_mid >= 2.0 * l_on and e_mid >= 0.15 * e_on:
        return mids
    return beat_frames


def _cover(beats, period, duration):
    """Extend / trim a beat list (seconds) so that it spans [0, duration]."""
    beats = np.asarray(beats, dtype=np.float64)
    head = []
    t = beats[0] - period
    while t >= 0.0:
        head.append(t)
        t -= period
    tail = []
    t = beats[-1] + period
    while t <= duration:
        tail.append(t)
        t += period
    out = np.concatenate([head[::-1], beats, tail])
    return out[(out >= 0.0) & (out <= duration)]


# ----------------------------------------------------------------------------
# bar phase, sections, hook
# ----------------------------------------------------------------------------

def _segment_means(Lc, times):
    """Mean log-mel spectrum between consecutive times (Lc = cumulative sum)."""
    n_frames = Lc.shape[0] - 1
    idx = np.clip(np.round(np.asarray(times) * FPS).astype(np.int64), 0, n_frames)
    b = np.minimum(np.maximum(idx[1:], idx[:-1] + 1), n_frames)
    a = np.minimum(idx[:-1], b - 1)
    return (Lc[b] - Lc[a]) / (b - a)[:, None]


def _downbeat_phase(beats, Lc, flux_low, period_s, first_sound, last_sound):
    """Which of the 4 beat phases is the bar start (best guess, 4/4 assumed).

    Three cues, each z-scored over the sounding beats and averaged per phase:
    the low-frequency onset at the beat (kick / bass attack), the
    low-frequency level during the beat, and how much new spectral content
    the following bar brings compared with the bar before.
    """
    n = len(beats)
    if n < 2 * BEATS_PER_BAR + 1:
        return 0
    spec = _segment_means(Lc, beats)                # n - 1 rows
    m = len(spec)
    low_level = np.zeros(n)
    low_level[:m] = spec[:, :N_LOW_BANDS].mean(axis=1)
    csum = np.vstack([np.zeros((1, spec.shape[1])), np.cumsum(spec, axis=0)])
    change = np.zeros(n)
    w = BEATS_PER_BAR
    k = np.arange(w, m - w + 1)
    if k.size:
        diff = (csum[k + w] - 2.0 * csum[k] + csum[k - w]) / w
        change[k] = np.maximum(diff, 0.0).mean(axis=1)
    low_onset = np.zeros(n)
    if len(flux_low):
        half = max(1, int(round(period_s * FPS / 8.0)))
        centre = np.clip(np.round(beats * FPS).astype(np.int64), 0, len(flux_low) - 1)
        low_onset = _running_max(flux_low, half)[centre]

    sounding = (beats >= first_sound - 1e-6) & (beats <= last_sound - period_s)
    if sounding.sum() < 2 * BEATS_PER_BAR:
        sounding = np.ones(n, dtype=bool)
    total = np.zeros(n)
    for cue in (low_onset, low_level, change):
        v = cue[sounding]
        sd = v.std()
        if sd > 1e-9:
            total += np.clip((cue - v.mean()) / sd, -3.0, 3.0)
    idx = np.arange(n)
    scores = []
    for c in range(BEATS_PER_BAR):
        sel = sounding & (idx % BEATS_PER_BAR == c)
        scores.append(total[sel].mean() if sel.any() else -np.inf)
    return int(np.argmax(scores))


def _novelty(feat, level, width):
    """Change across every bar line: ``width`` bars after it versus before it.

    The spectral distance (RMS over the coarse bands, dB) and the change of
    the plain bar level (dB) are added in quadrature.
    """
    n = len(feat)
    nov = np.zeros(n + 1)
    for i in range(1, n):
        a = slice(max(0, i - width), i)
        b = slice(i, min(n, i + width))
        d = feat[a].mean(axis=0) - feat[b].mean(axis=0)
        dl = float(level[a].mean() - level[b].mean())
        nov[i] = math.sqrt(float(np.mean(d * d)) + dl * dl)
    return nov


def _find_boundaries(feat, level):
    """Bar indices where a new section starts (always includes 0 and n).

    ``feat`` holds one coarse log spectrum (dB) per bar, ``level`` the bar
    RMS in dB.  The novelty of a bar line is the distance between the bars
    after and before it (2-bar and 4-bar neighbourhoods averaged).  Local
    maxima that stand out against the quiet quarter of the curve become
    boundaries, strongest first, at least MIN_SECTION_BARS apart.
    """
    n = len(feat)
    if n < MIN_SECTION_BARS + MIN_EDGE_SECTION_BARS:
        return [0, n]
    nov = 0.5 * (_novelty(feat, level, 2) + _novelty(feat, level, 4))
    thr = max(NOVELTY_MIN, NOVELTY_RATIO * float(np.percentile(nov[1:n], 25)))
    chosen = []
    for i in np.argsort(-nov, kind="stable"):
        i = int(i)
        if nov[i] < thr:
            break
        if i < MIN_EDGE_SECTION_BARS or i > n - MIN_EDGE_SECTION_BARS:
            continue
        if nov[i] < nov[i - 1] or nov[i] < nov[i + 1]:
            continue
        if all(abs(i - c) >= MIN_SECTION_BARS for c in chosen):
            chosen.append(i)
    return [0] + sorted(chosen) + [n]


def _levels(section_db, bar_db):
    """'low' / 'mid' / 'high' for each section, relative to the track.

    The reference is the level of the loud bars (90th percentile); a section
    within a third of the track's dynamic span below it is "high", within
    two thirds "mid".  The span is the distance to the quiet bars (15th
    percentile), limited to 4..9 dB, so "high" always means "at most
    1.3-3 dB under the loud bars".
    """
    bar_db = np.asarray(bar_db, dtype=np.float64)
    pool = bar_db if bar_db.size else np.asarray(section_db, dtype=np.float64)
    sounding = pool[pool > max(SILENCE_DB, pool.max() - LEVEL_RANGE_DB)]
    if sounding.size == 0:
        return ["low"] * len(section_db)
    hi = float(np.percentile(sounding, 90))
    lo = float(np.percentile(sounding, 15))
    span = min(max(hi - lo, 4.0), 9.0)
    out = []
    for d in section_db:
        r = 1.0 - (hi - d) / span
        out.append("high" if r >= 2.0 / 3.0 else ("low" if r < 1.0 / 3.0 else "mid"))
    return out


def _pick_hook(duration, bars, bounds, levels, energy):
    """Best HOOK_SECONDS window: bar-aligned, start of a 'high' section first.

    ``bounds`` are the bar indices at which sections start (plus the final n),
    ``levels`` the level of each section.  Among the candidates of the best
    available tier the window with the highest RMS wins (earliest on a tie).
    """
    if duration <= HOOK_SECONDS:
        return 0.0, duration

    def loudness(t):
        return energy.rms(t, t + HOOK_SECONDS)

    fits = [i for i, b in enumerate(bars) if b["start"] + HOOK_SECONDS <= duration + 1e-9]
    if not fits:
        t = max((0.0, duration - HOOK_SECONDS), key=loudness)
        return t, t + HOOK_SECONDS
    high = [(bounds[j], bounds[j + 1]) for j in range(len(levels)) if levels[j] == "high"]
    tiers = (
        [i for i in fits if any(i == a for a, _ in high)],      # first bar of a high section
        [i for i in fits if any(a <= i < b for a, b in high)],  # any bar of a high section
        fits,                                                   # any bar
    )
    for tier in tiers:
        if tier:
            best = max(tier, key=lambda i: (round(loudness(bars[i]["start"]), 9), -i))
            return bars[best]["start"], bars[best]["start"] + HOOK_SECONDS
    return 0.0, HOOK_SECONDS


# ----------------------------------------------------------------------------
# main entry points
# ----------------------------------------------------------------------------

def analyze_samples(y, sr=SR, bpm_hint=None):
    """Analyse mono float samples at 22050 Hz -> result dict.

    ``bpm_hint`` (optional, 30-300): the approximate tempo if it is known; it
    replaces the 110-BPM prior and so settles half / double tempo questions.
    Raises ValueError for anything shorter than 256 samples (12 ms).
    """
    if sr != SR:
        raise ValueError("expected audio at %d Hz" % SR)
    if bpm_hint is not None and not 30.0 <= float(bpm_hint) <= 300.0:
        raise ValueError("bpm_hint must be between 30 and 300")
    y = np.ascontiguousarray(y, dtype=np.float32)
    if y.ndim != 1:
        raise ValueError("expected a mono signal (1-D array)")
    if y.size < HOP:
        raise ValueError("audio is too short to analyse (%d samples)" % y.size)
    duration = len(y) / float(sr)
    energy = _Energy(y, sr)
    first_sound, last_sound, silent = _sound_bounds(energy, duration)

    mel = _mel_spectrogram(y)
    L, flux, flux_low = _log_flux(mel)
    del mel
    env = _onset_envelope(flux)
    L *= np.float32(20.0 / math.log(10.0))          # -> dB above the knee
    Lc = np.vstack([np.zeros((1, L.shape[1])), np.cumsum(L, axis=0, dtype=np.float64)])
    del L

    # ---- tempo and beats ----------------------------------------------------
    confident = False
    confidence = 0.0
    beats = None
    period_s = 60.0 / FALLBACK_BPM
    tempo = None if silent else _estimate_tempo(env, bpm_hint)
    if tempo is not None:
        period_frames, confidence = tempo
        sounding_frames = max(1.0, (last_sound - first_sound) * FPS)
        needed = max(MIN_CONFIDENCE, MIN_CONFIDENCE_SHORT / math.sqrt(sounding_frames))
        tracked = _track_beats(env, period_frames) if confidence >= needed else None
        if tracked is not None:
            beat_frames, period_frames = tracked
            beat_frames = _prefer_low_end_stream(beat_frames, env, flux_low,
                                                 first_sound * FPS, last_sound * FPS)
            t = beat_frames / FPS
            inside = t[(t >= first_sound) & (t <= last_sound)]
            if len(inside) >= 4:
                period_s = float((inside[-1] - inside[0]) / (len(inside) - 1))
            else:
                period_s = period_frames / FPS
            beats = _cover(t, period_frames / FPS, duration)
            confident = len(beats) >= 2
    confidence = float(min(1.0, max(0.0, confidence)))
    anchor = 0.0 if silent else first_sound
    if not confident:
        period_s = 60.0 / FALLBACK_BPM
        beats = _cover(np.array([anchor]), period_s, duration)
    bpm = 60.0 / period_s

    # ---- downbeats and bars -------------------------------------------------
    if confident:
        phase = _downbeat_phase(beats, Lc, flux_low, period_s, first_sound, last_sound)
    else:                                   # plain grid: the first sound starts a bar
        phase = int(np.argmin(np.abs(beats - anchor))) % BEATS_PER_BAR
    beats = np.round(beats, 4)
    downbeats = beats[phase::BEATS_PER_BAR]
    bar_rms = np.array([energy.rms(a, b) for a, b in zip(downbeats[:-1], downbeats[1:])])
    bar_db = np.array([_db(r) for r in bar_rms])
    top = float(bar_rms.max()) if bar_rms.size else 0.0
    bars = [{"start": float(a), "end": float(b),
             "energy": round(float(r / top), 4) if top > 0 else 0.0}
            for a, b, r in zip(downbeats[:-1], downbeats[1:], bar_rms)]

    # ---- sections -----------------------------------------------------------
    n_bars = len(bars)
    bounds = [0, n_bars]
    if n_bars >= 1:
        feat = _segment_means(Lc, downbeats)
        feat = feat.reshape(n_bars, N_COARSE_BANDS, -1).mean(axis=2)
        bounds = _find_boundaries(feat, np.maximum(bar_db, bar_db.max() - LEVEL_RANGE_DB))
    duration_r = round(duration, 4)
    edges = [0.0] + [float(downbeats[i]) for i in bounds[1:-1]] + [duration_r]
    section_db = []
    for a, b in zip(edges[:-1], edges[1:]):
        a2, b2 = max(a, first_sound), min(b, last_sound)   # leave out leading / trailing silence
        section_db.append(_db(energy.rms(a2, b2) if b2 > a2 else energy.rms(a, b)))
    levels = _levels(section_db, bar_db)
    sections = [{"start": edges[i], "end": edges[i + 1],
                 "n_bars": int(bounds[i + 1] - bounds[i]), "level": levels[i]}
                for i in range(len(edges) - 1)]

    # ---- hook ---------------------------------------------------------------
    h0, h1 = _pick_hook(duration, bars, bounds, levels, energy)
    h0 = round(float(h0), 4)
    h1 = round(min(float(h1), h0 + HOOK_SECONDS, duration_r), 4)

    return {
        "duration": duration_r,
        "sr": int(sr),
        "bpm": round(bpm, 3),
        "beat_period": round(period_s, 5),
        "confident": bool(confident),
        "confidence": round(confidence, 3),
        "first_sound": round(float(first_sound), 4),
        "last_sound": round(float(last_sound), 4),
        "silent": bool(silent),
        "beats": [float(t) for t in beats],
        "downbeats": [float(t) for t in downbeats],
        "bars": bars,
        "sections": sections,
        "hook": {"start": h0, "end": h1},
    }


def analyze(path, ffmpeg=None, bpm_hint=None):
    """Analyse an audio file (mp3 / wav / m4a / ogg ...) -> result dict.

    ``ffmpeg``: path of the ffmpeg binary (default: "ffmpeg" on PATH).
    ``bpm_hint``: approximate tempo if known, see analyze_samples().
    """
    return analyze_samples(decode(path, SR, ffmpeg=ffmpeg), SR, bpm_hint=bpm_hint)


def dumps(result):
    """JSON text with one top-level key per line (compact but readable)."""
    lines = ["  %s: %s" % (json.dumps(k), json.dumps(v, separators=(", ", ": ")))
             for k, v in result.items()]
    return "{\n" + ",\n".join(lines) + "\n}\n"


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Beat / bar / section / hook analysis for a music-video renderer.")
    ap.add_argument("song", metavar="SONG", help="audio file (mp3, wav, m4a, ogg, ...)")
    ap.add_argument("--out", metavar="JSON", help="write the analysis here (default: stdout)")
    ap.add_argument("--ffmpeg", metavar="PATH",
                    help="ffmpeg binary to use (default: ffmpeg on PATH)")
    ap.add_argument("--bpm-hint", metavar="BPM", type=float,
                    help="approximate tempo if you know it (settles half / double tempo)")
    args = ap.parse_args(argv)
    try:
        result = analyze(args.song, ffmpeg=args.ffmpeg, bpm_hint=args.bpm_hint)
        text = dumps(result)
        if args.out:
            with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
    except (OSError, RuntimeError, ValueError) as exc:
        sys.stderr.write("analyze.py: error: %s\n"
                         % str(exc).encode("ascii", "backslashreplace").decode("ascii"))
        return 2
    if not args.out:
        sys.stdout.write(text)
        return 0
    sys.stderr.write(
        "bpm %.2f (%s), %d beats, %d bars, %d sections, hook %.2f-%.2f s\n"
        % (result["bpm"],
           "confident" if result["confident"] else "NOT confident: fallback grid",
           len(result["beats"]), len(result["bars"]), len(result["sections"]),
           result["hook"]["start"], result["hook"]["end"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
