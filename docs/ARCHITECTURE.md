# Architecture

## Frontend (PWA)
React + TypeScript + Tailwind CSS, built with Vite, installable via a web app manifest and service worker.

## On-Device Inference
- ONNX Runtime Web (WASM, WebGPU when available) running a small image classification model
- Model file cached by the service worker on first load, versioned by filename hash
- Inference runs in a Web Worker so the UI never blocks
- Output: top-k disease classes with confidence; below the threshold the UI shows a low-confidence state

## Local-First Data
- IndexedDB (via Dexie) stores observations, photos (compressed thumbnails), and sync state
- Yjs documents hold synced observation metadata so offline edits merge without conflicts
- Photos upload separately as blobs when on Wi-Fi/mobile data permits

## Backend
Node.js + Express + TypeScript

## Database
MongoDB (Mongoose): synced reports, officers, aggregated regional stats

## Advisory Content
Curated JSON files (disease id -> Odia and English advisory), reviewed by a domain expert, versioned in the repo and shipped with the app bundle. No runtime LLM generation.

## Authentication
JWT for officers only. Farmers use the app anonymously; reports carry a random device id, not personal data.

## Deployment
- Frontend: Vercel (static PWA)
- Backend: Render or AWS
- Database: MongoDB Atlas
- Model artifacts: stored in object storage/CDN with versioned URLs

## Testing Stack
- **Frontend:** Vitest + React Testing Library; fake-indexeddb for local storage tests
- **Backend:** Jest + ts-jest, Supertest, mongodb-memory-server
- **Model:** an evaluation script runs the model against a fixed held-out image set in CI and fails the build if accuracy drops below the agreed threshold
- **Sync:** unit tests merge divergent Yjs documents and assert no data loss or duplicates
- **CI:** GitHub Actions runs all suites on every push and pull request; a red suite blocks merge

## System Flow
```
Farmer photographs leaf
        ↓
Web Worker: ONNX model inference (offline)
        ↓
Result + Odia advisory shown (offline)
        ↓
Observation saved to IndexedDB / Yjs doc
        ↓  (when online)
Sync service pushes changes to Express API
        ↓
MongoDB (reports) -> aggregation by block/district
        ↓
Officer dashboard (heatmap + list)
```

## Folder Structure
```
client/
├── public/            (manifest, icons)
├── src/
│   ├── app/
│   ├── components/
│   ├── features/
│   │   ├── diagnosis/
│   │   ├── history/
│   │   └── officer/
│   ├── workers/       (inference worker)
│   ├── services/      (storage, sync)
│   ├── content/       (curated advisory JSON)
│   ├── types/
│   └── utils/
server/
├── src/
│   ├── routes/
│   ├── controllers/
│   ├── services/
│   │   ├── sync/
│   │   └── aggregation/
│   ├── models/
│   ├── middleware/
│   ├── types/
│   └── utils/
ml/
├── training/          (notebooks/scripts, not shipped)
├── eval/              (held-out set + evaluation script)
└── export/            (ONNX export + quantisation)
```

## Architectural Rules
- Diagnosis must work with zero network access; never put a network call on the diagnosis path.
- UI components must not contain inference, storage, or sync logic.
- Advisory content is static, reviewed JSON; never generate advice at runtime.
- All database operations belong in `services/`, never in controllers.
- Authorization is verified server-side for every officer route.
- Model files are versioned and immutable; a new model means a new filename.
- Sync must be idempotent: replaying the same payload never creates duplicates.
