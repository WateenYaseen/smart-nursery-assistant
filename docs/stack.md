# Smart Nursery Assistant — Technology Stack

**Program:** IEEE WIE JS Mentorship Program 2026
**Track:** AI & Programming
**Status:** Flask, SQLite, and local image storage selected; remaining technology choices proposed
**Last Updated:** 2026-12-11

## 1. Application Type

**Responsive Web Application**

The first version will be developed as a responsive web application accessible through a browser on different screen sizes.

The application will follow a mobile-first approach, with Arabic as the primary interface language and right-to-left (RTL) support. English may be supported as a secondary language.

The application will include a login entry screen before the six main application screens. The authentication implementation method has not yet been selected.

## 2. Proposed Technologies

| Component | Proposed Technology | Purpose |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Build the responsive application interface |
| Backend | Python with Flask | Handle application requests and connect system components |
| AI and Computer Vision | Python with suitable machine-learning libraries | Process images and assess supported plant categories |
| Model Framework | TensorFlow or PyTorch — to be evaluated | Train and run the selected AI model |
| Data Storage | SQLite using Python's built-in `sqlite3` module | Store initial plant records without an additional database package |
| Image Storage | Local files under `instance/uploads/`, validated and re-encoded with Pillow | Store optional plant images and staged inspection images outside the public static directory |
| Image Processing | Pillow 13.0.0 | Validate and fully decode JPEG, PNG, and WebP uploads; remove EXIF metadata when re-encoding |
| Authentication | Implementation method not selected yet | Support access through the login entry screen |
| Version Control | Git and GitHub | Track project changes and maintain the repository |
| Development Environment | Local development environment | Build and test the application |

The frontend and backend technologies are proposed choices. SQLite is selected for the initial Plant table in T03. Other technology decisions will be made during development when the relevant requirements and implementation needs are evaluated.

## 3. Data Sources

Public plant-image datasets will be investigated as potential sources for model development.

Kaggle is one possible source, but no dataset has been finally selected or validated yet.

Before selecting a dataset, the project will evaluate:

- Supported plant types and conditions.
- Label quality and consistency.
- Image quality and diversity.
- Dataset size and suitability.
- Licensing and permitted use.
- Whether the data supports the intended assessment tasks.

Local nursery images may be reserved for independent evaluation rather than used for training or tuning.

No dataset or trained AI model is currently considered finalized or implemented.

## 4. Technology Selection and Decision Timing

The following decisions are assigned to specific development stages:

- **Database technology:** SQLite using Python's built-in `sqlite3` module was selected in T03 for the initial Plant table.
- **Image-storage method:** Selected in T07 — local storage under `instance/uploads/`, with separate `plants/` and `inspections/<plant-id>/` directories and UUID filenames. Pillow validates JPEG, PNG, and WebP content; each image is limited to 5 MB and 25 megapixels, then re-encoded without EXIF metadata. Flask serves images through an application route rather than the public static directory. Inspection images remain staged until T08 adds persisted inspection records.
- **Image processing dependency:** Pillow 13.0.0 is pinned in `requirements.txt`; it is compatible with the project's Python 3.14.11 environment.
- **Authentication implementation:** Remains open and requires a separate technical decision.
- **AI model and framework:** To be evaluated after reviewing the available data and model requirements.
- **Conversational AI approach or provider:** Not selected yet.
- **Deployment and hosting:** Not selected yet.

Decisions made during implementation must be documented in `docs/decisions.md` and reflected in this file when they affect the technology stack.

## 5. Rejected or Deferred Choices

### Native Android Application

Not selected for the first version. A responsive web application is preferred as the initial delivery format.

### IoT and Sensor Integration

Deferred to a future stage. The first version will not depend on sensors or physical devices to measure soil moisture or control watering.

### Deployment Platform

No deployment platform has been selected. Deployment will be evaluated separately according to project needs. Future database changes, if needed, will be assessed against the application requirements.

### Final AI Model and Framework

No final model or framework has been selected. TensorFlow and PyTorch remain candidates until the available data and model requirements are evaluated.

### Automatic Image Matching

Not included in the MVP. The owner must select an existing plant record or create a new one before starting an inspection.

## 6. Technology Selection Principle

Technology choices should support the project requirements, the available development time, and the ability to demonstrate a working first version.

The project should prioritize technologies that can be learned, implemented, tested, and demonstrated within the mentorship timeline.

Unconfirmed tools and technologies must not be presented as already implemented. Any major technology or architecture change must be documented before it is treated as an approved project decision.
