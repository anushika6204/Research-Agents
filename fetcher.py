import hashlib
import json
import time
import urllib.parse
import urllib.robotparser
from pathlib import Path

import requests

try:
    import trafilatura
except ImportError:
    trafilatura = None


UA = "ResearchAgentAssessment/1.0"
_last: dict[str, float] = {}
STORE: dict[str, dict] = {}
CORPUS_FILE = Path(__file__).parent / "data" / "corpus.json"


def _allowed(url: str) -> bool:
    parts = urllib.parse.urlparse(url)
    robots = urllib.robotparser.RobotFileParser()
    robots.set_url(f"{parts.scheme}://{parts.netloc}/robots.txt")
    try:
        robots.read()
    except Exception:
        return True
    return robots.can_fetch(UA, url)


def fetch(url: str, min_gap: float = 1.5, text: str | None = None) -> str:
    host = urllib.parse.urlparse(url).netloc
    if not _allowed(url) and text is None:
        return "denied by robots.txt"
    gap = time.time() - _last.get(host, 0)
    if gap < min_gap:
        time.sleep(min_gap - gap)
    _last[host] = time.time()

    if text is None:
        response = requests.get(url, timeout=10, headers={"User-Agent": UA})
        response.raise_for_status()
        extracted = trafilatura.extract(response.text) if trafilatura else response.text
        cleaned = extracted or ""
    else:
        cleaned = text

    sid = hashlib.sha1(url.encode()).hexdigest()[:10]
    span_count = 0
    for i in range(0, len(cleaned), 800):
        span_id = f"{sid}#{i // 800}"
        STORE[span_id] = {"url": url, "text": cleaned[i:i + 800]}
        span_count += 1
    return f"stored {sid} ({len(cleaned)} chars, {span_count} spans)"


def load_corpus() -> list[dict]:
    return json.loads(CORPUS_FILE.read_text(encoding="utf-8"))


def save_store(path: str | Path) -> None:
    Path(path).write_text(json.dumps(STORE, indent=2, ensure_ascii=False), encoding="utf-8")


def fetch_corpus(min_gap: float = 0) -> list[dict]:
    records = load_corpus()
    for record in records:
        record["fetch_result"] = fetch(record["url"], min_gap=min_gap, text=record["text"])
    return records
