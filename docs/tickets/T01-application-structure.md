# T01 — Application Structure

**Priority:** High\
**Estimate:** 1 working day\
**Status:** Done

## Why

The project needs a clear and working application foundation before individual screens and features can be implemented.

The application structure must support the planned login entry point, the main application entry point, reusable components, and the required Arabic-first responsive interface.

## Done When

- The web application project is created and runs locally.
- The basic source-code folder structure is organized.
- A shared location for reusable components is available.
- The application supports the planned responsive layout.
- Arabic right-to-left (RTL) layout can be applied.
- The application has a basic Login entry point as the first screen.
- A basic Home entry point is available as the main application screen after the login flow.
- Setup and run instructions are documented.

## Touches

- Application root files.
- Source-code folder structure.
- Main application entry points.
- Global styles.
- Reusable component location.
- Project setup documentation.

## Notes

- This ticket covers the initial project foundation only.
- The Login entry point is part of the planned application structure; full authentication functionality is not included in this ticket.
- The Home entry point provides the foundation for the main application screens.
- This ticket does not include the implementation of all six main application screens or AI functionality.
- Database selection and implementation are deferred to T03.
- Image-storage decisions and implementation are deferred to the image-upload ticket.
- The application structure must remain consistent with the approved system architecture and UI design documents.

## Implementation Evidence

- The Flask application, shared templates/components, Arabic RTL entry screens, responsive styles, local run path, and test foundation exist.
- The Login form is a demo entry only; it does not authenticate or protect routes. Authentication is outside the current MVP.
- Session Seven status reconciliation: foundation work is implemented. Current Figma visual verification remains a separate pending activity (T12).
