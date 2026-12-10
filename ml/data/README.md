# ML Dataset Storage

Dataset files are kept outside Git.

Directory structure:

- raw/          Original downloaded datasets.
- processed/    Validated and preprocessed images.
- external_eval/ Independent field-style evaluation images.

Do not commit raw image datasets, processed datasets or
external evaluation images to the Git repository.

Dataset sources, licences and attribution requirements are
documented in `ml/DATASETS.md`.
