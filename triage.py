import datetime
import json
from urllib.parse import urlparse

AUTHORITY = {
    "gov": 1.0,
    "edu": 0.9,
    "org": 0.7,
    "com": 0.5,
}


def score(url: str, published: str | None, independence: float = 1.0) -> float:
    host = urlparse(url).netloc.lower()
    suffix = host.rsplit(".", 1)[-1] if "." in host else "other"
    base = AUTHORITY.get(suffix, 0.4)
    if published:
        age_days = (datetime.date.today() - datetime.date.fromisoformat(published)).days
        base *= max(0.4, 1 - age_days / 3650)
    return round(base * independence, 3)


def scored_table(records: list[dict]) -> list[dict]:
    origins: dict[str, int] = {}
    result = []
    for record in records:
        host = urlparse(record["url"]).netloc
        origins[host] = origins.get(host, 0) + 1
    for record in records:
        host = urlparse(record["url"]).netloc
        independence = 1.0 if origins[host] == 1 else 0.85
        result.append({
            "source_id": record["source_id"],
            "title": record["title"],
            "url": record["url"],
            "published": record["published"],
            "authority_recency_independence": score(record["url"], record["published"], independence),
        })
    return result


def find_conflicts(claims: list[dict]) -> list[dict]:
    conflicts = []
    for i, left in enumerate(claims):
        for right in claims[i + 1:]:
            if left["span_id"] == right["span_id"]:
                continue
            if left["topic"] == right["topic"] and left["numbers"] and right["numbers"]:
                if set(left["numbers"]) != set(right["numbers"]):
                    conflicts.append({
                        "a": left["span_id"],
                        "b": right["span_id"],
                        "issue": f"Different estimates are given for {left['topic']}.",
                        "left": left["text"],
                        "right": right["text"],
                    })
    return conflicts
