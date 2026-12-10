# Smart Nursery Assistant 🌱

An AI-assisted web application designed to help nursery owners manage individual plant records, inspect plants using images, understand possible visible plant problems, and access practical plant-care guidance.

## Project Overview

Smart Nursery Assistant is designed around a real nursery environment.

The application aims to help the nursery owner:

- Register and manage individual plants.
- Submit plant images for AI-assisted inspection.
- Review possible visible plant conditions and symptoms.
- Access plant-care information and recommendations.
- Track inspection history and performed care actions.
- Communicate with a conversational plant-care assistant.

The application follows a mobile-first responsive web approach, with an Android smartphone browser as the primary access method.

## Main Features

- **Authentication:** Provides a login entry screen before accessing the main application.
- **Plant Identification:** Supports common-name identification within evaluated plant categories.
- **Plant Condition Assessment:** Identifies possible visible problems, symptoms, or diseases while communicating uncertainty.
- **Plant Care Guidance:** Provides practical care recommendations, including qualitative watering guidance when supported.
- **Individual Plant Records:** Maintains a separate record for each individual plant, even when multiple plants belong to the same species.
- **Inspection History:** Stores inspection results and associated images for future reference.
- **AI Care Assistant:** Allows the owner to ask plant-care questions in Arabic or English, using relevant plant context when available.
- **Care Action Tracking:** Records care actions only after the owner confirms that they have been performed.
- **Recommendations:** Suggests possible next steps and helps prioritize plants that may need attention.

## Main Application Screens

The application includes six main screens:

1. Home Dashboard
2. My Plants
3. Add Plant
4. Plant Details
5. Plant Inspection / Results
6. AI Assistant Chat

A separate Login screen serves as the entry point before accessing the main application.

## Important Scope Decisions

- The owner manually selects an existing plant record or creates a new one before starting an inspection.
- The application does not automatically match uploaded images to individual plant records.
- Each individual plant maintains its own inspection and care history.
- Image-based results are possible assessments, not guaranteed diagnoses.
- The system communicates uncertainty when the available evidence is insufficient.
- The inspection flow does not automatically initiate follow-up questions or request additional images.
- Watering guidance is qualitative; the application does not measure actual soil moisture.
- Recommendations remain suggestions until the owner confirms that an action has been performed.
- IoT devices, sensors, and automatic irrigation are outside the current MVP scope.
- Arabic is the primary interface language, with English supported as a secondary language.

## Technology and Implementation

The application foundation uses the following technologies:

- **Frontend:** HTML, CSS, and JavaScript.
- **Backend:** Python and Flask.
- **Plant data storage:** SQLite through Python's built-in `sqlite3` module.
- **AI and Image Processing:** Python-based machine-learning libraries.
- **Version Control:** Git and GitHub.

Image-file storage, authentication implementation, AI model, conversational AI approach, and deployment platform remain subject to evaluation and selection during their relevant development tasks. T03 stores only the optional image reference; it does not implement image uploads or file storage.

No unconfirmed technology should be treated as implemented or finalized.

## Local Setup and Run

Prerequisites: Python and pip.

From the project root, create and activate a virtual environment, install Flask, and run the application:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install Flask
python run.py
```

On macOS or Linux:

```bash
source .venv/bin/activate
python -m pip install Flask
python run.py
```

Open the local address printed by Flask in a browser. The Login screen is the entry point. Its continue action opens the basic Home screen as a demonstration; authentication is not implemented. Plant records are stored in `instance/nursery.db`, created automatically using the built-in SQLite support. No additional database package is needed.

### T02 Route Map

| Route | Screen | Access |
|---|---|---|
| `/` | Login | Entry point |
| `/home` | Home | Main navigation |
| `/plants` | My Plants | Main navigation |
| `/assistant` | Assistant | Main navigation |
| `/plants/add` | Add Plant | Home and My Plants actions |
| `/plants/<plant_id>` | Plant Details | Saved plant action from My Plants |
| `/plants/<plant_id>/inspection` | Inspection / Results | Action from Plant Details |

The main navigation contains only Home, My Plants, and Assistant. Plant IDs are generated by the database; the earlier hardcoded demo plant has been removed. Routes are currently unprotected and can be opened directly; authentication and access control are not implemented.

## Current Project Status

- Project idea, target user, and MVP scope defined.
- Task 03 project documentation prepared and refined.
- Initial data model and system architecture documented.
- Six main application screens designed.
- Login entry screen included in the UI design.
- UI design documentation prepared with screen elements, actions, data sources, and interface states.
- Visual design reference maintained in Figma.
- Ten development tickets prepared and reviewed.
- T01 application foundation implemented: Flask entry points, Arabic RTL Login and Home screens, shared template partial, responsive styles, and local run instructions.
- T02 navigation foundation implemented with main and action routes, shared Arabic RTL navigation, and placeholder screens; routes are not protected.
- T03 implemented SQLite storage for individual plant records, including create, list, and get-by-ID operations.
- No final AI model has been selected or trained.

**Next step:** Continue with T04 — Add Plant Screen, one ticket at a time.

## Documentation

Project documentation is available in the `docs/` folder:

| File | Description |
|---|---|
| `brief.md` | Project overview and problem definition |
| `plan.md` | Project plan and development direction |
| `progress.md` | Completed work and next steps |
| `research.md` | Research and supporting information |
| `requirements.md` | Functional and non-functional requirements |
| `screens.md` | Main application screens |
| `design.md` | Screen design details and UI states |
| `data-model.md` | Conceptual data model |
| `architecture.md` | Proposed application architecture |
| `stack.md` | Technology stack considerations |
| `rules.md` | Project rules and development guidelines |
| `decisions.md` | Project decision log |
| `workflow.md` | Project workflow |
| `tickets/README.md` | Development backlog and implementation order |

## Project Structure

```text
smart-nursery-assistant/
├── run.py
├── README.md
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── plant_store.py
│   ├── templates/
│   │   ├── index.html
│   │   ├── home.html
│   │   ├── base.html
│   │   ├── my_plants.html
│   │   ├── assistant.html
│   │   ├── add_plant.html
│   │   ├── plant_details.html
│   │   ├── inspection.html
│   │   ├── 404.html
│   │   └── components/
│   │       ├── _header.html
│   │       └── _main_nav.html
│   └── static/
│       ├── css/style.css
│       └── js/main.js
├── instance/
│   └── nursery.db (created at runtime; ignored by Git)
├── tests/
│   └── test_plant_storage.py
└── docs/
    ├── architecture.md
    ├── brief.md
    ├── data-model.md
    ├── decisions.md
    ├── design.md
    ├── plan.md
    ├── progress.md
    ├── research.md
    ├── requirements.md
    ├── rules.md
    ├── screens.md
    ├── stack.md
    ├── workflow.md
    └── tickets/
        ├── README.md
        ├── T01-application-structure.md
        ├── T02-navigation-and-routes.md
        ├── T03-plant-data-model-and-storage.md
        ├── T04-add-plant-screen.md
        ├── T05-my-plants-screen.md
        ├── T06-plant-details-screen.md
        ├── T07-image-upload-and-inspection.md
        ├── T08-inspection-results-and-history.md
        ├── T09-ai-assistant-chat.md
        └── T10-care-actions.md
```

## Design Reference

The visual UI design is maintained in Figma:

**Smart Nursery Assistant — Arabic UI**

https://www.figma.com/design/2PXRRxxj9GR4ARhafytOVl

## Project Status Note

This repository contains the project's planning, requirements, design documentation, architecture, development backlog, and the initial Flask application foundation.

The application will continue to be implemented incrementally through the documented development tickets. Project progress and technical decisions will be updated as implementation and testing proceed.
