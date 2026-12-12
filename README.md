# Smart Nursery Assistant

An Arabic-first responsive web prototype for organizing individual nursery plant records and their inspection, conversation, and owner-confirmed care histories.

## Current MVP

The application currently supports plant records, a data-backed dashboard and plant list, validated local image upload, per-plant inspection history, persistent conversations, and owner-confirmed care logs. Inspection results and assistant responses are **Demo/Test only**. Uploaded images are stored and associated with records, but are not analyzed by a model.

The Login screen is a demo entry page, not authentication. Routes have no account, session, or user-level access control. Plant editing/deletion and offline/synchronization are outside the current MVP. AI/model work and authentication require separate owner approval. Dataset, model, training method, categories, and evaluation criteria are unselected. Deployment/hosting is undecided.

## Screens and routes

| Route | Screen |
|---|---|
| `/` | Login demo entry |
| `/home` | Home Dashboard |
| `/plants` | My Plants |
| `/plants/add` | Add Plant |
| `/plants/<plant_id>` | Plant Details and histories |
| `/plants/<plant_id>/inspection` | Inspection / Demo-Test Results |
| `/assistant` | Persistent Demo/Test Assistant |

## Technology and storage

- Python 3.14.11, Flask 3.1.3, Jinja templates, HTML, CSS, JavaScript.
- SQLite through Python's built-in `sqlite3` at `instance/nursery.db`; tables: `plants`, `inspections`, `conversations`, `messages`, `care_actions`.
- Pillow 13.0.0 validates JPEG/PNG/WebP uploads, enforces 5 MB/25 MP limits, and re-encodes without EXIF. Files live under ignored `instance/uploads/` and are served through Flask routes.
- Cairo is loaded from Google Fonts. This and image serving require network access in intended use; there is no offline mode.

## Run locally

Prerequisites: Python. From the project root:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```

macOS/Linux:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

The SQLite database and uploaded files are created locally at runtime and should not be committed. Run the full automated suite from the project root:

```bash
python -m unittest discover -s tests -v
```

Latest recorded result: 86 passed, 4 skipped because Windows symlink permissions prevented those tests from creating symlinks. The owner reported 10 manual scenarios passing; that report was not independently verified here. Figma visual verification remains pending.

## Project documents

Start with `docs/PROJECT_SKILL.md`, then `docs/decisions.md`, `docs/requirements.md`, `docs/architecture.md`, and `docs/tickets/README.md`. The `docs/` directory contains project planning, implementation notes, and handover records. Approved visual source: connected Figma project references; do not infer unavailable frames.
