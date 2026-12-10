# KisanLens Odisha Field Photography Checklist

## 1. Collection objective

Collect independent, real-world rice-leaf photographs from Odisha
to evaluate the KisanLens MobileNetV3-Small model.

These photographs must not come from the training, validation,
or test datasets.

## 2. Required classes

Collect photographs for all six classes:

- bacterial_leaf_blight
- brown_spot
- leaf_blast
- tungro
- sheath_blight
- healthy

## 3. Photography guidelines

For every photograph:

- Use the original camera photograph.
- Prefer natural lighting.
- Capture the entire affected leaf where possible.
- Include close-up photographs showing visible symptoms.
- Capture different leaf orientations and distances.
- Include different backgrounds and lighting conditions.
- Avoid excessive blur and out-of-focus images.
- Avoid screenshots, downloaded images, and edited photographs.
- Do not apply filters, sharpening, artificial colour changes,
  or AI enhancement.
- Keep the original image resolution.

## 4. Ground-truth verification

- Every image must have a verified class label.
- Record the person responsible for verification.
- Prefer verification by an agricultural expert or qualified
  plant pathologist.
- Do not guess a disease from appearance alone.
- Exclude uncertain, mixed-infection, or unverified samples.
- Do not label an image healthy merely because symptoms are unclear.

## 5. Metadata requirements

Every image requires a matching record in:

collection_metadata_template.csv

Required fields:

- filename
- class_key
- collection_date (YYYY-MM-DD)
- location
- capture_conditions
- camera_notes
- verified_by

Never use invented or placeholder metadata.

## 6. Privacy and permissions

- Obtain permission before photographing private property.
- Avoid identifiable people in photographs.
- Do not publish farmers' personal information.
- Obtain consent before recording personal details.

## 7. Image storage

Store images in their corresponding class folders:

ml/data/external_eval/odisha_field_v1/

Example:

odisha_field_v1/
  bacterial_leaf_blight/
  brown_spot/
  leaf_blast/
  tungro/
  sheath_blight/
  healthy/

Use unique filenames, for example:

BLB_001.jpg
BLB_002.jpg
BS_001.jpg
LB_001.jpg
TUNGRO_001.jpg
HEALTHY_001.jpg

## 8. Collection targets

Initial pilot target:

- 20 verified images per class.
- 120 images total.

This is a pilot target, not enough by itself to establish
production-level performance.

After the pilot, assess class coverage and image diversity
before expanding collection.

## 9. Evaluation integrity

- Never add field evaluation images to training data.
- Never tune the model using field evaluation results.
- Preserve original photographs.
- Record the collection version.
- Regenerate the manifest if images or metadata change.

## 10. Completion criteria

- [ ] All six classes represented.
- [ ] Images independently collected.
- [ ] Labels verified.
- [ ] Metadata completed for every image.
- [ ] No duplicate photographs.
- [ ] No corrupt images.
- [ ] Manifest generated successfully.
- [ ] Independent ONNX evaluation completed.
