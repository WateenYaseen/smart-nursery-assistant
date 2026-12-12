# T09 — AI Assistant Chat Interface

**Priority:** Medium\
**Estimate:** 1 working day\
**Status:** In Progress

## Why

The owner needs a conversational interface to ask plant-care questions and receive guidance using relevant plant information when available.

## Done When

- The AI Assistant Chat screen follows the approved UI design.
- The screen displays a conversation area.
- The owner can enter and send a text message.
- User messages and assistant responses are displayed separately.
- A loading indicator appears while waiting for a response.
- A clear error message is displayed if sending or receiving a response fails.
- The interface supports Arabic RTL text.
- The assistant can receive the selected plant context when available.
- The conversation structure supports storing messages under a conversation identifier.
- An empty state displays a welcome message and example questions.
- The interface clearly distinguishes placeholder responses from actual assistant responses during testing.

## Touches

- AI Assistant Chat screen.
- Message input component.
- Conversation interface.
- Assistant response component.
- Conversation and message data models.
- Selected plant context.
- Loading and error states.

## Notes

- This ticket focuses on the chat interface and its basic conversation flow.
- The final conversational AI provider and integration approach have not yet been selected.
- If the assistant service is not available, use a clearly identified placeholder response for interface testing.
- Do not present placeholder responses as real AI-generated guidance.
- When opened from Plant Details or inspection results, the assistant should receive the selected plant context when supported.
- The assistant must distinguish between recorded plant information, inspection predictions, and general reference information.
- The assistant must communicate uncertainty and must not invent missing information.
- The assistant must not automatically initiate follow-up questions or request additional images. The owner may voluntarily provide more information during the conversation.

## Implementation Notes

- Added SQLite `conversations` and `messages` tables. Conversation IDs are UUIDs; messages reference their conversation, and a conversation may optionally reference a plant. Deleting a plant clears the association without deleting its conversation.
- The main Assistant screen lists all conversations, derives a title from each first user message, identifies linked plants, and offers a New Conversation action. Plant Details lists that plant's conversations and offers both reopen and new linked-conversation actions. Both lists link to the same stored conversation IDs; reopening does not create another record.
- The assistant screen supports an empty state with example prompts, persistent conversation display, loading and error feedback, and Arabic RTL text. Plant Details and Inspection link to the assistant with the selected plant context.
- The history improvement reuses the existing T09 schema; no database migration or new column was required.
- Responses are clearly labeled Demo/Test. No model or AI provider is connected. The response only reports selected plant fields and whether a saved inspection exists; it does not provide invented care guidance or claim access to unavailable knowledge.
- User and assistant message text is stored as text and rendered with template escaping or DOM `textContent`.
- The 11 focused assistant tests cover conversation creation, history lists, titles, plant filtering, shared IDs, persistence, context, errors, and safe rendering. The full suite passes 72 tests: 68 passed and 4 symlink tests skipped because Windows denied symlink creation with `WinError 1314`.
- Manual browser behavior checks are complete and passed. Comparison with a verifiable T09 Figma frame remains pending, so T09 stays In Progress.

The current assistant is a persistent Demo/Test interface, not an AI system. The owner subsequently reported all 10 main application manual scenarios passed; this is not independent ticket-specific verification. Figma visual comparison remains pending.
