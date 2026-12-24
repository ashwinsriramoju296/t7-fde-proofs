"""Full-record check of the gate against the MIT-BIH annotations.

Needs the raw record files (network, once):
  bash fetch_data.sh raw

Run: python3 full_record_eval.py <dir_with_records_and_annotations.json>
"""
import json
import os
import sys

import ecg_gate as g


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


def precision(detected, truth, fs, tol_s=0.15):
    tol = int(tol_s * fs)
    if not detected:
        return 0.0
    truth_sorted = sorted(truth)
    hits = 0
    for d in detected:
        lo, hi = d - tol, d + tol
        for t in truth_sorted:
            if t < lo:
                continue
            if t <= hi:
                hits += 1
            break
    return hits / len(detected)


def main():
    data_dir = sys.argv[1] if len(sys.argv) > 1 else 'data'
    ann = json.load(open(os.path.join(data_dir, 'mitdb_annotations.json')))
    out = {}
    for rec in ('100', '101', '102'):
        dat = os.path.join(data_dir, f'{rec}.dat')
        if not os.path.exists(dat):
            out[rec] = {'status': 'BLOCKED-TOOL', 'why': f'{dat} missing, run fetch_data.sh'}
            continue
        a = ann[rec]
        sig = read_dat212(dat, a['sig_len'])
        det = g.detect_beats(sig, a['fs'])
        out[rec] = {
            'status': 'ok',
            'fs': a['fs'],
            'duration_s': round(a['sig_len'] / a['fs'], 1),
            'annotated_beats': len(a['beats']),
            'detected_beats': len(det),
            'sensitivity': round(g.sensitivity(det, a['beats'], a['fs']), 4),
            'precision': round(precision(det, a['beats'], a['fs']), 4),
        }
        print(rec, out[rec])
    json.dump(out, open(os.path.join(data_dir, 'full_record_eval.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
