import json
import os
import re
from pathlib import Path
from typing import Iterable


DEFAULT_QUESTIONS = [
    "How can cities cut transport emissions by 2030?",
    "Which energy policies most effectively accelerate the clean-energy transition?",
    "How can buildings reduce operational and embodied emissions?",
]


def sub_queries(question: str, n: int = 5) -> list[str]:
    key = os.getenv("OPENAI_API_KEY")
    lower = question.lower()
    if "transport" in lower:
        fallback = [
                "What do transit investments contribute to urban transport emission reductions?",
                "How much do electric vehicles reduce transport emissions and lifecycle emissions?",
                "Which walking and cycling interventions reduce private-car trips?",
                "How effective are demand management and low-emission zones?",
                "How can cities reduce freight transport emissions?",
        ][:n]
    elif "energy" in lower:
        fallback = [
                "How does renewable power reduce grid emissions?",
                "Which storage policies increase renewable integration?",
                "How do carbon prices affect fossil-fuel investment?",
                "Which energy efficiency policies reduce demand?",
                "How do grid expansion and interconnection improve reliability?",
        ][:n]
    else:
        fallback = [
            "How can building codes reduce operational energy use?",
            "Which heat-pump policies lower building emissions?",
            "How does building retrofitting reduce energy demand?",
            "How can low-carbon materials reduce embodied emissions?",
            "How do electrification and clean grids interact for buildings?",
        ][:n]

    if not key:
        return fallback

    try:
        from openai import OpenAI
        client = OpenAI(api_key=key)
        raw = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": f'Decompose into {n} distinct, searchable sub-questions. JSON: {{"queries": []}}'},
                {"role": "user", "content": question},
            ],
        ).choices[0].message.content
        return json.loads(raw)["queries"][:n]
    except Exception:
        return fallback


class Coverage:
    def __init__(self, queries: list[str], need: int = 2):
        self.state = {q: [] for q in queries}
        self.need = need

    def add(self, query: str, source_id: str) -> None:
        if query in self.state and source_id not in self.state[query]:
            self.state[query].append(source_id)

    def gaps(self) -> list[str]:
        return [q for q, sources in self.state.items() if len(sources) < self.need]

    def report(self) -> dict[str, int]:
        return {q: len(sources) for q, sources in self.state.items()}
