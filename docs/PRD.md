# Product Requirements Document

## Product

**KisanLens Edge** — an offline-first PWA prototype for preliminary screening of common paddy-leaf diseases.

## Problem

Farmers in rural Odisha may have weak or no connectivity, while many agricultural advisory tools depend on cloud access and do not prioritize Odia. A farmer who notices possible disease symptoms needs accessible, timely information in the field.

## Target users

1. **Farmers (primary):** paddy farmers using Android phones, including in areas with unreliable connectivity.
2. **Agriculture officers (future secondary):** officers who may use aggregated, privacy-preserving reports to understand regional disease patterns.

## Product goal

Provide an accessible, Odia-first tool that can screen a paddy-leaf photo on-device without requiring a network connection. Over time, add expert-reviewed advisory content and privacy-preserving reporting workflows. A model result must never be presented as a confirmed diagnosis.

## Current prototype scope

Implemented:
- React/Vite PWA shell, manifest, icons and service worker.
- Odia and English interface toggle.
- Online/offline status indicator.
- Image file selection and preview.
- On-device six-class ONNX inference through ONNX Runtime Web/WASM.
- Preliminary result, model confidence score and screening disclaimer.
- Offline operation after the app, runtime and model have been cached.

Not yet implemented:
- Independently field-validated diagnosis or calibrated confidence.
- Validated low-confidence abstention threshold.
- Expert-reviewed disease-specific advisory.
- Persistent observation history.
- Background synchronization or conflict resolution.
- Officer authentication, dashboard or heatmap.

## Model classes

The current classifier predicts one of six classes:

1. Bacterial Leaf Blight (`bacterial_leaf_blight`)
2. Brown Spot (`brown_spot`)
3. Leaf Blast (`leaf_blast`)
4. Rice Tungro (`tungro`)
5. Sheath Blight (`sheath_blight`)
6. Healthy (`healthy`)

The class order is part of the model/client contract and must not be changed without updating and testing all dependent artifacts.

## Functional requirements

### Diagnosis
- The user can select a leaf image from the device.
- The app preprocesses the image locally and invokes the local ONNX model.
- The result displays the predicted class and a clearly named model confidence score.
- The result includes a disclaimer that it is preliminary screening, not confirmed diagnosis.
- Diagnosis must not require a network request.

### Language and accessibility
- Odia is the default language.
- The user can switch between Odia and English.
- Labels, status, errors and result text should be localized.
- Controls must have accessible labels and visible loading/error states.

### Offline behaviour
- After successful first load/cache population, the app shell, runtime and model should remain available offline.
- A fresh page reload while offline must continue to support inference.
- If required assets are unavailable, the app must explain the failure and provide a retry path where possible.

## Safety and quality requirements

- Treat softmax output as a model score, not a calibrated probability.
- Do not claim field diagnostic accuracy until an independent field-image evaluation is complete.
- Establish a validated abstention policy before showing confident disease recommendations.
- Do not provide pesticide or treatment instructions without expert-reviewed advisory content.
- Verify dataset licensing and provenance before distributing model artifacts.
- Report overall and per-class metrics; report field-style performance separately.
- Measure model download size, load time and inference latency on representative low-end devices.

## Future scope

- Curated Odia/English advisory entries reviewed by an agricultural domain expert.
- Local observation history and export/deletion controls.
- Optional, consent-based, privacy-preserving synchronization.
- Officer-facing regional summaries with strict access control and data minimization.

## Out of scope for the current prototype

- LLM-generated agricultural advice.
- Pesticide marketplace or purchasing.
- Multiple crops.
- Payments.
- Weather and market-price integrations.
- Native mobile applications.

## Success criteria

The prototype milestone is successful when:
1. A user can load the PWA and run the classifier after switching the browser offline and reloading.
2. The app displays a localized result and the screening disclaimer.
3. Automated tests, typecheck and production build pass.

Release-level success additionally requires independent field validation, expert-reviewed advisory, measured performance on low-end Android devices, privacy review and operational testing of any future backend/sync features.
