import json
import re
import sys
from pathlib import Path

from fetcher import STORE

CITE = re.compile(r"\[([0-9a-f]{10}#[0-9]+)\]")
NEGATIONS = ("not", "never", "no evidence", "unable")


def supported(claim: str, span_text: str) -> bool:
    claim_words = {
        word.strip(".,;:()").lower()
        for word in claim.split()
        if len(word.strip(".,;:()")) >= 5
    }
    span_lower = span_text.lower()
    if claim_words:
        overlap = sum(1 for word in claim_words if word in span_lower)
        if overlap >= max(2, len(claim_words) * 0.12):
            claim_negative = any(word in claim.lower() for word in NEGATIONS)
            span_negative = any(word in span_lower for word in NEGATIONS)
            return claim_negative == span_negative
    return False


def load_store(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(path="brief.md", store_path="artifacts/span_store.json") -> int:
    global STORE
    if Path(store_path).exists():
        STORE.clear()
        STORE.update(load_store(store_path))

    failures = []
    for line_number, line in enumerate(open(path, encoding="utf-8"), start=1):
        for span_id in CITE.findall(line):
            if span_id not in STORE:
                failures.append((line_number, span_id, "span does not exist"))
                continue
            if not supported(line, STORE[span_id]["text"]):
                failures.append((line_number, span_id, "span does not support the claim"))
    for line_number, span_id, reason in failures:
        print(f"FAIL line {line_number}: {span_id} - {reason}")
    print(f"{len(failures)} citation failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
