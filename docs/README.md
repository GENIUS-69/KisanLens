# KisanLens Edge

An offline-first PWA that diagnoses common paddy diseases from a leaf photo entirely on the phone, shows verified advice in Odia, and syncs anonymised reports to give agriculture officers an early-warning disease map.

## Why
Farmers in rural Odisha often have weak connectivity, and most advisory apps need the cloud and are not in Odia. KisanLens Edge runs the model on the device, so a farmer gets an answer in the field, with no signal.

## Tech Stack
- **Frontend:** React, TypeScript, Tailwind CSS, Vite (PWA)
- **On-device ML:** ONNX Runtime Web (WASM/WebGPU)
- **Local-first data:** IndexedDB (Dexie), Yjs (CRDT sync)
- **Backend:** Node.js, Express, TypeScript
- **Database:** MongoDB
- **Auth:** JWT (officers)

## Features
- Offline leaf-disease diagnosis with a confidence score
- Curated Odia and English advisory (no free-form LLM advice)
- Low-confidence fallback: consult an officer
- Offline history with background sync
- Officer dashboard with regional disease heatmap

## Getting Started
```bash
git clone <repo-url>
cd kisanlens-edge
npm install

cp .env.example .env
# fill in your MongoDB URI, JWT secret, and storage settings

cd server && npm run dev
cd client && npm run dev
```

## Testing
```bash
cd server && npm test
cd client && npm test
cd ml && python eval/run_eval.py   # model accuracy gate
```
Tests and the model quality gate run in CI on every push and pull request (`.github/workflows/test.yml`).

## Model Accuracy
To be filled in with measured results, including a separate figure for field-style photos.

## Project Docs
- [PRD.md](./PRD.md) - what and why
- [ARCHITECTURE.md](./ARCHITECTURE.md) - how it's built
- [DESIGN.md](./DESIGN.md) - visual system
- [RULES.md](./RULES.md) - development rules
- [TASKS.md](./TASKS.md) - build plan
- [TEST_PLAN.md](./TEST_PLAN.md) - what "working" means

## Status
Planning stage. See TASKS.md.
