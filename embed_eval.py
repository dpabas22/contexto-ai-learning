"""Embeddings and hybrid search, scored with hit@1 and hit@3 on keyed questions.

Methods compared: keyword (your existing search), embeddings, and hybrid
(keyword + embeddings merged by reciprocal rank fusion, RRF).

Run from the repo root, on the DEVELOPMENT file only:
    pip install sentence-transformers
    python embed_eval.py dev_v1_questions.json

Check the code without downloading a model (numbers are then meaningless):
    python embed_eval.py dev_v1_questions.json --fake-embeddings
"""
import argparse, csv, hashlib, json, sys
from pathlib import Path
import numpy as np
from retrieval import KeywordIndex
import lesson_index as li
from stats_helpers import fmt

ROOT = Path(__file__).parent
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
RRF_K = 60          # the usual RRF constant: a bigger number flattens the rank differences
POOL = 50           # how many results from each method go into the merge
UNITS = li.build_units(ROOT)
IDS = [u.id for u in UNITS]
INDEX = KeywordIndex(UNITS)


# ------------------------------------------------------------------ embedders
def real_embedder():
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(MODEL)
    return lambda texts: np.array(model.encode(texts, normalize_embeddings=True, show_progress_bar=False))


def fake_embedder(dim=64):
    """Deterministic random vectors from a hash of the text. Only for checking that the code runs."""
    def embed(texts):
        out = []
        for t in texts:
            seed = int(hashlib.sha256(t.encode()).hexdigest()[:8], 16)
            v = np.random.default_rng(seed).normal(size=dim)
            out.append(v / np.linalg.norm(v))
        return np.array(out)
    return embed


# ------------------------------------------------------------------ the three rankings
def keyword_ranking(q):
    return [a for a, _ in INDEX.search(q, k=POOL, min_score=0.0)]


def embedding_ranking(q_vec, unit_vecs):
    sims = unit_vecs @ q_vec                      # cosine similarity: vectors are already length 1
    order = np.argsort(-sims)[:POOL]
    return [IDS[i] for i in order], float(sims[order[0]])


def rrf(*rankings):
    """Reciprocal rank fusion: each list gives 1/(k+rank) to its items; add up and sort."""
    score = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            score[item] = score.get(item, 0.0) + 1.0 / (RRF_K + rank)
    return [i for i, _ in sorted(score.items(), key=lambda x: -x[1])]


def hit(ranked, key_ids, k):
    return bool(set(ranked[:k]) & set(key_ids))


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("questions")
    ap.add_argument("--fake-embeddings", action="store_true")
    ap.add_argument("--out", default="embed_eval_results.csv")
    args = ap.parse_args()
    if "test_v1" in Path(args.questions).name:
        sys.exit("The frozen test is not run here. It is run once, inside the final run.")

    data = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    embed = fake_embedder() if args.fake_embeddings else real_embedder()
    unit_vecs = embed([u.text[:400] for u in UNITS])
    q_vecs = embed([d["question"] for d in data])

    rows, per_group, top1 = [], {}, {}
    for d, qv in zip(data, q_vecs):
        kw = keyword_ranking(d["question"])
        em, top_score = embedding_ranking(qv, unit_vecs)
        hy = rrf(kw, em)
        top1.setdefault(d["type"], []).append(top_score)
        rows.append({"id": d["id"], "type": d["type"], "question": d["question"],
                     "keyword_top3": ";".join(kw[:3]), "embed_top3": ";".join(em[:3]),
                     "hybrid_top3": ";".join(hy[:3]), "embed_top1_cosine": round(top_score, 3)})
        if d["key_quality"] in ("strong", "weak") and d["type"] in ("findable", "translate"):
            g = per_group.setdefault((d.get("group"), d["type"]), [])
            g.append((d["key_quality"], d["key_units"], kw, em, hy))

    for (group, typ), items in per_group.items():
        strong = [x for x in items if x[0] == "strong"]
        print(f"\n{group} | {typ}: {len(items)} keyed ({len(strong)} strong)")
        print("| Method | hit@1 strong | hit@3 strong | hit@3 strong+weak |\n|---|---|---|---|")
        for name, pos in (("keyword", 2), ("embeddings", 3), ("hybrid", 4)):
            h1 = sum(hit(x[pos], x[1], 1) for x in strong)
            h3 = sum(hit(x[pos], x[1], 3) for x in strong)
            h3all = sum(hit(x[pos], x[1], 3) for x in items)
            print(f"| {name} | {h1}/{len(strong)} | {fmt(h3, len(strong))} | {fmt(h3all, len(items))} |")

    print("\nTop embedding cosine by question type (use this on DEVELOPMENT data to choose a refusal threshold):")
    for t, v in sorted(top1.items()):
        print(f"  {t:18s} n={len(v):3d}  mean={np.mean(v):.2f}  min={np.min(v):.2f}  max={np.max(v):.2f}")

    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nPer-question results saved to {args.out}")


if __name__ == "__main__":
    main()
