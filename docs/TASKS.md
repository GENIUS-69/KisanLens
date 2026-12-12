# Project Tasks

This roadmap reflects the implementation status known on 2026-12-11. A checked item means it is implemented or verified to the extent stated; it does not imply release readiness or field validation.

## Phase 1: Foundation

- [x] Initialize client/server/ML project structure.
- [x] Configure core TypeScript, Vite, Tailwind and formatting/lint tooling.
- [x] Configure client Vitest and React Testing Library.
- [x] Configure server test tooling.
- [x] Verify GitHub Actions workflow runs all relevant suites on push and pull request.
- [x] Verify `server/.env.example` and environment-variable documentation.
- [x] Initialize Git repository and main branch.

## Phase 2: Model and evaluation

- [x] Select six paddy disease/healthy classes and define stable class order.
- [x] Train MobileNetV3-Small classifier.
- [x] Add model training/evaluation pipeline and automated ML tests.
- [x] Export FP32 ONNX model and verify export parity.
- [x] Add evaluation script with configurable accuracy and macro-F1 thresholds.
- [ ] Record and verify dataset licence and provenance before redistribution.
- [ ] Build an independent held-out field-style image set.
- [ ] Report per-class precision, recall, F1 and confusion matrix on representative field images.
- [ ] Quantize the model and compare size, latency and quality against FP32.
- [ ] Reassess thresholds using independent representative data.

## Phase 3: PWA shell

- [x] Add web app manifest and application icons.
- [x] Add service worker app-shell caching and offline navigation fallback.
- [x] Add separate model cache.
- [x] Add online/offline indicator.
- [x] Add Odia/English toggle.
- [x] Add tests for service-worker caching and language/application behaviour.
- [x] Manually verify app-shell and model availability offline after reload.

## Phase 4: Browser-based diagnosis

- [x] Add ONNX Runtime Web WASM dependency and local runtime assets.
- [x] Configure local WASM runtime paths.
- [x] Add image upload and preview.
- [x] Add browser image preprocessing to 224 × 224 NCHW float32 tensor.
- [x] Add local ONNX inference with input/output validation and stable softmax.
- [x] Display disease class, model confidence score and preliminary-screening disclaimer.
- [x] Add localized progress, validation and error messages.
- [x] Add unit tests for inference and preprocessing.
- [x] Verify online browser inference.
- [x] Verify offline inference after a fresh page reload.
- [x] Move inference into a Web Worker and add automated worker-client tests.
- [ ] Verify UI responsiveness in a real browser (not yet benchmarked).
- [ ] Compare browser Canvas preprocessing numerically with the Python/PIL training transform; crop rounding is corrected, but resampling differences remain.
- [ ] Define and validate a low-confidence abstention policy; do not use an arbitrary threshold.
- [ ] Add expert-reviewed Odia/English advisory content.
- [ ] Evaluate load time and inference latency on low-end Android devices.

## Phase 5: Local storage and history

- [ ] Define observation schema and data-minimization requirements.
- [ ] Implement local persistence (choose and document the storage library).
- [ ] Save prediction, timestamp and optional user-approved context.
- [ ] Build observation history and detail view.
- [ ] Add retention, export and deletion controls.
- [ ] Test persistence across reloads and offline use.

## Phase 6: Synchronization (only after privacy design)

- [ ] Define consent, payload, retention and deletion requirements.
- [ ] Design idempotent sync identifiers and conflict behaviour.
- [ ] Implement retry/backoff and resumable uploads.
- [ ] Strip EXIF from images before upload.
- [ ] Add server-side validation and authorization.
- [ ] Test replay, duplicate prevention, offline edits and reconnect behaviour.

## Phase 7: Officer workflows

- [ ] Define officer roles, region boundaries and data access policy.
- [ ] Implement officer authentication and protected routes.
- [ ] Implement aggregation by approved geographic level, disease and date.
- [ ] Build dashboard, filters and report list.
- [ ] Add authorization, privacy and aggregation tests.

## Phase 8: Hardening and validation

- [ ] Obtain agricultural expert review of advisory content.
- [ ] Evaluate on independent field-collected images.
- [ ] Publish overall and per-class metrics, including field subset results.
- [ ] Test on low-end Android devices and constrained networks.
- [ ] Measure model download, model load and inference latency.
- [ ] Complete accessibility and localization review.
- [ ] Complete privacy/security review for any stored or synced data.
- [ ] Verify model and dataset redistribution rights.

## Phase 9: Release and deployment

- [ ] Define deployment architecture and environment configuration.
- [ ] Deploy the PWA and any approved backend services.
- [ ] Configure immutable/versioned model delivery.
- [ ] Verify CI and release checks on the target branch.
- [ ] Record an end-to-end demo including airplane-mode inference.
- [ ] Publish limitations, model evaluation results and support guidance.

## Current verification snapshot

- Client tests: 35 passed.
- ML tests: 19 passed.
- TypeScript typecheck: passed.
- Client production build: passed.
- Online inference: manually verified.
- Offline inference after page reload: manually verified.

Field-image validation, confidence calibration, quantization and release readiness remain outstanding.
