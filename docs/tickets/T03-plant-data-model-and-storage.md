# T03 — Plant Data Model and Storage

**Priority:** High\
**Estimate:** 1 working day\
**Status:** Done

## Why

The application needs a consistent way to create, identify, store, and retrieve individual plant records.

A reliable initial data model is required before implementing plant-related features and maintaining separate records for each individual plant.

## Done When

- The database technology is evaluated and selected for the initial application.
- The selected database technology is documented in the project technology stack and decision log.
- The initial plant-record structure is implemented.
- Each plant has a unique identifier.
- A plant record supports a common name.
- A plant record supports a registration date.
- Optional plant information, such as notes and an image reference, can be stored when available.
- The application can create a plant record.
- The application can retrieve saved plant records.
- Multiple plants with the same common name can exist as separate records.
- The owner can identify an individual plant through its unique record.
- The initial storage layer works with the selected database technology.

## Touches

- Database technology selection.
- Plant data model.
- Initial database configuration.
- Initial storage layer.
- Plant creation operation.
- Plant retrieval operation.
- Related application types or interfaces.
- Technology stack and decision log documentation.

## Notes

- This ticket focuses on the initial plant-record foundation and its storage.
- The database technology must be selected based on the project's requirements and compatibility with the planned Python Flask backend.
- Do not assume a database provider before evaluating and documenting the decision.
- Each individual plant must have its own unique record, even when multiple plants share the same common name.
- The optional image reference does not include implementing image upload or image-file storage. Those will be handled in the image-upload ticket.
- Inspection history, recommendations, conversations, and care-action storage will be handled in their related tickets.
- The data model must remain consistent with the approved system architecture and UI design.

## Session Seven Status Note

SQLite was selected and the Plant table was implemented in T03. Later tickets added `inspections`, `conversations`, `messages`, and `care_actions`; these are existing current tables, not outstanding T03 scope. Image files are stored separately under `instance/uploads/` as documented in T07/D33. Existing records are preserved by the additive schema setup.
