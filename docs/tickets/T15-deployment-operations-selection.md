# T15 — Deployment and Operations Selection

**Status:** Not Started — deployment scope/provider undecided\
**Purpose:** Evaluate operational requirements and deployment options only if the owner confirms deployment planning is in scope.

## Scope

- Document runtime, network, SQLite persistence, uploaded-image persistence, backup/recovery, logging, update, and process/worker assumptions.
- Evaluate candidate hosting approaches and their constraints without assuming a provider.
- Identify risks of process-local image locks and the current lack of user-level access control.
- Do not deploy, migrate data, purchase services, or change configuration.

## Acceptance criteria

- Scope and operating assumptions are confirmed with the owner.
- Candidate options are compared using documented requirements and limitations.
- Data durability, backups, uploaded files, recovery, and multi-process implications have a proposed treatment.
- No hosting provider or deployment decision is presented as approved until the owner decides.

## Dependencies

- Owner confirms deployment/hosting evaluation is in scope.
- Depends on the approved current product scope and any separately approved authentication/data-access requirements.
- No provider, credentials, or production environment is assumed.
