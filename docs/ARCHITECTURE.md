# Architecture

## Current system

KisanLens currently consists of a React/TypeScript client built with Vite, a PWA shell and an in-browser ONNX inference path.

```text
User selects a paddy-leaf image
        |
        v
Browser image decode (createImageBitmap)
        |
        v
Canvas resize + center crop + RGB normalization
        |
        v
Float32 NCHW tensor [1, 3, 224, 224]
        |
        v
ONNX Runtime Web (WASM, local runtime assets)
        |
        v
Six logits -> stable softmax -> top class + model score
        |
        v
Localized preliminary result + disclaimer
```

The current inference path runs on the browser main thread. There is no inference Web Worker or WebGPU provider in the current implementation.

## Client stack

- React 19 and TypeScript
- Vite 8
- Tailwind CSS
- Vitest and React Testing Library
- ONNX Runtime Web 1.31.1, imported from `onnxruntime-web/wasm`

## Model contract

- Architecture: MobileNetV3-Small
- Export: FP32 ONNX
- Model source artifact: `ml/artifacts/mobilenetv3_small_colab/model.onnx`
- Browser copy: `client/public/models/model.onnx`
- Browser URL: `/models/model.onnx`
- Input name: `input`
- Output name: `logits`
- Input tensor: float32 `[1, 3, 224, 224]`
- Output tensor: float32 `[1, 6]`
- Execution provider: WASM
- Class order:
  0. `bacterial_leaf_blight`
  1. `brown_spot`
  2. `leaf_blast`
  3. `tungro`
  4. `sheath_blight`
  5. `healthy`

The browser inference service validates tensor length and finite values, checks model input/output names and output shape/type, then computes a numerically stable softmax. The maximum softmax value is displayed as a **model confidence score**; it is not known to be calibrated.

## Image preprocessing

The current client preprocessing:
1. Decodes the selected image with `createImageBitmap`.
2. Resizes the shorter image side to 256 pixels while preserving aspect ratio (the other dimension is floored).
3. Takes a centered 224 × 224 crop.
4. Converts RGBA pixels to RGB.
5. Scales channels to `[0, 1]`.
6. Applies ImageNet normalization:
   - Mean: `[0.485, 0.456, 0.406]`
   - Standard deviation: `[0.229, 0.224, 0.225]`
7. Writes channel-first float32 data in NCHW order.

Canvas interpolation is not guaranteed to be numerically identical to the Python/PIL training transform. A browser-vs-training preprocessing parity test remains required.

## PWA and caching

- Manifest: `client/public/manifest.webmanifest`
- Service worker: `client/public/sw.js`
- App shell cache: `kisanlens-v2-app`
- Independent model cache: `kisanlens-v1-model`
- Runtime assets: `client/public/ort/`
- Model asset: `client/public/models/model.onnx`

The service worker precaches the app shell and local WASM runtime assets. The ONNX model is managed in a separate cache so an app-shell version update does not automatically invalidate the large model cache. The model and runtime were manually verified after an offline page reload.

When changing the model, preserve immutable model-versioning discipline: update the model URL/version and its checksum, and ensure cache invalidation is deliberate. Do not silently replace a released model at the same versioned URL.

## Model training and evaluation

The training/export pipeline lives under `ml/`. The current model artifact is FP32 ONNX. The recorded validation/test metrics are from the available dataset split; no independently collected field-style evaluation set has been established. Quantization has not been completed.

Dataset licence/provenance must be verified and recorded before redistribution.

## Planned architecture (not implemented)

The following are roadmap items, not current capabilities:

- Web Worker for inference to keep the UI responsive.
- A validated confidence/abstention policy.
- Curated, expert-reviewed Odia and English advisory data.
- IndexedDB persistence and observation history.
- Optional background sync with an idempotent backend.
- Officer authentication and regional reporting.

Any future sync architecture must define consent, data minimization, retention, deletion, idempotency, retry/backoff and authorization before implementation. Avoid storing precise GPS or personal identifiers unless a separately reviewed requirement justifies it.

## Repository map

```text
client/
  public/
    icons/
    models/model.onnx
    ort/
    manifest.webmanifest
    sw.js
  src/
    app/
    hooks/
    ml/
    pwa/
ml/
  artifacts/
  config/
  tests/
  training/evaluation/export scripts (see actual repository layout)
```

Consult the live repository before assuming additional folders or services exist.

## Architectural invariants

1. The diagnosis path must not require a network request.
2. The model input/output names, tensor shapes and class ordering are a versioned contract.
3. Runtime/model assets required for offline inference must be locally available and cached.
4. UI confidence wording must not imply calibrated diagnostic probability.
5. Advisory content, when added, must be static and expert-reviewed; no free-form generated treatment advice.
6. Report measured field performance separately from clean validation/test metrics.
7. Future storage and sync must be privacy-preserving, idempotent and independently tested.
