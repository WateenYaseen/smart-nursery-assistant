# Smart Nursery Assistant — Requirements and Status

**Program:** IEEE WIE JS Mentorship Program 2026\
**Status:** Current MVP requirements distinguished from future goals\
**Updated:** 2026-12-12

## 1. Current MVP — implemented behavior

- **M1 Plant records:** Create and retrieve individual SQLite plant records; duplicate names remain separate. Optional notes and validated plant image references are supported.
- **M2 Plant listing:** Load persisted plants with loading, empty, error/retry states, text search and filters based on saved inspection/care-action counts.
- **M3 Dashboard:** Show counts and recent activity queried from persisted records only; no fabricated status or moisture metrics.
- **M4 Inspection workflow:** Select an existing plant, upload/preview/remove supported image files, receive validation/loading/error feedback, and prevent duplicate submissions.
- **M5 Demo/Test inspection history:** Owner may save a clearly labeled static Demo/Test result and its image to the selected plant. It is not computed from the image and is not a diagnosis.
- **M6 Conversations:** Persist user and Demo/Test assistant messages, reopen saved conversations, and preserve optional plant context. No model or knowledge provider is connected.
- **M7 Care history:** Save only actions explicitly confirmed as performed, associated with the selected plant, with details/time and duplicate-submission protection.
- **M8 Interface:** Login demo entry, six main screens, Arabic-first RTL responsive UI, common loading/empty/error/success feedback where implemented.

There is no authentication or user-level isolation. The routes are directly accessible. Plant editing/deletion and offline/sync are outside the current MVP. Intended use assumes internet access; local development/testing can run locally.

## 2. Future goals — not implemented or authorized for implementation

These retain the earlier product vision and do not describe current behavior. Separate owner approval is required before implementing real AI or authentication.

- **F1 Identification:** Image-based common-name identification with confidence information for categories supported by future data/evaluation.
- **F2 Assessment:** Possible visible plant problems/symptoms, uncertainty, and no claim of certain diagnosis or actual soil-moisture measurement.
- **F3 Guidance:** Plant-care information and recommendations grounded in suitable documented knowledge. No recommendation priorities have been finalized.
- **F4 Assistant:** Model-generated Arabic/English plant-care answers grounded in relevant records and reliable knowledge, with uncertainty and safety behavior.
- **F5 Evaluation:** Define suitable plant/condition categories, dataset/license/coverage, model/training approach, and acceptance metrics before any claim of recognition performance.

All AI planning choices above remain unknown. No specific dataset, model, provider, category list, or performance threshold is selected.

## 3. Must-never rules for current and future work

- Never present Demo/Test output as model output, diagnosis, verified recommendation, or measured soil moisture.
- Never fabricate plant records, statuses, metrics, historical events, or care actions.
- Never treat a suggestion as a completed care action.
- Never automatically match an image to an individual plant; the owner selects the plant.
- Never add authentication, accounts, sessions, or user-level isolation without separate owner approval.
- Do not add plant editing/deletion or offline/synchronization to the current MVP; those decisions are provisional and may be revisited.

## 4. Evidence and verification

The latest recorded automated suite result is **86 passed, 4 skipped**. The four skips are Windows symlink tests skipped because the environment denied symlink creation. The owner reported that all 10 main application manual scenarios passed; this is owner-confirmed, not independently verified in this documentation task. Figma visual verification remains pending and must not be represented as complete.
