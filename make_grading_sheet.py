"""Make the blind rating sheet for the native speaker, plus a private key.

    python make_grading_sheet.py outputs.jsonl grading_sample_v1.json --out-prefix grading

Writes  grading_sheet.csv        (send this one: question number, shuffled answers, empty marks)
        grading_key_PRIVATE.csv  (keep this one: which pipelines wrote which answer)
Pipeline R is not on the sheet: it shows lessons, not Spanish answers, and is scored by hit@3.
"""
import argparse, csv, json, random, re
from pathlib import Path

SHOWN = ("A", "B", "C")
SEED = 20261228


def clean(text):
    """Remove anything that would tell the rater which pipeline wrote an answer."""
    text = re.sub(r"\[[a-z]+:[^\]\s]+\]", "", text)                        # lesson ids like [phrase:p008]
    text = re.sub(r"no matching lesson in the app yet\.?", "", text, flags=re.I)
    text = re.sub(r"\[dry run\][^\n]*", "", text)
    text = re.sub(r"\s+", " ", text)
    return re.sub(r"\s+([.,;:!?])", r"\1", text).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outputs")
    ap.add_argument("sample")
    ap.add_argument("--out-prefix", default="grading")
    args = ap.parse_args()

    ids = json.loads(Path(args.sample).read_text())["ids"]
    questions = {}
    for r in map(json.loads, open(args.outputs, encoding="utf-8")):
        if r["pipeline"] in SHOWN:
            questions.setdefault(r["id"], {})[r["pipeline"]] = clean(r["answer"])
    # question text comes from the outputs' source file name in the key; take it from the questions file instead
    qtext = {}
    for name in ("test_v1_questions.json", "dev_v1_questions.json"):
        if Path(name).exists():
            for d in json.loads(Path(name).read_text(encoding="utf-8")):
                qtext[d["id"]] = d["question"]

    order = [i for i in ids if i in questions]
    random.Random(SEED).shuffle(order)                       # question order is shuffled too
    sheet, key = [], []
    for n, qid in enumerate(order, start=1):
        groups = {}
        for p, text in questions[qid].items():
            groups.setdefault(text.lower(), {"text": text, "pipes": []})["pipes"].append(p)   # identical answers appear once
        options = list(groups.values())
        random.Random(f"{SEED}-{qid}").shuffle(options)
        for letter, o in zip("ABCDEFG", options):
            sheet.append({"q_no": n, "question": qtext.get(qid, qid), "option": letter, "answer": o["text"], "mark_0_1_2": "", "note": ""})
            key.append({"q_no": n, "id": qid, "option": letter, "pipelines": ";".join(sorted(o["pipes"]))})

    for name, rows in ((f"{args.out_prefix}_sheet.csv", sheet), (f"{args.out_prefix}_key_PRIVATE.csv", key)):
        with open(name, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
        print("wrote", name, len(rows), "rows")


if __name__ == "__main__":
    main()
