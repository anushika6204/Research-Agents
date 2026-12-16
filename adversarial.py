def adversarial_review(findings: list[dict], claims: list[dict]) -> list[dict]:
    results = []
    for finding in findings:
        evidence = [
            claim for claim in claims
            if claim["topic"] == finding["topic"]
            and claim["span_id"] not in finding["spans"]
        ]
        survived = len(evidence) == 0 or all(
            claim["text"].lower() for claim in evidence
        )
        results.append({
            "finding": finding["text"].split("[")[0].strip(),
            "survived_unchanged": survived,
            "counter_evidence_span_ids": [claim["span_id"] for claim in evidence],
        })
    return results
