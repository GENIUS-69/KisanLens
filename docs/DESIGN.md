# Design System

## Style
Simple, high-contrast, and forgiving. Built for outdoor use in bright sunlight, one-handed, by users who may have low digital literacy. Light theme by default (readable in sunlight); optional dark mode later.

## Typography
- Noto Sans Oriya (Odia text), Inter (English and numbers)
- Minimum body size 16px, key results 20px+
- Verify Odia conjuncts render correctly on low-end Android

## Colors
- Primary: #15803D (green)
- Background: #FFFFFF
- Surface: #F1F5F1
- Text: #0F172A
- Muted: #475569
- High confidence: #15803D
- Low confidence: #B45309
- Alert / disease detected: #B91C1C
- Offline indicator: #475569

## Buttons
- Primary: large, filled, minimum 48px tall (thumb friendly)
- Secondary: outline
- Destructive: red, used only for deleting local data, always with confirmation

## Cards
- Border radius: 12px
- 1px border, no heavy shadows

## Core Screens
1. **Capture**: full-screen camera with a framing guide; one big capture button
2. **Result**: disease name (Odia first), confidence meter, advisory text, "save" action
3. **Low confidence**: amber state, "not sure, consult your agriculture officer", retake tips
4. **History**: list of saved observations with a sync status icon
5. **Officer dashboard**: heatmap by block/district, filter by disease and date, report list

## Status Indicators
- Offline / online badge always visible
- Sync state per observation: pending, synced, failed (icon plus text, never color alone)

## UX Requirements
- Fully usable offline; clear message when a feature needs a connection
- Loading states: model loading on first run (show progress), inference in progress
- Empty states: no observations yet, no reports in this region
- Error states: camera permission denied, model failed to load, sync failed (with retry)
- Odia by default with an English toggle; icons accompany all key actions
- Accessible: large touch targets, labels, sufficient contrast, screen-reader friendly
- Responsive from 360px phones up to desktop (officer dashboard)
