"""EU bio instrument lab (archetype) ingest gate for UCI Cleveland heart disease records."""
import csv

COLS = "age sex cp trestbps chol fbs restecg thalach exang oldpeak slope ca thal num".split()
REQUIRED = ["age", "sex", "chol", "trestbps", "thalach", "ca", "thal"]
RANGES = {"age": (18, 110), "chol": (80, 700), "trestbps": (60, 260), "thalach": (40, 230)}


def parse(line):
    return dict(zip(COLS, line))


def check(rec):
    problems = []
    for k in REQUIRED:
        if rec.get(k) in (None, "", "?"):
            problems.append(f"missing:{k}")
    for k, (lo, hi) in RANGES.items():
        v = rec.get(k)
        if v in (None, "", "?"):
            continue
        try:
            x = float(v)
        except ValueError:
            problems.append(f"not_numeric:{k}")
            continue
        if x < lo or x > hi:
            problems.append(f"out_of_range:{k}={x}")
    return problems


def ingest(lines):
    accepted, held = [], []
    for line in lines:
        rec = parse(line)
        problems = check(rec)
        if problems:
            held.append({"record": rec, "problems": problems})
        else:
            accepted.append(rec)
    return {"accepted": accepted, "held": held, "n_in": len(lines), "n_accepted": len(accepted), "n_held": len(held)}


def from_file(path="heart.data"):
    with open(path) as f:
        return ingest([r for r in csv.reader(f) if r])


if __name__ == "__main__":
    import json
    res = from_file()
    print(json.dumps({"n_in": res["n_in"], "n_accepted": res["n_accepted"], "n_held": res["n_held"], "held_problems": [h["problems"] for h in res["held"]]}, indent=2))
