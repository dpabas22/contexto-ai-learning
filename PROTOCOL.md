# Contexto study protocol

Written 28 Nov 2026, **before** the main experiments. Changes are logged at the bottom, never edited silently.

## 1. Core question (the whole study)
When does retrieval-augmented generation (RAG) earn its place in a small, closed language-learning app, compared with simple lookup and keyword search?

## 2. Scope lock (protects the core)
**In scope for Post 1:** retrieval methods, generation pipelines, question types, refusal behaviour, cost.
**Out of scope for Post 1 (parking lot):** learner-history personalization, agents, new lesson content, UI work, extra languages.
Rule: anything new goes to the parking lot at the end of this file. It is considered only after the core tables (section 7) are complete.

## 3. Data
| Set | Source | Use |
|---|---|---|
| Development | Written by the author, 50-60 questions | Tuning, threshold choice, bug fixing |
| **Frozen test** | Written by family and friends who had not seen the app (27 so far, target 70+) | Final reported scores only |
| Synthetic | AI-written, labelled "synthetic" | Never in the frozen test |

Each question gets a **type**: findable (a lesson exists), not covered (no lesson exists), sentence to translate, grammar help. Answer keys are written once and confirmed by the author. The frozen test is not changed after labelling, and no content is added to fix its failures.

## 4. Methods compared
**Retrieval (core):** lookup; keyword router (current); embeddings; hybrid (keyword + embeddings, reciprocal rank fusion).
**Generation on sentence questions (core):**
- A: classic RAG, retrieve lessons first, then the AI answers from them
- B: translate first, the AI also tags verbs and nouns, exact lookup of each tag, unmatched words logged as "not covered"
- C: the AI alone, no lessons (control)

## 5. Measures
**Core:** hit@1 and hit@3 (findable questions); correct-refusal rate and wrong-answer rate (not-covered questions); translation rubric 0-2 on three items (Spanish correct, uses the lessons, nothing invented), graded blind by the author and a native Spanish speaker; cost per answer and latency.
**Optional add-ons, only after the core tables exist:** Ragas context-precision and faithfulness; an LLM-as-judge grader with its agreement rate against human grades.
Report counts with 95% confidence ranges, not percentages alone.

## 6. Decision rules (set in advance)
- Embeddings or hybrid replace the keyword router only if hit@3 on findable test questions improves by at least 10 points, or the wrong-answer rate on not-covered questions halves, without hurting the other.
- A generation pipeline is recommended only if its rubric total beats pipeline C and it invents fewer examples.
- If nothing beats the router on findable questions, report that result.

## 7. Core deliverables (definition of done for Post 1)
1. Question-type breakdown of the frozen test
2. Retrieval table: method x question type
3. Refusal table
4. Pipeline table: A / B / C with rubric, cost, latency
5. Error analysis and the "not covered" content-gap list
6. Limits: one author, family-written questions, small corpus

## 8. Rules
- No tuning on the frozen test.
- Negative and null results are reported.
- Generated answers are labelled as AI output; verb forms are checked against the lesson data where possible.

## Parking lot
- Learner-history answers (Post 2)
- Bounded agent for practice sets (Post 3)
- Phrase builder page
- More scenarios and lessons

## Change log
- 2026-11-28: first version.
- 2026-12-04: Question types widened beyond the original four. Added **out of scope** (general knowledge, recipes, local facts) and **sensitive** (health or safety advice: refuse everything, suggest a doctor or pharmacist). Test-candidate questions with no lesson are labelled "not covered" and no content is added for them before the test run. Splits are by person, every question has a source tag, private details are removed. Details: `PROTOCOL_addendum_2026-12-04.md`.
- 2026-12-05: Two AI-written question lists added. A blind list (47 questions, written by a different AI that never saw the app) and a Claude-written list (50, development only, because Claude knows the app).
- 2026-12-07: Short social sentences that could be chat or a phrase ("How are you?") are treated as phrases to translate.
- 2026-12-25: **Test v1 frozen** before any test question was run (`test_v1_questions.csv` and `.json`, `dev_v1_questions.csv` and `.json`, all in the repo root; rules and file fingerprints in `TEST_V1_FREEZE_MANIFEST.md`; 100 questions). Changes made with it, all logged in the manifest as Amendments 1-3: new columns `form` (sentence, intent, word) and `scenario`; new type `learning_guidance`; sentence lesson-guide keys (hit@3 is also scored on translate questions that have lessons, reported as a separate group); **baseline R = router only** added to the pipelines in section 4. The scorer `score_hit3.py` was written with Claude's help and reproduces the repo's own numbers on the old fresh set (router 4/5, lookup 1/5, 2/5 correct refusals).
- 2026-12-26: **Synthetic rule applied (section 3).** The 47 AI-written blind questions sit in the same file but are reported separately and are not part of the headline test results. The headline frozen test is the 53 questions from family and friends. The scorer reports each group on its own. Sizes against plan: frozen real test 53 (target was 70+, not reached by the 9 Dec reply deadline); author-written development questions 16 (plan was 50-60), plus 50 Claude-written development questions and the planned Google Translate history.
- 2026-12-26: Grading and statistics, as in section 5: the native speaker grades a fixed random sample of sentence answers, drawn once before grading; the author also grades. Counts are reported with 95% confidence ranges. The headline test has 11 strong keyed questions, so one question moves a score by about 9 points and the 10-point rule in section 6 cannot be judged reliably; the rule is unchanged and raw counts are reported.
- 2026-12-28: Native speaker sample fixed before any outputs exist (20 translate questions, seed 20261228; ids and fingerprint in `TEST_V1_FREEZE_MANIFEST.md`, Amendment 5). Tools added: pipelines R, A, B, C with a once-only lock for the frozen test, embeddings and hybrid evaluation (development only), a blind grading sheet maker and a grade summary. Prompts and the model name are frozen, and recorded in the manifest, before the single test run.
