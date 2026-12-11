# Development Rules

## General

- Use TypeScript for client code and follow the existing repository conventions.
- Inspect the current implementation before adding or replacing functionality.
- Keep changes focused; do not modify unrelated files.
- For broad changes, write a short plan and identify affected files before editing.
- Update documentation when implementation, commands, model contracts or project status changes.

## Documentation accuracy

- Clearly distinguish implemented, manually verified, tested and planned capabilities.
- Do not describe roadmap items as working features.
- Do not claim field accuracy based only on a clean dataset validation/test split.
- Record model/runtime versions, asset paths, checksums and class order when they change.
- Preserve user changes in unrelated documentation or source files unless the task explicitly includes them.

## Offline-first behaviour

- The diagnosis path must not depend on network access.
- Required app, model and runtime assets must be available locally after cache population.
- Test offline operation after a fresh page reload, not only in an already-open tab.
- Treat app-shell and model cache versioning deliberately.
- Any future online-only feature must communicate its connectivity requirement and must not block local diagnosis.

## Model and preprocessing safety

- Keep training and browser preprocessing contracts aligned.
- Validate tensor dimensions, type and finite values before inference.
- Validate model output names, type, shape and finite values.
- Keep the six-class ordering synchronized across training config, export, client and tests.
- Do not overwrite a released model in place; version model assets and record checksums.
- Compare browser preprocessing numerically with the training pipeline before claiming parity.
- Treat softmax output as a model score unless calibration has been demonstrated.
- Do not select an abstention threshold without evaluation on representative data.
- Verify dataset licence and provenance before redistribution.

## Agricultural safety

- Display the preliminary-screening disclaimer with results.
- Do not present a model prediction as a confirmed diagnosis.
- Do not provide unreviewed pesticide or treatment instructions.
- Advisory content must be curated and reviewed by a qualified agricultural expert.
- Report field-style evaluation separately and honestly.

## UI

- Odia is the default language; maintain the English alternative.
- Localize all user-visible labels, errors and status messages.
- Every asynchronous interaction needs loading and error feedback.
- Avoid color-only status communication.
- Maintain accessible labels, focus behaviour and touch targets.

## Privacy and security

- Collect the minimum data needed for a stated purpose.
- Do not collect precise GPS, names or phone numbers by default.
- Obtain informed consent before any future upload or synchronization.
- Strip image metadata such as EXIF before any future image upload.
- Never expose secrets in client code.
- Validate all server-side input and authorize every protected route.
- Define retention and deletion behaviour before adding remote reporting.

## Testing

- Add or update tests with each feature.
- Do not make unit tests depend on live external services.
- Run client tests, typecheck and production build after client changes.
- Run the ML test suite after changes to training, evaluation or model code.
- Test service-worker cache behaviour and offline reloads.
- Keep test results distinct from field validation evidence.
- CI should run the available automated suites on pushes and pull requests; verify the actual workflow before claiming CI coverage.

## Git

- Use small, focused commits with descriptive messages.
- Stage only files relevant to the task.
- Inspect `git diff --cached` before committing.
- Never include unrelated user modifications in a commit.
- Do not push unless explicitly requested.
