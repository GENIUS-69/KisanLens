# Test Plan

## Test strategy

Keep software correctness, offline functionality and model quality as separate evidence categories:

1. **Automated software tests:** unit/component tests for client and ML code.
2. **Manual browser verification:** install/load and offline reload/inference checks.
3. **Model evaluation:** fixed validation/test datasets and, separately, an independent field-image set.
4. **Device/performance validation:** real Android devices and constrained network conditions.

Passing software tests does not establish field diagnostic accuracy.

## Current automated coverage

Most recently verified:

| Suite/check | Result |
|---|---:|
| Service worker tests | 6 passed |
| Image preprocessing tests | 6 passed |
| Inference service tests | 12 passed |
| Online-status hook tests | 3 passed |
| App tests | 8 passed |
| **Client total** | **35 passed** |
| ML tests | **19 passed** |
| TypeScript typecheck | Passed |
| Vite production build | Passed |

Commands from the repository root:

```bash
npm --prefix client run test -- --run
npm --prefix client run typecheck
npm --prefix client run build
```

ML tests in Git Bash on Windows:

```bash
source ml/.venv/Scripts/activate
python -m pytest ml/tests -q
```

## Browser inference checks

- Select a valid image and confirm the preview appears.
- Reject non-image files with a localized error.
- Confirm the analyze action enters a loading state and prevents duplicate clicks.
- Confirm preprocessing produces the expected tensor length: `3 × 224 × 224`.
- Confirm the model loads from `/models/model.onnx`.
- Confirm runtime files load from `/ort/`.
- Confirm the result class matches the model output class order.
- Confirm model confidence score is displayed with the preliminary-screening disclaimer.
- Confirm model load, decode and inference failures show a useful error.
- Confirm the app remains responsive during inference; repeat after implementing a Web Worker.

## PWA and offline checks

- Install/load the app while online.
- Allow the app shell, WASM runtime and model to be cached.
- Switch the browser to offline mode.
- Reload the page while offline.
- Select an image and run inference.
- Confirm there are no required network requests on the diagnosis path.
- Confirm online/offline status changes are reflected.
- Verify service-worker cache version updates do not accidentally delete the independent model cache.

A successful inference in an already-open tab is not sufficient; the fresh offline reload is required.

## Preprocessing parity

The browser uses Canvas resizing while the training pipeline uses Python/PIL transforms. Compare both paths on a fixed set of source images:

- Compare resized dimensions and crop coordinates.
- Compare RGB pixel values after resize/crop.
- Compare normalized tensors.
- Report maximum absolute error and mean absolute error.
- Define an acceptable tolerance based on measured behaviour.
- Check whether interpolation differences materially affect model logits and predictions.

Do not claim exact preprocessing parity until this test passes.

## Model quality gate

- Preserve a fixed, reproducible validation/test split.
- Prevent image or near-duplicate leakage across splits.
- Report accuracy, macro-F1, per-class precision/recall/F1 and confusion matrix.
- Report field-style performance separately from clean/curated images.
- Build an independent field-collected evaluation set before making field-accuracy claims.
- Evaluate confidence calibration and class-wise failure patterns.
- Select an abstention threshold using validation data, then assess it on held-out data.
- Keep dataset provenance and licence records with the model release.
- Compare quantized and FP32 models for size, latency and metric changes.

## Safety and UI checks

- Every result includes the preliminary-screening disclaimer.
- UI labels say “model confidence score,” not a calibrated disease probability.
- No unreviewed pesticide or treatment advice is displayed.
- Odia and English labels, errors and status text are checked.
- Keyboard access, focus visibility, screen-reader announcements, contrast and touch targets are checked.

## Future local storage and sync checks

When implemented:
- Saved observations survive reload and offline restart.
- History shows correct timestamps and status.
- Deletion requires confirmation and actually removes local data.
- Sync resumes after reconnecting.
- Replaying the same payload creates no duplicate records.
- Concurrent/offline edits do not silently lose data.
- EXIF is stripped before image upload.
- Retry/backoff does not block local diagnosis.
- Consent, retention and deletion requirements are enforced.

## Future officer workflow checks

When implemented:
- Invalid credentials are rejected.
- Unauthenticated requests to protected routes are rejected.
- Officers cannot access data outside their authorized region.
- Aggregations match deterministic fixtures.
- API input is validated and privacy constraints are enforced.

## Device and performance matrix

Test at minimum:
- 360 px wide phone viewport.
- Tablet-sized viewport.
- Desktop viewport.
- Low-end Android device with limited memory/CPU.
- Slow network for initial cache population.
- Airplane mode after cache population.

Record model download size, cold model-load time, warm inference latency, memory behaviour and any browser-specific failures.

## CI expectations

- Run all available automated suites on pushes and pull requests.
- Do not rely on live external services in unit tests.
- Verify the actual CI workflow before describing it as active.
- Keep field evaluation and device testing as explicit release gates; they are not replaced by unit tests.
