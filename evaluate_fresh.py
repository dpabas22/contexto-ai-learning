"""Held-out family questions: python evaluate_fresh.py"""
import json
from pathlib import Path
from retrieval import KeywordIndex, guarded_route, lookup
import lesson_index as li

root = Path(__file__).parent
units = li.build_units(root); idx = KeywordIndex(units)
data = json.loads((root / "eval_queries_fresh.json").read_text(encoding="utf-8"))["queries"]

def top(method, q):
    if method == "lookup":
        return [x[0] if isinstance(x, tuple) else x for x in lookup(q, units)[:3]]
    if method == "keyword":
        return [a for a, _ in idx.search(q, k=3, min_score=0.12)]
    return [a for a, _ in guarded_route(q, units, idx, k=3, min_score=0.12)[1]]

by = lambda t: [d for d in data if d["type"] == t]
find = [d for d in data if d["type"] in ("lookup", "grammar") and d["expected"]]
nocov = [d for d in data if d["type"] in ("lookup", "grammar") and not d["expected"]]
trans = by("translate")
print(f"{len(data)} questions: {len(find)} findable | {len(nocov)} not covered | {len(trans)} sentences to translate\n")
print("Findable questions (a lesson exists):\n| Method | Hit@1 | Hit@3 |\n|---|---|---|")
for m in ("lookup", "keyword", "router"):
    h1 = h3 = 0
    for d in find:
        t = top(m, d["query"])
        h1 += bool(t) and t[0] in d["expected"]; h3 += bool(set(t) & set(d["expected"]))
    print(f"| {m} | {h1}/{len(find)} | {h3}/{len(find)} |")
ref = sum(1 for d in nocov if not top("router", d["query"]))
print(f"\nNot-covered questions correctly refused by router: {ref}/{len(nocov)}")
print("Wrongly answered with a lesson:", ", ".join(d["id"] for d in nocov if top("router", d["query"])) or "-")
got = sum(1 for d in trans if top("router", d["query"]))
print(f"\nSentences to translate: router showed some lesson for {got}/{len(trans)}; "
      "none of these can be answered by finding a lesson (needs generation).")
