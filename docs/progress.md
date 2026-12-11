# Project Progress

## Current Status

- **Done:**
  - Completed Task 03 project documentation.
  - Defined and refined the project scope, requirements, and initial data model.
  - Prepared the system architecture and technology considerations.
  - Designed six main application screens.
  - Prepared the Login entry screen.
  - Prepared the UI design documentation, including screen purposes, elements, data sources, actions, and interface states.
  - Prepared ten development tickets, T01–T10.
  - Reviewed and aligned the architecture, UI design, and development tickets.
  - Established the correct GitHub repository.
  - Completed T01 — Application Structure.
  - Created the initial Flask application structure and entry point.
  - Implemented the Arabic RTL Login and basic Home screens.
  - Added a shared template component and responsive CSS.
  - Prepared local setup and run instructions.
  - Installed Python 3.14.11 and Flask 3.1.3 in a project virtual environment.
  - Successfully ran the application locally and tested navigation between Login and Home.
  - Completed T02 — Main Navigation and Routes.
  - Implemented the consistent three-item Arabic RTL main navigation: الرئيسية, نباتاتي, and المساعد, with the active item highlighted.
  - Implemented all seven routes: `/`, `/home`, `/plants`, `/assistant`, `/plants/add`, `/plants/<int:plant_id>`, and `/plants/<int:plant_id>/inspection`.
  - Used demo plant ID `1` for T02 navigation; T03 replaced it with saved plant records.
  - Successfully tested the routes and navigation with Flask's test client and manually tested them in the browser.
  - Completed T03 — Plant Data Model and Storage.
  - Selected SQLite using Python's built-in `sqlite3` module; no additional database package was installed.
  - Implemented the Plant table with a unique ID, required name, generated registration timestamp, optional notes, and nullable image reference.
  - Implemented plant creation, list retrieval, and get-by-ID operations, and connected Add Plant, My Plants, and Plant Details to saved records.
  - Replaced the T02 demo plant link with actual saved plant records and added an Arabic 404 page for missing plant IDs.
  - Passed all 8 automated T03 tests for creation, retrieval, persistence, duplicate names, optional fields, plant-list behavior, missing IDs, and the one-table schema.
  - Manually tested the T03 plant creation and retrieval flow in the browser.
  - Completed T04 — Add Plant Screen.
  - Added an accessible Arabic RTL image-selection placeholder; image uploading and storage remain deferred to T07.
  - Added a success confirmation linking the completed save to the new plant's details, plus clear save-error feedback that preserves entered values.
  - Passed all 13 automated tests, including focused T04 checks for the image placeholder/reference, validation, save errors, and success flow.
  - Completed T05 — My Plants Screen.
  - Implemented the plant list with loading, empty, results, error, and retry states, plus four loading skeleton cards and separate cards for duplicate plant names.
  - Added Arabic registration-date display with a safe fallback for missing or invalid dates; stored UTC registration timestamps display in Asia/Amman time using IANA timezone rules. Plant names and notes render as text.
  - Kept the safe image placeholder; image upload, storage, and serving are deferred to T07. Follow-up and inspection data are not available in the current data model.
  - Passed all 22 automated tests. Manually checked duplicate-name cards, correct details navigation, literal rendering of HTML-like plant names, and four skeleton cards under slow network conditions. Browser JavaScript behavior was not tested automatically.
  - Completed T06 — Plant Details Screen. The implementation and 25-test suite were reviewed; the changes were committed and pushed. Its Figma comparison remains unverified.

- **Doing:**
  - T07 — Image Upload and Inspection Flow implementation and automated tests are complete; required manual browser checks and comparison with the approved Figma frame remain pending.
  - T08 — Inspection records, explicitly labeled Demo/Test results, durable per-inspection image references, and per-plant history are implemented. Preview and save requests are bound to the same staged image reference and reject stale references; post-commit staging cleanup is best effort. UTC inspection timestamps display in Asia/Amman time using IANA timezone rules. The full suite passed 61 tests: 57 passed and 4 directory-symlink tests were skipped because Windows returned `WinError 1314` when creating symlinks. Manual browser and visual review remain pending. No AI model/provider was added. T07 remains In Progress.

- **Next:**
  1. Complete T07 manual browser checks and compare the inspection screen with its approved Figma frame.
  2. Complete T08 manual browser checks and compare its screen with the approved design reference.

- **Blocked:** Manual browser verification and the T07 Figma comparison await an accessible browser-control host and the approved design frame. Implementation and automated tests are complete.

## Implementation Status

- The initial application foundation has been implemented and tested locally.
- T02 navigation and routes have been implemented and tested with Flask's test client and manually in the browser.
- The main navigation contains Home, My Plants, and Assistant in Arabic RTL, with the current section highlighted.
- All seven Login, main, and action routes are implemented. T03 replaced the T02 demo plant ID with database-generated plant records.
- The current Login flow is a demonstration only; real authentication has not been implemented.
- Routes are not protected and can be opened directly; authentication and access control are outside T02.
- The Home screen is a basic starting point and does not yet include the full dashboard functionality.
- Python 3.14.11 and Flask 3.1.3 are installed in the project virtual environment.
- SQLite has been selected and implemented for the initial Plant table.
- T03 passed all 8 automated tests and the manual browser test.
- T04 Add Plant screen is implemented and passed all 13 automated tests; no manual browser check has been recorded.
- T05 My Plants screen is implemented and passed all 22 automated tests; the listed browser behaviors were checked manually, not through automated browser testing.
- T06 Plant Details now displays the selected plant's name, registration date, optional notes, safe image placeholder, Start Inspection action, and honest inspection and care history empty states. Missing IDs return 404; database retrieval errors show a retry link.
- T06 passes the full 25-test suite and was reviewed, committed, and pushed. Its visual comparison with the approved Figma frame remains unverified because the frame was not accessible.
- T07 selected and implemented local image storage under `instance/uploads/`, with separate plant and per-plant inspection staging directories. Pillow validates JPEG, PNG, and WebP images, enforces 5 MB and 25 megapixel limits, and re-encodes uploads without EXIF metadata. Images are served through a safe Flask route.
- T07 keeps inspection images staged until T08 creates persisted inspection records; no inspection table or AI result was added.
- T07 staged-image replacement/removal is serialized with process-local per-plant locks; multiple worker processes or hosts are not coordinated. Authentication is not implemented, and uploaded-image routes do not enforce user-level authorization or cross-user privacy.
- T07 rejects existing symlink/junction components in storage paths and serves staged images under the plant lock through response close. It does not claim protection against a separate hostile local process racing filesystem operations; Windows junction detection depends on runtime support.
- The full automated test suite ran 50 tests: 46 passed and 4 symlink tests were skipped because Windows returned `WinError 1314` when creating directory symlinks. The Windows junction rejection test passed. T07 manual browser checks and visual comparison with Figma remain pending; T07 is not complete.
- T08 adds SQLite inspection records linked to individual plants, owner-controlled saving, idempotent submission keys, and history on Plant Details. Inspection images are copied from replaceable staging into per-record storage only when a record is saved; failed persistence leaves the staged image available. Preview and save requests are bound to the same reference, stale references are rejected, and cleanup after a committed save is best effort. Inspection dates remain stored in UTC and display in Asia/Amman local time using timezone database rules. The current assessment is clearly labeled Demo/Test data and is not AI output or a diagnosis. No actual soil-moisture measurement is claimed. T08 passes the full 61-test suite (57 passed, 4 Windows symlink-creation skips). Manual browser checks and visual review remain pending.
- No AI model has been selected, trained, or integrated.
- No deployment or hosting platform has been finalized.

## Important Notes

- The Login screen is the application entry screen, followed by the six main application screens.
- The six main screens remain Home Dashboard, My Plants, Add Plant, Plant Details, Plant Inspection / Results, and AI Assistant Chat.
- The initial Plant data is stored in the ignored local SQLite database; related entity tables are deferred to their tickets.
- Local image storage and Pillow-based upload validation were selected and implemented during T07; manual browser and Figma verification remain pending.
- Development follows the one-ticket-at-a-time workflow.
- The virtual environment is local to the project and should not be committed to GitHub.
