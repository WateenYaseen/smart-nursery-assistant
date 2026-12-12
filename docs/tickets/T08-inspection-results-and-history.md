# T08 — Inspection Results and History

**Priority:** High\
**Estimate:** 1 working day\
**Status:** In Progress

## Why

The owner needs to review inspection results and keep saved inspection records associated with the correct individual plant.

## Done When

- The inspection result area follows the approved UI design.
- The screen can display an inspection result associated with the selected plant.
- Available possible conditions or visible problems are displayed.
- Supporting symptoms are displayed when available.
- Care guidance and recommendations are displayed when available.
- An uncertainty notice is displayed with the results.
- The owner can choose to save an inspection result.
- A saved inspection is associated with the correct plant record.
- The saved inspection includes its date and available image reference.
- Saved inspections can be retrieved as part of the plant's inspection history.
- The Plant Details screen can display the saved inspection history.
- A clear message is displayed when no result is available or saving fails.

## Touches

- Plant Inspection / Results screen.
- Inspection data model.
- Inspection storage and retrieval operations.
- Image references.
- Plant Details screen.
- Inspection history component.
- Recommendation display.

## Notes

- Inspection results are possible visual assessments, not guaranteed diagnoses.
- The system must not claim that an image measures actual soil moisture.
- An inspection result is saved only when the owner chooses to save it.
- Displaying a recommendation does not mean that the owner has performed the suggested action.
- Each inspection must remain associated with the individual plant selected by the owner.
- If the AI model or service is not ready, use clearly identified test data only for interface and workflow testing.
- Mock results must not be presented as real AI-generated assessments.

## Implementation Notes

- Added an `inspections` SQLite table linked to `plants.id`, with a UTC inspection timestamp, optional image reference, serialized result data, `demo_test` source marker, and unique submission key.
- Until an AI assessment service is selected, the screen displays clearly labeled Demo/Test data only. It explicitly says that no AI analysis was performed and that an image does not measure soil moisture.
- The owner can leave the result unsaved. Saving persists the record for the selected plant and copies the staged image into a per-record path under that plant's inspection storage directory.
- A repeated submission key returns the existing record instead of creating another row. Saved history and image access are scoped to the selected plant.
- The save form and preview URL carry the exact staged image reference selected for the result. Both image serving and saving validate that reference while holding the per-plant lock; stale references are rejected instead of serving or saving a replacement. Staged-image cleanup after a committed save is best effort and logged if it fails.
- Inspection dates remain stored in UTC and are converted only for display with the `Asia/Amman` IANA timezone. The pinned `tzdata` package supplies timezone rules on Windows.
- Automated coverage has been added for per-plant history, duplicate submissions, stale result pages and preview URLs, no-save behavior, image persistence, unavailable results, image serving, failed database persistence, post-commit cleanup failure, and Jordan-local display of UTC timestamps. The full suite passed 61 tests: 57 passed and 4 symlink tests were skipped because Windows returned `WinError 1314` while creating directory symlinks.
- The owner subsequently reported all 10 main application manual scenarios passed. This is owner-confirmed, not independently verified here, and the scenario-to-ticket mapping is unavailable. Figma visual verification remains pending; T08 remains In Progress.
