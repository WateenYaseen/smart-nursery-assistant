# Smart Nursery Assistant — Development Tickets

This folder contains the implementation backlog for the Smart Nursery Assistant MVP.

The tickets are organized in a practical development order. Each ticket is intended to represent a small task that can be completed, tested, and reviewed independently, approximately within one working day.

## 1. Development Order

| Order | Ticket | Title | Priority |
|---|---|---|---|
| 1 | T01 | Application Structure | High |
| 2 | T02 | Main Navigation and Routes | High |
| 3 | T03 | Plant Data Model and Storage | High |
| 4 | T04 | Add Plant Screen | High |
| 5 | T05 | My Plants Screen | High |
| 6 | T06 | Plant Details Screen | High |
| 7 | T07 | Image Upload and Inspection Flow | High |
| 8 | T08 | Inspection Results and History | High |
| 9 | T09 | AI Assistant Chat Interface | Medium |
| 10 | T10 | Owner-Confirmed Care Actions | Medium |

## 2. Why This Order?

The development starts with the basic application structure and navigation so that the main screens have a stable foundation.

The Login screen is the application's entry point, followed by the Home Dashboard after the user enters the application. The initial structure and navigation can prepare these entry points without requiring the full authentication implementation to be completed.

The plant data model and storage are implemented before plant-management features because the application needs a consistent way to create and retrieve individual plant records.

The Add Plant and My Plants screens establish the basic plant-management workflow. Plant Details then brings together the information and history associated with an individual plant.

Image upload and inspection flow are implemented before displaying inspection results and history.

The assistant interface follows the plant and inspection foundations so it can use relevant plant context and available records.

Finally, owner-confirmed care-action logging connects recommendations with actions that were actually performed.

## 3. First Three Tickets

The first three planned development tasks are:

1. **T01 — Application Structure:** Set up the basic application project, folder organization, and initial application entry points.
2. **T02 — Main Navigation and Routes:** Add navigation and routes for Login, Home, My Plants, and Assistant, with access to the other screens through relevant actions.
3. **T03 — Plant Data Model and Storage:** Evaluate and select the database technology, define and implement the initial plant-record structure, and support basic storage operations.

These tasks provide the foundation for the remaining implementation work.

## 4. Important Technical Decision Timing

The following technical decisions are assigned to the relevant development stages:

- **Database technology:** Evaluated and selected during T03.
- **Image-storage method:** Evaluated and selected during T07.
- **Authentication implementation:** Not yet selected. The Login screen and its entry route do not by themselves implement authentication.
- **AI model and framework:** Not selected yet.
- **Conversational AI provider or approach:** Not selected yet.
- **Deployment and hosting:** Not selected yet.

Any approved technical decision or major change must be reflected in the relevant project documentation, including `docs/stack.md` and `docs/decisions.md` when applicable.

## 5. Definition of Done

A ticket is considered complete when:

- Its stated requirements have been implemented.
- The listed acceptance conditions can be tested.
- The affected screens or components work as expected.
- No unrelated functionality has been added.
- Relevant documentation is updated when necessary.
- The changes are reviewed before moving to the next ticket.

A ticket must not be marked as complete merely because its files or interface have been created. Its acceptance conditions must be tested.

## 6. Scope Notes

- The first version is a responsive, Arabic-first web application.
- The interface is mobile-first and supports right-to-left Arabic layout.
- The Login screen is a separate entry screen before the six main application screens.
- Each individual plant has a separate record.
- The owner selects the plant before starting an inspection.
- Plant images and inspection images use the shared image-handling approach implemented in T07.
- AI results are possible visual assessments, not guaranteed diagnoses.
- Recommendations are separate from owner-confirmed care actions.
- IoT sensors, automatic irrigation, and actual soil-moisture measurement are outside the MVP.
- AI model training and final model selection are not assumed to be completed by these interface and foundation tickets.
- Authentication implementation is not assumed to be completed by the Login interface or navigation tickets.

The tickets may be refined during implementation if technical findings require changes. Any major scope or architecture change should be documented in `docs/decisions.md` before being treated as an approved project decision.