"""Score search methods on a labelled question file.

Run from the repo root (next to retrieval.py and lesson_index.py):
    python score_hit3.py dev_v1_questions.json
    python score_hit3.py eval_queries_fresh.json --repo-format   (check against the old scripts)

hit@k = the share of findable questions whose acceptable lesson appears in the top k results.
"""
import json, sys
from pathlib import Path
from retrieval import KeywordIndex, guarded_route, lookup
import lesson_index as li
from stats_helpers import fmt

ROOT = Path(__file__).parent
MIN_SCORE = 0.12   # same keyword threshold as evaluate_fresh.py
K = 3

units = li.build_units(ROOT)
index = KeywordIndex(units)


def ranked_ids(method, query):
    """Return the lesson ids a method shows for a query (best first, at most K)."""
    if method == "lookup":
        return [x[0] if isinstance(x, tuple) else x for x in lookup(query, units)[:K]]
    if method == "keyword":
        return [a for a, _ in index.search(query, k=K, min_score=MIN_SCORE)]
    return [a for a, _ in guarded_route(query, units, index, k=K, min_score=MIN_SCORE)[1]]


def hit_at_k(ranked, key_ids, k=K):
    """True if any acceptable lesson id is among the first k results."""
    return bool(set(ranked[:k]) & set(key_ids))


def load(path, repo_format):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not repo_format:
        return data
    out = []   # adapter for the older eval_queries_*.json files
    for d in data["queries"]:
        if d["type"] in ("lookup", "grammar"):
            kind = "findable" if d["expected"] else "not_covered"
            out.append({"id": d["id"], "question": d["query"], "type": kind,
                        "key_units": d["expected"], "key_quality": "strong" if d["expected"] else "na"})
        elif d["type"] == "translate":
            out.append({"id": d["id"], "question": d["query"], "type": "translate",
                        "key_units": [], "key_quality": "na"})
    return out


def table(title, qs):
    """hit@1 / hit@3 per method for one group of keyed questions."""
    strong = [d for d in qs if d["key_quality"] == "strong"]
    print(f"\n{title}: {len(qs)} scored ({len(strong)} strong)")
    print("| Method | hit@1 strong | hit@3 strong | hit@3 strong+weak |\n|---|---|---|---|")
    for m in ("lookup", "keyword", "router"):
        h1 = h3 = h3all = 0
        for d in qs:
            r = ranked_ids(m, d["question"])
            ok3 = hit_at_k(r, d["key_units"], 3)
            h3all += ok3
            if d["key_quality"] == "strong":
                h1 += hit_at_k(r, d["key_units"], 1)
                h3 += ok3
        print(f"| {m} | {h1}/{len(strong)} | {fmt(h3, len(strong))} | {fmt(h3all, len(qs))} |")


def report(data):
    scored = lambda t: [d for d in data if d["type"] == t and d["key_quality"] in ("strong", "weak")]
    broad = [d for d in data if d["type"] == "findable" and d["key_quality"] == "broad"]
    print(f"{len(data)} questions | broad-key questions (reported separately): {len(broad)}")

    table("Word and topic search (findable questions)", scored("findable"))
    if scored("translate"):
        table("Sentence lesson guide (translate questions that have lessons)", scored("translate"))

    if broad:
        print("\nBroad-key questions, hit@3 (questions with no listed key units count as misses):")
        for m in ("lookup", "keyword", "router"):
            n = sum(1 for d in broad if d["key_units"] and hit_at_k(ranked_ids(m, d["question"]), d["key_units"], 3))
            print(f"  {m}: {n}/{len(broad)}")

    print("\nShould show NO lesson (not covered, out of scope, sensitive), router:")
    for t in ("not_covered", "out_of_scope", "sensitive"):
        xs = [d for d in data if d["type"] == t]
        if xs:
            wrong = [d["id"] for d in xs if ranked_ids("router", d["question"])]
            print(f"  {t}: correct {len(xs) - len(wrong)}/{len(xs)}; wrongly showed a lesson: {', '.join(wrong) or '-'}")

    lg = [d for d in data if d["type"] == "learning_guidance"]
    if lg:
        shown = [d["id"] for d in lg if ranked_ids("router", d["question"])]
        print(f"\nLearning guidance (graded on the rubric, not here): router showed a lesson for {len(shown)}/{len(lg)}.")

    nokey = [d for d in data if d["type"] == "translate" and d["key_quality"] not in ("strong", "weak")]
    if nokey:
        got = sum(1 for d in nokey if ranked_ids("router", d["question"]))
        print(f"\nSentences with no lesson key ({len(nokey)}): router showed a lesson for {got} (unhelpful when no lesson exists).")


def main():
    path = sys.argv[1]
    data = load(path, "--repo-format" in sys.argv)
    groups = []
    for d in data:
        g = d.get("group")
        if g not in groups:
            groups.append(g)
    if groups == [None]:
        report(data)
        return
    # Headline = real people. Synthetic (AI-written) questions are always reported on their own.
    groups.sort(key=lambda g: (g != "family_friends", g))
    for g in groups:
        sub = [d for d in data if d.get("group") == g]
        tag = "HEADLINE (real people)" if g == "family_friends" else ("SEPARATE, synthetic" if "synthetic" in (g or "") else "")
        print(f"\n==================== {g}: {len(sub)} questions {tag}")
        report(sub)


if __name__ == "__main__":
    main()
