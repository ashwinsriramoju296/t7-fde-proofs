"""ECG ingest gate for a Kuwait clinical monitoring feed.

Dataset: MIT-BIH Arrhythmia Database (physionet mitdb/1.0.0), record 100.
Pure stdlib so the gate runs inside a client's air-gapped ingest box.

The gate answers one question per window: is this patient stream safe to sit
in the nurse queue, or does it need a person in the next minute.
"""
import json
import math

THRESHOLDS = {
    "brady_bpm": 50.0,
    "tachy_bpm": 100.0,
    "urgent_tachy_bpm": 150.0,
    "pause_factor": 1.8,
    "rr_cv_max": 0.18,
}


def load_excerpt(path):
    with open(path) as f:
        d = json.load(f)
    return d


def bandpass_like(sig, fs):
    """Cheap QRS band emphasis: 5-point difference of a short moving average."""
    n = len(sig)
    win = max(1, int(fs / 25))  # ~40 ms smoothing
    ma = []
    acc = 0.0
    for i, v in enumerate(sig):
        acc += v
        if i >= win:
            acc -= sig[i - win]
        ma.append(acc / (i + 1 if i < win else win))
    out = [0.0] * n
    for i in range(2, n - 2):
        out[i] = (ma[i] - ma[i - 2]) * (ma[i] - ma[i - 2])
    return out


def detect_beats(sig, fs, refractory_ms=250, k=2.6, half_window_s=0.75):
    """Pan-Tompkins style detector with a local (not global) threshold.

    A global peak threshold dies on long noisy records, so the threshold is
    k times the local mean energy over +-half_window_s around each sample.
    """
    energy = bandpass_like(sig, fs)
    n = len(energy)
    if n < 5:
        return []
    obswin = max(1, int(fs * 0.12))
    smooth = [0.0] * n
    acc = 0.0
    for i, e in enumerate(energy):
        acc += e
        if i >= obswin:
            acc -= energy[i - obswin]
        smooth[i] = acc / min(i + 1, obswin)
    prefix = [0.0] * (n + 1)
    for i, v in enumerate(smooth):
        prefix[i + 1] = prefix[i] + v
    half = max(1, int(fs * half_window_s))
    floor = 1e-6 * (sum(smooth) / n if n else 1.0)
    refractory = int(fs * refractory_ms / 1000.0)
    guard = 1
    beats = []
    last = -10 ** 9
    for i in range(guard, n - guard):
        lo = max(0, i - half)
        hi = min(n, i + half)
        local_mean = (prefix[hi] - prefix[lo]) / (hi - lo)
        thresh = max(k * local_mean, floor)
        if smooth[i] < thresh:
            continue
        if smooth[i] < smooth[i - 1] or smooth[i] < smooth[i + 1]:
            continue
        if i - last < refractory:
            continue
        beats.append(i)
        last = i
    return beats


def rr_intervals(beat_samples, fs):
    return [(b - a) / fs for a, b in zip(beat_samples, beat_samples[1:])]


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def stdev(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def rate_bpm(beats, fs, window_s):
    if len(beats) < 2:
        return 0.0
    rr = rr_intervals(beats, fs)
    med = sorted(rr)[len(rr) // 2]
    return 60.0 / med if med > 0 else 0.0


def longest_pause(rr):
    return max(rr) if rr else 0.0


def classify(bpm, rr, th=THRESHOLDS):
    flags = []
    if bpm and bpm < th["brady_bpm"]:
        flags.append("bradycardia")
    if bpm > th["tachy_bpm"]:
        flags.append("tachycardia")
    if rr:
        med = sorted(rr)[len(rr) // 2]
        if max(rr) > th["pause_factor"] * med:
            flags.append("pause")
        cv = stdev(rr) / mean(rr) if mean(rr) else 0.0
        if cv > th["rr_cv_max"]:
            flags.append("irregular")
    return flags


def gate(excerpt):
    """Return tier P1 (call now), P2 (same hour), P3 (queue)."""
    fs = excerpt["fs"]
    sig = excerpt["samples"][0] if isinstance(excerpt["samples"][0], list) else excerpt["samples"]
    beats = detect_beats(sig, fs)
    rr = rr_intervals(beats, fs)
    bpm = rate_bpm(beats, fs, len(sig) / fs)
    flags = classify(bpm, rr)
    pause = longest_pause(rr)
    tier = "P3"
    action = "keep in nurse queue, re-check next window"
    if "pause" in flags or bpm > THRESHOLDS["urgent_tachy_bpm"] or bpm < 35:
        tier = "P2"
        action = "assign a nurse to this bed within 1 hour"
    if pause > 3.0 or bpm < 30 or bpm > 170:
        tier = "P1"
        action = "page the on-call cardiologist now"
    return {
        "record": excerpt["record"],
        "fs": fs,
        "window_s": round(len(sig) / fs, 1),
        "beats_detected": len(beats),
        "bpm": round(bpm, 1),
        "rr_mean_s": round(mean(rr), 3),
        "rr_cv": round(stdev(rr) / mean(rr), 3) if mean(rr) else 0.0,
        "longest_pause_s": round(pause, 3),
        "flags": flags,
        "tier": tier,
        "action": action,
    }


def sensitivity(detected, truth, fs, tol_s=0.15):
    """Fraction of annotated beats that a detected beat lands within tol_s of."""
    tol = int(tol_s * fs)
    if not truth:
        return 0.0
    hit = 0
    j = 0
    for t in truth:
        while j < len(detected) and detected[j] < t - tol:
            j += 1
        if j < len(detected) and abs(detected[j] - t) <= tol:
            hit += 1
    return hit / len(truth)
