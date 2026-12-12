# Smart Nursery Assistant — Data Model

**Status:** Current SQLite schema documented; future AI/recommendation/knowledge entities remain conceptual.\
**Updated:** 2026-12-12

SQLite is initialized in `app/database.py`; images are filesystem objects under ignored `instance/uploads/`, not database blobs. Current MVP uses five tables:

| Table | Current purpose and fields |
|---|---|
| `plants` | Individual record: integer `id`, required nonunique `name`, UTC `registered_at`, optional `notes`, nullable `image_reference`. |
| `inspections` | Per-plant saved result: `id`, `plant_id`, UTC `inspected_at`, optional `image_reference`, `result_json`, constrained `result_source='demo_test'`, unique `submission_key`. |
| `conversations` | UUID `id`, optional `plant_id`, UTC `created_at`. |
| `messages` | `id`, `conversation_id`, role (`user`/`assistant`), text `content`, UTC `created_at`. |
| `care_actions` | `id`, `plant_id`, constrained action type (watering/treatment/cleaning/other), optional `details`, UTC `performed_at`, unique `submission_key`. |

Foreign keys associate inspections, conversations, messages, and care actions with their records. Plant deletion behavior is encoded in SQLite, but plant deletion is not exposed in the current UI/MVP. Conversation titles and last-message times are derived from messages rather than stored columns. Inspection results and assistant replies are Demo/Test; no AI output exists. There is no recommendation table, recommendation-to-care-action relationship, knowledge table, category/cultivar field, account, or user table.

## Data handling rules

- Keep each plant and its histories distinct; an inspection image is retained in saved-history storage only when the owner saves the inspection.
- Plant and inspection images are validated and stored separately from SQLite, then served through Flask routes.
- Care actions are stored only after explicit owner confirmation; recommendations are not persisted or completed automatically.
- Timestamps are stored in UTC and formatted for display in `Asia/Amman` where applicable.
- Do not claim ordinary images measure soil moisture.

## Future conceptual entities

Recommendations and sourced plant-care knowledge may be considered only in future scope. Their schema, categories, relationships, and priorities are not approved or finalized. AI categories/models/datasets and authentication/user isolation also remain unselected; do not treat conceptual fields or diagrams in older materials as implemented schema.
