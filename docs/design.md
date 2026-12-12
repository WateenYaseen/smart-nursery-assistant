# Smart Nursery Assistant — UI Design

**Program:** IEEE WIE JS Mentorship Program 2026\
**Track:** AI & Programming\
**Status:** Updated proposed UI design

**Implementation note (Session Seven):** This document describes design intent, not verified implementation. Current inspection/results and assistant content are Demo/Test only; Login is not authentication. Figma visual verification remains pending. Do not infer inaccessible frames or mark all states as visually verified.

## 1. Design Overview

Smart Nursery Assistant is a responsive, Arabic-first web application designed to help a nursery owner monitor individual plants, review possible plant problems, receive care recommendations, and ask an AI assistant questions.

The interface follows a mobile-first approach because the main user is expected to access the application through a mobile browser, primarily on an Android smartphone.

The application includes a login screen followed by six main application screens.

### Design Principles

- Arabic is the primary language, with right-to-left (RTL) layout.
- Use simple, clear, and gender-neutral wording.
- Keep the interface easy to understand and navigate.
- Display AI recommendations clearly without presenting results as guaranteed diagnoses.
- Keep a separate record for each individual plant.
- Require the owner to select an individual plant record before starting an inspection.
- Use consistent navigation and visual components across all screens.
- Provide clear feedback when an action succeeds, fails, or is in progress.
- Communicate uncertainty and system limitations clearly.

## 2. Screen 1 — Login

### Purpose

Allow the owner to access the application before viewing and managing nursery information.

### Main Elements

- Application name and identity.
- Login credentials fields.
- Login action.
- Clear validation and error messages.

### Data Sources

- User-entered login credentials.
- Authentication service, when implemented.

### User Actions

- Enter login credentials.
- Submit the login form.
- Correct entered information when validation fails.

### UI States

- **Empty:** Display the login form with empty credentials fields.
- **Loading:** Show a loading indicator while the login request is being processed and prevent duplicate submissions where appropriate.
- **Error:** Display a clear message when credentials are invalid or the login request fails, while allowing the owner to try again.
- **Full:** Display the login form with the required information entered and ready for submission.

### Important Notes

- The demo Login entry is shown first in the current prototype; continuing only navigates to Home.
- Real authentication and access control are outside the current MVP and require separate approval.
- Authentication implementation details remain subject to the technical decisions made during development.

## 3. Screen 2 — Home Dashboard

### Purpose

Provide a quick overview of the nursery and highlight plants that may need attention.

### Main Elements

- Welcome message.
- Total number of registered plants.
- Plants that need follow-up.
- Recently added plants.
- Quick actions: Add Plant and Start Inspection.
- Recent plant activity.
- Main navigation.

### Data Sources

- Registered plant records.
- Latest inspection records.
- Owner-confirmed care actions.
- Pending recommendations.
- Saved plant records and their latest available statuses.

### User Actions

- Open a plant's details.
- Add a new plant.
- Start an inspection after selecting an individual plant.
- Open the AI Assistant.
- Navigate to My Plants.

### UI States

- **Empty:** No plants are registered. Show a short welcome message and an "Add First Plant" action.
- **Loading:** Show loading indicators while retrieving plant counts, follow-up information, and recent activity.
- **Error:** Show a clear message if dashboard data cannot be loaded, with a Retry action.
- **Full:** Display plant counts, follow-up reminders, recent activity, and quick actions using available records.

## 4. Screen 3 — My Plants

### Purpose

Display all registered plants and allow the owner to find and open an individual plant record.

### Main Elements

- Screen title.
- Plant list.
- Plant name and optional image.
- Short status or follow-up indicator.
- Last inspection date, when available.
- Add Plant action.
- Main navigation.

### Data Sources

- Saved plant records.
- Latest inspection associated with each plant.
- Available recommendations and follow-up information.

### User Actions

- Open an individual plant record.
- Add a new plant.

### UI States

- **Empty:** No plant records exist. Show an explanation and an Add Plant action.
- **Loading:** Show placeholder cards while the plant list is retrieved.
- **Error:** Show a message explaining that the plant list could not be loaded and provide Retry.
- **Full:** Display the saved plants with their available images, names, and latest follow-up information.

## 5. Screen 4 — Add Plant

### Purpose

Allow the owner to create a separate record for an individual plant.

### Main Elements

- Screen title.
- Optional plant image upload.
- Plant name field.
- Optional notes field.
- Save Plant action.
- Cancel or Back action.

### Data Sources

- Information entered by the owner.
- Uploaded plant image, when provided.

### User Actions

- Upload or select an optional plant image.
- Enter a plant name.
- Add optional notes.
- Save the new plant record.
- Cancel and return to the previous screen.

### UI States

- **Empty:** Display the blank form and explain which information is required.
- **Loading:** Show a saving indicator while the plant record and optional image are being saved.
- **Error:** Display a clear validation or saving error and allow the owner to try again without losing entered information.
- **Full:** Display the completed form with the entered plant information, ready for submission. After successful saving, show a confirmation message and provide access to the new plant record.

### Important Notes

- Each plant must have its own individual record, even when multiple plants belong to the same species.
- Adding a plant image does not automatically identify or match the plant to another existing record.
- Image storage implementation will be determined in the relevant development task.

## 6. Screen 5 — Plant Details

### Purpose

Show the information and history associated with one selected plant.

### Main Elements

- Plant name and image.
- Current follow-up indicator, if available.
- Plant notes.
- Care summary.
- Latest inspection information.
- Inspection history.
- Recorded care actions.
- Related recommendations.
- Start Inspection action.
- Ask Assistant action.

### Data Sources

- Selected plant record.
- Inspection history linked to that plant.
- Care actions confirmed by the owner.
- Care recommendations generated for the selected plant.
- Related assistant conversations, when available.

### User Actions

- Start a new inspection for this plant.
- View a previous inspection.
- Ask the AI Assistant about this plant.
- Review care recommendations.
- Record a care action after it has been performed.
- Review available plant history.

### UI States

- **Empty:** The plant record exists, but no inspection or care history is available. Show the available plant information and actions to get started.
- **Loading:** Show placeholders while plant details and related records are retrieved.
- **Error:** Show a clear message if plant details or related records cannot be retrieved, with a Retry action.
- **Full:** Display the plant information, latest inspection, care summary
