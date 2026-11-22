"""'Also in ...' links: which other lessons contain the same word.
Two layers, no AI: (1) automatic, the same Spanish word in another tab;
(2) SEE_ALSO, hand-written pointers the code cannot guess."""
import json
from functools import lru_cache
from pathlib import Path

from mentor_registry import SCENARIO_FILES

TAB_NAMES = {"market": "Market", "hospital": "Hospital", "papeleria": "Papelería",
             "school": "School", "basics": "Basics"}

SEE_ALSO = {
    "vocab:papeleria:cinta adhesiva": ["Basics › colours"],
    "vocab:papeleria:marcador": ["Basics › colours"],
    "vocab:papeleria:colores": ["Basics › colours"],
    "vocab:market:cortar": ["Basics › sizes"],
    "vocab:market:trozos pequeños": ["Basics › sizes"],
    "vocab:market:barato": ["Basics › sizes"],
    "vocab:market:caro": ["Basics › sizes"],
    "vocab:market:fresco": ["Basics › tastes"],
    "vocab:hospital:dolor de cabeza": ["Basics › body"],
    "vocab:hospital:dolor de garganta": ["Basics › body"],
}


def _category(entry):
    return entry.get("context", "").split("/")[-1]


@lru_cache(maxsize=4)
def _build(base):
    where = {}
    for scenario, filename in SCENARIO_FILES.items():
        entries = json.loads((Path(base) / filename).read_text(encoding="utf-8"))["vocabulary"]
        for entry in entries:
            key = entry["spanish"].strip().lower()
            where.setdefault(key, []).append((scenario, _category(entry), entry["spanish"]))
    also = {}
    for items in where.values():
        for scenario, _cat, word in items:
            labels = [f"{TAB_NAMES[s]} › {c}" if c else TAB_NAMES[s]
                      for s, c, _w in items if s != scenario]
            if labels:
                also[f"vocab:{scenario}:{word}"] = labels
    for uid, extra in SEE_ALSO.items():
        merged = also.get(uid, [])
        also[uid] = merged + [x for x in extra if x not in merged]
    return also


def build_also_in(base=None):
    """{lesson id: [labels of other lessons that contain the same word]}"""
    return dict(_build(str(base or Path(__file__).parent)))
