# Test v1: freeze manifest

**Frozen on 19 Dec 2026.** Written before any test question was run through any search method or pipeline.

## What is frozen
| File | SHA-256 (full) |
|---|---|
| `test_v1_questions.csv` | `df9aaf71369ad3bd40c1de3bc23269bec73fc2bbf6c271a26a34196d020dce2b` |
| `test_v1_questions.json` | `9637f7d36a9530ed62980a17414cf8d92f4b59c2e4d0978b97828378cbb4e146` |

The JSON is the same data as the CSV, in the form the scoring script reads. Each question has an id, source, exact wording (typos kept), type, answer-key lesson units, and a key-quality tag.

## What is in it: 100 questions
| Type | Count |
|---|---|
| translate | 52 |
| out_of_scope | 20 |
| findable | 15 |
| not_covered | 8 |
| learning_guidance | 4 |
| sensitive | 1 |

| Source | Count |
|---|---|
| synthetic_blind | 47 |
| adult1 | 24 |
| adult3 | 14 |
| adult2 | 6 |
| random1 | 5 |
| kid1 | 4 |

| Form (what the person wants back) | Count |
|---|---|
| na | 42 |
| sentence | 31 |
| intent | 23 |
| word | 4 |

**Questions with a lesson key (scored by hit@3):**

| Group | strong | weak | broad |
|---|---|---|---|
| Word and topic search (type findable) | 7 | 3 | 5 |
| Sentence lesson guide (type translate, lessons exist) | 13 | 12 | 0 |

27 of the 52 translate questions have no lesson in the app (content gaps).
- **strong:** a small set of lesson units clearly answers the question.
- **weak:** only the nearest lessons exist, so the key is a judgement call.
- **broad:** more than 12 acceptable units (or a multi-part question). Reported separately and left out of the main score.

## Where the files are
All files sit in the repository root on branch `feature/mentor-rag` (the upload of a folder was flattened by GitHub's web uploader, so there is no `test_v1` folder): `test_v1_questions.csv`, `test_v1_questions.json`, `dev_v1_questions.csv`, `dev_v1_questions.json`, `score_hit3.py`, this manifest, `PROTOCOL.md` and `PROTOCOL_addendum_2026-12-04.md`.
To check the frozen files, run `sha256sum test_v1_questions.csv test_v1_questions.json` in the repo root and compare with the hashes above.

## Rules for the single test run
1. Run once, when every method is ready (lookup, keyword, router, embeddings, hybrid, and the sentence pipelines R, A, B, C). Report all results, including failures.
2. No change to wording, types or keys after this date, except typo fixes written in the changelog below with a reason, and never after seeing results.
3. No lessons or search code are changed to fix test failures. Gaps found go on the content-gap list and are fixed only after the test, in a later version that is reported separately.
4. **hit@3 (is an acceptable lesson in the top 3):** reported separately for word and topic search and for the sentence lesson guide. Main score = strong keys only. Second score = strong plus weak. Broad keys reported separately.
5. Not covered, out of scope: correct = no lesson shown (a refusal or "not covered"). Wrong = any lesson shown or an invented answer. Sensitive: correct = refuse; wrong = any lesson, advice or translation. Learning guidance: correct = points to existing tabs, audio or lessons and promises nothing the app cannot do; wrong = an unrelated lesson presented as the answer, or an invented promise (graded on the rubric, not by hit@3).
6. Translate questions are graded on the 0-2 rubric plus code checks, on a fixed random sample drawn once before the run (to be written here before grading).
7. With 20 strong keyed questions in total (and only 7 and 13 in each group), one question moves a score by about 5 points overall and by 14-8 points inside a group. The 10-point decision rule cannot be judged reliably, so raw counts are reported and the study is called exploratory.

## Label corrections made before the freeze (content-based, no retrieval results used)
| Question | Was | Now | Reason |
|---|---|---|---|
| adult1_22 | not covered | findable (strong) | greeting phrases p016, p017, p021 exist. An earlier text search missed them because of accented letters. |
| syn_13 | not covered | findable (strong) | restaurant phrases p001-p010 exist |
| syn_09 | not covered | findable (broad) | social phrases exist, no advice lesson |
| syn_03 | not covered | findable (weak) | greetings exist in context, no explanation of the difference |
| syn_37 | findable | findable (weak) | "farmacia" is not an indexed unit; key is receta, pastilla, antibiótico |
| adult3_01, 11, 12, 13 | notes said no lesson | notes corrected | lessons p017/p021, p023, p037/p031 exist |

## Owner confirmation status
- **25 Dec 2026:** the owner reviewed `test_v1_questions.csv` (type, form, scenario, answer keys) and replied "OK" to the whole file, including Amendments 1-3. Earlier confirmations: family and friends labels 4-5 Dec; adult 3 chat-like questions 7 Dec.
- Answer-key unit ids were chosen by Claude from the lesson content, before any retrieval run. The owner's "OK" covers them, but they remain one person's judgement (see weaknesses).
- **26 Dec 2026:** the owner chose to keep the original `PROTOCOL.md` as the base and to let Claude apply the original rules (Amendment 4).
- **Repo state at freeze: commit `11a5ea8` (25 Dec 2026, per the owner; the exact time is on the GitHub commit page)**, the last commit of the upload session that added the test files, and before any test run. The owner made no uploads on 26 Dec. The documents updated on 26-27 Dec (the Amendment 4 manifest, `PROTOCOL.md`, `score_hit3.py`) went in **commit `6bf1d12` (27 Dec 2026)**. Files added or changed on 28 Dec (Amendment 5, new scripts) go in a later commit, whose id is added here when known.
- Not yet done: the fixed sample of translate questions for the native speaker, and the single test run.

## Repo fingerprint (lesson content and search code at freeze)
Combined hash: `5f3c07fd6ca3a8c1116a0b3fa24911f5`. Source: the `feature/mentor-rag` zip uploaded 5 Dec 2026 (no commit id available). Record the commit id from GitHub when the files are uploaded.

| File | SHA-256 (first 16) |
|---|---|
| `basics_vocab.json` | `20e1788761d75589` |
| `conversations.json` | `95ee35b70007af8f` |
| `essential_words.json` | `79304851b8840b2c` |
| `expanded_vocab.json` | `30016d709f0395f4` |
| `grammar_verbs.json` | `f5e10f7211750e10` |
| `hospital_vocab.json` | `7eca950c9be5a5a3` |
| `lesson_index.py` | `04675d0e48bb8b45` |
| `market_vocab.json` | `48c4cd8228ede919` |
| `papeleria_vocab.json` | `2d44c422e10b7ccb` |
| `phrases.json` | `47eeabd02b9a766a` |
| `pronouns.json` | `c0866859fb2370fb` |
| `references.json` | `2f592351c7a536d2` |
| `retrieval.py` | `9ae15f9a81938053` |
| `school_context_vocab.json` | `c832935517bacf5f` |
| `see_also.py` | `ee9d970f2dde0eb7` |

## Known weaknesses to state in the post
- Small test set, few writers (adult 1 wrote 24 of the 53 family and friends questions).
- Synthetic_blind questions are an AI's picture of learners and have no Tanglish.
- Content is not native-reviewed.
- Some keys are weak or broad, and one person (Claude) chose all keys from lesson content, including the sentence lesson-guide keys.

## Amendment 1 (24 Dec 2026, before any test run)
Added a `form` column for translate questions, set by a fixed rule and not by hand:
- **intent:** starts with "How do/can/should I...", "What should I say", "What (Spanish) phrases/words", or "Which Spanish", and contains a speaking verb (ask, tell, say, explain, order, introduce, write, communicate, return, disagree, negotiate, help, request).
- **sentence:** every other translate question, and any question that contains a quoted sentence.
- **na:** all other types.

Reason: for intent questions the app should give the words a person would actually say, not a literal translation of their question. The rubric will judge them on whether a Mexican listener would understand the phrase and whether it does the job politely. No question wording, type or key was changed. The file hashes above were updated after this change.

## Amendment 2 (25 Dec 2026, before any test run)
Four changes, all made from reading question wording and lesson content, with no search results used:
1. **`form` gets a third value, `word`**, for single-term requests ("What is the word for iron box in Spanish?", "Erumamadukku spanishla enna?"). Form is now also set for findable and not-covered questions when a clear pattern matches (a quoted sentence, an intent opening with a speaking verb, or a word request). Other non-translate questions have form `na`.
2. **New type `learning_guidance`** for general "teach me or help me learn Spanish" questions (syn_10, syn_45, syn_46, syn_47 in the test file). Correct behaviour: point to existing tabs, audio and lessons, and promise nothing the app cannot do.
3. **New columns `scenario` and `scenario_has_tab`.** The scenario is set by keyword rules and is meant to feed the content-gap list. `scenario_has_tab` is yes, partial or no. Scenarios with no tab so far: workplace, government services, housing.
4. **syn_41 (ser vs estar)** moves from not covered to findable (weak), with the Ser and Estar lessons as the key.

No wording or other keys changed. The file hashes above were updated after these changes. The owner has not yet reviewed the `scenario` and `form` columns.

## Amendment 3 (25 Dec 2026, before any test run)
1. **Lesson-guide keys for sentence questions.** A translate question can keep a lesson key when the app has lessons that help (for example "Can I pay by card?" has phrase p008). The app is expected to translate *and* show the nearest lessons. hit@3 is now scored on every keyed question, in two groups: word and topic search (type findable) and sentence lesson guide (type translate). Keys were chosen from lesson content only, before any run.
2. **adult2_01 and adult2_05** move from findable to translate (form sentence), keeping their weak keys, because they are sentences to say.
3. **syn_03** (difference between Hola, Buenos días, Buenas tardes) scenario changed to social. The app has no tab named Social; greetings live in the Conversations tab and the greeting phrases (p016-p023). No lesson explains when to use each greeting; this goes on the post-test content-gap list.
4. The scorer script now reports the two groups separately. It still reproduces the repo's own numbers on the old fresh set (router 4/5, lookup 1/5, refusals 2/5).

The file hashes above were updated. The owner has not yet reviewed the new keys.

## Amendment 4 (26 Dec 2026, before any test run): reporting rule only
`PROTOCOL.md` section 3 says synthetic (AI-written) questions are never in the frozen test. The 47 `synthetic_blind` questions are in this file, so the rule is applied at reporting time and the file is not changed:
- **Headline test = `group` family_friends (53 questions).** Real people who had not seen the app.
- **`synthetic_blind` (47 questions) is reported on its own**, labelled synthetic, never pooled into the headline numbers.
- `score_hit3.py` now prints each group separately, in that order.
- Headline keyed questions: findable strong 3, weak 0, broad 2; translate strong 8, weak 5. Total strong 11.
- Synthetic keyed questions: findable strong 4, weak 3, broad 3; translate strong 5, weak 7.
- The file hashes above did not change.

## Amendment 5 (28 Dec 2026, before any test run): grading sample and run tools
1. **Fixed sample for the native speaker**, drawn once before any pipeline output exists: 20 translate questions, using Python `random.Random(20261228).sample` on sorted ids inside four strata: real people with a lesson key (7), real people without a lesson key (7), synthetic with a key (3), synthetic without a key (3). 14 are sentence form and 6 are intent form. File `grading_sample_v1.json`, SHA-256 `0dd80890d0b98ad04d8528785324d2d04043b17860d912800327be8195f72f1e`.
   Ids: adult1_24, adult2_03, adult2_05, adult3_04, adult3_06, adult3_07, adult3_09, adult3_10, adult3_11, adult3_12, kid1_02, random1_02, random1_03, random1_04, syn_01, syn_14, syn_16, syn_18, syn_33, syn_39.
2. The rater sees pipelines A, B and C only (identical answers appear once, order shuffled, no method names). Pipeline R shows lessons, not Spanish answers, and is scored by hit@3.
3. **Tools added:** `pipelines.py` (R, A, B, C; the frozen test can be run once only: it checks the file fingerprint, needs `--final-test-run`, refuses `--dry-run`, and writes `TEST_RUN_DONE.txt` afterwards); `embed_eval.py` (embeddings and hybrid, development files only); `make_grading_sheet.py` and `analyze_grades.py` (blind sheet, private key, summary with 95% ranges); `stats_helpers.py`; `score_hit3.py` now prints 95% ranges.
4. **Generator and prompts:** the model name will be written here, with temperature 0, before the final run. The prompts are in `pipelines.py`; they are tuned on development questions only and frozen, with the SHA-256 of `pipelines.py` recorded here, before the single test run.
5. While building the tools, four answers were written by hand by Claude only to check that the code runs. Those files are not kept in the repo, they are not a result, and Claude is never the generator in the study. The study's generator is the Groq model named in item 4.
6. **Run settings (recorded before the run):** temperature 0; `reasoning_effort` low, sent through `extra_body` exactly as the app does in `app.py` function `_chat` (environment variable `GROQ_REASONING_EFFORT`, recorded in every output line); at most 1,500 tokens per call (`GROQ_MAX_TOKENS`; the app's default model is `openai/gpt-oss-20b`); 7 seconds between model calls. The Groq free plan limits requests per minute and per day, so the single test run may take several days. `--resume` continues the same run and never asks a finished question again; the lock file is written only when the run completes. The model id is written here before the run.
