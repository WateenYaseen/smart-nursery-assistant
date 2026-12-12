# Smart Nursery Assistant — Decision Log

**Program:** IEEE WIE JS Mentorship Program 2026
**Track:** AI & Programming
**Last Updated:** 2026-12-12
**Update:** Session Seven approved MVP scope and documentation reconciliation

This document records the confirmed project decisions, design choices, rejected ideas, deferred features, and remaining open decisions for Smart Nursery Assistant.

## Current Approved MVP Decisions — Session Seven

These decisions govern the current MVP and take precedence over older descriptions of future goals in this log and related planning documents.

1. **Demo/Test AI scope:** Inspection and assistant behavior remain Demo/Test only. Real AI capabilities are future goals. Do not integrate or implement a model or provider without separate owner approval.
2. **Demo entry, not authentication:** The Login screen is a demonstration entry screen. Real authentication, accounts, sessions, and user-level access control are outside the current MVP and require separate approval.
3. **No plant editing or deletion:** Editing and deleting plant records are outside the current MVP; this provisional decision may be revisited later.
4. **No offline mode:** Offline use and later synchronization are outside the current MVP. Intended use requires an internet connection; local development and testing remain possible.
5. **AI categories and prioritization deferred:** Plant and condition categories and recommendation priorities are not finalized. Future AI planning must first select suitable data; dataset, model, training approach, and evaluation criteria are all unselected.

Earlier AI product decisions (D1–D6, D11–D13, D15, D18–D20) describe future goals and constraints, not implemented MVP capability. D31's authentication requirement is superseded for the current MVP by decision 2 above. This is a scope clarification, not authorization to implement AI or authentication.

## 1. Confirmed Project Decisions

### D1. Image-Based Plant Inspection
**Decision:** The first version will use plant images as the main input for AI-assisted plant identification and visible condition assessment within supported categories.

**Reason:** Images provide a practical starting point for inspecting plants without requiring additional physical equipment.

### D2. Common Plant Name
**Decision:** The system will display the plant's common name. A full botanical name is not required in the first version.

**Reason:** Common names are more practical for the intended nursery workflow.

### D3. Visible Condition Assessment
**Decision:** The system will identify possible supported diseases or visible plant problems and explain the symptoms observed.

**Reason:** The owner needs useful information about what may be affecting a plant and how to respond.

### D4. Multiple Possible Conditions
**Decision:** The system may display more than one possible disease or condition when visible symptoms overlap.

**Reason:** A single image may not provide enough evidence to distinguish between similar problems.

### D5. No Disease Severity Scoring
**Decision:** Disease severity percentages or numerical severity scores are not required in the first version.

**Reason:** The initial focus is identifying possible problems and providing useful guidance rather than estimating disease severity.

### D6. Handling Insufficient Inspection Evidence
**Decision:** The image inspection flow will not automatically ask follow-up questions or request additional images. If the submitted image and available plant information are insufficient for a useful assessment, the system will clearly communicate that the result is uncertain or that there is insufficient information.

The owner can voluntarily continue the discussion through the separate AI Assistant Chat screen.

**Reason:** The MVP should keep the inspection process simple and avoid requiring additional steps from the owner. Uncertain results should be communicated honestly rather than presented as confirmed diagnoses.

### D7. Separate Individual Plant Records
**Decision:** Every individual plant will have its own record, even when multiple plants belong to the same species.

**Reason:** The owner needs to track the inspection and care history of each individual plant separately.

### D8. Manual Plant Selection
**Decision:** Before an inspection, the owner will select an existing plant record or create a new one.

**Rejected for v1:** Automatically matching an uploaded image to an individual plant record.

**Reason:** Manual selection keeps each inspection associated with the intended plant.

### D9. Plant Inspection History
**Decision:** The system will retain previous inspection results and associated images for each plant.

**Reason:** Previous inspections help the owner review changes in the plant's condition over time.

### D10. Explicit Care-Action Logging
**Decision:** The owner must explicitly record care actions that have actually been performed.

**Reason:** A suggested action must not be confused with an action that has already happened.

### D11. Recommended Next Actions
**Decision:** The system will suggest relevant next actions and help prioritize plants that may need attention, with explanations when available.

**Reason:** The owner needs help deciding which plants to inspect or handle first.

### D12. Qualitative Water-Need Assessment
**Decision:** Watering guidance may be provided qualitatively when supported by visible signs and available information. The system will not claim to measure actual soil moisture from an image.

**Reason:** An ordinary plant image cannot reliably measure moisture inside the soil.

### D13. Limited Supported Categories
**Decision:** The first version will support only plant types and conditions for which suitable data and evaluation are available.

**Reason:** The system should not claim recognition capabilities that have not been supported and evaluated.

### D14. Responsive Web Application
**Decision:** The first version will be a responsive web application, primarily accessed through an Android smartphone browser.

**Rejected for v1:** A native Android application.

**Reason:** A responsive web application is the selected delivery format. Android is the primary device for initial use and testing, not the application platform.

### D15. Conversational Plant-Care Assistant
**Decision:** The first version will include a conversational assistant that allows the owner to ask plant-related questions and receive explanations and care guidance in Arabic or English.

The assistant should use available plant records, inspection results, plant history, and documented plant-care knowledge when relevant.

**Reason:** The project is intended to provide ongoing assistance, not only a one-time image classification result.

### D16. Integrated Assistant Screen
**Decision:** The current design includes six main screens, including a dedicated AI Assistant Chat screen. The assistant will also be accessible from relevant plant details and inspection-result workflows.

**Reason:** A dedicated chat interface provides a clear place for ongoing questions while keeping the assistant connected to individual plant records.

### D17. Arabic-First Interface
**Decision:** Arabic will be the primary interface language, with English supported as a secondary language. Arabic screens will use right-to-left (RTL) layout.

**Reason:** The application is intended for use in a Jordanian nursery, so Arabic accessibility is important.

### D18. Individual Plant Context in Chat
**Decision:** The assistant should use the selected plant's information and available history when the conversation is related to that plant.

**Reason:** Plant-specific context makes the guidance more relevant and avoids treating every question as unrelated to previous inspections.

### D19. Save Inspection Records
**Decision:** Inspection results and related images should be saved and associated with the selected plant record.

**Reason:** The owner needs to review previous findings and compare the plant's condition over time.

### D20. Recommendations Are Not Completed Actions
**Decision:** AI recommendations will remain suggestions until the owner confirms that an action has been performed and records it.

**Reason:** The system must keep recommendations separate from actual nursery activities.

## 2. UI and Design Decisions

### D21. Six Main Application Screens
**Decision:** The first-version interface will contain six main application screens:

1. Home Dashboard
2. My Plants
3. Add Plant
4. Plant Details
5. Plant Inspection / Results
6. AI Assistant Chat

A separate Login screen will appear before the owner accesses the main application. It is an entry screen and is not counted as a seventh main application screen.

**Reason:** The six main screens cover the core plant-management and assistance workflow, while Login provides the application entry point.

### D22. Mobile-First Responsive Layout
**Decision:** The interface will prioritize mobile usability while remaining responsive to larger screens.

**Reason:** The owner is expected to use the application mainly through a smartphone browser.

### D23. Simple and Clear Interface
**Decision:** The interface will use clear navigation, readable Arabic text, simple actions, and consistent screen layouts.

**Reason:** The application should be practical for everyday nursery use and should not require advanced technical knowledge.

### D24. Visual Design Direction
**Decision:** The interface will use a calm, nature-inspired visual style with a cream background, green accents, and purple/lavender supporting colors.

**Reason:** These colors support a clear plant-care identity while keeping the interface comfortable and visually organized.

### D25. Consistent Screen States
**Decision:** The design documentation defines four interface states for each main application screen: Empty, Loading, Error, and Full.

The Login screen also documents these four states.

The corresponding visual frames must be maintained in the design reference. Any state not yet created in the design file must be treated as pending rather than completed.

**Reason:** Documenting these states clarifies how each screen should behave when data is missing, being loaded, unavailable, or successfully displayed.

### D26. Design Documentation and Reference
**Decision:** The visual designs are maintained in Figma, while their purposes, elements, data sources, actions, and interface states are documented in `docs/design.md`.

**Reason:** The visual design and implementation details need to be documented separately and clearly.

### D31. Login Entry Screen and Authentication
**Decision:** The application displays a Login screen as a demo entry point. Real authentication is not part of the current MVP. Accounts, sessions, authentication, and user-level access control require separate owner approval before implementation.

The Login screen is separate from the six main application screens. Its continue action opens the demo application; it does not validate credentials or protect routes.

**Reason:** The application should provide a defined access point before displaying nursery records and other main application features.

## 3. Development and Backlog Decisions

### D27. Small Implementation Tickets
**Decision:** Development work will be divided into small, independently understandable tickets, each intended to fit approximately one working day.

**Reason:** Small tickets make the solo development process easier to plan, implement, test, and review.

### D28. Implementation Order
**Decision:** Development will begin with the application structure, navigation, and plant data model before implementing the main plant-management and AI features.

**Reason:** The core application structure and data model are needed before the remaining features can work consistently.

### D29. One Ticket at a Time
**Decision:** Tickets will be implemented in the documented order, with progress reviewed before moving to the next ticket.

**Reason:** This reduces overlapping changes and makes problems easier to identify and fix.

### D30. First Development Priorities
**Decision:** The first three planned development tickets are:

1. T01 — Application Structure
2. T02 — Main Navigation and Routes
3. T03 — Plant Data Model and Storage

**Reason:** These tasks establish the foundation required for the remaining application features.

### D32. SQLite for Initial Plant Records
**Decision:** Use SQLite through Python's built-in `sqlite3` module for the initial Plant table. No additional database package or paid service is required.

The current database contains `plants`, `inspections`, `conversations`, `messages`, and `care_actions`. Recommendations and a plant-knowledge store are not persisted. Image files are stored separately under local `instance/uploads/` storage as decided in D33.

**Reason:** SQLite provides persistent local storage for the current single-owner Flask MVP with a small implementation footprint and no additional database package.

### D33. Image-Storage Selection During T07
**Decision:** Store image files locally under `instance/uploads/`, using separate `plants/` and `inspections/<plant-id>/` directories. Generate UUID filenames and derive file extensions from the detected image format. Support JPEG, PNG, and WebP only; enforce a 5 MB file limit and a 25 megapixel limit. Use Pillow to validate, verify, fully decode, and re-encode images without EXIF metadata. Serve images through a Flask route, outside the public static directory.

Plant image references remain in the existing nullable `image_reference` field; no plant-schema change was needed. T07 initially staged inspection uploads; T08 later added persisted inspection records and copies the image into saved inspection storage when the owner saves the record. Per-plant replacement/removal uses process-local locks; this does not coordinate multiple application worker processes or hosts. Pillow 13.0.0 and Flask 3.1.3 are pinned in `requirements.txt` for the current Python 3.14.11 environment.

Authentication is not implemented. The uploaded-image route does not enforce user-level authorization, so the application does not claim cross-user privacy or access isolation for uploaded image URLs.

**Reason:** Local storage provides one simple shared mechanism for optional plant photos and staged inspection photos without adding a database table or exposing files through Flask's static directory.

### D34. T03 Plant Record Fields
**Decision:** The initial Plant table contains `id` (generated integer primary key), required `name` (not unique), generated `registered_at` (UTC date and time), nullable `notes`, and nullable `image_reference`.

Each individual plant receives a separate ID and record, including plants with the same name. The image reference is metadata only; T03 does not upload or store image files.

**Reason:** These fields meet the T03 plant-record requirements while keeping image handling and related record types within their assigned tickets.

## 4. Rejected or Deferred Ideas

| Idea | Decision | Reason |
|---|---|---|
| Disease severity percentages | Not included in v1 | Not required for the initial goal |
| Actual soil-moisture measurement | Not included in v1 | Requires physical measurement capabilities |
| IoT sensors | Deferred | Outside the first version |
| Automatic watering system | Deferred | Outside the first version |
| Automatic individual-plant image matching | Rejected for v1 | The owner will select the plant record |
| Native Android application | Not selected | Responsive web application chosen |
| Recognition of every possible plant or disease | Rejected | Support depends on suitable data and evaluation |
| Guaranteed AI diagnosis | Rejected | Image-based assessment may be uncertain |
| Automatic logging of care actions | Rejected | The owner must confirm performed actions |
| Continuous nursery camera monitoring | Deferred | Not required for the first version |
| Offline-first functionality | Not confirmed | Requires further technical evaluation |
| Employee, inventory, sales, and accounting management | Outside v1 | Not part of the core plant-care objective |

## 5. Fresh-Chat Test Findings and Corrections

A fresh-chat review was performed using the project documentation prepared for Task 03.

The review correctly understood the project's main purpose, intended user, individual plant records, image-based assessment, care guidance, recommendations, and scope limitations.

It identified inconsistencies in the earlier documentation:

1. The BRD described an Android-focused application, while the architecture and technology documents selected a responsive web application.
2. The BRD described automatic image matching, while the decision log and architecture required manual plant selection.
3. The conversational assistant needed to be stated more clearly as a core project capability.

**Corrections made:**

- Updated the project description to specify a responsive web application primarily accessed through an Android smartphone browser.
- Removed automatic individual-plant image matching from the first-version scope.
- Clarified manual plant selection before inspection.
- Added the conversational assistant as a core capability.
- Clarified the relationship between the assistant, individual plant records, inspection results, and plant history.
- Updated the relevant requirements, screen descriptions, and architecture documentation.

## 6. Decisions Still Open

The following decisions remain open for future planning and are not authorization to implement out-of-scope capabilities:

- Dataset-based plant and condition categories and recommendation priorities.
- Final training and evaluation datasets.
- Dataset suitability, label quality, licensing, and coverage.
- Final AI model and model framework.
- Conversational AI implementation approach and provider.
- Database migration or replacement needs, if future requirements exceed the initial SQLite plant-record storage.
- Authentication method and access-control design, only if separately approved for a later scope.
- Model deployment method.
- Hosting platform.
- Whether to revisit offline operation in a later scope (excluded from the current MVP).
- Detailed recommendation prioritization rules.
- Whether the provisional exclusion of plant editing/deletion should later change.
- Final evaluation metrics and acceptance thresholds.
- Any future conversation-history retention changes beyond the current SQLite implementation.
- Offline mode and synchronization remain excluded from this MVP; any future change requires a separate scope decision.

These decisions will be finalized during implementation and testing when technical feasibility and available resources are clearer.

## 7. Current Project Status

- The local Flask MVP contains the six main screens and a separate demo Login entry.
- SQLite stores plants, inspections, conversations, messages, and care actions. Validated images are stored locally under `instance/uploads/`.
- Inspection examples and assistant responses are Demo/Test only. No AI/model/provider or sourced knowledge system is connected.
- No authentication, accounts, sessions, user-level access control, plant editing/deletion, or offline/synchronization is implemented or included in the current MVP.
- The latest recorded automated suite result is 86 passed and 4 skipped due to Windows symlink-permission limitations. It was not rerun for Session Seven documentation work.
- The owner reported all 10 main application manual scenarios passed; this is owner-confirmed, not independently verified here, with no per-ticket mapping.
- Figma visual verification remains pending where frames or rendering access were unavailable. No complete visual audit is claimed.
- No hosting or deployment platform has been selected; the application is not deployed.
- T01–T03 and T05 are marked Done. T04 and T06–T10 remain In Progress where visual comparison or ticket-level evidence is pending. T11–T15 are in `docs/tickets/README.md`.

This decision log will be updated whenever a major project decision changes or a previously open decision is finalized.
