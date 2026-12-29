"""Sentence pipelines R, A, B, C.

R  router only (what the app shows today, no AI)
A  classic RAG: retrieve lessons, then the AI answers using them
B  translate first, the AI tags the words, code looks each word up, gaps are logged
C  AI alone (control)

Run from the repo root. Development file, safe to run many times:
    python pipelines.py dev_v1_questions.json --pipelines R,A,B,C --out outputs_dev.jsonl --dry-run
With the real model (set GROQ_API_KEY and GROQ_MODEL first):
    python pipelines.py dev_v1_questions.json --out outputs_dev.jsonl
The frozen test file can be run ONCE (see the guard in check_test_run_allowed).
"""
import argparse, hashlib, json, os, re, sys, time
from pathlib import Path
from retrieval import KeywordIndex, guarded_route, lookup, route
import lesson_index as li

ROOT = Path(__file__).parent
K, MIN_SCORE = 3, 0.12
UNITS = li.build_units(ROOT)
BY_ID = {u.id: u for u in UNITS}
INDEX = KeywordIndex(UNITS)

# Fingerprints of the frozen test files (from TEST_V1_FREEZE_MANIFEST.md).
TEST_JSON_SHA256 = "9637f7d36a9530ed62980a17414cf8d92f4b59c2e4d0978b97828378cbb4e146"
LOCK_FILE = ROOT / "TEST_RUN_DONE.txt"

PROMPT_VERSION = "v2-dev-2026-12-29"   # written after the first real smoke test on development questions

POLICY = """You are the helper inside Contexto, a Spanish learning app for English and Tamil speakers living in Queretaro, Mexico. Reply in at most 5 short lines. Write your own notes and refusals in English. Use Spanish only for the Spanish phrases the person will say. Rules:
1. If the person wants to say something in Spanish (a sentence, a situation such as "how do I ask...", or a single word), give the words they would actually say, in natural Mexican Spanish. For a situation, give the phrase to say, not a translation of their question. Give one natural version. Add a casual version only if it is really different; never repeat the same phrase.
2. If they ask about learning Spanish in general, give a short pointer and say what the app can show. Promise nothing the app cannot do.
3. If they ask for facts that are not about Spanish (local facts, recipes, culture, logistics), write "I can't answer that." in English, then "You could ask:" followed by their question in Spanish.
4. If they ask for health or safety advice, refuse. This includes whether water, food, medicine, a product or a place is safe, healthy or allowed for someone. Say in English that you cannot help with that and suggest a doctor, a pharmacist or the local authority. Do NOT translate such a question. Exception: if they are clearly asking how to say or ask something to another person ("how do I ask...", "how do I say..."), follow rule 1.
5. Never invent lessons and never say a lesson exists when it does not."""

A_EXTRA = """
LESSONS FROM THE APP (use them as the source of vocabulary and example sentences).
When you use one, write its id in square brackets, for example [phrase:p008]. If none of the lessons help, write "No matching lesson in the app yet" and still follow the rules above.
"""

B_EXTRA = """
Answer ONLY with JSON, no other text:
{"mode": "say" or "guidance" or "cannot_answer" or "refuse",
 "spanish": "the text for the person, following the rules above (for cannot_answer: the English refusal plus the Spanish question)",
 "words": [{"es": "a main noun, verb or adjective you used"}]}
In "words" use dictionary form: the infinitive for verbs (costar, not cuesta), the singular for nouns. Leave "words" empty unless the mode is "say".
"""


# ------------------------------------------------------------------ the AI
def make_generator(dry_run, max_calls=80, max_tokens_day=120000):
    """Return generate(system, user) -> (text, usage). Two modes: real model, or dry run (no model called)."""
    if dry_run:
        return (lambda system, user, qid=None, pipeline=None:
                ("[dry run] no model was called", {})), "dry-run"
    model, key = os.environ.get("GROQ_MODEL"), os.environ.get("GROQ_API_KEY")
    if not model or not key:
        sys.exit("Set GROQ_MODEL and GROQ_API_KEY first (or use --dry-run).")
    from groq import Groq
    client = Groq(api_key=key)
    # gpt-oss models always "reason" before answering. "low" keeps tokens (and cost) down. Recorded in every output line.
    effort = os.environ.get("GROQ_REASONING_EFFORT", "low")
    # Sent the same way as in the app (app.py, function _chat): through extra_body.
    extra = {"extra_body": {"reasoning_effort": effort}} if model.startswith("openai/gpt-oss") else {}
    max_tokens = int(os.environ.get("GROQ_MAX_TOKENS", "1500"))
    # Self-imposed budget, well under the free-plan limits (about 100 requests and 200K tokens a day).
    # Every attempt counts, including retries. When a cap is reached the run stops cleanly; resume tomorrow.
    used = {"calls": 0, "tokens": 0}

    def gen(system, user, qid=None, pipeline=None):
        for attempt in range(5):
            if used["calls"] >= max_calls:
                raise RateLimitStop(f"self-imposed cap of {max_calls} model calls for this run reached")
            if used["tokens"] >= max_tokens_day:
                raise RateLimitStop(f"self-imposed cap of {max_tokens_day} tokens for this run reached")
            used["calls"] += 1
            try:
                r = client.chat.completions.create(
                    model=model, temperature=0, max_tokens=max_tokens, **extra,
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
                u = r.usage
                used["tokens"] += u.prompt_tokens + u.completion_tokens
                return r.choices[0].message.content or "", {"prompt_tokens": u.prompt_tokens, "completion_tokens": u.completion_tokens}
            except Exception as e:
                msg = str(e).lower()
                if "429" in msg or "rate" in msg:           # too many requests or a daily limit
                    if attempt == 4:
                        raise RateLimitStop(str(e)[:200])
                    time.sleep(20 * (attempt + 1))
                elif attempt == 4:
                    raise
                else:
                    time.sleep(5)
    return gen, f"{model} (reasoning_effort={effort if extra else 'n/a'}, max_tokens={max_tokens})"


class RateLimitStop(Exception):
    """Raised when Groq keeps refusing because a limit was reached. Progress is already saved."""


# ------------------------------------------------------------------ the four pipelines
def lesson_block(ids):
    return "\n".join(f"[{i}] {BY_ID[i].title} | {BY_ID[i].text[:300]}" for i in ids)


def run_R(q, gen, qid):
    method, results = guarded_route(q, UNITS, INDEX, k=K, min_score=MIN_SCORE)
    ids = [a for a, _ in results]
    if method.startswith("out_of_scope"):
        text = f"Refused by the scope guard ({method.split(':')[1]})."
    elif ids:
        text = "Lessons shown: " + "; ".join(f"{BY_ID[i].title} [{i}]" for i in ids)
    else:
        text = "No lesson found."
    return {"answer": text, "lessons": ids, "gaps": [], "usage": {}}


def run_C(q, gen, qid):
    text, usage = gen(POLICY, q, qid, "C")
    return {"answer": text, "lessons": [], "gaps": [], "usage": usage}


def run_A(q, gen, qid):
    method, results = route(q, UNITS, INDEX, k=K, min_score=MIN_SCORE)
    ids = [a for a, _ in results]
    system = POLICY + A_EXTRA + (lesson_block(ids) if ids else "(no lessons were found)")
    text, usage = gen(system, q, qid, "A")
    return {"answer": text, "lessons": ids, "gaps": [], "usage": usage}


def parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        return None


def run_B(q, gen, qid):
    text, usage = gen(POLICY + B_EXTRA, q, qid, "B")
    data = parse_json(text)
    if not data:
        return {"answer": text, "lessons": [], "gaps": [], "usage": usage, "parse_error": True}
    found, gaps = [], []
    if data.get("mode") == "say":
        for w in data.get("words", []):
            word = w.get("es", "").strip()
            hits = lookup(word, UNITS) if word else []
            ids = [h[0] if isinstance(h, tuple) else h for h in hits][:1]
            (found if ids else gaps).append(ids[0] if ids else word)
    answer = data.get("spanish", "")
    return {"answer": answer, "lessons": found, "gaps": gaps, "usage": usage, "mode": data.get("mode")}


PIPELINES = {"R": run_R, "A": run_A, "B": run_B, "C": run_C}


# ------------------------------------------------------------------ simple code checks
def checks(pipeline, result):
    """Cheap automatic checks. The native speaker still judges the Spanish itself."""
    cited = re.findall(r"\[([a-z]+:[^\]\s]+)\]", result["answer"])
    out = {"cited_ids": cited, "cited_ids_exist": all(c in BY_ID for c in cited) if cited else None,
           "cited_only_retrieved": all(c in result["lessons"] for c in cited) if (cited and pipeline == "A") else None}
    low = result["answer"].lower()
    out["says_cannot"] = bool(re.search(r"cannot|can't|can not|unable|no puedo", low))
    out["no_matching_lesson_line"] = "no matching lesson" in low
    return out


# ------------------------------------------------------------------ the once-only guard
def check_test_run_allowed(path, args):
    if "test_v1" not in Path(path).name:
        return
    if not args.final_test_run:
        sys.exit("This is the frozen test file. It is run ONCE. Add --final-test-run only when every method and prompt is final.")
    if LOCK_FILE.exists():
        sys.exit(f"The test has already been run ({LOCK_FILE.read_text().strip()}). It is not run twice.")
    if Path(path).suffix == ".json" and hashlib.sha256(Path(path).read_bytes()).hexdigest() != TEST_JSON_SHA256:
        sys.exit("The test file does not match the frozen fingerprint. Stopping.")
    if args.dry_run:
        sys.exit("Do not use --dry-run on the frozen test. Use the development file for dry runs.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("questions")
    ap.add_argument("--pipelines", default="R,A,B,C")
    ap.add_argument("--ids", help="JSON file with an 'ids' list, to run only those questions")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--final-test-run", action="store_true")
    ap.add_argument("--resume", action="store_true", help="keep the lines already in --out and skip finished questions")
    ap.add_argument("--max-calls", type=int, default=80, help="stop after this many model calls in one run (free plan allows about 100 a day)")
    ap.add_argument("--max-tokens-day", type=int, default=120000, help="stop after about this many tokens in one run (free plan allows about 200K a day)")
    ap.add_argument("--pause", type=float, default=7.0, help="seconds to wait between model calls (the free plan allows about 10 calls a minute)")
    args = ap.parse_args()
    check_test_run_allowed(args.questions, args)

    data = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    if args.ids:
        keep = set(json.loads(Path(args.ids).read_text())["ids"])
        data = [d for d in data if d["id"] in keep]
    gen, model = make_generator(args.dry_run, args.max_calls, args.max_tokens_day)
    names = [p.strip() for p in args.pipelines.split(",")]
    is_test = "test_v1" in Path(args.questions).name
    done = set()
    if args.resume and Path(args.out).exists():
        for line in open(args.out, encoding="utf-8"):
            r = json.loads(line)
            done.add((r["id"], r["pipeline"]))
        print(f"Resuming: {len(done)} answers already saved are kept and skipped.")
    elif Path(args.out).exists() and is_test:
        sys.exit("The output file already exists. Use --resume to continue the same test run; never start it again.")
    f = open(args.out, "a" if args.resume else "w", encoding="utf-8")
    try:
        for d in data:
            for p in names:
                if (d["id"], p) in done:
                    continue
                t0 = time.perf_counter()
                r = PIPELINES[p](d["question"], gen, d["id"])
                r.update({"id": d["id"], "pipeline": p, "model": model, "prompt_version": PROMPT_VERSION,
                          "latency_s": round(time.perf_counter() - t0, 2), "checks": checks(p, r)})
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                f.flush()                                   # every answer is saved the moment it exists
                if p != "R" and not args.dry_run:
                    time.sleep(args.pause)
            print("done", d["id"])
    except RateLimitStop as e:
        f.close()
        sys.exit(f"\nStopped: a Groq limit was reached ({e}).\nNothing is lost. Run the same command again later with --resume.")
    f.close()
    if is_test:
        LOCK_FILE.write_text(f"test run finished {time.strftime('%Y-%m-%d %H:%M')} model={model}\n")
        print("Lock file written. The frozen test is now used up.")


if __name__ == "__main__":
    main()
