# T04 — Add Plant Screen

**Priority:** High\
**Estimate:** 1 working day\
**Status:** In Progress — functional implementation present; visual verification pending

## Why

The owner needs to register each individual plant before managing its details or starting an inspection.

## Done When

- The Add Plant screen follows the approved UI design.
- The screen includes a required plant name field.
- The screen includes an optional notes field.
- The screen provides an optional plant image field.
- The plant image field can display an image reference when available.
- Required fields are validated before saving.
- The Save Plant action creates a separate plant record.
- A successful save displays a confirmation message.
- The owner can access the newly created plant record.
- Validation or saving errors are displayed clearly.
- Entered information is not lost when a saving error occurs.

## Touches

- Add Plant screen.
- Plant form component.
- Plant data model.
- Plant creation and storage operation.
- Optional plant image reference.
- Form validation and feedback.

## Notes

- Each submission creates a new individual plant record.
- The system must not automatically match an uploaded image to an existing plant record.
- The plant image is optional during registration.
- Plant registration must work even when no image is provided.
- Shared image upload and storage were implemented in T07; the plant image remains optional.
- Image upload is implemented; the plant image remains optional, so the plant record must support an empty image reference.
- This ticket does not include inspection image analysis or AI functionality.

## Session Seven Status Note

The form and image handling are implemented. The Figma visual comparison has not been verified in a rendered application and remains pending in T12; the owner-reported 10 manual scenarios are not mapped to this ticket individually.
