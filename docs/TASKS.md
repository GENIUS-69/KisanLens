# Tasks

## Phase 1: Setup
- [ ] Initialize monorepo (client / server / ml)
- [ ] Configure TypeScript, Vite, Tailwind, ESLint/Prettier
- [ ] Configure Vitest + React Testing Library + fake-indexeddb (client)
- [ ] Configure Jest + ts-jest + Supertest + mongodb-memory-server (server)
- [ ] Add GitHub Actions workflow to run tests on push/PR
- [ ] Configure Git + .env.example

## Phase 2: Model (ml/)
- [ ] Select dataset and verify its licence
- [ ] Pick 5-6 paddy diseases plus a "healthy" class
- [ ] Train a small classifier (e.g. MobileNet-class) and record metrics
- [ ] Build a held-out evaluation set including field-style (messy) photos
- [ ] Export to ONNX and quantise; check size is under target
- [ ] Add evaluation script with an accuracy threshold for CI

## Phase 3: PWA Shell
- [ ] Web app manifest and icons
- [ ] Service worker: cache app shell and model
- [ ] Offline/online indicator
- [ ] Odia/English language toggle
- [ ] Write tests for offline behaviour and language toggle

## Phase 4: On-Device Diagnosis
- [ ] Camera capture and photo upload fallback
- [ ] Inference Web Worker with ONNX Runtime Web
- [ ] Result screen with confidence meter
- [ ] Low-confidence fallback state
- [ ] Load curated Odia/English advisory content
- [ ] Write tests with a mocked model: high confidence, low confidence, model load failure

## Phase 5: Local Storage and History
- [ ] Dexie schema for observations and thumbnails
- [ ] Save observation from result screen
- [ ] History list with sync status icons
- [ ] Write storage tests with fake-indexeddb

## Phase 6: Sync
- [ ] Yjs document model for observation metadata
- [ ] Sync service with retry/backoff
- [ ] Server sync endpoint (idempotent) and blob upload
- [ ] Strip EXIF before upload
- [ ] Write sync tests: divergent docs merge, replay creates no duplicates, offline edits survive

## Phase 7: Officer Side
- [ ] Officer auth (JWT) and protected routes
- [ ] Aggregation service by block/district, disease, date
- [ ] Dashboard: heatmap, filters, report list
- [ ] Write tests for auth, aggregation correctness, access control

## Phase 8: Hardening
- [ ] Expert review of all advisory content
- [ ] Field-style testing on a low-end Android device
- [ ] Measure inference time and model load time
- [ ] Accessibility pass (contrast, touch targets, screen reader)
- [ ] Publish real accuracy numbers in the README

## Phase 9: Deploy
- [ ] Deploy PWA (Vercel) and backend (Render/AWS)
- [ ] Versioned model delivery via CDN
- [ ] Confirm CI is green on `main`
- [ ] Record demo video (include airplane-mode demo)
