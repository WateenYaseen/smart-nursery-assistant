# T05 — My Plants Screen

**Priority:** High\
**Estimate:** 1 working day\
**Status:** Done

## Why

The owner needs one place to view and access all registered individual plants.

## Done When

- Saved plant records are retrieved and displayed as separate cards, including records with duplicate names.
- Each card displays the plant name as text and opens the correct Plant Details screen.
- An Add Plant action opens the Add Plant screen.
- Loading, empty, results, and error states are provided; the error state includes a Retry action.
- Four loading skeleton cards appear while records are being retrieved.
- A safe image placeholder is used when no image exists; available plant images use the storage and serving implemented in T07.
- Inspection and care filters use persisted record counts. Do not infer health status or attention priority; those data do not exist.

## Touches

- My Plants screen.
- Plant list component.
- Plant data model.
- Plant retrieval operation.
- Plant Details navigation.
- Empty, loading, and error states.

## Notes

- Each registered plant must appear as a separate item, including plants with the same common name.
- Follow-up information and inspection dates must be displayed only when corresponding records are available.
- Search and filtering may be added if time and implementation requirements allow. They are not required for the basic plant-list workflow.
- Search and persisted-record filters have since been implemented. Their presence does not add AI-derived categories or statuses.
- The screen must remain usable when plant images or inspection records are unavailable.

## Verification

- All 22 automated tests passed with `python -m unittest discover -s tests -v`.
- Manual browser checks passed for duplicate names appearing as separate cards, each plant opening its correct details page, HTML-like plant names rendering as literal text, and all four skeleton cards appearing under slow network conditions.
- JavaScript behavior was checked manually in the browser; no automated browser testing was performed.

## Session Seven Status Note

The latest owner report says all 10 main application manual scenarios passed. This is owner-confirmed and not independently verified in this task; individual scenario mapping is unavailable. Figma visual verification remains pending and is tracked separately in T12.
