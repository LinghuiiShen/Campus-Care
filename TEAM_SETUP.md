# Team setup: local interface development

## Neck and shoulder addition — 17 November 2026

Seven official pages add 10 literal excerpts (eight general, two safety-only), bringing the corpus to **41 documents / 136 passages (99 general, 37 safety-only)**. All preceding 126 records retain their original text, dates and attribution. No source-language or API contract change is required; these new originals are English, searchable from all three answer languages.

The NLM summaries provide neck-pain background and shoulder-assessment context. HSE workstation setup and breaks provide practical, conditional screen-use information; they are not treatment for an injury or proof of the cause. Personal reports of injury or sports activity receive the existing conditional NIAMS activity/assessment selections instead of workstation advice. Explicit selected neck-injury neurological/walking signs and shoulder-injury signs preempt optional model/search calls; existing higher-priority warnings remain in place. Unknown or denied injury/exercise is not an affirmative history. New neck/shoulder topics retain bounded questions, corrections and resets.

No frozen-shoulder/whiplash diagnosis, manipulation, medicine, collar, RICE protocol or rehabilitation program is inferred from nonspecific pain. HSE is a Great Britain workplace source, not Hong Kong employment law. The expired NHS generic neck/shoulder pages remain excluded. Actual model synthesis of this addition remains unverified; offline checks do not establish medical accuracy. Teammates continue local development without owner-host access.


## Local common-health expansion (16 November 2026)

At the 16 November batch, the local corpus contained 34 documents / 126 passages (91 general, 35 safety-only), including eight additional NHS sources. The first 101 passage records are unchanged. Source collection and indexed retrieval require no API key at runtime. Common Chinese/English questions about adult fever, toothache, mouth ulcers, earache, poor sleep, ankle pain, leg cramps and abdominal discomfort now retrieve selected original information. Responses retain the existing fields and three languages; no frontend contract migration is required.

Abdominal-pain evidence supports assessment only. Ordinary leg pain uses conditional NIAMS help rather than guessed sprain/cramp treatment. Personal ankle reports receive assessment and conditional activity guidance; unreported fracture status is not clearance for the general ankle self-care protocol. The indexed cramp advice applies only to explicit cramps. New selected warning routes run before model or search calls. At that batch, neck/shoulder care remained a documented gap: the screened NHS pages were past their stated review deadlines and alternative pages could not be fetched.

Indexed toothache and the other new topics now take priority over optional web search; the previous toothache search example will normally answer from local sources. Search adapter tests simulate a corpus gap to exercise that path. Do not remove local sources to force paid searches in normal use. The search adapter remains disabled without its separate configuration. New corpus and prompt changes are prepared in the draft branch; real model-content review and deployment are pending. Earlier model runs do not validate this batch.


## Optional search provider (16 November 2026)

`app/web_search.py` implements the official [DeepSeek Search API](https://api-docs.deepseek.com/guides/search/) separately from the Chat Completions adapter. This is an opt-in backend feature, **not activated or verified merely by changing `LLM_CHAT_URL`**. The current adapter does not use provider-generated search answers or built-in chat web tools. Its HTTP contract has fixture tests; authenticated search and real search-to-model evaluation remain pending. Christy's actual provider is not yet known.

The owner can set `WEB_SEARCH_PROVIDER=deepseek` and `WEB_SEARCH_API_KEY` locally after confirming an official DeepSeek account and testing it. Never send a key through chat or place it in frontend code. The key is independent of `LLM_API_KEY`, so a local Qwen answer model can use the same search adapter. Third-party DeepSeek resellers may not expose this API. Search is a billed service; no credentials are reused implicitly and this change makes no paid calls. Do not replace an existing `.env`; `config/web-search.env.example` documents the optional fields. Teammates need neither key.

The search path runs only when local evidence is absent, after existing priority routes, and does not run for photos, closed episodes or English-source exclusion. It recognizes public labels for toothache, neck pain, earache, mouth ulcers, insomnia and stomach ache in Chinese/English. Ambiguous multiple labels and unrecognized topics are not searched. Only the fixed public label and `site:www.nhs.uk` are sent; original questions, context, names, images and identifiers are not included. A configured cloud answer model still receives the ordinary bounded question/evidence as documented elsewhere. A topic label can itself reveal the type of health information being sought.

At most one search request (five results) and one approved-page GET are made per uncached topic. The exact NHS host and simple condition/symptom paths are allowlisted; search snippets/titles/claims are not model evidence. Results outside that policy are discarded. Ordinary discovered pages appear only as reference links. Currently only the reviewed NHS toothache food selection can be promoted to answer evidence, after verifying its surrounding section hash on the directly fetched original. It retains the dental-appointment context and supports no diagnosis, medication, dose or waiting interval. The earlier fixed leg-page supplement is independent and unchanged. This does **not** establish treatment coverage for the other five search labels or arbitrary medical fields.

Responses add `web_search={provider,status,source_ids,scope}`. Status distinguishes `verified`, `reference_only`, `verification_failed`, `no_results`, `unavailable`, `not_configured` and `source_language_gap`. `verified` means a reviewed text selection matched the fetched page, not clinical validation. Applicable source cards use the existing `external_verified_page` provenance and original dates; `follow_up.coverage` may be `supplemented_web_information`. Translated notices explain search failures, reference-only results and language gaps. Citation validation, one model repair and explicit source-only failure remain unchanged. `/api/status.web_search_connection` is `disabled`, `not_configured` or `not_checked`; it never makes a paid probe.

Network reads are bounded by response size and timeout, redirects are rejected, and public results use bounded in-memory topic caches (one hour, or one minute on failures). No private question cache or production answer log is introduced. Expanding answer coverage requires a reviewed source selection, source-context verification and separate output evaluation; adding a search keyword alone is insufficient.

## Helpful coverage and external-page supplement (16 November 2026)

The preview now recognizes colloquial hoarseness in all three languages, retrieves the existing voice-care/assessment passages, and keeps personal symptom requests containing “general advice” in the complaint flow. Independent education/procedure questions still remain direct. A new explicit complaint can reset the old topic/onset; additional symptoms and unresolved respiratory care warnings retain the episode. Generic “leg” is not a precise anatomical location, and a known side is not requested again.

Optional `LLM_EXTERNAL_EVIDENCE_ENABLED=true` enables a **fixed official leg-information page**, not unrestricted web search or model-memory treatment. It defaults to false; teammates still work offline without keys or a model. The server sends no question/history to the website. Only a reviewed short quotation is supplied after HTTPS retrieval, a size/content check, no redirects, and verification of both the quotation and the hash of its surrounding advice section. Changed/unavailable content is omitted. Public evidence is cached in memory for one hour; failures for one minute. No fetched full page is saved or included in source packages. Original quotations, publisher, region, check time and hashes remain available; an unstated review date stays unstated.

For unexplained limb pain in this optional mode, narrow conditional NIAMS support is available immediately and the model can ask about precise location/walking. Broader external activity adjustment is supplied only after the user explicitly reports no injury and ability to walk; these are reports, not clinical clearance. No sprain diagnosis, ice/heat, massage, medication or recovery timetable is inferred. Explicit severe pain/inability to bear weight takes the care route before optional inference/network access. Source-language filtering is preserved. A failed external fetch still permits the existing narrow support with an explicit notice. Failed generation retains source-only fallback and the one-repair limit.

Other evidence gaps now permit one optional initial round to clarify a potentially covered topic or prepare a visit. The gap is stated before questions; replies/refusals do not trigger another questionnaire. This does not create treatment evidence for every campus-health question.

Additive response metadata: `external_evidence={status, source_ids, applicability, scope}`; status is `verified`, `unavailable` or `source_language_gap`. `verified` means the fixed page matched the reviewed selection/context, not that it applies to the user. `source_ids` lists only external passages actually supplied. Source cards add `source_origin=external_verified_page`, `checked_at`, `raw_sha256`, `text_sha256`; `updated` may be null. The three-language interface labels the external source and unknown date. Corpus counts remain **26 documents / 101 passages**, because external material is separate. No schema removal or changed existing field meaning.

Real-model development results and limitations are recorded in `evaluation/README.md`. This change is a local owner preview, not an approved production deployment.

## Model-selected dialogue actions (16 November 2026)

For recognized current complaints, `LLM_DIALOGUE_POLICY_ENABLED=true` adds conversation planning to the existing semantic-intake request. It also requires `LLM_INTAKE_REVIEW_ENABLED=true`; both default to true in `Settings.from_env()`. No extra model, key or third planning call is introduced. Plain `Settings()` remains a disabled configuration for tests. Set the dialogue flag false to reproduce the prior selective-question policy. Owner runtime `.env` files are not changed by this feature.

The model returns validated quote patches plus one of three actions: `answer`, `clarify`, or `answer_and_clarify`. It sees the bounded user turns, actual previous question IDs, rule facts, candidate questions and selected general evidence. The program filters its selection again after applying valid patches. Reported/unknown/declined fields are not re-asked. After an initial question round, only one focused confirmation of an unresolved prior reply is allowed; unrelated new fields cannot start another questionnaire. The existing two-questions/three-rounds/six-prior-turns/8000-character limits remain upper bounds.

Questions use existing field IDs and reviewed three-language wording. The model selects the questions and timing; it does not supply arbitrary question text, diagnosis or safety classifications. Existing priority care/medicine routes bypass planning. Unsupported topics and source-language gaps disclose their limits before collecting further details. Narrow sports support remains cited rule text, not generated treatment. The topic recognizers and safety guards remain limited lexical patterns; this is not unrestricted semantic triage.

Additive `follow_up.dialogue_policy` reports `{status, action, question_ids, coverage}`. Status follows the intake result (`applied`, `fallback`, `unavailable`); coverage is `available`, `absent`, or `source_language_gap`. An empty object means this path did not run. This describes planning, not medical confidence or successful answer generation. Existing `generation_status` separately describes the answer. On a generated reply with follow-up questions, render the cited answer first and `follow_up.questions` afterwards, exactly once; include those questions in Copy. Store their actual IDs in the existing question history. A failed generation clears unshown pending questions. A planning failure uses the bounded fallback and a visible notice, without retries or raw provider errors.

`POST /api/ask` now optionally accepts `reviewed_facts`, with the same exact-quotation schema already used by `/api/summary`. Send it from the preceding active `follow_up` alongside its matching context/history. The server revalidates field IDs, statuses, quote provenance and source turns against the previous episode; fabricated or misaligned data returns HTTP 400. Newer recognized corrections win. Topic/person resets do not import prior facts. This browser-held cache preserves accepted details during a later model failure; it is neither authenticated patient data nor server-side storage. New question, Clear and reload reset it. Older clients may omit it and continue to work.

Generation now prioritizes the latest specific question; short answers/corrections continue the original request. Referential follow-ups such as "Then what general information applies?" retain the complaint; independent educational questions still reset it. No assistant transcript is accepted as context, so references to an unspecified earlier assistant sentence are not a complete conversation-memory feature.

## Semantic intake review contract (15 November 2026)

The dialogue strategy above supersedes the question-selection policy below when enabled. This section retains the earlier behavior and its ablation path.

`/api/status.features.semantic_intake_review` indicates that the model and review flag are both enabled. The normal environment-backed server defaults `LLM_INTAKE_REVIEW_ENABLED=true`; `false` preserves the legacy extraction/question policy. No-model/failure paths keep rule facts and use the selective question policy. Existing request fields and response routes remain compatible.

`follow_up.intake_review` adds `{status, fields, elapsed_ms}`. Status is `applied`, `fallback`, `unavailable` or `skipped_priority_route`. It describes processing, not medical confidence. `follow_up.reviewed_facts` is a bounded array of `{field,text,turn,status}` patches: exact user quotations and zero-based retained-turn indices. Keep this array with the summary snapshot; do not display it as an extra diagnostic score.

Send that array as optional `reviewed_facts` to `/api/summary`, together with the matching retained turns and question history. The endpoint validates schema, quote provenance and stale-field constraints again, rejecting invalid patches with HTTP 400. The summary renderer makes no additional model call. Quotes are not authenticated patient records; neither an exact substring nor a schema-valid patch proves the field's semantic interpretation.

The default question policy replaces the legacy retry budget below: ask at most two missing priority fields initially, then proceed after a reply (at most one further main-complaint question for general/respiratory ambiguity). Unknown/refused/unanswered fields remain explicit. Preserve actual displayed question IDs, reset behavior and truthful modes. Review sees only user text, actual question IDs and rule facts, never images or generated assistant answers. Remote model configuration sends this bounded text to that configured provider in one additional call per eligible turn, with an 18-second request timeout and no retry. No server-side history is added.

## Optional photo input

`POST /api/ask` accepts optional `image`: one inline `data:image/jpeg|png|webp;base64,...` string, up to 2,000,000 decoded bytes. External URLs and other formats are rejected. The maximum photo JSON request is 2,800,000 bytes; text-only and `/api/summary` requests remain limited to 64,000 bytes. Existing text fields/context limits are unchanged.

`/api/status.features` adds `photo_upload` and `photo_understanding`. Photo analysis is opt-in through the generic model settings, not active in a clean checkout. A photo response may add `photo: {status, observations, features, message}`. Status is `observed`, `unclear`, `unsupported` or `unavailable`. Observations are unverified model output, not user facts or source quotations. Unclear/unsupported/unavailable routes carry no generated medical claims; successful observations can lead to the existing generated/insufficient/extractive routes. Existing urgent/medication routes can preempt processing and omit `photo`.

The app sends an image only for the current request, never in later textual context or summaries. The browser displays it in the in-memory transcript; the server does not persist it. No upload storage, image URLs, image file logging or image-based patient history is implemented.

## Visit-summary API (15 November 2026)

`POST /api/summary` accepts `context` (the complete retained `follow_up.turns`), optional aligned `context_questions` (`follow_up.question_history`), and `language` (`zh-Hans`, `zh-Hant`, or `en`). It accepts one to seven user strings: up to six previous turns within 8000 characters, plus the final accepted turn; each message is limited to 4000 characters. Existing JSON-size, origin and host checks apply. Responses are not cached.

The result has `mode=template`, `title`, `notice`, `facts`, `missing`, `originals`, `labels`, `topic_label`, `revision`, `limited`, `limit_notice` and `copy_text`. Facts link to the retained original message through `source_turn`, `source_text` and `source_label`; statuses distinguish reported, unknown, declined and unresolved. Original messages include clearly labelled superseded reports. This endpoint makes no model call and persists nothing.

The browser keeps a separate summary snapshot even when follow-up collection closes. It does not insert a summary request into the complaint. Disable generation while an ask/summary is pending; abort and ignore obsolete results after new messages or resets. Mark existing summaries stale after an update and as previous-episode summaries after New question. Clear/reload removes them. `/api/status` exposes `features.visit_summary=true`. The legacy typed-summary intent retains its `summary_not_implemented` route name for compatibility but now directs users to the summary button.

Decision on 10 November 2026: teammates develop the interface and interactions on their own computers. The project owner handles data, RAG, prompts, LLM experiments and final model integration on the owner machine. **Teammates do not connect to the owner host.**

The prepared project gateway and dedicated Tailscale project node have been stopped. The HTTPS activation marker was removed. No teammate node shares or member credentials were issued. The owner's existing local model service is retained for owner experiments. Do not start the inactive sharing components as part of team setup.

## Teammates

1. Accept the private GitHub invitation and clone [COMP4431-CampusCare](https://github.com/Llleeeo/COMP4431-CampusCare).
2. Install Python 3.10 or later. No GPU or extra Python packages are required.
3. Create a task branch. Use a clean clone without `.env` or model environment variables.
4. Run `python3 -m unittest discover -s tests -v`, then `python3 -m app.server --port 8765`. On Windows use `py -3`.
5. Open <http://127.0.0.1:8765>, develop the interface and submit a PR for owner review.

Do not install Ollama, Go, Docker or Tailscale for this workflow. Do not download the 27B model, obtain API tokens or configure `TEAM_API_URL`. The local app's evidence-only mode is expected; it is not a model connection failure.

See [COLLABORATION.md](COLLABORATION.md) for responsibilities and PR handoff, and [AGENTS.md](AGENTS.md) for coding-agent instructions. The interface keeps Simplified Chinese, Traditional Chinese and English. Preserve the API contract, source inspection, citation behavior and truthful response-mode labels.

For generated-answer layout or loading/error states, use clearly labelled fictional local fixtures or fictional response samples supplied by the owner. Keep these separate from production behavior. The owner performs final integration with actual model outputs.

## Owner

Keep the existing local model configuration private. The selected model is Qwen3.8 27B with thinking disabled. After reviewing a teammate PR, integrate its changes and verify the interface with the real model on the owner machine. Keep model and medical-content evaluation separate from frontend preview checks.

The project's remote-sharing source files are retained for possible future use, but are inactive and not prerequisites. The current account has no sudo access; no administrator setup is needed for the selected collaboration plan. Do not change the host's existing Tailscale login, expose Ollama, or restart the dedicated sharing services unless the owner explicitly requests a new sharing plan.

## Current-complaint API and interface contract

`POST /api/ask` keeps `question`, `answer_language` and `source_language`. Optional `context` is a list of **user strings only**, at most six previous messages, 4000 characters per message and 8000 characters in total. Invalid context returns HTTP 400; the JSON body limit is 64000 bytes. Do not submit assistant/system role objects or a transcript of generated medical claims. Omit context for an independent question.

Symptom responses may add `follow_up` with `topic`, `topic_label`, `questions` (up to two `{id,text}` objects), `reported` (user quotations with `id`, `label`, `text`, `status` and zero-based `turn`), `turns`, `active`, `continuation`, `limited`, `complete`, `declined` and `closed`. `complete` only means no more collection questions are pending, never that an assessment is complete or the user is safe. A care boundary can add `questions_paused=true`; keep the episode for later updates while displaying the care message first. `context_update` ends a recognized closing exchange without medical reassurance. Existing fields and source/citation behavior remain intact.

Reported body site uses `id=location`; laterality uses optional `id=side`. Keep these user quotations separate when rendering corrections. A side-only reply can update the side without replacing the site. Recent activity duration is not automatically symptom duration; unknown onset stays missing. Recognizing sports activity does not establish an injury or its cause.

The next request sends `follow_up.turns` only while `active=true`; keep them in browser memory, never localStorage or cookies. New question resets context and evidence while retaining the visible transcript. Clear resets context and transcript; reload resets both. Abort/ignore stale pending responses on reset. Examples start independent questions. Render user reports as text, separately from cited medical evidence. Basic follow-up works locally without a model; enough detail leads to evidence excerpts in a clean teammate clone. No remote host setup is required.

### Actual question history and response states

Optional request `context_questions` is an array aligned one-to-one with previous user `context` turns. Each entry contains zero to two unique known question-field IDs, never free-form assistant text or role objects. The response `follow_up.question_history` is aligned with `follow_up.turns`, including the current turn. Send both back while active. Empty question arrays after care/source-filter notices prevent a later bare answer being attributed to a question that was never shown. Older clients may omit this field; the compatibility replay remains bounded.

`follow_up.collection_state` contains `{id,status,asked}` per required field. Status may be `missing`, `reported`, `unknown`, `declined` or `unresolved`. Each field gets at most two prompts; unanswered/unparseable replies after the confirmation remain unresolved. Optional `response_to` and `answered_question` on a reported item explain a short reply's binding; `text` remains the user's quotation. Render unresolved items explicitly as not confirmed. Do not turn `complete` or a stopped questionnaire into medical clearance.

`follow_up.coverage` distinguishes `indexed_topic`, `preparation_only`, `source_language_gap`, `bounded_sports_support` and `safety_notice`. New route `guided_support` uses `mode=rule` and cited, reviewed application text. Display its help before the optional questions and label it as source-based support, not model generation or raw source extraction. Preserve copying, source inspection and the existing citation fields. No GPU or host connection is required to develop these interactions locally.


### Configuration versus actual answer generation (16 November 2026)

The frontend calls the existing Python `/api/ask` endpoint. Provider URLs and credentials belong only in owner-controlled backend configuration, never browser code. `/api/status.mode` remains configuration information for compatibility. Additive `model_connection` is `disabled` or `not_checked`; this endpoint never probes a model or loads one.

Each ask response adds `generation_status`:

| Value | Meaning |
| --- | --- |
| `not_attempted` | No answer-generation call was made, for example clarification, care notice or an evidence gap detected before generation |
| `disabled` | Usable passages were found but answer generation is not configured |
| `succeeded` | A generated answer passed the existing output/citation checks |
| `insufficient_evidence` | The called model declined to produce supported claims |
| `failed` | The configured generation call did not yield a usable answer; original passages remain available |

`answer_model` is included only when answer generation was attempted. It identifies the configured model string, not an independently verified model revision. Intake review remains separately reported in `follow_up.intake_review`; photo observation remains in `photo`. A successful intake or image call must not be labelled as successful answer generation. Existing `mode`, `route`, `claims`, sources and question-history fields keep their meanings. The three-language interface labels fallback separately from a disabled model. No production prompt or answer is logged.

Priority rules run before optional intake/photo processing, including selected sports warning signs. Safety eligibility uses the reported complaint families rather than only the one family selected for clarification. Negation, corrections and explicit report scope have limited lexical guards; these are not comprehensive semantic or clinical validation.
