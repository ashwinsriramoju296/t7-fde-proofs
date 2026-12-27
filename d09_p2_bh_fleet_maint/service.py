"""Bahrain yacht / car-yacht asset operator (archetype): maintenance prioritisation.

Dataset: EngineAD (engine anomaly detection), real tabular CSV sample,
200 segments, vehicle 'truck 12'. Scores each asset, ranks the work list,
exposes it through a stdlib HTTP handler. Pure standard library.
"""
import csv, json, os, statistics
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "enginead_sample.csv")
LOG = os.path.join(HERE, "maint_log.json")

HIGH_PRIORITY_SCORE = 1.5


def load(path=DATA):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def aggregate(rows):
    by = {}
    for r in rows:
        vid = r["vehicle_id"]
        try:
            score = float(r["score"])
            label = int(float(r["label"]))
        except (ValueError, KeyError):
            continue
        by.setdefault(vid, {"vehicle_id": vid, "segments": 0,
                            "scores": [], "failures": 0})
        by[vid]["segments"] += 1
        by[vid]["scores"].append(score)
        by[vid]["failures"] += label
    out = []
    for v in by.values():
        sc = v["scores"]
        mean_s = statistics.fmean(sc) if sc else 0.0
        max_s = max(sc) if sc else 0.0
        fail_rate = v["failures"] / v["segments"] if v["segments"] else 0.0
        priority = round(mean_s * 0.6 + max_s * 0.3 + fail_rate * 10 * 0.1, 3)
        if priority >= HIGH_PRIORITY_SCORE:
            band = "high"
        elif priority >= 1.0:
            band = "medium"
        else:
            band = "low"
        out.append({
            "vehicle_id": v["vehicle_id"],
            "segments": v["segments"],
            "mean_score": round(mean_s, 4),
            "max_score": round(max_s, 4),
            "failure_rate": round(fail_rate, 4),
            "priority": priority,
            "band": band,
        })
    out.sort(key=lambda x: x["priority"], reverse=True)
    for i, a in enumerate(out, 1):
        a["rank"] = i
    return out


def work_list(path=DATA):
    rows = load(path)
    assets = aggregate(rows)
    result = {
        "client": "Bahrain yacht / car-yacht asset operator (archetype)",
        "dataset": "EngineAD (engine anomaly detection), 200 segments",
        "licence": "Open research dataset (EngineAD)",
        "url": "https://github.com/ashwinsriramoju296/t7-fde-proofs (cached sample)",
        "rows": len(rows),
        "assets": len(assets),
        "high_priority": sum(1 for a in assets if a["band"] == "high"),
        "work_list": assets,
    }
    with open(LOG, "w") as f:
        json.dump(result, f, indent=2)
    print(f"EngineAD rows: {result['rows']} assets: {result['assets']} "
          f"high: {result['high_priority']}")
    for a in assets:
        print(f"  rank {a['rank']}: {a['vehicle_id']} priority {a['priority']} ({a['band']})")
    return result


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self._send(200, {"status": "ok", "service": "bh-fleet-maint"})
            return
        if parsed.path == "/worklist":
            r = work_list()
            self._send(200, {"count": len(r["work_list"]), "work_list": r["work_list"]})
            return
        if parsed.path == "/asset":
            qs = urllib.parse.parse_qs(parsed.query)
            vid = qs.get("id", [None])[0]
            r = work_list()
            for a in r["work_list"]:
                if a["vehicle_id"] == vid:
                    self._send(200, a)
                    return
            self._send(404, {"error": "asset not found"})
            return
        self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


def serve(host="0.0.0.0", port=8010):
    httpd = HTTPServer((host, port), Handler)
    print(f"Serving Bahrain fleet maint on http://{host}:{port}")
    httpd.serve_forever()


def main():
    work_list()


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        serve()
    else:
        main()
