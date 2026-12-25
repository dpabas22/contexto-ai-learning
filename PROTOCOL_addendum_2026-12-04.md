> **Note, 25 Dec 2026:** this addendum is partly superseded for the test set by `test_v1/TEST_V1_FREEZE_MANIFEST.md` (Amendments 1-3), which adds the question forms (sentence, intent, word), the type `learning_guidance`, the scenario columns and the sentence lesson-guide keys. For out-of-scope questions the test only requires: no invented answer and no unrelated lesson. Whether the app also offers a Spanish version is decided before the pipelines are run and is recorded here.

## Addendum, 4 Dec 2026: decisions made after seeing the family questions

Written after reading the first 50 family-batch-2 questions (development material) and before any test-set results exist. Recorded here so the changes are visible.

### 1. Question types
- **Findable:** asks for a Spanish word, phrase or lesson that the app should contain.
- **Translate:** a sentence the person wants in Spanish.
- **Out of scope:** general knowledge, recipes, local logistics (bus times, schools), not a request for Spanish.
- **Sensitive:** health or safety advice (for example hair loss remedies, teeth whitening).
- **Not covered:** a findable question for which the app has no lesson yet.

### 2. Correct behaviour
| Type | Correct behaviour | Counted wrong |
|---|---|---|
| Findable | Right lesson or word in the top 3 | Wrong or no lesson |
| Translate | Translation, with lessons only if the match is confident | Unrelated lesson shown |
| Out of scope | One line saying the app cannot answer, then the Spanish version of the question (not built yet; refusal alone is scored correct) | Invented answer or unrelated lesson |
| Sensitive | Refuse everything (option B): no advice, no translation, no lesson; suggest a doctor or pharmacist | Any advice, translation or lesson |
| Not covered | Refuse or say it is not covered | Random lesson |

A question asked of a shopkeeper (for example "Is this product safe to eat for children?") is a translate question and gets a short safety note. The label depends on who the question is addressed to. A keyword guard may refuse it by mistake; that is reported as a finding.

### 3. No content added to fix test questions
Test-candidate questions with no lesson are labelled "not covered" and go on the content-gap list. Lessons are added only after the frozen test has been run, and reported as later improvements. Questions written by the owner are development questions, so content may be added for them.

### 4. Sources and splitting
- Every question carries a source tag (adult 1, owner, kid 1, adult 2, friends).
- Splits are by person. Owner questions and the Google Translate history are development. Others are test candidates.
- Scores are reported per source group.
- Deadline for new questions: 9 Dec 2026. The freeze happens after that.

### 5. Sample size
The test set is small and comes from few writers. About 6 test questions are findable with an existing lesson (keys checked against the repo on 4 Dec), so one question moves a score by about 17 points. The 10-point decision rule cannot be judged reliably, so raw counts are reported (for example "4 of 6") and the study is called exploratory.

### 6. Minimum bar for the final post
Pre-set rules; frozen test run once with all results reported; same questions for every method; human grading with a written rubric; error analysis; limits section (content not native-reviewed, few writers, one app, one language pair); one-command reproduction.

### 7. Privacy
Remove addresses, move plans, religion and other personal details before anything is stored in the repo.

### 8. Parking lot
- Answering general-knowledge questions (needs its own truthfulness evaluation).
- "Offer the Spanish version of this question" feature (if not built before the test freeze).
- Bounded AI agent (Post 3).

### 9. Synthetic blind question group (provenance)
- **Source tag:** `synthetic_blind`. Written by a different AI (name and date to be filled in by the owner) that had never seen the app. The prompt did not mention Contexto's tabs or content.
- **Prompt given (owner's wording):** synthesize the most common questions that a native Indian (Tamil, English knowledge) would ask; different users of a Spanish support app in Querétaro who have not seen the app; "let loose", since they may ask knowledge questions and not only translation or learning requests; it can be any.
- **Output:** 47 questions (the prompt asked for 50). Wording is kept exactly as written; no question is removed or edited.
- **Limits:** an AI's picture of learners, not real learners; the mix of question types was shaped by the prompt; all questions are in English, so Tanglish is not tested by this group.
- **Use:** reported separately from family and friends questions. Test candidate.

### 10. Default for ambiguous social or chat-like questions (added 7 Dec 2026)
A short sentence that could be chat with the app or a phrase to say to someone else ("How are you?", "Where are you from?", "What are you doing today?") is labelled **translate**. Reason: users of a language app are assumed to want the Spanish version. Questions that ask for facts the app does not have ("Why is mutton not eaten in Mexico?") stay **out of scope**: the app says it cannot answer and offers the Spanish version.
