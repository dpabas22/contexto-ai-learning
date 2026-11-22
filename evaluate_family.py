"""Score the family questions: python evaluate_family.py
Shopping questions: hit@1 / hit@3 per method. Out-of-scope: should be refused."""
import json
from pathlib import Path
from retrieval import KeywordIndex, guarded_route, lookup, route
import lesson_index as li

root = Path(__file__).parent
units = li.build_units(root); idx = KeywordIndex(units); ids = {u.id for u in units}
data = json.loads((root / "eval_queries_family.json").read_text(encoding="utf-8"))["queries"]

def top(name, q):
    if name == "lookup":
        return [x[0] if isinstance(x, tuple) else x for x in lookup(q, units)[:3]]
    if name == "keyword":
        return [a for a, _ in idx.search(q, k=3, min_score=0.12)]
    return [a for a, _ in guarded_route(q, units, idx, k=3, min_score=0.12)[1]]

shop = [d for d in data if d["type"] == "shopping"]
oos = [d for d in data if d["type"] == "out_of_scope"]
print(f"{len(units)} lesson units | {len(shop)} shopping | {len(oos)} out-of-scope\n")
print("| Method | Hit@1 | Hit@3 | Missed |\n|---|---|---|---|")
for name in ("lookup", "keyword", "router"):
    h1 = h3 = 0; miss = []
    for d in shop:
        exp = [e for e in d["expected"] if e in ids]
        t = top(name, d["query"])
        h1 += bool(t) and t[0] in exp
        ok = bool(set(t) & set(exp)); h3 += ok
        if not ok: miss.append(d["id"])
    print(f"| {name} | {h1}/{len(shop)} | {h3}/{len(shop)} | {', '.join(miss) or '-'} |")
refused = sum(1 for d in oos if not top("router", d["query"]))
print(f"\nOut-of-scope correctly refused by router (with scope guard): {refused}/{len(oos)}")
