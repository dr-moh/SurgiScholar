# SurgiScholar

AI-powered surgical education built on [NotebookLM](https://notebooklm.google.com) via the [notebooklm-py](https://github.com/teng-lin/notebooklm-py) library.

Create study notebooks for surgical procedures, then generate quizzes, flashcards, audio overviews, slide decks, and more — all driven by your own curated sources.

## Installation

```bash
pip install surgischolar
```

Requires Python 3.10+ and a Google account with NotebookLM access.

## Authentication

SurgiScholar delegates auth to the `notebooklm-py` CLI:

```bash
notebooklm login
```

This opens a browser for OAuth. Credentials are stored locally and reused automatically.

## Quick Start

```bash
# Create a study notebook for appendectomy (auto-adds default sources)
surgischolar create "Appendectomy Review" --topic appendectomy

# List your notebooks
surgischolar list

# Add a PubMed article as a source
surgischolar add <notebook-id> https://pubmed.ncbi.nlm.nih.gov/12345678/

# Generate a quiz
surgischolar quiz <notebook-id> --difficulty hard

# Generate flashcards
surgischolar flashcards <notebook-id> --quantity many

# Ask a clinical question
surgischolar chat <notebook-id> "What are the key steps in a laparoscopic appendectomy?"

# Generate an audio overview (podcast)
surgischolar podcast <notebook-id>

# Generate a slide deck
surgischolar slides <notebook-id> --output deck.pdf
```

## Commands

| Command | Description |
|---|---|
| `login` | Authenticate with Google NotebookLM |
| `list` | List all notebooks |
| `create <title>` | Create a new study notebook |
| `add <id> <url>` | Add a URL source |
| `add-file <id> <path>` | Upload a local PDF/file |
| `sources <id>` | List sources in a notebook |
| `quiz <id>` | Generate a multiple-choice quiz |
| `flashcards <id>` | Generate study flashcards |
| `podcast <id>` | Generate an audio overview |
| `study-guide <id>` | Generate a written study guide |
| `slides <id>` | Generate a slide deck |
| `chat <id> "<question>"` | Ask a question about the content |
| `chat-history <id>` | View past Q&A |
| `artifacts <id>` | List generated artifacts |
| `download <id> <type> <path>` | Download an artifact |
| `topics` | List built-in surgical topics |

## Built-in Surgical Topics

Use `--topic <slug>` with `create` to auto-populate default learning sources:

```bash
surgischolar topics
```

Included topics: `appendectomy`, `cholecystectomy`, `hernia-repair`, `coronary-artery-bypass`, `thyroidectomy`, `total-hip-replacement`, `colectomy`, `nephrectomy`, `craniotomy`, `mastectomy`.

## License

MIT
