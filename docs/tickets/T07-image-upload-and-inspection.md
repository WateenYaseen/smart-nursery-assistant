# T07 — Image Upload and Inspection Flow

**Priority:** High  
**Estimate:** 1 working day  
**Status:** Planned

## Why

The owner needs to submit an image of a selected plant to begin an AI-assisted inspection.

The application also needs a consistent image-upload mechanism for optional plant images and inspection images.

## Done When

- The inspection screen follows the approved UI design.
- The selected plant's name is displayed.
- The owner can select or upload a plant image.
- The selected image can be previewed before analysis.
- The owner can change the selected image before starting.
- The image upload and storage method is selected and documented.
- The shared image-upload mechanism supports inspection images.
- The mechanism supports optional plant images used by plant records.
- The Start Inspection action validates that an image has been selected.
- A loading state is displayed while the inspection request is processed.
- Duplicate submissions are prevented while a request is in progress.
- Upload or processing errors are displayed clearly.
- The inspection request remains associated with the plant selected by the owner.

## Touches

- Plant Inspection / Results screen.
- Image upload component.
- Image preview component.
- Shared image handling and storage mechanism.
- Optional plant image handling.
- Selected plant context.
- Inspection request flow.
- Loading and error states.
- Technology stack and decision log documentation.

## Notes

- This ticket covers image submission and the initial inspection workflow.
- The image storage method must be evaluated and selected as part of this ticket, then documented in the project technology stack and decision log.
- The same image-handling approach should support optional plant images and inspection images.
- The owner must select an individual plant record before starting an inspection.
- The system must not automatically match an image to an individual plant record.
- This ticket does not require a fully trained or validated AI model.
- If the final AI service is not yet available, use a clearly identified placeholder or mock response for interface testing.
- Do not present mock results as real AI predictions.