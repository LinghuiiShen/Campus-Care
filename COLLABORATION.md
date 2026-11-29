# Team collaboration

Repository: [Llleeeo/COMP4431-CampusCare](https://github.com/Llleeeo/COMP4431-CampusCare), private. Accept your GitHub invitation, work in your own local clone, and submit pull requests. Read [AGENTS.md](AGENTS.md) before editing.

## Current division of work

| Responsibility | Where it runs | Main files |
| --- | --- | --- |
| Teammates: interface, layout, responsive design, language switching and interaction states | Each teammate's own computer | `app/static/index.html`, `app/static/styles.css`, `app/static/app.js` |
| Owner: source collection, data preparation, RAG, prompts, LLM experiments and evaluation | Owner machine | `knowledge/`, `app/retrieval.py`, `app/model.py`, `app/service.py`, `evaluation/` |
| Owner: review PRs, integrate and test with the real model | Owner machine | Approved project version |

Teammates need no model weights, GPU, API credentials, Tailscale, Docker or access to the owner host. The prepared remote-sharing services are stopped and shared inference is outside the current workflow.

## Local setup

Install Python 3.10 or later, then:

```bash
git clone https://github.com/Llleeeo/COMP4431-CampusCare.git
cd COMP4431-CampusCare
git switch -c feature/your-task
python3 -m unittest discover -s tests -v
python3 -m app.server --port 8765
```

On Windows replace `python3` with `py -3`. Open <http://127.0.0.1:8765>. The app uses the Python standard library and prepared knowledge files; no additional Python packages or model downloads are required.

Use a clean clone without model configuration. The app displays evidence excerpts and labels this mode clearly. This is sufficient for layout, language controls, source cards, copy/clear actions and other local interactions. Do not copy a model or team-client configuration example to `.env` for this work.

Generated-answer, loading and error states can be previewed with clearly labelled fictional local fixtures or fictional response samples supplied by the owner. Such previews are interface checks, not real inference or medical evaluation. Preserve the API contract and production defaults. The owner checks the integrated interface with actual model responses.

## Pull request handoff

Push your task branch and open a PR. Include:

- A short description of the changed interface behavior and files.
- Relevant screenshots in Simplified Chinese, Traditional Chinese and English.
- The local checks you ran and any untested states.
- Any proposed backend contract changes for owner review.

The owner reviews and merges the PR, updates the owner checkout and runs real-model integration checks. Changes to source material, RAG, prompts or model settings remain owner work unless tasks are explicitly reassigned.

Never commit `.env`, credentials, model weights, host configuration or real personal health information. Keep citations, source text and the distinction between retrieved excerpts and generated explanations intact. Use English for repository documentation and commit messages.

## Source snapshot

`python3 scripts/package_team_bundle.py` creates `dist/campus-care-team.zip` with a file/hash manifest. It contains allowlisted source, examples, public knowledge snapshots and fictional development cases. Runtime configuration, private credentials, model weights and historical evaluation outputs are excluded. GitHub provides the shared version history.
