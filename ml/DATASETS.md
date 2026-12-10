# KisanLens Dataset Register

## 1. Main Training Dataset

Name:
A Rice Leaf Disease Image Dataset for Multi-Class Disease Classification

Provider: Mendeley Data
Version: 1
Published: 29 September 2026
DOI: 10.17632/n8jpkpfz5p.1
URL: https://data.mendeley.com/datasets/n8jpkpfz5p/1
Licence: CC BY 4.0

Reported image count: 6,758

Selected target classes:
- Bacterial Leaf Blight
- Brown Spot
- Leaf Blast
- Rice Tungro
- Sheath Blight
- Healthy

Excluded classes:
- Rice Hispa
- Leaf Scald
- Neck Blast
- Narrow Brown Spot

Verification status: PENDING ARCHIVE AUDIT

Known metadata discrepancies:
- Description says nine categories but lists ten.
- Listed category counts total 6,712, not 6,758.
- Actual archive structure and image counts must be verified
  before dataset approval.

## 2. Independent Field Evaluation Dataset

Name:
RiceLeafDiseaseBD: A Field-Based Annotated Smartphone Image
Dataset of Healthy and Diseased Rice Leaves from Bangladesh

Provider: Mendeley Data
Version: 3
Published: 1 September 2026
DOI: 10.17632/86s4jzj2m4.3
URL: https://data.mendeley.com/datasets/86s4jzj2m4/3
Licence: CC BY 4.0

Reported image count: 9,769
Reported image resolution: 1024 x 1024

Classes:
- Healthy
- Blast
- Brown Spot
- Leaf Smut
- Rice Tungro
- Sheath Blight

Intended use: Independent external evaluation only.

Verification status: CANDIDATE - NOT DOWNLOADED

Limitations:
- Does not contain Bacterial Leaf Blight.
- Collected in Bangladesh, not Odisha.
- Archive, metadata, and image quality must be inspected.

Use Version 3, not earlier versions.

## 3. Odisha Field Evaluation Dataset

Status: NOT COLLECTED

Purpose:
Collect independent smartphone photographs under Odisha
field conditions, with verified labels and consent.

Do not mix these images into training or validation.

## 4. Licence and Attribution

Both candidate datasets specify Creative Commons Attribution
4.0 International (CC BY 4.0).

When using either dataset:
- Credit the dataset contributors.
- Include the dataset title and DOI.
- Link to the CC BY 4.0 licence.
- Describe modifications, filtering, resizing, or preprocessing.
- Do not imply dataset contributors endorse KisanLens.

Licence reference:
https://creativecommons.org/licenses/by/4.0/

## 5. Data Separation Policy

- Training data: main approved training dataset only.
- Validation data: split from approved training data.
- Test data: held-out split from approved training data.
- External evaluation: independent field dataset only.
- Odisha evaluation: independently collected field images.

Target internal split:
- Training: 70%
- Validation: 15%
- Test: 15%

Keep related images, duplicate images, and augmented versions
in the same split to prevent data leakage.

## 6. Approval Checklist

- [ ] Verify archive integrity.
- [ ] Inspect actual folder and class structure.
- [ ] Reconcile reported and actual image counts.
- [ ] Verify image labels and class mapping.
- [ ] Detect corrupt images.
- [ ] Detect exact and near-duplicate images.
- [ ] Review licence and attribution requirements.
- [ ] Approve dataset before training.
