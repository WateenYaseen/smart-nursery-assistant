# T06 — Plant Details Screen

**Priority:** High  
**Estimate:** 1 working day  
**Status:** In Progress

## Why

The owner needs to review the information and available history of one selected plant in a single place.

## Done When

- The Plant Details screen is compared with the approved UI design; this remains pending access to the Plant Details Figma frame.
- The selected plant's information is retrieved using its unique identifier.
- The screen displays the plant name, registration date, optional notes, and a safe image placeholder until image serving is implemented in T07.
- Inspection and care history are shown only when corresponding records are available; honest empty states are shown until T08 and T10 provide those records.
- Related recommendations and follow-up information are displayed only when corresponding data is available.
- A Start Inspection action opens the inspection flow for the selected plant.
- The Ask Assistant action with selected-plant context is deferred to T09.
- The page remains server-rendered and does not add asynchronous loading behavior.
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
- The referenced Figma file is `Smart Nursery Assistant — Arabic UI`; the Plant Details frame has not yet been visually verified.
