# Smart Nursery Assistant — Technology Stack

**Status:** Current local prototype stack selected; AI, authentication, and hosting decisions remain open for separately approved future scope.
**Last Updated:** 2026-12-12

## Current implementation

| Area | Technology / state | Notes |
|---|---|---|
| UI | Server-rendered Jinja HTML, CSS, JavaScript | Arabic-first RTL and responsive styling; Cairo is loaded from Google Fonts. |
| Backend | Python 3.14.11, Flask 3.1.3 | Flask routes render screens and provide JSON endpoints. |
| Database | SQLite via Python `sqlite3` | Tables: `plants`, `inspections`, `conversations`, `messages`, `care_actions`. |
| Images | Local files under `instance/uploads/`; Pillow 13.0.0 | JPEG, PNG, WebP; 5 MB and 25 MP limits; validation, decode/re-encode without EXIF; Flask image routes. |
| Tests | Python `unittest` | Most recently reported suite: 86 passed, 4 skipped due to Windows symlink permission limitations. |
| Version control | Git/GitHub | Repository workflow documented separately. |

Inspections persist owner-saved records with a `demo_test` result source. Image upload is implemented; image recognition is not. Conversations/messages persist, but assistant replies are Demo/Test and no AI provider or knowledge base is integrated. Plant care actions persist only after owner confirmation. No recommendation table exists.

The Login screen is a demo entry only. There is no authentication, account/session mechanism, or user-level authorization. Routes and uploaded-image URLs must not be represented as user-isolated or private.

## Future decisions — not selected or approved for implementation

- Dataset, supported categories, model, training/inference approach, evaluation criteria, and conversational AI provider.
- Authentication and user-level access design; requires separate owner approval.
- Hosting/deployment provider and production operations; no provider is selected.
- Offline behavior and synchronization are excluded from the current MVP.

SQLite and local image files are suitable for the current local prototype. Multi-process image locking is not provided by the process-local locks. Production persistence, backups, and deployment topology require future evaluation; this does not imply a migration is currently required.

## Dependency versions

Flask 3.1.3 and Pillow 13.0.0 are pinned in `requirements.txt`. Python 3.14.11 is the environment recorded in existing project notes. Check the repository's requirements file for the installable dependency set.
