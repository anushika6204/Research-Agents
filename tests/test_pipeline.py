import json
from pathlib import Path

from fetcher import STORE, fetch_corpus
from planner import Coverage, sub_queries
from triage import find_conflicts, scored_table
from verify_citations import supported


def test_planner_and_coverage():
    queries = sub_queries("How can cities cut transport emissions by 2030?")
    assert 4 <= len(queries) <= 5
    coverage = Coverage(queries)
    coverage.add(queries[0], "source-a")
    coverage.add(queries[0], "source-b")
    assert coverage.gaps()


def test_corpus_fetches_at_least_fifteen_spans_across_five_sources():
    records = fetch_corpus(min_gap=0)
    assert len(STORE) >= 15
    assert len({record["source_id"] for record in records}) >= 5


def test_triage_and_conflict_detection():
    records = fetch_corpus(min_gap=0)
    table = scored_table(records)
    assert len(table) == len(records)
    claims = [
        {"topic": "transit", "text": "Emission reduction is 20 percent.", "span_id": "a"*10+"#0", "numbers": ["20%"]},
        {"topic": "transit", "text": "Emission reduction is 12 percent.", "span_id": "b"*10+"#0", "numbers": ["12%"]},
    ]
    assert find_conflicts(claims)


def test_support_checker_accepts_matching_span_and_rejects_broken_claim():
    assert supported("Battery electric vehicles have lower lifecycle emissions.", "Battery electric vehicles produce lower lifecycle greenhouse gas emissions than comparable gasoline cars.")
    assert not supported("The moon is made of cheese.", "Battery electric vehicles produce lower lifecycle greenhouse gas emissions.")
