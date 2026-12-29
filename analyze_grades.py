"""Summarise the native speaker's marks by pipeline.

    python analyze_grades.py grading_sheet_filled.csv grading_key_PRIVATE.csv

Prints, per pipeline: how many 0, 1 and 2 marks, the mean mark, and the share of 2s with a 95% range.
Then head-to-head counts per question (which pipeline got the higher mark), and every note for a 0 or 1,
grouped by pipeline, ready for the error analysis.
"""
import csv, sys
from itertools import combinations
from stats_helpers import fmt

PIPES = ("A", "B", "C")


def main():
    sheet = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
    key = {(r["q_no"], r["option"]): r for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig"))}
    marks, notes = {p: {} for p in PIPES}, {p: [] for p in PIPES}
    for r in sheet:
        if r["mark_0_1_2"].strip() == "":
            continue
        m = int(r["mark_0_1_2"])
        for p in key[(r["q_no"], r["option"])]["pipelines"].split(";"):
            marks[p][r["q_no"]] = m                       # an answer shared by two pipelines counts for both
            if m < 2 and r["note"].strip():
                notes[p].append((r["q_no"], m, r["note"].strip()))

    print("| Pipeline | graded | 0 | 1 | 2 | mean | share of 2s |\n|---|---|---|---|---|---|---|")
    for p in PIPES:
        v = list(marks[p].values())
        if v:
            print(f"| {p} | {len(v)} | {v.count(0)} | {v.count(1)} | {v.count(2)} | {sum(v)/len(v):.2f} | {fmt(v.count(2), len(v))} |")

    print("\nHead to head (questions where both were graded): first better / tie / second better")
    for a, b in combinations(PIPES, 2):
        common = set(marks[a]) & set(marks[b])
        better = sum(marks[a][q] > marks[b][q] for q in common)
        worse = sum(marks[a][q] < marks[b][q] for q in common)
        print(f"  {a} vs {b}: {better} / {len(common) - better - worse} / {worse}   (n={len(common)})")

    print("\nNotes on marks of 0 or 1 (for the error analysis):")
    for p in PIPES:
        for q, m, n in notes[p]:
            print(f"  {p} q{q} mark {m}: {n}")


if __name__ == "__main__":
    main()
