# KisanLens Edge

KisanLens Edge is an offline-first progressive web app (PWA) prototype for preliminary screening of common paddy-leaf diseases. It runs a six-class ONNX image classifier in the browser using ONNX Runtime Web and locally cached WebAssembly assets. The interface supports Odia and English.

> **Prototype and safety status:** KisanLens is a screening aid, not a confirmed diagnostic system. Its model has been evaluated on the available validation/test data, but it has not yet been independently validated on field-collected images. A model confidence score is not a calibrated probability that a disease is present. Farmers should consult an agricultural expert before taking treatment decisions.

## Current implementation (Phases 1–4)

- React, TypeScript and Vite client application.
- Installable PWA shell with manifest, icons and service worker.
- Odia-first interface with an English toggle.
- Online/offline connection indicator.
- Paddy-leaf image upload and preview.
- Browser-side image preprocessing and ONNX inference using the WASM execution provider.
- Dedicated Web Worker for inference, keeping model execution off the main UI thread.
- Six output classes: Bacterial Leaf Blight, Brown Spot, Leaf Blast, Rice Tungro, Sheath Blight and Healthy.
- Result name, model confidence score and preliminary-screening disclaimer.
- Separate service-worker caches for the app shell/runtime and the ONNX model.
- App shell, runtime assets and model verified to work after reloading the app while offline.

Worker implementation and automated tests are complete. Real-browser UI responsiveness has not yet been benchmarked. Canvas preprocessing crop rounding has been aligned with Python center-crop behavior, but Canvas and Pillow resampling differences remain.

The application does not yet implement a calibrated low-confidence abstention policy or expert-reviewed disease advisory content.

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
- **Background inference:** Dedicated Web Worker

Backend APIs, farmer observation history, background sync, officer authentication/dashboard and curated disease advisory content are planned work; they are not implemented features.

## Model and runtime assets

- Training/export artifact: `ml/artifacts/mobilenetv3_small_colab/model.onnx`
- Browser model: `client/public/models/model.onnx`
- Browser model URL: `/models/model.onnx`
- Model SHA-256: `e7a586d0c2b24e389a8dca957d667dd9d19321f2894ab73048a2eb7d33b78c8e`
- Local ONNX Runtime assets: `client/public/ort/`
- Runtime URL prefix: `/ort/`

The FP32 model is approximately 5.82 MiB. The WASM runtime asset is approximately 14.85 MB. Together, these public assets add roughly 20.9 MB before transfer compression. The WASM asset is gzip-compressible, but first-use download and storage costs should be considered on limited data plans.

For offline inference, first open the app while online and allow the service worker to cache the app shell, runtime assets and model. Then reload the app while offline.

## Getting started

Run commands from the repository root.

Install client dependencies and start the development server:

```bash
npm --prefix client install
npm --prefix client run dev
