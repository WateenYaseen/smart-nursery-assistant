# T05 — My Plants Screen

**Priority:** High  
**Estimate:** 1 working day  
**Status:** Done

## Why

The owner needs one place to view and access all registered individual plants.

## Done When

- Saved plant records are retrieved and displayed as separate cards, including records with duplicate names.
- Each card displays the plant name as text and opens the correct Plant Details screen.
- An Add Plant action opens the Add Plant screen.
- Loading, empty, results, and error states are provided; the error state includes a Retry action.
- Four loading skeleton cards appear while records are being retrieved.
- A safe image placeholder is used. Image upload, storage, and serving are deferred to T07.
- Follow-up information and inspection dates are not displayed because they are not available in the current data model.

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
- The screen must remain usable when plant images or inspection records are unavailable.

## Verification

- All 22 automated tests passed with `python -m unittest discover -s tests -v`.
- Manual browser checks passed for duplicate names appearing as separate cards, each plant opening its correct details page, HTML-like plant names rendering as literal text, and all four skeleton cards appearing under slow network conditions.
- JavaScript behavior was checked manually in the browser; no automated browser testing was performed.
