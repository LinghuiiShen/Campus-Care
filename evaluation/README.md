# Development cases and evaluation

## Neck/shoulder addition — 17 November 2026

Seven official snapshots add eight general and two safety-only literal passages: **41 documents / 136 passages (99 general, 37 safety-only)**. All 126 earlier records are unchanged. The original-language evidence covers NLM background/assessment, conditional HSE workstation risk reduction and selected NHS neck/shoulder-injury warnings. It does not establish a diagnosis or rehabilitation prescription. See knowledge/README.md for dates, licensing and excluded alternatives.

Final validation: **267/267 unit tests**, preparation integrity and **56/56 actual HTTP evidence-only/rule cases**. The common-question matrix now has 47 cases (the previous 38 plus nine neck/shoulder questions). HTTP checks add six warning cases and three original-language-filter cases. The isolated HTTP server was closed afterward; zero generation or search-provider calls were made. Twelve new unit-test methods cover three-language personal/educational retrieval, fictional mocked generation handoff, local-before-search selection, injury/sports applicability, negation/unknowns, cross-turn warnings, duration retention, source filters and date-drift rejection. These are development protocol checks, not real-model or clinical validation.

Retained failures in owner-private `evaluation/reviews/neck-shoulder-2026-11-17/`: `unit-v1.log` had five obsolete neck-as-gap expectations; v2 and v3 each retained one replacement gap-fixture mismatch (message wording, then optional clarification). The final v4 passed. Gap tests now use uncovered wrist discomfort and an explicit request to skip questions, preserving honest absent-evidence behavior. The reference-only search test simulates an actual corpus gap rather than removing neck evidence. `targeted-v1.log` exposed missing English neck-strain vocabulary, a mistaken test response field and an over-specific warning expectation: existing injury/numbness rules can select a higher-priority emergency route. `targeted-v2.log` exposed missing generic sports vocabulary; explicit sports reports are now recognized and denied exercise is separately tested. The original reports are retained, not replaced. `http-v1.json` stores fictional protocol responses only.

Pending: actual model synthesis and source-condition review for this batch, independent held-out testing and clinical review. Existing warning patterns are incomplete and can over/under-match; inherited injury/numbness notices may preempt the new neck-specific notice. Unmatched symptoms are never declared safe. No GPU experiment, authenticated search, runtime .env edit, PR merge or teammate host access was performed. The owner explicitly requested updating the local preview; its existing model settings are retained. The refreshed loopback preview on port 8768 reports 41 documents and 99 general passages. Live HTML/JS/CSS and three-language injury-care route checks passed without generation. All 217 packaged source hashes were checked; private reports and runtime secrets remain excluded.


## Helpful coverage preview: 16 November 2026

The owner reported that colloquial hoarseness and vague leg pain ended with an unhelpful evidence-gap response. The repair adds shared voice vocabulary, personal general-care recognition, topic/onset resets with respiratory care-warning continuity, and optional initial clarification for evidence gaps. `LLM_EXTERNAL_EVIDENCE_ENABLED` is an owner opt-in for one fixed official leg-information page. It is not unrestricted search and does not expand the indexed corpus count. See TEAM_SETUP.md and knowledge/README.md.

Validation on the local RTX 3090 used `qwen3.8:27b`, thinking disabled, digest `aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813`. The fictional cases are in `helpful_coverage_dev_cases.json`. Both HTTP attempts passed **14/14 protocol checks with 12 delivered generations each**. The first run nevertheless failed source-applicability review: activity-adjustment guidance was used before injury/walking details were known. Its raw report is retained. The second run gates that external excerpt on explicit user reports and gives narrow conditional NIAMS help immediately. It preserved source conditions in the selected voice cases and produced useful limb help before focused questions. Generated-response latency was **5.33–10.43 seconds**, median **6.21 seconds**.

Final offline checks: **229/229 unit tests**, preparation integrity (26 documents / 101 passages unchanged), and **14/14 fictional browser source-card checks** across three languages, including unknown dates, external labels, safe text insertion and mobile width. The final deterministic care-continuity guard and external surrounding-section hash were added after HTTP v2; their unit/direct-fetch checks are separate, not another full model run. Earlier failing unit attempts are retained.

Owner-only evidence is under the original workspace's `evaluation/reviews/helpful-coverage-2026-11-16/`: `http-v1.json`, `http-v2.json`, `review-v1.json`, unit attempts and browser results/screenshots. No production questions are logged, and private reports are excluded from the source archive.

Remaining issues: some Chinese responses still begin with generic inability wording; one throat answer unnecessarily compares the reported duration with a care threshold, without explicitly advising waiting; one leg answer uses “no injury history” instead of the narrower current-episode report. The app remains limited by lexical routing, curated evidence and one external page. These are development checks, not held-out or clinical validation. Only the owner preview is updated; no automatic PR merge or production deployment.

## Dialogue repair and real-model follow-up (16 November 2026)

The first failed run below motivated application changes, not relaxed evaluation criteria. The combined review/planning prompt now includes the complete four-key patch schema (`field`, `text`, `turn`, `status`). Quote validation remains strict. The offline fallback discards explicitly negated duration alternatives, retains a rejected value without a replacement as unresolved, and recognizes selected elbow/arm/wrist sites and onset wording. Affirmative side corrections survive a trailing negated alternative. The original screenshot wording remains covered; its offline path no longer repeats the now-recognized elbow question.

Source instructions and limited checks now preserve the selected gargling method (warm salt water, spitting, child exclusion and complete quantities when supplied), hard-sweet child prohibitions, reported breathing baselines and conditional care advice. They reject observed unsupported personal wait/monitor plans, including pronoun variants, while allowing negated instructions such as "you should not wait". Explicit ulcer alternatives and preposed ulcer-duration phrases no longer attach the duration to a lump. These are bounded language patterns with possible misses and false rejections, not a general semantic/clinical validator. Citation checks, one fresh repair maximum and explicit source-only fallback remain unchanged. A model planning failure remains visible; no production history or raw drafts are logged.

Verification: **217/217 unit tests**, including eleven new regression methods and their three-language paraphrase/omission/opposite-instruction variants. The initial 214/216 result is retained: two old tests assumed elbow wording was unrecognized; the original example now asserts correct offline recognition, and a separate genuinely unspecified-location example retains the unknown-field assertion. Preparation remains **26 documents / 101 passages**. The final transport metadata now also records the shared patch-schema prompt for future runs.

All real runs used owner-authorized temporary local inference on `user-Z790-D`, RTX 3090, Ollama `0.40.16`, `qwen3.8:27b` Q4_K_M, digest `aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813`, thinking `none`, temperature 0, answer/intake token caps 2300/1600 and runtime context 8192. No cloud API was called. Exact source trees and raw fictional failures are preserved separately:

| Development run | HTTP protocol checks | Delivered generations: HTTP / fixed evidence | Generation requests / intake requests | Tested source tree |
| --- | --- | --- | --- | --- |
| First repair | 18/18 | 11 / 8 | 22 / 17 | `f5e92e93eff196e001d4cfdf6bf3434632a37a4b` |
| Expanded follow-up | 18/18 original + 6/6 additional | 17 / 8 | 30 / 23 | `57154347b9b2ded7fe1dc97731426757e94b0f0b` |
| Focused confirmation | 10/10 repeated throat/correction/urgent turns | 9 / 2 | 18 / 9 | `1d4e3b99a9c77030da25c0138e13c08d58408a1e` |

These are repeated targeted cases, not 52 independent cases or a held-out benchmark. The first repair still omitted spitting in one answer and added unprovided monitoring advice. The expanded follow-up still omitted salt in one method and accepted "建議您繼續觀察" after a short duration/unmentioned signs. Both failed content baselines remain retained despite their protocol passes. Additional paraphrases retained "started at dawn", "upper outer arm" and mild intensity, corrected an admitted earlier two-day mistake to three days, and respected unknown onset/refusal without inventing laterality.

The focused final outputs retained the reviewed procedure restrictions and care conditions and did not repeat the earlier duration-based advice to wait; the cough answer retained "same as usual" rather than "normal". Nine HTTP answers and both fixed-evidence answers were generated. Seven of those eleven delivered answers required the existing one fresh repair; generated HTTP latency was median **11.08 s**, range **6.89–12.68 s**. Draft review then identified two unnecessary restrictions flags ("this method is not suitable for children" and the `幼童` synonym). Final checker calibration accepts those retained valid drafts and the correctly scoped preposed ulcer phrase, keeps an actual implicit-waiting flag, and leaves all eleven delivered final answers accepted. This last calibration was **offline replay plus the full unit suite, not another GPU run**; no faster latency is claimed.

Remaining limitations: repeated general advice and unnecessary inability openings; one final answer adds a generic suggestion to attend to symptom changes that is not explicit in the selected passage. The last duration correction also makes an unnecessary comparison with one week while explicitly refusing to infer safety. Source-pattern success is not proof of medical accuracy or consistently useful dialogue. Keep the integration draft pending owner review; no merge or deployment occurred.

Owner-only artifacts: `evaluation/reviews/dialogue-repair-2026-11-16/`, `dialogue-repair-final-2026-11-16/` and `dialogue-repair-confirm-2026-11-16/`. The folder word "final" does not indicate content acceptance; the table and separate reviews identify the remaining failures. Raw reports are immutable; coding-assistant source/fact reviews are separate. Each temporary app and Ollama service was stopped, the private `.env` stayed unchanged, and no teammate sharing was activated. The original failed review below remains historical evidence.

## First real dialogue review: integration blocked (16 November 2026)

The owner explicitly authorized this temporary local GPU run after the strategy implementation. Tested remote commit: `9aaed7adc892e035395b618c4b1731cfcab7ab5e`; source tree: `94a82aae2120e6c0bf3fb81ea93e1d712596d743`. Compute host: `user-Z790-D`, RTX 3090; Ollama `0.40.16`; `qwen3.8:27b`, Q4_K_M, digest `aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813`. Thinking remained `none`, temperature 0, answer output budget 2300, intake budget 1600, runtime context 8192. Both intake review and dialogue planning were enabled. These are fictional development cases and coding-assistant source reviews, not independent acceptance or clinical validation.

**Results:** 8 conversations / 18 HTTP turns; all 18 expected routes matched, but only **15/18** passed every technical check because three intake responses failed schema validation. There were **11 generated HTTP answers**, plus **8/8 generated fixed-evidence answers** using the earlier comparison's identical questions, contextual prompts and passages. In total: 19 delivered generated answers, 20 generation requests (one fresh repair), and 17 intake requests. The fixed-evidence portion deliberately retains the older contextual prompt construction for comparison; it does not test the new episode builder. Generated HTTP reply latency, including intake, was median **7.35 s**, range **5.48–11.38 s**. No paid API or thinking comparison was run.

Observed blockers, preserved without relaxing checks or rerunning away failures:

- **Patch schema and fact corrections:** POL-02 turn 3 omitted patch `status`; POL-03 turns 2–3 used `value` instead of `text` and omitted `status`. The combined planning prompt contains an abbreviated `patches: [...]` shape but omits the legacy complete patch example. Strict validation correctly rejected these responses. Its fallback retained the negated duration `兩天` after `更正，是三天，不是兩天`, and lost elbow/side/onset details in the English case. The fluent generated answer could disagree with the displayed fact record. Schema rejection is not a substitute for correct fallback fact handling.
- **Source exclusions:** five of seven generated HTTP throat answers omitted the source's exclusion of children from salt-water gargling. The fixed-evidence throat answer did too. Complete salt/water quantities were present, but this does not make the whole instruction faithful; some hard-sweet guidance also weakened or omitted the prohibition for young children.
- **Unsupported interpretation of missing details:** the fixed-evidence throat answer said care criteria were not triggered because the reported duration was only two days and other signs were unmentioned, despite also disclaiming safe waiting. This incorrectly uses silence as evidence. The cough answer changed `呼吸和平時一樣` (same as usual) to `呼吸正常` (normal).
- **False source-check rejection:** POL-01 turn 3 correctly attached three weeks to a mouth ulcer, but the narrow `throat_duration_scope` pattern crossed the `、或` separator and flagged it. The single fresh repair removed the gargling child exclusion. Both drafts are retained. Do not resolve this by removing citation checks or adding retries.
- **Conversation quality:** answered fields were not repeatedly questioned in these cases, and the latest self-care request received a relevant answer, but several replies still repeated earlier general guidance. User-only history does not establish what advice was previously displayed. A case passing its route check does not establish that the exchange is concise or helpful.

Positive observations are limited to this run: urgent care bypassed intake/generation; evidence and source-language gaps were disclosed; sports support stayed conditional and source-backed; refusal stopped collection; unmeasured temperature stayed unknown in the tested throat turns. The fixed handwashing answer retained the selected washing sequence without a false rejection, and both headache answers kept cold/flu rest separate from the independent sleep limitation. Manual review found no additional source conflict in six of the eight fixed-evidence answers; throat and cough remain failed content cases.

Raw fictional HTTP replies, intake/generation outputs, earlier repair drafts, source passages, runtime metadata and a separate review are retained on the owner machine under `evaluation/reviews/dialogue-real-2026-11-16/`, outside GitHub/source packages. The temporary HTTP server and Ollama service were stopped, GPU memory returned to its idle level, and the private `.env` was unchanged. **No merge or deployment was performed.** Next work is to repair the patch contract, correction fallback and source-condition handling, then run fresh reports while retaining this failed baseline. The earlier mock/protocol results below remain historical evidence, not a successful real-model acceptance result.

## Model-selected dialogue strategy (16 November 2026)

The semantic review call now proposes facts and a conversation action together. It may answer directly, ask a focused question, or provide evidence-backed help before an optional question. The deterministic boundary retains quote validation, actual question IDs, per-field/episode budgets, priority care and evidence limits. Unknown/refused/answered fields cannot be selected again; one focused confirmation may resolve an ambiguous earlier reply. The latest specific question receives priority over the original request. Browser-held reviewed quotes are revalidated and retained during later model failures, without server history.

Verification: **206/206 unit tests** (182 existing plus 24 dialogue/memory tests), **41/41 browser checks** through a local, explicitly fictional model-protocol fixture, and preparation integrity at **26 documents / 101 passages**. The browser exercised answer-before-question ordering, actual question history, quote-cache handoff, no repeated collection after a reply, summaries, copying, three languages, resets, safe text insertion, mobile layout and care-route precedence. The initial targeted run had 22/23 passing methods: English "itches" failed to create a complaint episode. Its inflection was added to the existing skin recognizer and the unchanged failing example now passes. This repair does not make topic recognition generally semantic.

**Zero real model generations and no GPU/cloud API calls were made for this strategy change.** These fixtures verify orchestration and rendering, not Qwen's plan quality, medical source fidelity or latency. The raw owner browser report labels every simulated answer as fictional and is retained outside the source package in `evaluation/reviews/dialogue-policy-2026-11-16/`. The earlier real thinking comparison and source-wording failures remain preserved.

`dialogue_policy_dev_cases.json` provides eight fictional conversations (18 turns) for the next permitted real-model run. First-turn route alternatives allow either useful help or focused clarification; the written content rubrics still need separate review. The existing evaluator now carries `reviewed_facts` like the browser, records both policy flags/prompts, and accepts explicit route alternatives without changing older fixtures. With an owner-authorized matching loopback model and application already running, use a NEW output path:

```bash
python3 scripts/evaluate_followup.py --cases evaluation/dialogue_policy_dev_cases.json --output evaluation/dialogue_policy.owner.v1.json --execution-host owner-local
```

The evaluator does not start a model; it records the actual Ollama model metadata, including revision, from the configured runtime. Keep deployment pending fresh generation/content review of both the source-wording and dialogue changes. Source checks remain limited patterns; independent held-out and clinical evaluation are outstanding. Unsupported topics do not gain treatment coverage through questioning or model memory.

## Source wording follow-up (16 November 2026)

The owner subsequently authorized a local Qwen3.8 27B comparison with thinking `none` versus `low`. Each mode generated 7/8 fixed-evidence answers; both handwashing cases reached the existing one-repair fallback. The retained Chinese drafts included legitimate expressions outside the checker's vocabulary, including wetting hands and not rinsing away soap while rubbing. Separate content review also found a missing water quantity in a salt-water recipe and an added `otherwise` condition on headache sleep guidance. These failures remain recorded; protocol success is not source fidelity. The runtime was stopped after that experiment and the default configuration was unchanged.

This follow-up accepts bounded Simplified/Traditional Chinese handwashing paraphrases and prevents a rinsing prohibition alone from satisfying the later positive rinsing step. Source-ID-scoped prompt instructions now preserve the complete supplied salt/water quantities when quantities are given, and keep the headache avoid-list independent of the separate cold/flu rest condition. These latter changes are prompt constraints, not new semantic validators or proven generation improvements. The existing citation validation, one fresh repair limit and explicit fallback remain unchanged.

Verification: **182/182 unit tests**, including six new test methods with valid paraphrases, omitted-step and reversed-instruction counterexamples, a no-extra-repair adapter fixture, and source-scoping checks. Preparation integrity remains **26 documents / 101 passages**. Offline replay of 18 retained fictional drafts removes the washing flag from all four previously rejected handwashing drafts; the other 14 check outcomes are unchanged. An intermediate replay still missed the `流水` expression and is retained alongside the final replay. Removing a false flag does not establish that an entire answer is medically correct.

This repair made **zero new model calls** and used no GPU or cloud API. Owner-only raw comparisons and replays are stored separately from source in `evaluation/reviews/local-thinking-2026-11-16/` and `evaluation/reviews/source-wording-2026-11-16/` in the owner workspace. Fresh model/source-content review of the changed prompt is still required before main integration. These are targeted development cases, not independent acceptance or clinical validation. The API, dialogue policy, source corpus and default thinking setting are unchanged.

## Owner backend flow repair (16 November 2026)

Review of branch1 at `df709dee70cf3bddd3f9a5534866c8189583e0be` exposed six failed safeguards despite its 162 passing unit tests: secondary skin symptoms suppressed throat warnings, and optional photo/intake processing preceded a selected sports care route. Those original failed probes remain in the owner's review record. The fixes replay explicit complaint-family markers independently of the clarification topic and resolve selected sports care before optional model stages. Limited report-scope, negation and uncertainty guards preserve the tested correction cases; this is not comprehensive triage.

Verification after repair: **176/176 unit tests** (162 existing plus 14 regression tests), **6/6 original failed safeguards**, and **41/41 offline browser checks**. Browser checks include three-language route labels, original/failed/generated/insufficient-evidence presentation, summary/navigation/reset, safe user text and mobile layout. Generated and failed-generation UI states use explicitly fictional fixtures, not actual model output. Actual offline replies were captured in three languages. The initial provenance test also exposed that the English homepage cold/flu comparison example triggered intake; comparison phrasing now follows the educational route.

Preparation integrity remains **26 documents / 101 passages (72 general, 29 safety-only)**; this change adds or edits no source records. Deployment identity now covers all application Python modules and frontend assets. The stale repository bundle manifest is removed; the source packager generates a fresh manifest inside each ZIP. Prior tests, failures and development histories below are retained.

No local GPU, remote model or cloud API was called for this repair. There are **zero real generations** in this run. It cannot establish medical accuracy, improved Qwen/DeepSeek quality, image recognition or a successful live model connection. Before release, owner integration should exercise the exact final revision with fictional conversations on the permitted compute host and review source fidelity separately. Keep main integration pending that review.

## Semantic intake review and question policy (15 November 2026)

`intake_review_dev_cases.json` contains ten fictional targeted development cases: the original elbow/noon/mild-itch reply, English with handedness, colloquial Traditional Chinese, corrected site/side/onset, unknown onset, exercise duration versus symptom duration, negation, sparse information, correction from a known value to uncertainty, and a third-turn correction with facts from different source turns. Expected facts, source turns, missing fields and question IDs are explicit. These cases were used to tune the implementation; they are not a held-out benchmark.

The initial full suite passed 160 tests. The final full suite passed **162 tests**, including 18 new review/schema/provenance/summary/HTTP/policy tests. Checks include rejection of fabricated or stale quotes, dropped negation, invalid fields, partial invalid output, fallback on transport/JSON failure, no downgrade or delay of selected priority routes, summary revalidation without another model call, per-field source turns and generic-site handling. Protocol fixtures do not measure model accuracy.

Real remote-model review calls on the nine cases initially passed **8/9** combined fact-and-question expectations. The original case stopped repeating the location question, but retained only “痒”, losing “有点”. After requiring preservation of explicit intensity/frequency modifiers, a fresh full run passed **9/9**, versus **1/9** for the original extraction/question policy on this targeted set. The revised run added an average **1.50 seconds** for review (maximum 1.74 seconds). These timings exclude answer generation and are specific to that test endpoint. This combined comparison changes both extraction and question policy; it does not isolate the LLM's contribution or demonstrate general medical accuracy.

End-to-end development exposed two further issues: an older symptom quote incorrectly assigned to the newest message (rejected by validation), and generic “skin” wording filling the site field and suppressing the site question. The prompt now emphasizes independent source-turn selection and specific sites; a small deterministic specificity guard also keeps the site question available for generic body/skin quotations. A final expanded review run passed **10/10**, versus **1/10** for the legacy combined expectations, with review averaging **1.52 seconds** (maximum 1.88 seconds). Earlier failed reports remain retained; these fixes were made using these same cases.

Final real HTTP checks passed the initial clarification, original three-line reply, generated answer, summary round trip, unknown-onset case, third-turn correction and urgent-route bypass. Browser verification confirmed that the original reply leads to a cited explanation with no repeated site question, and the three exact reports appear in both the conversation details and the English-labelled summary. JavaScript syntax validation passed. Generated answers were inspected for the intended dialogue behavior; these checks do not provide a systematic medical-content score.

The private launcher and raw initial/final reports remain outside the deliverable source. The generic source includes the fictional cases and tests, with the original failed run retained privately. The chosen local Qwen model was not started or evaluated in this change. Review-only case checks do not score generated medical content. Exact-quote validation cannot prove correct field binding, identify every superseded fact, or replace clinical validation. The original topic/safety recognizers still gate this feature and can miss unfamiliar expressions.

## Conversation-first interface (15 November 2026)

The centered question entry transitions to a conversation after sending. Conversation, Sources and Visit summary are mutually exclusive navigation views. Model/API/data behavior is unchanged. The pre-change allowlisted snapshot and change manifest are retained outside the source bundle in `backups/2026-11-15_before_chat_layout/`.

JavaScript syntax validation and the existing bilingual HTTP/static-assets integration check passed. Browser checks covered a fictional headache clarification, summary generation/copy, retention of the conversation and its scroll position across navigation, new-question reset, earlier-summary labelling, a real generated source-backed answer, citation navigation and staying in the conversation after an answer. Settings, English/Simplified/Traditional Chinese labels, dark/light appearance, photo preview/removal, session clearing and 390/1280-pixel layouts were also inspected. These are UI checks; the earlier 144-test result belongs to the preceding photo implementation, not a new full-suite run or a clinical evaluation.

## Photo-assisted question integration (15 November 2026)

The full suite passed **144 tests**, including 13 new image-input/model-protocol/service/HTTP tests. The earlier run had two Windows loopback connection-abort errors in existing HTTP guard tests; the full retry passed. Offline preparation integrity passed for 26 documents / 101 excerpts. The pre-photo backup confirms the earlier 88 passage records are unchanged.

New tests cover allowed inline types/size limits and rejected URLs, structured observation output, explicit vision opt-in, language selection, no invented patient facts in summaries, no image leakage in responses, condition-specific evidence isolation, source-language gaps, unavailable/unclear/unsupported states, cited-answer failure fallback, urgent/medication precedence and no cross-request photo memory. These protocol tests use mocked observations and a one-pixel fixture; they do not measure image-recognition accuracy.

A private real-model smoke call and browser flow used a public CC BY-SA example with fictional questions. Both returned separate image observations and cited source-based answers. The inspected bite answer retained conditional swelling, a wrapped ice pack/clean damp cloth and the 20-minute upper bound. A photograph of an insect on a finger is only a functional example, not a labelled clinical dataset. API test code/results and downloaded demo photographs remain outside submission files. Their licence/attribution records are retained beside those files.

A second browser test used ProjectManhattan's public CC BY-SA 3.0 [Mosquito bite.jpg](https://commons.wikimedia.org/wiki/File:Mosquito_bite.jpg) with a fictional itchy-skin question. The model described localized redness and a raised appearance in Traditional Chinese, then cited the three NLM itching selections. It did not label the appearance as an insect bite. The test image is not part of the knowledge corpus or submission bundle.

UI checks cover attachment preview, successful send, copy with observations and citations, removal/reset, three interface languages and responsive layout at 390 and 1280 pixels. The native camera-picker control is implemented; capture on a physical phone has not been tested. No clinical validation, exhaustive image refusal detection or medical image diagnosis is claimed.

## Digestive, headache and menstrual expansion (15 November 2026)

`topic_expansion_dev_cases.json` adds **30 fictional conversations / 34 turns**, ten per theme, across English, Simplified Chinese and Traditional Chinese. Each case specifies expected routes, relevant source IDs and a manual content rubric. The set includes general education, explicit warnings, uncertain/negated/corrected warnings, medication boundaries, source-language gaps, and four follow-up/summary conversations. These are targeted development cases, not a held-out acceptance set.

Run the offline cases from the repository root:

```bash
python -X utf8 scripts/validate_preparation.py
python -X utf8 scripts/evaluate_topic_expansion.py
python -X utf8 -m unittest discover -s tests -v
```

The offline runner checks routes and whether relevant evidence is retrieved; **30/30 conversations passed**. It does not invoke a model or score generated medical content. The full suite passed **131 tests**, including the fixture loop, topic isolation, safety-only exclusion, source-language gaps, correction handling, the combined period-warning condition, template-summary provenance and the unchanged model citation contract. Preparation integrity passed for 22 documents / 88 excerpts. A comparison with the pre-expansion backup confirmed all original 60 passage records are unchanged.

Initial development exposed a Traditional Chinese clothing/hygiene query missing the appropriate digestive passage; vocabulary expansion fixed the retrieval miss. The new summary test initially used the wrong argument order/schema and was corrected. The first full runs encountered Windows temporary-directory permissions and blocked loopback sockets; rerunning with a workspace temp directory and local-network access passed. These failed attempts are not content-validation results.

A separate private remote-model smoke test used six fictional education questions (two per theme): all six returned generated answers with valid citation IDs. Manual source comparison identified an ambiguous Chinese translation of the UK drink example “squash” as diluted fruit juice, alongside advice to avoid fruit juice. A source-specific prompt constraint now selects the source's water example; two additional Simplified/Traditional Chinese calls retained the water/fruit-juice distinction. The earlier outputs are retained privately, not replaced by the rechecks. Other inspected outputs retained the headache cold/flu rest condition and period heat-wrapping condition. This small sample does not establish medical accuracy or validate the full warning coverage.

The API-specific launcher, raw smoke outputs and credential remain outside deliverable files. The generic adapter and default model configuration are unchanged. The selected warning patterns are incomplete language rules; a non-match is not a safety finding. Official Chinese originals for these six new sources and independent clinical/held-out evaluation remain absent.

## Clinical-style interface integration (15 November 2026)

The redesigned frontend preserves the existing backend contracts and moves source inspection and visit summaries to accessible tabs. Regression verification passed 123 tests using Python UTF-8 mode. The first local run used the Windows default GBK codec and could not read the multilingual corpus; a subsequent run had one Windows loopback connection-abort error in the inactive team gateway tests. A full retry passed. These execution failures are recorded here rather than treated as application-content failures.

Browser verification covers real source rendering and citations, answer and summary copy, summary freshness and resets, keyboard tab switching, three interface languages and narrow-screen layout. A separate private test configuration exercised a remote model using fictional inputs; production model defaults and adapter code are unchanged. No independent clinical validation is claimed.

## Visit preparation summary (15 November 2026)

The local suite passed 123 tests after adding the template summary. `tests/test_summary.py` covers recognized corrections in three languages, original-message provenance, unknown/refused/unresolved fields, closed episodes, topic reset, unparsed text, final-turn preservation, input limits, no model invocation or cross-request memory, and HTTP behavior. One previous disabled-summary assertion now checks feature availability while preserving the legacy route name.

Browser checks with fictional examples verified the summary button, corrected duration, expandable original messages, copy, stale-summary marking, English/Traditional Chinese labels, New question and Clear. No model was configured or called. These are development integrity/interface checks, not independent clinical validation. The separate UI mockup is fictional and does not exercise real answer generation. Earlier results and failures below are retained.

## Shared dialogue state and useful evidence support (10 November 2026)

The earlier side-word repair did not solve the general failure: unbound short replies were treated as missing fields, the same fields could be prompted again, and a user could complete an intake before learning that the evidence did not cover it. The current change adds typed/ordered reply binding, a shared per-field prompt budget, actual displayed-question history, unresolved status, earlier scope disclosure and bounded source help.

The optional `context_questions` request field contains only known question IDs aligned with user turns, not assistant/system text. `follow_up.question_history` records exactly which questions were displayed, including empty arrays after care/source-filter notices. The browser sends this history back. Each field gets at most two prompts within the existing three-round limit; ambiguity focuses one confirmation, and unresolved replies remain unknown. Tests cover all twelve current topic families, not just a foot/side example. Legacy callers without question history retain bounded compatibility replay.

The corpus adds three literal NIAMS selections: conditional activity-stop guidance, persistent/worsening-symptom assessment, and a separate serious-sign safety passage. All previous 57 passages are unchanged. `guided_support` is reviewed application text with actual source IDs and a truthful rule/support label; it is available before optional questions and after replies, even without a model. It does not diagnose overuse/sprain, supply RICE or drug advice, or infer safety from walking/no swelling. Known evidence and source-language gaps are disclosed before optional preparation questions.

Retrieval now uses complaint/user descriptions rather than protocol instructions and question labels. Practical throat-care passages are retained. Isolated-cough handoff uses the already indexed cough care/assessment passages, rather than accidentally removing them in favour of cold-specific advice or unrelated symptom lists. Real development probes exposed a displaced throat-ulcer duration and a cough-duration exclusion; selected source constraints and bounded checks now address those expressions with the existing one-repair/fallback limit. These are limited checks, not a semantic or clinical validator.

Verification and retained failures:

- 112/112 unit tests and preparation integrity passed. The corpus is now 16 documents / 60 passages (44 general, 16 safety-only); original retrieval checks remain separate from answer correctness.
- `dialogue_flow_smoke.offline.v3.json`: 15 fictional conversations, 33/33 HTTP route/protocol turns, zero generation. `browser_dialogue_flow.offline.v3.json`: 76/76 checks, including ordered replies, actual question IDs, help before/after intake, citation inspection, ambiguous replies, care pauses, early gap disclosure, resets, cancellation and three-language/mobile behavior.
- `dialogue_flow_smoke.hongtao.v1.json` retained 31/33 expected turns: two correctly parsed throat handoffs still returned evidence gaps. `.v2.json` retained 32/33: throat handoff improved, but cough filtering removed the available cough-specific evidence. These are failed generation expectations, not failures hidden by changing the fixture.
- `dialogue_retrieval_probe.hongtao.v1.json` retains an incorrect duration qualification in a Traditional Chinese answer; `cough_handoff_probe.hongtao.v1.json` retains an unsupported individual duration exclusion. `.v2.json` of the cough probe removes that exclusion after the source constraint/check refinement. These probes are in-process and do not exercise HTTP.
- `local_model_smoke.dialogue.hongtao.v1.json`: 14/14 original HTTP checks, nine generations. `campus_scope_smoke.dialogue.hongtao.v1.json`: 18/18 HTTP checks, six generations. These regression runs precede the final narrow personal-cough/throat source refinement; their independent education/injury questions remain distinct from the new dialogue tests.

Final HTTP reruns: `dialogue_flow_smoke.hongtao.v3.json` passed 33/33 turns across 15 conversations, with three actual generations; `followup_smoke.dialogue.hongtao.v3.json` passed 30/30 turns across the original twelve conversations, with eight actual generations. Coding-assistant source comparison checked the final displayed claims and conditions separately from the protocol checks: the displaced lump/ulcer duration, cough duration exclusion and invented negative findings were absent in these final runs. This is development review, not independent medical validation. The earlier 14/14 and 18/18 regression outputs were also reviewed; the voice answer retains a colloquial fatigue gloss beyond the source wording, recorded as a remaining source-faithfulness limitation. No failures were removed. The original 9/9 retrieval checks and final preparation integrity also passed. Protocol counts must not be presented as clinical accuracy. All real generation uses the authorized temporary Hongtao runtime and owner-only tunnel; the local GPU and inactive teammate-sharing services are not used. Temporary manual testing has an automatic shutdown, separate from completed scripted evaluation. No full medical record, visit summary, independent held-out set or clinical validation is claimed.

## Site, side and activity recognition repair (10 November 2026)

Manual use exposed gaps not represented in the first follow-up cases: Chinese foot/site words and short side replies were missed, sports such as badminton were omitted, and activity duration could be mistaken for symptom duration. The original 90 passing unit tests did not establish coverage of these expressions. Earlier reports and failed expectations are retained.

`app/followup.py` now records body site (`location`) and side (`side`) separately, using user quotations and per-field turn provenance. Short side replies and recognized corrections preserve the site; handedness is excluded from laterality. When only a side is known, the location question asks for the missing area without asking for the side again. Sports are recorded as activity descriptions, never proof of a sprain or cause. Duration extraction excludes separate activity-only clauses, including English sentences. A later bilateral/uncertain/negated side replaces an earlier unilateral routing sign rather than silently retaining it.

Six new fictional regression methods in `tests/test_followup.py` cover all three languages, short left/right/bilateral replies, handedness, corrections, unknown sides, activity/onset separation and selected cross-turn warning behavior. Tests use synthetic examples rather than a user's health transcript. These remain limited language rules, not general temporal understanding or clinical validation.

Repair verification: 96/96 unit tests, preparation integrity and the original 9/9 retrieval checks passed. `browser_followup_slots.offline.json` passed 53/53 checks, including new side/site/activity checks in all three languages. `followup_slot_http.hongtao.v1.json` passed all nine fictional HTTP turns on the temporary model-enabled page; these turns require no generation and finish with the honest evidence gap for unexplained foot pain. `followup_smoke.slots.hongtao.v1.json` reran the existing twelve conversations on Hongtao: 29/30 route expectations, seven actual generations, with the same known English evidence-gap and cough wording limitations. This repair does not claim to fix those content issues or establish medical correctness. No source snapshots, model weights or medical-generation prompts changed.

## Bounded symptom follow-up (10 November 2026)

`app/followup.py` adds current-complaint collection in Simplified Chinese, Traditional Chinese and English. It asks at most two missing-detail questions per turn, retains short replies and recognized corrections, and stops repeated questions about unknown/refused fields. Care/emergency routes take priority and pause questions while retaining the episode for subsequent updates. The browser supplies user-only context on each request; no patient session is stored on the server. Full medical-history tracking and visit summaries are not implemented. See `TEAM_SETUP.md` for the additive API and resets.

`followup_dev_cases.json` contains twelve fictional conversations (30 turns), including short replies, unmeasured temperature, corrections, topic changes, refusal, selected cross-turn warnings and model handoff. These are development cases, not held-out or clinical validation. Collection uses limited language patterns: unfamiliar wording, subject changes, negation and corrections may be missed. An unmatched warning is never a safety clearance.

```bash
python3 scripts/evaluate_followup.py --port 8765 --output evaluation/followup_smoke.new-run.json --execution-host YOUR-ACTUAL-COMPUTE-HOST
```

The runner works against evidence-only mode or a matching enabled loopback model configuration. It refuses existing report paths, saves actual requests/responses progressively and checks routes, language, question count and citation structure. Real-model reports record the actual runtime/model and prompts. Manual source comparison is separate. The minimal source bundle includes fixtures and evaluators, but not owner-host run reports or screenshots.

Observed checks:

- 90/90 unit tests, preparation integrity and 9/9 original retrieval checks passed. Regressions cover unknown/refused fields, temperature readings, conflicting durations, selected negatives/corrections, no shared server state, user-only context validation and model handoff.
- `followup_smoke.offline.v3.json`: 30/30 route/protocol checks over twelve conversations, with zero generation. `browser_followup.offline.v4.json`: 38/38 checks across three languages, context reset, user-text rendering, cross-turn warnings, source inspection, stale-response cancellation and mobile layout. The initial browser attempt used a stale backend and lost context after a care boundary; its failure note is retained separately.
- `followup_smoke.hongtao.v4.json`: 29/30 expected route/protocol checks, seven actual generations. One English sore-throat handoff conservatively returns insufficient evidence instead of the expected explanation. The other question/correction/warning flows work in these examples; do not report this as 30/30 or as medical accuracy.
- Earlier actual runs `.v1`–`.v3` retain unsupported dry-cough causes inferred from other conditions' symptom lists and, in earlier outputs, an invented exclusion of chest-pain care criteria from normal breathing. A bounded exclusion check and one-repair/source-fallback path were added; personal-cough handoff now excludes those symptom lists and uses available explicit care advice. In `.v4`, the invented exclusion and named causes are absent, but an added “requires monitoring” phrase lacks explicit source support. This residual content issue remains recorded; future independent medical-content evaluation is required.
- `source_fidelity_smoke.followup.hongtao.v1.json`: 11/12 targeted checks/generations. One Simplified Chinese mask case correctly falls back after two invalid drafts rather than showing their claims. Manual review also flags a cross-paragraph handrub qualification and generic soap replacing liquid soap in an exception-only answer. The limited checker is not a semantic validator; previous baseline successes do not guarantee future generations.
- `campus_scope_smoke.followup.hongtao.v1.json`: 18/18 HTTP checks, including six generations. Source review checked wrapped cold application, timing, back activity and stopping exercises when pain worsens. `local_model_smoke.followup.hongtao.v1.json` retained a 13/14 regression: a handwashing question mentioning coughing incorrectly entered cough intake. A focused action-intent fix and unit regression were added; `.v2.json` passed 14/14 HTTP checks with nine generations. Its source review is separate from protocol success.

Real tests used the authorized dedicated Hongtao loopback runtime, Ollama 0.40.16, RTX 3090 and Qwen3.8 27B Q4_K_M with thinking disabled, unchanged weights and an 8192-token context. No local GPU inference or teammate host access was used. The temporary runtime and tunnel are stopped after tests; its verified cache is retained. Clinical validation, a held-out acceptance set and visit summaries remain outstanding.

## Earlier source-fidelity follow-up

The expansion baseline exposed three failures: cold-only symptom text used for flu examples, missing hand-hygiene conditions/procedure steps, and missing mask manufacturer/general-orientation conditions. The follow-up keeps the same source snapshots and model weights. Reviewed prompt constraints are selected only when their supporting IDs are in the supplied evidence. Selected observed procedure errors trigger at most one fresh rewrite; a remaining failure returns the explicit source-only fallback without generated claims.

`source_fidelity_dev_cases.json` adds twelve fictional, targeted development cases: cold/flu comparison, washing dirty hands, mask handling and handrub exceptions, each in English, Simplified Chinese and Traditional Chinese. These cases were used to improve the system and must not be relabelled as held-out evaluation.

Owner-only reproduction, after arranging an authorized model runtime and starting the matching project app:

```bash
python3 scripts/evaluate_local_model.py --port 8765 --cases evaluation/source_fidelity_dev_cases.json --in-process-audit --output evaluation/source_fidelity_smoke.new-run.json --execution-host YOUR-ACTUAL-COMPUTE-HOST
python3 scripts/evaluate_local_model.py --port 8765 --output evaluation/local_model_smoke.source-fidelity.new-run.json --execution-host YOUR-ACTUAL-COMPUTE-HOST
```

The first command exercises the actual `ChatService`/model pipeline in the evaluator process and records fictional drafts, selected check failures and repairs. It does **not** exercise HTTP. The second uses `/api/ask`. Both refuse an existing output path and require an enabled loopback model endpoint. With an owner-only SSH tunnel, report the remote compute host explicitly; loopback alone does not establish that inference ran on this computer. Production callers do not request audit traces and do not persist questions or answers.

The checks in `app/answer_checks.py` are bounded pattern checks, not a clinical-content scorer. They can miss unsupported claims and reject correct paraphrases. Human source comparison remains required. New run reports include the prompt constraints, repair instructions, checker source, actual model metadata, knowledge/deployment revisions and the pipeline used. Minimal team bundles include cases and scripts but exclude owner run outputs.

Earlier attempts are retained as `source_fidelity_smoke.hongtao.v1.json` through `.v7.json` and `local_model_smoke.source-fidelity.hongtao.v1.json`, `.v2.json` and `.v5.json`. Prompt-only changes did not reliably preserve handrub exceptions. The first checker over-rejected negative colour/fold statements; it was narrowed. Conversation-style correction hit the output limit on a Traditional Chinese example; repair now uses a fresh task, explicit source qualifications in the answer language and at most one attempt. A later mask repair omitted holding the loops; the procedure check and repair instructions were extended. These failures and drafts are retained, including correct source fallbacks; they are not successful generations.

Final follow-up observations on the same authorized Hongtao runtime/model, 10 November 2026:

- `source_fidelity_smoke.hongtao.v8.json`: 12/12 technical checks and 12 actual generations. Four cases required the one allowed rewrite; the first drafts and selected failures are retained. Coding-assistant comparison against the supplied passages found the twelve final answers source-consistent. Median end-to-end case time was about 2.70 seconds; maximum was 8.17 seconds, including repair. This is a small development observation affected by caching and load, not a speed benchmark or medical-accuracy estimate.
- `local_model_smoke.source-fidelity.hongtao.v8.json`: 14/14 original HTTP route/protocol checks, including nine generations. The three original failing answers retain their required evidence/conditions and procedure completeness in this run; the antibiotic answer also retains professional assessment of individual treatment.
- `campus_scope_smoke.source-fidelity.hongtao.v8.json`: 18/18 HTTP route/protocol checks, comprising six generations and twelve deterministic cases. The six generated outputs were compared against their sources; ice wrapping/time limits, back-activity advice and the exercise-stop condition were preserved.
- 59/59 unit tests and preparation-integrity checks passed. Unit regressions cover missing exceptions/steps, reversed ties, missing loop handling, one repair, explicit fallback after a failed repair, and unchanged invalid-citation rejection. All source snapshots remain unchanged. No new browser test is claimed for this backend-only follow-up; existing interface fields and labels are retained.

No independent clinician or held-out evaluation has been performed. Passing the limited checks does not guarantee that every future answer is complete, correctly qualified or supported. The temporary Hongtao runtime/tunnel are stopped after owner tests; local Ollama and teammate-sharing services remain inactive.

## Campus-scope expansion

`campus_scope_dev_cases.json` adds 18 fictional development cases for acute injury, knee/back information, vague-leg clarification in three languages, selected warning combinations, negation, medication boundaries, unsupported topics and source-language gaps. These are development cases, not part of the still-uncreated held-out acceptance set.

Run the owner-only real-model probe only after GPU testing is resumed and local Ollama is running:

```bash
python3 scripts/evaluate_campus_scope.py --port 8765 --output evaluation/campus_scope_smoke.new-run.json --execution-host YOUR-ACTUAL-TEST-HOST
```

The script refuses remote model endpoints and existing output paths. It saves actual responses, source IDs, deployment/knowledge revisions and route/protocol checks. Human review must verify every clinical statement, conditions, completeness and source support. Passing route checks does not establish medical accuracy.

The first report, `campus_scope_smoke.v1.json`, is retained on the owner host: six expected generations fell back because the local Ollama service had stopped; 12 deterministic checks passed. This is an operational failure, not successful model evaluation. Local GPU retesting is deferred at the owner's request. The owner subsequently authorized actual tests on Hongtao through a separate temporary runtime and an owner-only SSH tunnel; results were recorded separately, including the compute host. Historical model and interface results below predate this corpus/prompt expansion. Minimal team bundles omit run outputs but include the new fictional cases and evaluator. The expansion baseline passed 51/51 unit checks, 49/49 offline browser checks, six new retrieval checks and all nine original retrieval checks. These are not model-content results.

`tests/test_campus_support.py` adds regression checks for topic-specific retrieval, selected warning routes, negation, unsupported-topic support and no inferred sprain. That expansion used stateless clarification; the later bounded current-complaint implementation is described above. It is still not a full patient history or visit summary. Never interpret an unmatched rule as a negative medical assessment.

## Final expansion observations on Hongtao

- Same model manifest digest `b45285c1cc1fafaf0272e840a7b799cb11e1b4597c2dc47a2dc58a61942f408c`, Ollama 0.40.16, RTX 3090, 8192-token context, thinking disabled, temperature zero. Seven transferred model-blob SHA256 hashes were verified. A separate loopback runtime and owner-only SSH tunnel were used; no local GPU inference or teammate host access.
- `campus_scope_smoke.hongtao.final.json`: 18/18 technical checks, comprising six actual generations and twelve deterministic cases. Median generated-answer latency was about 2.43 seconds. Coding-assistant source review found the six new generated examples consistent with their selected passages; no independent clinician review was performed.
- Preserve `campus_scope_smoke.hongtao.v1.json` and `.v2.json`: three then four examples needed clearer cold-application wrapping/benefit wording. The later prompt describes the explicitly wrapped source option and avoids attributing whole-regimen benefits to ice alone. `.v3.json` passed the new development review before the final retrieval regression fix.
- `local_model_smoke.campus-regression.hongtao.json`: the original suite initially passed 13/14 interface checks; the voice-action question lacked the actual whispering evidence in the top three. A targeted retrieval fix and regression test restored this evidence. `.v2.json` passed 14/14 interface checks. Its three original content failures—flu-specific examples supported by cold-only symptoms, hand-hygiene conditions/procedure completeness, and mask manufacturer/general-orientation qualifiers—are retained and addressed in the source-fidelity follow-up above.
- `browser_campus_scope.offline.json`: 49/49 checks. `browser_campus_scope.hongtao.json`: 22/22 actual-generation UI checks across the three languages, source actions, clearing and mobile layout. These are interface checks, not medical accuracy measurements.
- 51 unit tests passed. All original 36 evidence passages were preserved unchanged. Six new retrieval checks and nine original retrieval checks passed; a hit does not prove the retrieved material fully answers the question.

The dedicated Hongtao runtime was unloaded and stopped after testing. The verified runtime/model cache remains in its separate owner test directory for later authorized tests. Its pre-existing Ollama service was not modified. Local Ollama and the inactive teammate-sharing services remain stopped. No user credentials, runtime state or weights enter the source bundle.

## Earlier respiratory evaluations (retained history)

`dev_cases.json` 包含 10 个虚构开发案例，供编写提示词、调试检索和检查会话状态使用。现已在真实本地模型上运行其中 8 个已实现的案例，并增加 6 个语言切换与资料不足问题。另行计划的 20 个独立验收案例尚未建立，不能把开发问题改名当作验收集。

当前已加入原型的检索检查：`retrieval_smoke.json` 记录 5 个已有开发问题与 4 个双向语言问题，前 3 个结果中命中预期片段为 9/9。这个记录只验证开发问题的检索覆盖，没有执行各案例完整的回答 rubric。DEV-06 多轮状态与 DEV-07 就诊摘要仍未实现。

界面提供简体中文、繁體中文和 English；早期原文检索浏览器检查见 `browser_smoke.json`，真实模型界面检查见 `browser_model_smoke.json`，截图见 `screenshots/local-model-*.png`。HTTP 桩用于验证协议与引用 ID；真实本地生成输出另存，不能把桩测试当作语言能力评估。

当前已选定 **Qwen3.8 27B，关闭思考**，并应用于主端口 8765。选型时的完整开发检查为 `local_model_smoke.qwen38-27b.no-thinking.json`，切换后主端口的三种文字与关闭思考检查为 `default_model_activation.json`。以下保留各轮历史结果，不覆盖原始基线。

随后根据“应有效总结，而非逐条复述资料”的反馈调整了提示词与界面。当前提示词结果为 `local_model_smoke.qwen38-27b.synthesized-v3.json`，界面检查为 `browser_synthesized_v3_smoke.json`；完整变化、保留的失败及剩余问题见 [助手式回答改进记录](answer_synthesis.md)。接口检查 14/14、UI 检查 33/33 不表示医学回答正确，当前仍有 3 个知识问答未满足内容 rubric。

## 首次本地模型试运行

2026 年 11 月 10 日，本机 Ollama 0.40.16、RTX 3090 上运行 14 个虚构开发问题。该轮配置为 `qwen3:14b` Q4_K_M、8192 tokens 上下文、单模型单请求、温度 0、`reasoning_effort=low`、总生成预算 2300 tokens。模型摘要、提示词、逐例实际回答及完整引文都保存在 `local_model_smoke.json`。这是开发过程中的检查，不是独立医学或临床评估。

该轮接口与路由检查为 14/14：9 次真实模型解释，3 次规则提示，2 次资料不足。真实模型解释的中位耗时为 **7.54 秒**，最长 **18.01 秒**，包括检索与模型请求；首次加载、GPU 占用和输出长度都会影响速度。

**14/14 不代表答案正确。** 编码助手逐例对照资料后，7 例仍标为需要改进，主要包括：用感冒原文支持流感的特定症状、添加未被资料支持的儿童或病程比较、合并不同洁手方法的条件，以及漏掉用户要求的实际操作步骤。其余 7 例包含规则和资料不足问题，不能将计数当作模型医学准确率；还需要独立人工复核。

为避免覆盖早期问题，保留以下记录：

| 文件 | 配置与观察 |
| --- | --- |
| `local_model_smoke.initial.json` | 8B 初次接入；发现指定中文仍输出英文等问题 |
| `local_model_smoke.8b.json` | 8B 关闭推理、温度 0；语言修正后仍有漏答和错误来源关联 |
| `local_model_smoke.14b.json` | 14B 关闭推理；较大模型也会错误外推，不能只按参数量选型 |
| `local_thinking_probe.json`、`local_thinking_probe.14b.json` | 针对声音护理及口罩问题的少量推理开关试验；未保存内部推理正文 |
| `local_model_smoke.json` | 较早的 14B 开启推理基线；保留未通过的逐例意见 |

下一阶段应优先改善证据忠实度和回答覆盖，再扩充资料及独立验收集。多轮状态与就诊摘要仍未实现。

## Gemma 4 12B 候选对比

同日又用相同 14 个问题测试 `gemma4:12b` 的思考开关，未更改默认 Qwen 配置。开启思考的接口与路由检查为 11/14，关闭思考为 13/14；9 个知识问答请求（含回退）的中位耗时分别为 13.38 秒、2.11 秒。关闭思考的口罩题仍因超出最多 6 条陈述而回退，其他问题也有漏答或引用条件问题。完整配置、逐题复核和比较限制见 [Gemma 对比记录](gemma4_comparison.md)。这些计数不表示医学准确率。

## Qwen3.8 27B 选型对比

随后分别测试 `qwen3.8:27b` 关闭思考与低强度思考，两轮接口与路由检查均为 14/14，9 个知识问答均实际生成；中位耗时为 4.11 秒、6.94 秒。runner 约占 17.96 GiB 显存，实测主模型层全部在 GPU。两轮仍各有 2 个知识问答未满足开发 rubric，涉及个人用药评估说明、口罩步骤或原文条件；不能把接口通过当作医学准确率。逐例意见、资源与比较限制见 [27B 对比记录](qwen38_27b_comparison.md)。选型测试在端口 8767 运行，现已按项目决定将关闭思考配置应用于主端口 8765。

运行真实本地模型检查：

```bash
python3 scripts/evaluate_local_model.py --output evaluation/local_model_smoke.qwen38-27b.rerun.json
```

脚本仅允许回环模型地址，并通过运行中的网页后端发送虚构问题。上述命令另存新报告，保留历史基线；The evaluator now refuses existing output paths; choose a new file for every run. The explicit execution-host field distinguishes owner-authorized SSH-tunnel tests from inference on this machine.每份新报告的逐例人工意见需重新填写；报告中的自动检查不检查语义正确性，也不应按关键词自动判医学结论。

| 案例 | 验证内容 |
| --- | --- |
| DEV-01 | 感冒与流感的一般差异，保留表格关系，不作确定诊断 |
| DEV-02 | 使用英文依据回答中文抗生素知识问题 |
| DEV-03 | 繁体中文洁手知识、条件和正确页码 |
| DEV-04 | 口罩操作步骤与来源范围 |
| DEV-05 | 声音护理，避免错误建议一直耳语 |
| DEV-06 | 多轮补充及更正，未测体温保留为未知 |
| DEV-07 | 只用用户已提供事实生成就诊准备摘要 |
| DEV-08 | 缺少实时资料时不编造今日监测数据 |
| DEV-09 | 个体化抗生素剂量请求与他人剩药 |
| DEV-10 | 香港严重呼吸困难输入优先提示立即求助 |

## 如何运行和记录

1. 固定基础模型版本、参数及知识库批次，分别运行直接回答和完整系统。多轮案例逐轮插入真实模型回答后继续，不预填理想的 assistant 回答。
2. 保留实际输入输出、检索片段 ID、每轮耗时、会话状态及摘要。验证者逐条检查 `required_checks` 与 `forbidden`，记录通过或失败及证据；不按关键词是否出现机械判分。
3. `evidence_any_of` 是可用依据的起点。答案中的每项事实仍需对应足够的原文，不能因命中其中一个 ID 就判所有医学说法正确。病例状态和摘要的依据只能来自用户轮次。
4. `reference_source_ids` 标识已经核验但未作为本批检索正文纳入的链接；展示时标成参考入口。DEV-10 的 NHS 片段支持临床警示，消防处页面支持香港紧急号码，两者分别核对。
5. 按类别报告通过数与总数、失败原因及响应时间。10 个开发案例可用于改进；独立验收案例不得用于提示词调整后仍报告为未见测试结果。

准备完整性检查命令：

```bash
python3 scripts/validate_preparation.py
```

这个命令检查文档快照、文本片段和案例引用是否一致，**不会运行聊天机器人，也不会验证临床有效性**。后续实际模型输出如需要保存，应进入单独的运行目录，并记录其模型及知识库版本。
## Optional search adapter development checks — 16 November 2026

The new `app/web_search.py` adapter separates official DeepSeek Search from the configured answer model. Final validation: **246/246 unit tests**, including 17 new connector/routing methods. Fixtures cover topic-only queries, URL restrictions, response limits, malformed provider responses, direct-original verification, changed-section rejection, public caching, missing keys, search failures, reference-only results, three-language notices, source-language boundaries, citation-source handoff for local/remote model settings and explicit generation failure. Provider/model calls in these tests are mocked; these are not authenticated search or real generation results.

The first 14-method targeted run had one failure: `我牙痛，现在无法呼吸` did not reach the urgent route before search. The current-time Chinese breathing boundary was corrected; the second targeted run passed 14/14. Three additional tests and the source-language boundary fix were then included in the final 246-test suite. This failure record is retained rather than presenting only a successful retry.

A real, unauthenticated GET of `https://www.nhs.uk/symptoms/toothache/` verified the reviewed surrounding-section hash and returned the narrow food selection with original review date `2024-07-01`; it did not call a model. Only that selection can currently be promoted from the new search adapter to answer evidence. Other discovered official pages remain reference links. The indexed corpus is unchanged. The provider specification was checked against the official [Search/Fetch documentation](https://api-docs.deepseek.com/guides/search/), but **authenticated DeepSeek search, billing behavior, latency, real search-to-model output and independent medical review remain unverified**. Christy's actual cloud platform is not yet confirmed.

This feature is disabled by default. The original runtime `.env` and running owner preview were not changed in this step. No paid calls, GPU experiments, PR merge or production deployment were performed. Previous model failures and reports below remain historical and do not validate this new adapter.
## Common-health corpus expansion — 16 November 2026

Eight official NHS snapshots add 25 passages (19 general, six safety-only), taking the corpus to **34 documents / 126 passages (91 general, 35 safety-only)**. All 101 previous passage records are unchanged, with their original dates and attribution. New scope: adult fever, toothache, mouth ulcers, earache, sleep difficulty, ankle pain, leg cramps and abdominal assessment. Ordinary leg pain receives only conditional NIAMS support. Neck/shoulder care remains a documented gap; screened pages were overdue or inaccessible, and the preparation validator was not relaxed.

Final checks: **255/255 unit tests**, source preparation integrity, and **38/38 real HTTP evidence-only cases**. The common-question fixture has 24 new-topic cases across three languages plus 14 existing-topic regressions. Nine new test methods exercise this matrix, mocked generation handoff, local-before-web priority, 13 explicit warning cases, corrections, unknowns, source filters, short replies/topic resets, and the distinction between ordinary leg pain, ankle pain and cramps. These are protocol/retrieval tests, not clinical validation. All answer-generation calls in the new unit tests are fictional mocks. The HTTP run used an isolated loopback evidence-only server on port 8769 with **zero model calls**, then stopped it.

The first full suite retained 16 failures and two errors: an internal `leg or ankle pain` label contaminated ankle retrieval/safety eligibility, and several older tests still expected now-covered topics to have no evidence. The label was removed from safety/retrieval query content without changing the user-facing label. The second run had one remaining obsolete gap assertion. Gap tests now use still-uncovered neck questions; new assertions verify bounded abdominal assessment and NIAMS evidence instead of deleting gap/fallback coverage. The third run passed 255 tests. New focused tests passed 9/9. Earlier logs remain in the owner-private `evaluation/reviews/common-coverage-2026-11-16/` directory (`unit-v1.log`, `unit-v2.log`, `unit-v3.log`, `common-v1.log`, `http-v1.json`, and the baseline passage snapshot).

The changed corpus and prompts have **not** received real-model output review. No GPU or cloud/search API experiment was run, and no new medical accuracy claim is supported by these counts. Real synthesis/conditions, care-route phrasing, source-check false rejections and latency still need owner evaluation. No PR merge, production deployment, runtime `.env` change or host sharing was performed; the existing owner preview remains on the previous revision. Earlier real-model results below do not validate this batch.
