"""Tox21 compound screen for a Bahrain pharma safety desk.

Dataset: Tox21 (DeepChem dc.molnet.load_tox21 / tox21.csv.gz), 12 nuclear
receptor and stress response assays. The excerpt used here is real rows taken
from the published file; the full file has 7831 compounds.
"""
import csv
import json

ASSAYS = [
    "NR-AR", "NR-AR-LBD", "NR-AhR", "NR-Aromatase", "NR-ER", "NR-ER-LBD",
    "NR-PPAR-gamma", "SR-ARE", "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53",
]


def load(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def label(row, assay):
    v = (row.get(assay) or "").strip()
    if v == "":
        return None
    return int(float(v))


def assay_stats(rows, assays=ASSAYS):
    out = {}
    for a in assays:
        labs = [label(r, a) for r in rows]
        lab = [x for x in labs if x is not None]
        pos = sum(lab)
        out[a] = {
            "labelled": len(lab),
            "positive": pos,
            "prevalence": round(pos / len(lab), 4) if lab else None,
        }
    return out


def weights(stats):
    """Rare endpoints carry more weight; an assay with 3% hits is a sharper signal."""
    w = {}
    for a, s in stats.items():
        p = s["prevalence"]
        if p is None or p == 0.0 or p == 1.0:
            w[a] = 0.0
        else:
            w[a] = round(-1.0 * __import__("math").log(p), 4)
    return w


def score(row, stats, w):
    hits, total = 0, 0.0
    for a in ASSAYS:
        v = label(row, a)
        if v is None:
            continue
        total += w.get(a, 0.0)
        if v == 1:
            hits += 1
    return {
        "mol_id": row["mol_id"],
        "positives": hits,
        "labelled": sum(1 for a in ASSAYS if label(row, a) is not None),
        "risk_score": round(sum(w.get(a, 0.0) for a in ASSAYS if label(row, a) == 1), 4),
        "max_weight": round(total, 4),
    }


def shortlist(rows, n=10, min_positives=3):
    stats = assay_stats(rows)
    w = weights(stats)
    scored = [score(r, stats, w) for r in rows]
    scored.sort(key=lambda x: (-x["risk_score"], -x["positives"], x["mol_id"]))
    for s in scored:
        s["flag"] = "deprioritise" if s["positives"] >= min_positives else "screen normally"
    return {
        "assays": stats,
        "weights": w,
        "compounds": len(scored),
        "shortlist": scored[:n],
        "flagged": sum(1 for s in scored if s["flag"] == "deprioritise"),
    }


def check(compound_id, rows):
    stats = assay_stats(rows)
    w = weights(stats)
    for r in rows:
        if r["mol_id"] == compound_id:
            out = score(r, stats, w)
            out["smiles"] = r["smiles"]
            out["assay_calls"] = {a: label(r, a) for a in ASSAYS if label(r, a) is not None}
            return out
    return {"error": "not_found", "mol_id": compound_id}


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "data/tox21_100.csv"
    print(json.dumps(shortlist(load(path)), indent=1))
