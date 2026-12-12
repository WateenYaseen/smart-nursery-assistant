# T12 — Figma and Responsive Visual Verification

**Status:** Not Started — pending accessible references/rendering\
**Purpose:** Verify the implemented UI against approved, accessible Figma frames and responsive behavior, documenting exact coverage and discrepancies.

## Scope

- Map each screen/state to an exact Figma frame before comparing.
- Compare only frames that can be accessed and rendered; preserve unavailable/rate-limited states as unverified.
- Check layout, spacing, typography, color, RTL, components, and the documented mobile reference size where available.
- Record screenshots/evidence and findings for owner review. This ticket does not authorize redesign or implementation changes.

## Acceptance criteria

- Each reviewed screen lists its exact frame ID and verification evidence.
- Inaccessible or unmapped frames are explicitly identified without guessing.
- Visual discrepancies are separated from functional results.
- Responsive behavior is checked at the approved reference viewport when an actual render is available.
- Owner approves any implementation changes before a separate fix ticket is started.

## Dependencies

- Approved Figma file access and frame mapping.
- Working application rendering/browser or screenshot capture.
- T01–T10 implementation available for review.
