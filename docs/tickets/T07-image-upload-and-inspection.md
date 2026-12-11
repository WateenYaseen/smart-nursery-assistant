# T07 — Image Upload and Inspection Flow

**Priority:** High  
**Estimate:** 1 working day  
**Status:** In Progress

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

## Implementation Notes

- Plant images are optional on Add Plant. Inspection images are stored separately in a per-plant staging directory until T08 provides inspection records.
- Images are stored under `instance/uploads/plants/` or `instance/uploads/inspections/<plant-id>/`. Filenames are UUIDs; the stored extension and served content type come from Pillow's detected format.
- Pillow validates JPEG, PNG, and WebP image content, verifies and fully decodes each image, enforces a 5 MB file limit and 25 megapixel limit, and re-encodes the image without carrying EXIF metadata. Flask limits the full request body to 6 MiB.
- Plant records continue to use the existing nullable `image_reference`; no database schema change or inspection table was introduced.
- Uploaded images are served through a Flask route with a fixed image MIME type, `X-Content-Type-Options: nosniff`, and no filesystem path in the response. Uploaded user files are excluded from Git.
- The application has no implemented authentication. The uploaded-image route does not provide user-level authorization; its URLs must not be treated as private or as cross-user access isolation.
- Per-plant locks serialize staged-image replacement and removal within one application process. They do not coordinate multiple WSGI worker processes or multiple application hosts; the current local development deployment runs as one process.
- Storage validation checks existing path components for symlinks and Windows junctions, resolves paths before file operations, and holds the per-plant lock while a staged image response is open. A separate hostile local process with write access to storage ancestors could still race filesystem checks and operations; the application does not claim protection from that local filesystem race. Junction detection depends on the Python/OS support exposed by `os.path.isjunction`.
- Pillow `13.0.0` is pinned in `requirements.txt` and was installed successfully in the project’s CPython `3.14.11` environment. Flask `3.1.3` is also pinned.
- No AI model or inspection result is implemented. The page clearly reports that the image is staged and analysis is not available yet.
- The full automated suite ran 50 tests: 46 passed and 4 symlink tests were skipped because Windows returned `WinError 1314` when creating directory symlinks. The Windows junction rejection test passed. Coverage includes supported formats, malformed/unsupported/oversized files, EXIF GPS removal, plant creation cleanup, per-plant staging association/replacement/removal, concurrent replacement, staged-serving lock lifecycle and close-error cleanup, safe serving, and existing project behavior.

## Remaining Before Completion

- Complete manual browser checks for Add Plant image selection, preview/removal, optional no-image saving, My Plants and Plant Details image display, inspection preview/change/removal, selected-plant association, validation feedback, loading feedback, and duplicate-submission protection.
- Compare the Plant Inspection screen with the approved T07 Figma frame. The frame and an available browser-control host were not accessible during implementation, so visual and manual browser verification remain pending.

T07 remains **In Progress** until the required manual checks and design comparison are completed.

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
