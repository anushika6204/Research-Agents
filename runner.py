import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from adversarial import adversarial_review
from fetcher import fetch_corpus, save_store
from planner import Coverage, DEFAULT_QUESTIONS, sub_queries
from triage import find_conflicts, scored_table
from verify_citations import main as verify_main


def terms(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{4,}", text.lower()))


def locate_source_spans(records: list[dict]) -> tuple[dict, list[dict]]:
    from fetcher import STORE
    span_lookup = {}
    claims = []
    for record in records:
        sid = next(
            (span_id for span_id, data in STORE.items()
             if data["url"] == record["url"]),
            None,
        )
        span_lookup[record["source_id"]] = sid
        claims.append({
            "topic": record["topic"],
            "text": record["text"],
            "span_id": sid,
            "numbers": re.findall(r"\d+(?:\.\d+)?%", record["text"]),
        })
    return span_lookup, claims


def build_brief(records: list[dict], claims: list[dict], conflicts: list[dict],
                table: list[dict], question: str) -> str:
    selected = {}
    topic_order = []
    for claim in claims:
        if claim["topic"] not in selected:
            selected[claim["topic"]] = claim
            topic_order.append(claim["topic"])
    selected_claims = topic_order[:5]

    executive = []
    for topic in selected_claims:
        claim = selected[topic]
        executive.append(f"- {claim['text']} [{claim['span_id']}]")

    conflict_lines = []
    for conflict in conflicts[:3]:
        conflict_lines.append(
            f"- Sources disagree: \"{conflict['left']}\" [{conflict['a']}]; "
            f"\"{conflict['right']}\" [{conflict['b']}]. "
            "Resolution rule: report both; for policy recommendations, prefer the more recent and authoritative source."
        )

    source_lines = [
        "| Source | Published | Authority/recency/independence | URL |",
        "|---|---|---:|---|",
    ]
    for row in table:
        source_lines.append(
            f"| {row['title']} | {row['published']} | "
            f"{row['authority_recency_independence']:.3f} | {row['url']} |"
        )

    return "\n".join([
        "# Research Brief",
        "",
        f"## Research question",
        "",
        question,
        "",
        "## Executive summary",
        "",
        *executive,
        "",
        "## Five findings",
        "",
        *[f"{i + 1}. {claim['text']} [{claim['span_id']}]" for i, claim in
          enumerate(selected[topic] for topic in selected_claims)],
        "",
        "## Contradiction section",
        "",
        *(conflict_lines or ["- No genuine contradiction was detected in the retrieved evidence."]),
        "",
        "## Resolution rule",
        "",
        "Report disagreements without averaging. For decision-making, prioritize the higher-authority and more recent source, while preserving minority evidence.",
        "",
        "## Source table",
        "",
        *source_lines,
        "",
    ])


def run(question: str, gap_requery: bool = True) -> dict:
    started = time.perf_counter()
    questions = sub_queries(question)
    records = fetch_corpus(min_gap=0)
    coverage = Coverage(questions)
    for query in questions:
        query_terms = terms(query)
        supporting = []
        for record in records:
            overlap = query_terms & terms(record["text"] + " " + record["title"])
            if overlap:
                supporting.append(record)
        from fetcher import STORE
        for record in sorted(supporting, key=lambda r: r["source_id"])[:2]:
            span_id = next(span_id for span_id, data in STORE.items() if data["url"] == record["url"])
            coverage.add(query, record["source_id"])

    before = coverage.report()
    if gap_requery:
        for query in coverage.gaps():
            query_terms = terms(query)
            from fetcher import STORE
            matches = []
            for record in records:
                if query_terms & terms(record["text"] + " " + record["title"]):
                    matches.append(record)
            for record in matches[:2]:
                coverage.add(query, record["source_id"])
    after = coverage.report()

    span_lookup, claims = locate_source_spans(records)
    conflicts = find_conflicts(claims)
    table = scored_table(records)
    brief = build_brief(records, claims, conflicts, table, question)
    elapsed = time.perf_counter() - started

    artifacts = Path("artifacts")
    traces = Path("traces")
    artifacts.mkdir(parents=True, exist_ok=True)
    traces.mkdir(parents=True, exist_ok=True)
    save_store(artifacts / "span_store.json")
    (Path("brief.md")).write_text(brief, encoding="utf-8")
    (artifacts / "source_scores.json").write_text(json.dumps(table, indent=2), encoding="utf-8")
    (artifacts / "coverage_before.json").write_text(json.dumps(before, indent=2), encoding="utf-8")
    (artifacts / "coverage_after.json").write_text(json.dumps(after, indent=2), encoding="utf-8")
    (artifacts / "conflicts.json").write_text(json.dumps(conflicts, indent=2), encoding="utf-8")

    findings = [
        {"topic": claim["topic"], "text": claim["text"], "spans": [claim["span_id"]]}
        for claim in claims[:5]
    ]
    review = adversarial_review(findings, claims)
    (artifacts / "adversarial_review.json").write_text(json.dumps(review, indent=2), encoding="utf-8")

    trace = {
        "question": question,
        "sub_queries": questions,
        "coverage_before": before,
        "coverage_after": after,
        "source_count": len({record["source_id"] for record in records}),
        "span_count": len(__import__("fetcher").STORE),
        "conflict_count": len(conflicts),
        "wall_seconds": round(elapsed, 3),
        "provider": "offline-local-corpus",
        "estimated_cost_usd": 0.0,
    }
    (traces / "run.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")
    (traces / "trace_transport.json").write_text(json.dumps({
        "agent_loop": [
            {"phase": "reason", "observation": "Question decomposed"},
            {"phase": "act", "observation": "Fetched local corpus sources"},
            {"phase": "observe", "observation": f"{len(records)} sources evaluated"},
        ]
    }, indent=2), encoding="utf-8")
    (traces / "trace_verification.json").write_text(json.dumps({
        "brief": "brief.md",
        "store": "artifacts/span_store.json",
        "result": "run verify_citations.py",
    }, indent=2), encoding="utf-8")
    return trace


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="*", help="Research question")
    args = parser.parse_args()
    question = " ".join(args.question) or DEFAULT_QUESTIONS[0]
    trace = run(question)
    print(json.dumps(trace, indent=2))
    return verify_main()


if __name__ == "__main__":
    raise SystemExit(main())
