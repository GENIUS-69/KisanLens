# Development Rules

## General
- Use TypeScript everywhere (client and server).
- Reuse existing components and services; do not duplicate logic.
- Keep functions small and single-purpose.
- Do not modify unrelated files in a given task.

## Before Coding
- Read PRD.md and ARCHITECTURE.md before starting a feature.
- Inspect existing implementation for similar functionality first.
- For large changes, write a short plan before touching code.

## Offline-First
- The diagnosis path must never depend on the network.
- Every feature must define its offline behaviour before it is built.
- Sync is idempotent and resumable; failures retry with backoff and never block the UI.

## Model and Advisory Safety
- Show confidence with every result; below the threshold, show the low-confidence state, never a forced answer.
- Advisory content is curated JSON reviewed by a domain expert; never generate advice at runtime.
- Report model accuracy honestly, including on field-style photos.
- Model files are immutable and versioned; never overwrite a released model.
- Verify the dataset licence before training or shipping.

## UI
- Follow DESIGN.md: large touch targets, Odia first, high contrast.
- Every async view needs loading, empty, and error states.
- Never rely on color alone to convey state.

## Privacy and Security
- Farmers are anonymous: store a random device id, no names, phone numbers, or precise GPS (block/district level only).
- Never expose secrets client-side.
- Validate all input server-side.
- Verify officer authorization server-side on every protected route.
- Strip image metadata (EXIF) before upload.

## Testing
- Test the sync logic and the evaluation gate first; they must be provably correct.
- Run tests after every implementation step and fix failures before moving on.
- Frontend: Vitest + React Testing Library + fake-indexeddb. Backend: Jest + Supertest + mongodb-memory-server.
- Every new route, service function, or component ships with a test in the same PR.
- No test hits a live external service; mock network calls.
- CI runs all suites on every push and pull request; a red suite blocks merge to `main`.
- CI fails if model accuracy on the held-out set drops below the threshold in `ml/eval/`.

## Git
- Small, focused commits.
- Descriptive commit messages tied to a task ID (see TASKS.md).
