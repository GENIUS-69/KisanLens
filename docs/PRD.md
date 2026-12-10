# Product Requirements Document

## Product
KisanLens Edge

## Problem
Farmers in rural Odisha often have weak or no connectivity, and most agri-advisory apps are cloud-only and English or Hindi first. A farmer who spots a disease on a paddy leaf cannot get a timely answer in their own language. By the time a signal returns, the damage is done. Agriculture officers also lack early visibility into where diseases are spreading.

## Target Users
1. **Farmers** (primary): smallholder paddy farmers with a basic Android phone and unreliable internet.
2. **Agriculture officers** (secondary): district/block officers who need a regional view of disease reports.

## Goal
Build an offline-first PWA that diagnoses common paddy diseases from a leaf photo entirely on the device, shows verified advisory in Odia, and syncs anonymised reports to the cloud when a connection is available, so officers get an early-warning heatmap.

## Core Features
1. On-device disease detection (no network needed)
2. Curated, verified Odia advisory content (no free-form LLM generation)
3. Offline-first local storage of observations
4. Automatic background sync with conflict-free merging (CRDT)
5. Confidence display with a "low confidence, consult an officer" fallback
6. Officer dashboard: regional disease heatmap and report list
7. Authentication for officers (farmers can use the app without an account)

## MVP
- Installable PWA that works fully offline after first load
- One crop (paddy) and 5-6 common diseases
- Camera/photo capture, on-device inference, result with confidence score
- Odia advisory text for each disease (plus English toggle)
- Local history of past observations
- Sync to backend when online
- Officer login and a basic heatmap/list view

## Out of Scope (v1)
- Voice input and speech recognition
- Multiple crops
- LLM-generated advice (advisory content is curated only)
- Pesticide purchase or marketplace features
- Native mobile apps
- Weather and market price integrations
- Payments

## Success Criteria
A user should be able to:
1. Install the PWA and use it with airplane mode on
2. Photograph a leaf and get a diagnosis with a confidence score in under 3 seconds on a mid-range phone
3. Read the advisory in Odia
4. See low-confidence results flagged with a consult-an-officer message instead of a forced answer
5. Have offline observations appear on the officer dashboard after reconnecting, without duplicates or lost data
6. (Officer) Log in and see reports aggregated by block/district

## Quality Targets
- Report real measured accuracy on field-style photos, not only clean dataset images
- Model size small enough to cache on first load (target under 15 MB)

## Risks
- Real-field accuracy is lower than clean-dataset accuracy: mitigate with confidence thresholds and honest reporting
- Dataset licence must be verified before shipping
- Wrong advice can cause harm: advisory content must be reviewed by a domain expert before release
