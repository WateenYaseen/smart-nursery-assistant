# Project Skill — Smart Nursery Assistant

Use this as the working brief when a new developer or AI assistant starts a task in this repository.

## Read first

1. `docs/decisions.md` — approved scope and approval gates.
2. `docs/requirements.md` — current MVP vs future goals and evidence.
3. `docs/architecture.md` and `docs/stack.md` — actual architecture and data/storage.
4. `docs/tickets/README.md`, then the single ticket being worked.
5. `docs/progress.md` and `docs/handover.md` for current state and limitations.

Figma is the visual source of truth for details that are accessible and mapped. Do not infer blocked/unavailable frames. Visual verification is not complete.

## Project and approved scope

This is an Arabic-first responsive Flask web prototype for managing individual plant records. Current MVP includes a demo entry Login, data-backed dashboard/list, plant creation/details, validated image storage, saved Demo/Test inspection history, persistent Demo/Test conversations, and owner-confirmed care history.

Rules:

- Keep AI inspection and assistant behavior Demo/Test. Do not add a model/provider without separate owner approval. Never claim the uploaded image is analyzed.
- Login is not authentication. Do not add accounts, sessions, or user-level access control without separate approval.
- Plant editing/deletion are provisionally excluded. Offline/sync are excluded; intended use requires internet (local development/testing may run locally).
- Do not invent plant categories, disease classes, recommendation priorities, measurements, records, or test evidence. Dataset/model/training/evaluation choices are unknown.
- Do not automatically record suggestions as completed care. Only owner-confirmed actions are persisted.
- Do not mark Figma review complete without actual frame mapping and rendered comparison.

## Actual stack and layout

Python/Flask/Jinja, HTML, CSS, JavaScript, SQLite via `sqlite3`, Pillow, and local uploads. Main code is in `app/__init__.py`, stores in `app/*_store.py`, schema in `app/database.py`, templates in `app/templates/`, and styling/scripts in `app/static/`. SQLite tables are `plants`, `inspections`, `conversations`, `messages`, and `care_actions`; images live under ignored `instance/uploads/`. See `docs/data-model.md` for details. No recommendation/knowledge/account tables exist.

## Run and verify

Create/activate `.venv`, install `requirements.txt`, then run `python run.py`. Run tests from the project root with `python -m unittest discover -s tests -v`. Latest recorded suite result is 86 passed, 4 skipped due to Windows symlink permission limits; do not report this as freshly rerun unless it is.

## Work discipline

- Work one numbered ticket at a time. Read its dependencies and acceptance criteria first.
- Preserve existing behavior, SQLite records, image validation/storage, safe rendering, and duplicate-submission guards.
- For tickets T13/T14, obtain separate owner approval before even starting planning. They do not authorize AI/auth implementation. T15 requires deployment scope approval and must not assume a host.
- Ask the owner when a product decision is genuinely unresolved; otherwise document it as unknown/pending.
- Keep code, docs, evidence, and limitations distinct. Owner-reported manual results are not independently verified results.
