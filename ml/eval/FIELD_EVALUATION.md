# KisanLens Odisha Field Evaluation

## Dataset location

Place independently collected, real-world field photographs in:

ml/data/external_eval/odisha_field_v1/

## Class directories

- bacterial_leaf_blight
- brown_spot
- leaf_blast
- tungro
- sheath_blight
- healthy

## Collection rules

1. Use independently collected field photographs.
2. Do not copy images from the training, validation, or test datasets.
3. Include varied lighting, backgrounds, camera distances, and leaf orientations.
4. Use only images with verified ground-truth labels.
5. Keep uncertain or unverified images out of the evaluation set.
6. Preserve original photographs; do not artificially improve or alter them.
7. Record collection location, date, and capture conditions for every image.
8. Obtain appropriate permission before photographing identifiable people or private property.

## Image metadata

Complete this CSV for every collected image:

ml/data/external_eval/odisha_field_v1/collection_metadata_template.csv

Required columns:

- filename: Exact image filename, including extension.
- class_key: One of the six class directory names.
- collection_date: Date in YYYY-MM-DD format.
- location: Collection location.
- capture_conditions: Lighting and relevant field conditions.
- camera_notes: Camera or mobile device notes (may be blank).
- verified_by: Person responsible for verifying the ground-truth label.

Every image must have exactly one matching metadata record. Filenames must be unique within each class. Do not invent metadata or use placeholder values for uncollected images.

## Build the evaluation manifest

After collecting images and completing their metadata, activate the ML environment and run:

```bash
source ml/.venv/Scripts/activate

python -m ml.eval.build_field_manifest \
  --data ml/data/external_eval/odisha_field_v1 \
  --metadata ml/data/external_eval/odisha_field_v1/collection_metadata_template.csv \
  --output ml/data/external_eval/odisha_field_v1/manifest.csv
```

## Evaluation policy

- This dataset is exclusively for independent evaluation.
- Never use these images for training or model selection.
- Keep the six classes consistent with ml/config/classes.yaml.
- Report per-class precision, recall, F1, support, overall accuracy,
  macro-F1, and confusion matrix.
- Record the dataset version and image count with every evaluation.
- If images or metadata change, regenerate the manifest.

## Current status

Dataset structure created. No field images have been collected yet.
