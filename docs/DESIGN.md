# Design System

## Design goals

KisanLens is intended for outdoor use, often on basic Android phones and with unreliable connectivity. The interface should be readable in bright light, usable one-handed and understandable to people with varied digital literacy.

## Current interface

The current prototype includes:
- Odia-first welcome screen with English toggle.
- Online/offline status indicator.
- Image file picker with mobile camera capture hint and desktop file-selection fallback.
- Selected-image preview.
- Analyze action and progress state.
- Local inference result with disease label and model confidence score.
- Preliminary-screening disclaimer.
- Localized validation and inference error messages.

The current interface is a functional prototype, not the complete product screen set. It does not yet include history, advisory cards, low-confidence guidance, sync state or an officer dashboard.

## Language

- Default language: Odia.
- Alternate language: English.
- All user-facing diagnosis labels and operational messages should be translated.
- Use correct Odia glyph shaping and verify rendering on low-end Android devices.
- Disease IDs remain stable machine-readable English identifiers; translate only their display labels.

## Visual principles

- High contrast and uncluttered layout.
- Large touch targets (minimum target 48 × 48 CSS pixels where practical).
- Body text should generally be at least 16 px.
- Key result text should be prominent without overstating certainty.
- Use clear labels and text in addition to color for status.
- Keep layouts responsive from narrow phones to desktop.

## Status and feedback

- Online/offline status must include text and must not rely on color alone.
- Show a visible progress state while preprocessing/inference runs.
- Disable duplicate analyze actions while a request is running.
- Show a clear, localized error if image decoding, preprocessing or model inference fails.
- Do not expose raw runtime stack traces to farmers.
- Keep the screening disclaimer visible with every result.

## Result presentation and safety

- Label the percentage as **Model confidence score** (localized in Odia), not simply a probability or diagnostic certainty.
- Explain that the output is preliminary screening, not a confirmed diagnosis.
- Do not invent a low-confidence threshold. Add an abstention state only after selecting and validating a threshold on representative evaluation data.
- Future advisory content must be clearly separated from the model prediction and reviewed by an agricultural expert.

## Accessibility

- Associate file-picker labels with the input.
- Provide accessible names for language and action buttons.
- Announce status, loading and result changes using appropriate live regions.
- Ensure keyboard focus is visible.
- Verify contrast and touch target sizes.
- Test Odia screen-reader output where supported.

## Planned screens

1. **Capture/select:** image capture or file selection, framing guidance and retry.
2. **Result:** disease class, model score, screening disclaimer and (future) reviewed advisory.
3. **Uncertain result:** validated abstention message and retake/consult guidance.
4. **History (future):** saved observations with clear local/sync status.
5. **Officer dashboard (future):** regional summaries with filters and privacy safeguards.
