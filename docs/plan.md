# Smart Nursery Assistant — Project Plan

**Current state:** Local MVP implementation is present; Session Seven documentation and handover are being completed. This plan separates the current prototype from future capabilities.

## Purpose and user

The prototype is for the documented primary persona: a family nursery owner in Jordan who uses an Android phone and manages individual potted plants in a greenhouse. This persona and workflow come from project planning, not a claim of completed field validation. The immediate product value demonstrated today is organizing individual plant and activity records in an Arabic RTL web interface.

## Current MVP (implemented)

- Responsive Flask web interface with six main screens and a demo Login entry.
- Individual plant records stored in SQLite.
- Optional validated plant/inspection image storage.
- Persisted Demo/Test inspections/history, conversations/messages, and owner-confirmed care actions.
- Dashboard values and plant filters based on saved records.

The image is not analyzed. No real AI guidance or recommendation prioritization is implemented. Login does not authenticate users. Editing/deleting plants and offline/sync are out of scope. No deployment has been selected.

## Future goals (approval and planning required)

- Real image recognition/assessment and model-generated assistant responses: require separate approval. Dataset, category list, model/provider, training and evaluation approach are unknown.
- Authentication/accounts/sessions/user-level access control: require separate approval.
- Plant and condition categories and recommendation priorities: defer until future AI planning selects suitable data.
- Hosting, production storage/backups and operational model: no decision or provider exists yet.
- Offline operation and later synchronization are excluded from the current MVP and require a future scope decision.
- Plant edit/delete remains provisionally out of scope.

## Current ticket plan

T01–T03 and T05 are marked Done. T04–T10 have implemented core functionality but remain In Progress where design comparison or ticket-specific evidence is pending. The owner confirmed 10 manual main-application scenarios passed; this is not independent verification and is not mapped to every ticket. Figma visual verification remains pending. See `tickets/README.md` and `progress.md`.

## Next sequence

1. Owner reviews the completed T11 documentation reconciliation and the updated baseline; no T11 implementation work remains.
2. T12: verify Figma visual alignment when accessible references and browser rendering are available.
3. Only after owner approval, conduct future AI feasibility (T13) or authentication/data-access design (T14); these tickets do not authorize implementation.
4. T15: evaluate hosting and operations only after the owner confirms deployment is in scope.

Work one ticket at a time. Preserve the current Flask/SQLite/HTML/CSS/JavaScript architecture and existing records. Do not make assumptions to fill unavailable design or product details.
