"""The scope guard must refuse health/cooking questions and leave language questions alone."""
import json
from pathlib import Path

import pytest

import lesson_index
from retrieval import KeywordIndex, guarded_route, out_of_scope

ROOT = Path(__file__).parent


@pytest.mark.parametrize("query,reason", [
    ("is this face paint safe for skin?", "health"),
    ("Can kids eat this fish?", "health"),
    ("how to cook nopal?", "cooking"),
    ("idha epdi samikanum?", "cooking"),
    ("is it healthy for my baby", "health"),
])
def test_refuses_out_of_scope(query, reason):
    assert out_of_scope(query) == reason


@pytest.mark.parametrize("query", [
    "how do I say it is safe in Spanish",
    "how do I make an appointment at the clinic",
    "what does cocinar mean",
    "Organic eggs available?",
    "Do you have any good tour operators contact? Reliable and safe.",
    "Show me the verb ser",
])
def test_leaves_language_questions_alone(query):
    assert out_of_scope(query) is None


def test_no_existing_eval_query_is_refused_by_mistake():
    queries = json.loads((ROOT / "eval_queries.json").read_text(encoding="utf-8"))["queries"]
    family = json.loads((ROOT / "eval_queries_family.json").read_text(encoding="utf-8"))["queries"]
    for item in queries + [f for f in family if f["type"] != "out_of_scope"]:
        assert out_of_scope(item["query"]) is None, item["query"]


def test_guarded_route_returns_no_lessons_when_refused():
    units = lesson_index.build_units(ROOT)
    method, results = guarded_route("how to cook nopal?", units, KeywordIndex(units), k=3, min_score=0.12)
    assert method.startswith("out_of_scope") and results == []
