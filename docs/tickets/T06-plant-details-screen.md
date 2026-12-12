# T06 — Plant Details Screen

**Priority:** High\
**Estimate:** 1 working day\
**Status:** In Progress

## Why

The owner needs to review the information and available history of one selected plant in a single place.

## Done When

- Plant information and available histories for one selected plant are displayed. Figma comparison remains pending; do not mark visual verification complete.
- The selected plant's information is retrieved using its unique identifier.
- The screen displays plant name, registration date, optional notes, and an available stored image or placeholder.
- Persisted inspection and owner-confirmed care histories are shown for the selected plant, with honest empty/error states.
- No persisted recommendation model exists; do not claim recommendations or priority are available.
- A Start Inspection action opens the inspection flow for the selected plant.
- The Ask Assistant action with selected-plant context is deferred to T09.
- The page remains server-rendered.
- A missing plant ID returns 404. A database retrieval error displays a clear message and a server-rendered Retry link without exposing internal error details.

## Touches

- Plant Details screen.
- Plant data model.
- Plant retrieval operation.
- Inspection history display.
- Recommendation display.
- Care-action history display.
- Navigation to inspection and assistant screens.

## Notes

- All displayed history must belong to the selected individual plant.
- Information from another plant must not be mixed into its record.
- Inspection history, recommendations, and care actions must be displayed only when corresponding records are available.
- The screen must support a plant record that has not yet been inspected or received any care actions.
- This ticket focuses on displaying plant information and available related records. Creating inspection records and care actions is handled in their respective tickets.
- No inspection, recommendation, or care records are fabricated while their data sources are unavailable.
- The Plant Details Figma comparison has not been verified in a live rendered comparison. See T12.

## Session Seven Status Note

Core details/history and care-action behavior are implemented. The owner reported 10 main application scenarios passing overall; ticket-level mapping was not supplied, so this ticket remains In Progress pending visual review and evidence traceability.
