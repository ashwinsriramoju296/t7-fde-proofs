"""Materialise the day 5 data files from the real sources.

Run `bash fetch_data.sh raw` first, then `python3 make_excerpts.py raw data`.
Deterministic: the same download gives byte identical excerpts.
"""
import json
import os
import sys


def read_dat212(path, n_samp):
    raw = open(path, "rb").read()
    lead0 = []
    for i in range(0, min(len(raw), n_samp * 3), 3):
        b0, b1 = raw[i], raw[i + 1]
        s0 = b0 | ((b1 & 0x0F) << 8)
        if s0 > 2047:
            s0 -= 4096
        lead0.append(s0)
    return lead0


def beats_from_atr(path):
    """MIT annotation stream: type = a >> 2, interval = ((a & 3) << 8) | b."""
    raw = open(path, "rb").read()
    t, beats, i = 0, [], 0
    while i + 1 < len(raw):
        a, b = raw[i], raw[i + 1]
        i += 2
        typ, interval = a >> 2, ((a & 0x03) << 8) | b
        t += interval
        if typ:
            beats.append(t)
    return beats


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "raw"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data"
    os.makedirs(dst, exist_ok=True)

    n = 2160  # 6 s at 360 Hz
    sig = read_dat212(os.path.join(src, "100.dat"), n)
    beats = [b for b in beats_from_atr(os.path.join(src, "100.atr")) if b >= 60]
    json.dump({"record": "mitdb/100",
               "source": "https://physionet.org/files/mitdb/1.0.0/100.hea",
               "fs": 360, "lead": "MLII", "window_s": round(n / 360, 2),
               "window_samples": n, "samples": sig,
               "beats_in_window": [b for b in beats if b < n]},
              open(os.path.join(dst, "mitdb100_6s.json"), "w"))

    import gzip
    with open(os.path.join(src, "tox21.csv.gz"), "rb") as f:
        rows = gzip.decompress(f.read()).decode().splitlines()
    open(os.path.join(dst, "tox21_100.csv"), "w").write("\n".join(rows[:101]) + "\n")

    d = json.load(open(os.path.join(src, "pqa_ori.json")))
    keys = list(d)[:8]
    json.dump({k: {"QUESTION": d[k]["QUESTION"],
                   "CONTEXTS": [c[:900] for c in d[k]["CONTEXTS"]][:3],
                   "final_decision": d[k]["final_decision"],
                   "LONG_ANSWER": d[k]["LONG_ANSWER"][:300]} for k in keys},
              open(os.path.join(dst, "pqa_8q.json"), "w"))
    print("wrote 3 files into", dst)


if __name__ == "__main__":
    main()
