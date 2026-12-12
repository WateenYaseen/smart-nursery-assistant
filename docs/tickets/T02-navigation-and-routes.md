# T02 — Main Navigation and Routes

**Priority:** High\
**Estimate:** 1 working day\
**Status:** Done

## Why

The owner needs a clear way to move between the main application sections and access the related plant screens.

The application must also maintain the planned login entry point before providing access to the main application.

## Done When

- The Login screen is available as the application's entry route.
- The main application routes are accessible after the login entry flow.
- The main navigation includes Home, My Plants, and Assistant.
- The Home screen can be opened through navigation.
- The My Plants screen can be opened through navigation.
- The AI Assistant screen can be opened through navigation.
- Add Plant can be reached through relevant screen actions.
- Plant Details can be opened for an individual plant.
- Plant Inspection / Results can be reached through the relevant plant actions.
- Navigation labels support Arabic RTL layout.
- The selected navigation item is visually distinguishable.
- Navigation works on the mobile layout.
- Navigation remains consistent across the main application screens.

## Touches

- Application routes.
- Login entry route.
- Main navigation component.
- Home screen entry point.
- My Plants screen entry point.
- AI Assistant screen entry point.
- Add Plant route.
- Plant Details route.
- Plant Inspection / Results route.
- Shared layout and navigation styles.

## Notes

- This ticket establishes navigation and routes. It does not implement the full content or business logic of every screen.
- The Login screen is the entry point before accessing the main application.
- Full authentication functionality is outside the scope of this ticket.
- The main navigation appears after the login entry flow.
- Add Plant, Plant Details, and Plant Inspection / Results are accessed through relevant screen actions rather than being additional main navigation items.
- All routes must remain consistent with the approved UI design and system architecture.

## Session Seven Status Note

The required routes and main navigation are implemented. The Login route is a demo entry point only; direct route access is not protected. No authentication behavior is implied by T02.
