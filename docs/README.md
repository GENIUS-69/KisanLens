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

Clone the repository and install dependencies:

```bash
git clone <repo-url>
cd kisanlens-edge
npm ci
cp server/.env.example server/.env
```

**Terminal 1 — backend**

```bash
cd server
npm run dev
```

**Terminal 2 — frontend**

```bash
cd client
npm run dev
```

## Testing

Run these commands from the repository root:

```bash
npm run format:check
npm run lint
npm run typecheck --workspace=client
npm run typecheck --workspace=server
npm run build --workspace=client
npm run build --workspace=server
npm run test --workspace=client
npm run test --workspace=server
python -m pytest ml/tests -q
```

The GitHub Actions workflow at `.github/workflows/ci.yml` runs these validation suites on pushes and pull requests targeting `main`. Its ML job runs unit tests; it does not run the model accuracy evaluation gate.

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
