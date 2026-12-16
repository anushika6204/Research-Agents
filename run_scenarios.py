import json
from pathlib import Path

from planner import DEFAULT_QUESTIONS
from runner import run
from verify_citations import main as verify


def main() -> int:
    results = []
    for index, question in enumerate(DEFAULT_QUESTIONS, start=1):
        result = run(question)
        results.append(result)
        Path("traces", f"scenario_{index}.json").write_text(
            json.dumps({
                "scenario": index,
                "question": question,
                "trace": result,
            }, indent=2),
            encoding="utf-8",
        )
    Path("artifacts", "three_scenario_metrics.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    run(DEFAULT_QUESTIONS[0])
    print(json.dumps(results, indent=2))
    return verify()


if __name__ == "__main__":
    raise SystemExit(main())
