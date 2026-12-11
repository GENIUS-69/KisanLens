# KisanLens Edge

KisanLens Edge is an offline-first progressive web app prototype for preliminary screening of common paddy-leaf diseases. It runs a six-class ONNX image classifier in the browser using ONNX Runtime Web and locally cached WebAssembly assets. The interface supports Odia and English.

> **Prototype and safety status:** KisanLens is a screening aid, not a confirmed diagnostic system. Its current model has been evaluated on the available validation/test data, but it has not yet been independently validated on field-collected images. A model confidence score is not a calibrated probability that a disease is present. Farmers should consult an agricultural expert before taking treatment decisions.

## Current implementation

- Installable PWA shell with manifest, icons and service worker.
- Odia-first interface with an English toggle.
- Online/offline connection indicator.
- Paddy-leaf image upload and preview.
- Browser-side image preprocessing and ONNX inference using the WASM execution provider.
- Six output classes: Bacterial Leaf Blight, Brown Spot, Leaf Blast, Rice Tungro, Sheath Blight and Healthy.
- Result name, model confidence score and preliminary-screening disclaimer.
- Separate service-worker caches for the app shell/runtime and the ONNX model.
- App shell, runtime assets and model verified to work after reloading the app while offline.

The current inference path runs in the browser's main thread. It does **not** yet use a Web Worker, WebGPU, a low-confidence abstention threshold, or calibrated confidence.

## Disease classes

The model output order is fixed:

| Index | Class ID | Display name |
|---:|---|---|
| 0 | `bacterial_leaf_blight` | Bacterial Leaf Blight |
| 1 | `brown_spot` | Brown Spot |
| 2 | `leaf_blast` | Leaf Blast |
| 3 | `tungro` | Rice Tungro |
| 4 | `sheath_blight` | Sheath Blight |
| 5 | `healthy` | Healthy |

Keep this order synchronized across the training configuration, ONNX export, client inference code and any future advisory data.

## Technology

- **Client:** React, TypeScript, Vite, Tailwind CSS
- **Inference:** `onnxruntime-web` 1.31.1, WASM execution provider
- **Model:** MobileNetV3-Small, exported to FP32 ONNX
- **Input:** RGB, 224 × 224, NCHW, ImageNet mean/std normalization
- **PWA:** Web App Manifest and service worker

Backend APIs, farmer observation history, background sync, officer authentication/dashboard and curated disease advisory content are planned work; do not treat them as implemented features.

## Model and runtime assets

- Training/export artifact: `ml/artifacts/mobilenetv3_small_colab/model.onnx`
- Browser model: `client/public/models/model.onnx`
- Browser model URL: `/models/model.onnx`
- Model SHA-256: `e7a586d0c2b24e389a8dca957d667dd9d19321f2894ab73048a2eb7d33b78c8e`
- Local ONNX Runtime assets: `client/public/ort/`
- Runtime URL prefix: `/ort/`

The FP32 model is approximately 5.82 MiB (about 5.9 MB in the public directory). The WASM runtime asset is approximately 14.85 MB. Together, these public assets add roughly 20.9 MB before transfer compression. The WASM asset is gzip-compressible, but first-use download and storage costs should be considered on limited data plans.

## Getting started

Run commands from the repository root.

```bash
npm --prefix client install
npm --prefix client run dev
```

Open the local URL printed by Vite. For a production build and local preview:

```bash
npm --prefix client run typecheck
npm --prefix client run test -- --run
npm --prefix client run build
npm --prefix client run preview
```

The ML test suite uses the repository's Python virtual environment. In Git Bash on Windows:

```bash
source ml/.venv/Scripts/activate
python -m pytest ml/tests -q
```

If the virtual environment has not been created on your machine, follow the dependency/setup instructions in the `ml/` directory rather than assuming an environment already exists.

## Verification status

Most recently verified:

| Verification | Result |
|---|---:|
| Client automated tests | 35 passed |
| ML automated tests | 19 passed |
| TypeScript typecheck | Passed |
| Vite production build | Passed |
| Online browser inference | Manually verified |
| Offline inference after page reload | Manually verified |

The same sample produced `Leaf Blast` with a displayed model score of 98.1% in both online and offline runs. This is a functional smoke test, **not** evidence of 98.1% field diagnostic accuracy.

## Known limitations and next work

1. Collect an independent, representative field-image test set and report per-class metrics separately.
2. Verify numerical preprocessing parity against the Python/PIL training pipeline; browser Canvas interpolation may differ.
3. Add a validated low-confidence/abstention policy. Do not invent a threshold from the current softmax score.
4. Move inference off the main thread (for example, into a Web Worker) and measure responsiveness on low-end Android devices.
5. Add expert-reviewed Odia/English disease advisories.
6. Add local observation persistence/history, then design and implement secure, idempotent synchronization.
7. Build officer authentication and regional reporting only after privacy, access-control and data-governance requirements are defined.
8. Verify dataset licensing and document provenance before distribution.

## Project documentation

- [Product Requirements](./PRD.md)
- [Architecture](./ARCHITECTURE.md)
- [Design System](./DESIGN.md)
- [Development Rules](./RULES.md)
- [Task Roadmap](./TASKS.md)
- [Test Plan](./TEST_PLAN.md)

## Project status

The PWA shell and first browser-based offline inference milestone are implemented and committed. KisanLens is still a prototype: field validation, calibrated uncertainty handling, advisory review, persistence, sync, officer workflows, deployment and release hardening remain outstanding. See [TASKS.md](./TASKS.md) for the tracked roadmap.
