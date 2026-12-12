# Smart Nursery Assistant — Application Screens

**Program:** IEEE WIE JS Mentorship Program 2026\
**Track:** AI & Programming\
**Status:** Updated after Task 04 UI Design and Backlog\
**Last Updated:** 2026-12-10

**Implementation note (Session Seven):** These screen descriptions are design/product intent. The current Login screen is a demo entry only; inspection/results and assistant replies are Demo/Test. Real AI and authentication are not implemented and require separate approval. Figma visual comparison remains pending.

## Overview

The Smart Nursery Assistant MVP includes one login entry screen followed by six main application screens.

The demo Login screen provides an entry point. Its continue action navigates to the six main screens; it does not authenticate the user. Those screens support plant records and histories, with inspection and assistant content labeled Demo/Test.

The interface follows a mobile-first responsive design, with Arabic as the primary language, English as a secondary language, and right-to-left (RTL) support for Arabic.

Each screen is intended to support four UI states:

- **Empty:** No relevant content is available yet.
- **Loading:** The application is processing or retrieving information.
- **Error:** An operation failed or information could not be loaded.
- **Full:** The screen displays its available content.

These states describe the intended interface behavior. They do not imply that every state has already been implemented or designed as a separate Figma frame.

## Entry Screen: Login

Provides the initial entry point before the user accesses the main application.

**Main elements:**

- Application name and branding.
- Login form.
- Required credential fields.
- Login action.
- Validation and error feedback.

**Main actions:**

- Enter login credentials.
- Submit the login form.
- Continue to the demo application (no authentication is performed).

**Notes:**

- The login screen is separate from the six main application screens.
- The authentication implementation method has not yet been selected.
- The presence of a login interface does not mean that authentication functionality has already been implemented.

## Screen 1: Home Dashboard

The main screen provides an overview of the nursery and quick access to the application's main features.

**Main elements:**

- Welcome section.
- Nursery overview.
- Quick access to My Plants.
- Recent activity or inspections, when available.
- Navigation to the main application sections.

**Main actions:**

- Open the plant collection.
- Add a new plant.
- Access the AI Assistant.

## Screen 2: My Plants

Displays the individual plant records saved in the user's nursery.

**Main elements:**

- List or grid of saved plants.
- Plant images, when available.
- Plant names.
- Available basic plant information.
- Search or filtering options, when implemented.

**Main actions:**

- View a plant's details.
- Select a plant record.
- Add a new plant.

The owner selects the plant record manually. The application does not automatically match uploaded photos to existing plant records.

Each individual plant has its own record, even when multiple plants have the same name.

## Screen 3: Add Plant

Allows the owner to create an individual plant record.

**Main elements:**

- Required plant name field.
- Optional notes field.
- Optional plant image selection or upload.

**Main actions:**

- Enter the plant name.
- Add optional notes.
- Select or upload an optional image.
- Save the plant record.

**Behavior:**

- The plant name must be validated before saving.
- The image and notes are optional.
- A plant record can be created without an image.
- Saving creates a separate record for the individual plant.
- The user can access the newly created plant record after saving.
- Errors should be communicated without unnecessarily losing the entered information.

## Screen 4: Plant Details

Displays the saved information for one selected plant.

**Main elements:**

- Plant name and unique record information.
- Plant image, when available.
- Saved notes.
- Inspection history, when available.
- Previous owner-confirmed care actions, when available.
- Related recommendations, when available.

**Main actions:**

- Start a new inspection.
- Review previous inspections.
- Record a care action.
- Open the AI Assistant with the selected plant context.

The displayed information and history must belong to the selected plant record. Missing information should not be presented as if it were available.

## Screen 5: Plant Inspection / Results

Allows the owner to upload a photo for a manually selected plant, view a clearly labeled Demo/Test example, and optionally save it to history. No image assessment is performed.

**Main elements:**

- Selected plant information.
- Image upload area.
- Inspection progress.
- Possible plant conditions or visible problems, when supported.
- Supporting symptoms, when available.
- Care and qualitative watering recommendations, when supported.
- Assessment limitations or uncertainty.

**Main actions:**

- Upload a plant image.
- Start an inspection.
- Review the generated result.
- Save the inspection to the selected plant's history.

**Behavior and limitations:**

- The owner selects the plant record before starting an inspection.
- The application does not automatically match the uploaded image to a plant record.
- Results describe possible conditions and guidance, not a guaranteed diagnosis.
- Watering recommendations are qualitative and are not based on actual soil sensor measurements.
- The application must communicate uncertainty when the available image or information is insufficient.
- The owner decides whether to save the inspection result.

## Screen 6: AI Assistant Chat

Provides a conversational interface for asking questions about plants and their care.

**Main elements:**

- Chat message area.
- Message input.
- Send action.
- Selected plant context, when available.
- Conversation loading and error feedback.

**Main actions:**

- Ask plant-care questions.
- Discuss available inspection results.
- Request watering and general care guidance.
- Continue discussing a previously selected plant using its available saved record and history.

**Behavior and limitations:**

- The assistant can be used with or without a selected plant.
- When a plant is selected, the assistant should use its relevant available context.
- The assistant should distinguish recorded information from AI-generated assessments and reference information.
- The assistant must not automatically ask follow-up questions or request additional images.
- The user may voluntarily continue the discussion by sending another message.
- The conversational AI provider or implementation approach has not yet been selected.

## Navigation Summary

The login screen is the entry point to the application.

After using the demo entry, the user accesses the six main screens through navigation and plant-specific actions. Real authentication is not implemented.

The main workflow is:

1. Open the application and access the Login screen.
2. Continue from the demo Login entry to the application (no authentication).
3. Open the Home Dashboard.
4. View the plant collection or create a new plant record.
5. Open the details of an individual plant.
6. Start an inspection for the selected plant.
7. Review and save the inspection result when appropriate.
8. Access the AI Assistant with the selected plant context when needed.
9. Record care actions only after they have actually been performed and confirmed by the owner.

## Scope Limitations

- No automatic photo matching between uploaded images and saved plant records.
- No IoT sensors or automatic irrigation in the MVP.
- No actual soil-moisture measurement from ordinary images.
- No guaranteed disease diagnosis.
- No automatic watering or treatment execution.
- AI-generated recommendations are guidance for the owner to review and confirm.
- Recommendations must not be treated as completed care actions without owner confirmation.
- The authentication implementation and conversational AI approach remain open technical decisions.
