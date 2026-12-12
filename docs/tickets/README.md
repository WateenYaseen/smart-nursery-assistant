# Smart Nursery Assistant — Ticket Backlog

Ticket statuses distinguish implementation from remaining evidence/design work. This is a solo project; finish and review one ticket at a time. Current MVP constraints in `../decisions.md` take precedence over older future-goal phrasing in ticket descriptions.

## Phase 1 — Foundation

| Ticket | Title | Status |
|---|---|---|
| T01 | Application Structure | Done |
| T02 | Main Navigation and Routes | Done |
| T03 | Plant Data Model and Storage | Done |

## Phase 2 — Plant Management

| Ticket | Title | Status |
|---|---|---|
| T04 | Add Plant Screen | In Progress — visual verification pending |
| T05 | My Plants Screen | Done |
| T06 | Plant Details Screen | In Progress — visual verification pending |

## Phase 3 — Inspection and History

| Ticket | Title | Status |
|---|---|---|
| T07 | Image Upload and Inspection Flow | In Progress — Figma visual verification pending |
| T08 | Inspection Results and History | In Progress — Figma visual verification pending |

## Phase 4 — Assistant and Care Records

| Ticket | Title | Status |
|---|---|---|
| T09 | AI Assistant Chat Interface | In Progress — Demo/Test only; Figma visual verification pending |
| T10 | Owner-Confirmed Care Actions | In Progress — Figma visual verification pending |

## Phase 5 — Documentation and visual handover

| Ticket | Title | Status |
|---|---|---|
| T11 | Reconcile Documentation and Ticket Statuses | Complete; owner review of completed deliverable pending |
| T12 | Figma and Responsive Visual Verification | Not Started / blocked on accessible references and render verification |

## Phase 6 — Future planning (approval-gated)

| Ticket | Title | Status |
|---|---|---|
| T13 | AI Feasibility and Evaluation Plan | Blocked pending separate owner approval of AI planning scope |
| T14 | Authentication and Data-Access Design | Blocked pending separate owner approval; design only, no implementation authorization |
| T15 | Deployment and Operations Selection | Not Started; hosting/deployment scope and provider remain undecided |

## Verification record

The latest automated result recorded for the project is 86 passed and 4 skipped. The skips are Windows symlink tests that could not create symlinks because of OS permissions. The owner reported that all 10 main application manual scenarios passed; this is owner-confirmed, not independently verified here, and no ticket-by-ticket mapping is available. Figma visual verification remains pending; inaccessible frames must not be guessed or marked complete.

## Dependencies and approval gates

- T01–T10 retain their original functional sequence. The current implementation includes Demo/Test inspection outputs and assistant replies; those must remain explicitly labeled.
- T11 reconciles project docs and T01–T10 status notes. It does not change code or scope.
- T12 depends on accessible approved Figma frames and a working render/browser method. It must record unverified screens rather than invent details.
- T13 depends on separate owner approval to conduct AI feasibility planning. It may evaluate options only; it does not select a final model/provider or authorize integration. Dataset, categories, training, and metrics remain undecided.
- T14 depends on separate owner approval to plan authentication. Its design work does not authorize adding accounts, sessions, authentication, or access control.
- T15 requires owner confirmation that deployment planning is in scope. It must evaluate options rather than assume a hosting provider.

Tickets should be reviewed against `docs/decisions.md`, `docs/requirements.md`, and `docs/PROJECT_SKILL.md` before work begins.
