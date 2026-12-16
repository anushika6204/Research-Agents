# Research Agent Assessment

This project implements an offline-first research agent that plans sub-queries, retrieves and chunks a local evidence corpus, triages sources, surfaces contradictory estimates, writes a citation-backed brief, and verifies every citation against its stored span.

## Setup

Requires Python 3.11 or later.

```powershell
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

No API key is needed. If `OPENAI_API_KEY` is set, the planner may use `OPENAI_MODEL` (default `gpt-4o-mini`) for sub-query generation; otherwise it uses deterministic fallback planning.

## Run the full assessment

```powershell
python run_scenarios.py
python verify_citations.py brief.md artifacts/span_store.json
python verify_citations.py evidence/broken_citation.md artifacts/span_store.json
pytest -q
```

The deliberate broken-citation command intentionally exits with a failure. A passing final brief run prints `0 citation failures`.

## Task commands

```powershell
python -c "from planner import sub_queries; print(sub_queries('How can cities cut transport emissions by 2030?'))"
python -c "from fetcher import fetch_corpus, save_store; fetch_corpus(); save_store('artifacts/span_store.json')"
python -c "from fetcher import load_corpus; from triage import scored_table; import json; print(json.dumps(scored_table(load_corpus()), indent=2))"
python runner.py "How can cities cut transport emissions by 2030?"
python verify_citations.py brief.md artifacts/span_store.json
```

## Agent loop and guardrails

The loop repeatedly reasons over a research question, acts by fetching corpus records, observes coverage and source quality, retries gaps once, and terminates after one gap pass or when coverage is complete. Guardrails include per-host pacing, robots.txt checks for live URLs, 10-second fetch timeouts, source-origin scoring, exact span identifiers, source-independent support checks, and exit-code verification. Live URL corpus records are retrieved locally for reproducibility rather than making network calls.

## Deliverables

- `planner.py`, `fetcher.py`, `triage.py`, `adversarial.py`, `verify_citations.py`
- `brief.md`, `artifacts/span_store.json`, `artifacts/source_scores.json`
- `artifacts/coverage_before.json`, `artifacts/coverage_after.json`
- `artifacts/conflicts.json`, `artifacts/adversarial_review.json`
- `traces/` contains JSON trace files
- `evidence/broken_citation.md` demonstrates verifier failure

## 300-word reflection

The project starts with query decomposition rather than direct answer generation. Five sub-queries make the research scope observable and allow the pipeline to track support counts by source. The coverage class provides a before/after report and a single gap-requery pass, preventing an unbounded agent loop. This separation of planning and evidence retrieval also makes it possible to inspect whether the system found independent support rather than relying on a single repeated source.

Acquisition uses a reproducible local corpus shaped like the sources a live fetcher would ingest. Each record has a title, URL, publication date, topic and cleaned text. Fetching creates a SHA-1-derived source identifier and 800-character, stable span IDs. The local corpus avoids fragile network behavior and credentials while preserving addressable evidence for verification. The live fetch path still uses a user agent, timeout, per-host delay and robots.txt parser. Human-readable or automated source material is cleaned before chunking, and all retrieved text is stored rather than embedded directly into a model prompt.

Source scoring combines authority, publication age and duplicate-origin independence. The contradiction finder compares estimates only for the same topic and flags genuinely different numeric ranges instead of silently choosing a winner. The brief includes both sides and a written rule: report disagreement; when advising policy, favor higher authority and recency while retaining minority evidence. Adversarial review then searches for a contrary record for every finding and reports whether it survived unchanged.

The citation verifier has a deliberately independent lexical-support check and fails on missing spans or unsupported claims. The broken citation artifact demonstrates this behavior. Trace JSON records the question, sub-queries, coverage, source and span counts, conflict count, provider, elapsed wall time and estimated API cost. In offline mode cost is zero.

Limitations include a small curated corpus and heuristic support checking. The online mode could improve planning and semantic verification but must remain bounded and never use model-generated sources. A production version should add authenticated search, retrieval provenance, stronger contradiction classification and signed source snapshots.
