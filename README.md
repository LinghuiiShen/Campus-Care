# Campus Care

**COMP4431 — Artificial Intelligence Course Project (2026)**

A multimodal campus health assistant for university students. **Physical** provides practical, structured health information, while **Mental** offers empathetic emotional support. The interface supports English, Simplified Chinese, and Traditional Chinese.

![Campus Care — the avatar follows the cursor](docs/homepage.gif)

**Technologies:** Python, JavaScript, HTML/CSS, OpenRouter, Qwen Omni, Gemini, local document retrieval, web search, and text-to-speech.

## Features

- **Multimodal interaction:** text, image upload/paste, and voice transcription; short spoken summaries of replies.
- **Physical:** guided follow-up questions, selectable answers, local references and web search with source links, and editable visit notes.
- **Mental:** a dedicated system prompt sent with conversation context on each turn to encourage empathetic, non-judgmental responses.
- **Interactive avatar:** cursor-following eyes and animations for listening, thinking, and speaking.

The current implementation uses `qwen/qwen3.8-omni-flash` for Physical and `google/gemini-3.8-flash` for Mental through OpenRouter. Voice input is transcribed with Qwen before the message is sent to the selected mode.

## Repository Structure

- `app/studio.py`: presentation app, model routing, prompts, search, transcription, and speech integration.
- `app/studio_static/`: web interface and animated avatar.
- `knowledge/`: local reference documents, prepared passages, and source attributions.
- `tests/`: automated tests.
- `config/`: example configurations; `scripts/` and `evaluation/`: development utilities and evaluation cases.
- `docs/`: [presentation (PDF)](docs/Campus_Care_Presentation.pdf), [editable slides (PPTX)](docs/Campus_Care_Presentation.pptx), and homepage animation.

The earlier evidence-retrieval app (`app.server`), deployment utilities, and development notes are retained for reference. Use `app.studio` for the version shown above.

## Run Locally

Requires **Python 3.10+** and a recent browser. The Python backend uses only the standard library.

```bash
git clone https://github.com/LinghuiiShen/Campus-Care.git
cd Campus-Care
```

Create a `.env` file in the repository root with your own OpenRouter key:

```dotenv
LLM_ENABLED=true
LLM_CHAT_URL=https://openrouter.ai/api/v1/chat/completions
LLM_MODEL=qwen/qwen3.8-omni-flash
LLM_API_KEY=YOUR_OPENROUTER_API_KEY
```

Start the app:

```bash
python3 -m app.studio --port 8767
```

Open **http://127.0.0.1:8767**. On Windows, replace `python3` with `py -3`. Allow microphone access to record audio.

The interface loads without a key; live model features require internet access, available provider models, and a funded OpenRouter account. Usage is billed to that account. Keep `.env` private; it is excluded from Git.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Tests check software behavior, not clinical accuracy. Conversation memory is limited to the current session. Campus Care is an educational prototype, not a substitute for professional medical or mental health care.

## Team

Shen Linghui · Yuan Haoming · Chen Yangxuan

Developed as a group project in [COMP4431-CampusCare](https://github.com/Llleeeo/COMP4431-CampusCare). This repository contains the Physical/Mental presentation version based on commit `9363523`.
