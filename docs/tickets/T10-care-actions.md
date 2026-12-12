# T10 — Owner-Confirmed Care Actions

**Priority:** Medium\
**Estimate:** 1 working day\
**Status:** In Progress

## Why

The owner needs to record care actions that have actually been performed so the plant's history remains accurate.

## Done When

- The owner can access a way to record a care action for a selected plant.
- The care-action form includes an action type.
- The owner can enter optional action details.
- The action date is recorded.
- The action is associated with the correct individual plant.
- A saved care action appears in the plant's care history.
- A related recommendation can be linked when applicable.
- A confirmation message is displayed after successful saving.
- Validation or saving errors are displayed clearly.
- Recommendations are not automatically recorded as completed actions.
- The Plant Details screen displays saved care actions associated with the selected plant.

## Touches

- Plant Details screen.
- Care-action form or component.
- Care Action data model.
- Care-action storage operation.
- Plant care history display.
- Recommendation status handling.

## Notes

- Only actions explicitly entered or confirmed by the owner may be stored as performed actions.
- Saving a care action means the owner confirms that the action has been performed.
- The system must distinguish between a suggested action and an action that has actually happened.
- A care action must remain associated with the correct individual plant.
- This ticket does not include automatic watering, IoT control, or sensor-based care tracking.

## Implementation Notes

- Added an additive SQLite `care_actions` table linked to `plants.id`. The action type is constrained to watering, treatment, cleaning, or other care. Optional details are stored as entered, and `performed_at` defaults to SQLite's UTC timestamp. No recommendation table or recommendation link was added because persisted recommendations do not exist yet.
- Plant Details lets the owner confirm and save a completed action, displays only that plant's saved actions, and shows action times in Asia/Amman using the existing timezone-aware inspection formatter. Recommendations are never converted to care actions automatically.
- A unique form submission token and client-side submit guard prevent duplicate saves. Success, validation, and database errors have clear feedback; entered details are preserved after errors.
- Eleven focused care-action tests pass. The full suite passes 83 tests: 79 passed and 4 symlink tests skipped because Windows denied symlink creation with `WinError 1314`.
- The acceptance item for linking an action to a persisted recommendation is deferred: the current MVP has no recommendation entity or stored recommendations.
- Manual browser care-action checks are complete and passed. Comparison with the Plant Details Figma design remains pending, so T10 stays In Progress.

The owner subsequently reported all 10 main application manual scenarios passed. This is owner-confirmed and not independently mapped to T10. Figma visual comparison remains pending.
