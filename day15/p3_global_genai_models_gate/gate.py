"""GenAI ecosystem gate (GenAI, industry 48).

Reads the GitHub search total for repositories tagged 'generative-ai' and
reports a size band for the GenAI open-source ecosystem.
Runs locally: python gate.py
"""
import json
import urllib.request

GITHUB_SEARCH_URL = "https://api.github.com/search/repositories?q=topic:generative-ai&per_page=1"


def fetch_search(url=GITHUB_SEARCH_URL):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def parse_total(data):
    return (data or {}).get("total_count")


def parse_incomplete(data):
    return bool((data or {}).get("incomplete_results", False))


def classify(total):
    if total is None:
        return "unknown"
    if total >= 20000:
        return "large"
    if total >= 5000:
        return "growing"
    return "small"


def run(url=GITHUB_SEARCH_URL):
    data = fetch_search(url)
    total = parse_total(data)
    return {
        "source": url,
        "topic": "generative-ai",
        "total_repos": total,
        "incomplete": parse_incomplete(data),
        "band": classify(total),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
