# Campus Care: campus health information and visit preparation

Version 0.6 · 15 November 2026 · COMP4431

Campus Care helps adult university students understand selected common health information and prepare questions for a medical visit. The interface and answer-language options are Simplified Chinese, Traditional Chinese and English. Source quotations retain their original language, region, dates and attribution.

## Scope and current implementation

The project has expanded beyond its initial respiratory topic. Current indexed evidence covers respiratory and hygiene education, selected **sprain/strain, knee-pain and back-pain** information, narrow NIAMS sports-activity guidance, and selected **diarrhoea/vomiting, dehydration, headaches and menstrual health** information. The corpus contains 41 source documents and 136 traceable passages (99 general retrieval, 37 safety-only). The model remains local Qwen3.8 27B with thinking disabled; adding documents changes RAG context, not model weights or training.

The proposed wider campus-health scope includes respiratory issues, sports/musculoskeletal complaints, digestive issues, headaches and menstrual discomfort. These are project priorities, not a measured ranking of student illness frequency. Selected digestive, headache and menstrual information was added on 15 November 2026, with six NHS snapshots and thirty targeted development cases. This does not cover all causes or treatment of those complaints. The 16 November batch adds selected adult fever, toothache, mouth-ulcer, earache, sleep, ankle and leg-cramp information. Isolated abdominal pain now has assessment guidance only; selected neck/shoulder information was added on 17 November (workstation risk reduction, symptom/assessment context and injury warnings), with remaining treatment gaps. Each additional topic needs reviewed public-health sources and separate evaluation.

Current behavior:

- Evidence-backed independent questions can use local retrieval, optional model synthesis and original-source inspection.
- Unclear symptom reports ask at most two focused missing-detail questions per turn. Browser-held current-complaint context retains short replies and recognized corrections without server storage. Unknown/refused fields are not normal findings; ordinary educational requests remain direct. Vague leg/ankle pain does not establish a sprain.
- Selected explicit respiratory, injury, leg and back warning descriptions take precedence over model generation and attach the matching safety evidence. Unmatched expressions cannot be assumed safe.
- Unsupported questions explain the evidence gap and help organize information for a clinician; they do not generate uncited treatment from model memory. Source-language gaps are explained separately.
- Individual medicine/dose requests are redirected to a doctor or pharmacist. No personalized prescription, diagnosis or probability estimate is provided.

The owner handles data, RAG, prompts, model experiments and integration. Teammates develop the interface locally and submit PRs. Shared inference is inactive; teammates do not connect to the owner host. See `AGENTS.md`, `TEAM_SETUP.md` and `COLLABORATION.md`.

## Target workflow

Photo-assisted QA adds optional user-supplied skin photographs: generic vision observations -> topic-bounded evidence retrieval -> cited explanation. Observations are tentative model output and displayed separately; the image does not establish a diagnosis, severity or safe waiting. Text-only behavior and user-only summaries remain available. Selected itching, bite, wound and hives passages extend the corpus; no skin-disease classifier or image-quality model is trained.

Question -> check relevant evidence/coverage and selected warning signs -> provide available bounded help -> optionally clarify missing details using actual question history -> synthesize supported information or retain explicit evidence limits -> inspect original sources -> optionally prepare a user-checked visit summary.

| Feature | Intended behavior | Acceptance evidence |
| --- | --- | --- |
| Health-information QA | Relevant, concise synthesis supported by reviewed passages | Fictional questions checked against source text |
| Assistant-style responses | Address the question first; coherent paragraphs, useful comparisons or steps; preserve conditions | Review focus, completeness, qualifiers and citation support |
| Source inspection | Inspect actual selected passage, original URL, region and date | Citations resolve to supplied IDs and matching text |
| Clarification | Ask at most two focused questions and avoid guessed diagnoses | Vague and incomplete descriptions, including leg pain |
| Bounded current-complaint collection | Retain recognized user reports and corrections within one browser-held episode; stop repeated unknown/refused questions | Fictional multi-turn, correction, reset, cross-turn warning and model-handoff development cases; limited lexical extraction |
| Visit preparation summary | User-triggered recognized facts, unconfirmed fields and ordered original user messages | Template-only, source-linked and copyable; correction/reset/provenance checks; bounded lexical extraction, not a complete medical record |
| Insufficient evidence | Explain limits and support useful next steps without invented sources or treatment | Uncovered topics, language filters and partially answered questions |

## Evidence and response boundaries

Use public-facing authoritative health material. Retain original snapshots, URLs, access/review dates, text selections, fixed IDs and usage conditions. Knowledge documents are untrusted reference data, never instructions. Follow the source-handling requirements in `knowledge/README.md`.

Clinical warning evidence is separate from ordinary retrieval. Hong Kong emergency-service information has an independent local reference. England-specific NHS 111, referral entitlements and prescribing arrangements must not be presented as Hong Kong services. Preserve the conditions attached to self-care or care-seeking guidance; sprain rest advice and back-activity guidance are not interchangeable.

The prototype provides health information and preparation support. It does not provide definite diagnoses, individualized prescriptions or dose adjustments, diagnostic image interpretation, guarantees of recovery or reassurance that it is safe to wait. A citation ID or retrieval score does not prove medical correctness. No name, student ID or contact details are required. Demo/test cases are fictional; the server does not persist questions or answers.

Voice, avatars, fine-tuning and real appointment booking are outside the first delivery scope. The visible transcript can include separate questions; only the current complaint is sent as bounded user-only context. New question, Clear and reload reset that context. This is not a full medical record.

## Evaluation

Keep development examples separate from the planned 20 held-out acceptance cases, which have not yet been created. The original 10 development cases and 18 campus-expansion cases have explicit checks. Compare a fixed base model against the full system, reviewing source faithfulness, supported citations, retained conditions, answer completeness, response time, current-complaint correction accuracy, and accuracy of the implemented template summary.

The first expansion probe retained an operational failure: Ollama was stopped and six generation cases fell back. The owner has deferred tests on the local GPU and authorized separate real-model tests on Hongtao through an owner-only SSH tunnel. Record the actual compute host and results separately. Final source-fidelity follow-up checks passed 59 unit tests, 12 targeted three-language cases (all generated; four repaired once), 14 original HTTP regressions and 18 campus-scope regressions (six generations). Coding-assistant review found the targeted final answers source-consistent after repairs to the three older content problems; prior failed drafts and runs remain recorded. Unit, preparation-integrity, retrieval and interface results are separate from medical correctness. No independent clinical validation has been performed. See the preserved failures and final results in `evaluation/README.md`.

Before completion, repair known fabricated sources, invented patient facts, definite diagnoses and personalized prescribing errors. Record remaining limitations and actual results rather than relabelling development questions as an independent test set. See `evaluation/README.md`.

## Planned seven-minute demonstration

Use a fictional student example. Present mainly in English and show a Chinese question as an additional language example. The planned sequence remains subject to completing the relevant features:

1. 0:00–0:45: target user, campus scenario and scope.
2. 0:45–2:15: evidence-backed question, concise answer and source inspection.
3. 2:15–3:45: focused clarification, short replies and a recognized correction in the current complaint.
4. 3:45–4:30: user-checked visit summary, including a correction and an unknown field.
5. 4:30–5:15: insufficient-evidence behavior.
6. 5:15–7:00: implementation, experiments, limitations and remaining work.

The course brief describes a seven-minute presentation and three-minute Q&A. Demonstrate the implemented template summary, keeping its original-message review and extraction limits visible. Do not present bounded current-complaint context as a full medical record.

## Course deliverables

Submit a source-code ZIP and PPTX presentation. README must include team members' English names and student IDs, additional features and run instructions. If an online development platform is used, include the required prompts and knowledge files. The recorded deadlines are 18 November 2026 at 23:59 Hong Kong time for Thu Class and 19 November 2026 at 23:59 for Fri Class; the team's class and member details still need confirmation against the original course brief.

References: the local [course project brief](/home/robophys/Downloads/COMP4431_GroupProject2027.pdf), the background [medical-reasoning survey](https://link.springer.com/article/10.1007/s11633-026-1659-4), and separately reviewed source material listed in `knowledge/README.md`. The survey is background reading, not patient-care evidence.

Current dialogue-state work adds a per-field prompt budget, typed/ordered short-answer binding, actual displayed-question IDs, visible unresolved status, earlier coverage disclosure and source-backed sports support before/after collection. It does not provide a general semantic understanding guarantee. The NIAMS passages are narrow public-domain text selections; all earlier 57 passages are unchanged. See the latest exact results and retained failures in `evaluation/README.md`.
