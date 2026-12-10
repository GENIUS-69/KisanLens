# Test Plan

## Tooling
- **Frontend:** Vitest + React Testing Library + fake-indexeddb
- **Backend:** Jest + ts-jest + Supertest + mongodb-memory-server
- **Model:** evaluation script on a fixed held-out image set
- **CI:** GitHub Actions on every push/PR; merge to `main` blocked on a red suite

## On-Device Diagnosis
- With the network disabled, a photo produces a diagnosis
- High-confidence result shows disease name, confidence, and Odia advisory
- Result below the threshold shows the low-confidence state, not a forced answer
- Model load failure shows a clear error with retry
- Inference runs off the main thread (UI stays responsive)

## Advisory Content
- Every disease class has both Odia and English advisory entries
- No disease class is missing content (test fails if a class lacks an entry)
- Language toggle switches all visible text

## PWA / Offline
- App shell and model load from cache with no network
- Offline/online indicator reflects connectivity changes
- App is installable (manifest valid)

## Local Storage
- Saved observation persists after reload
- History lists observations in order with correct sync status
- Deleting local data requires confirmation

## Sync
- Observations made offline sync after reconnecting
- Two devices editing offline merge without data loss
- Replaying the same sync payload creates no duplicates
- Failed sync retries with backoff and does not block the UI
- EXIF data is stripped from uploaded images

## Officer Side
- Officer can log in; invalid credentials show an error
- Unauthenticated requests to officer routes are rejected
- Aggregation by block/district, disease, and date matches fixture data
- An officer cannot access data outside their permitted region (if region scoping is enabled)

## Model Quality Gate
- Accuracy on the held-out set meets the threshold in `ml/eval/`
- Field-style subset accuracy is reported separately
- CI fails if either drops below the threshold

## Privacy
- Reports contain a random device id and block/district only: no names, phone numbers, or precise GPS

## Responsive / Device
Test at 360px, 768px, 1440px, and on a low-end Android device.

## CI Gate
- All suites and the model quality gate must pass before merging to `main`
- No test calls a live external service
