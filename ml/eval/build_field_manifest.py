"""Build a provenance-checked manifest for independent field images."""

import argparse
import csv
import hashlib
from datetime import date
from pathlib import Path

import yaml
from PIL import Image, UnidentifiedImageError


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

FIELDS = [
    "path",
    "filename",
    "class_id",
    "class_key",
    "sha256",
    "collection_date",
    "location",
    "capture_conditions",
    "camera_notes",
    "verified_by",
]

METADATA_FIELDS = {
    "filename",
    "class_key",
    "collection_date",
    "location",
    "capture_conditions",
    "camera_notes",
    "verified_by",
}


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_metadata(path):
    metadata = {}

    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames or not METADATA_FIELDS.issubset(
            reader.fieldnames
        ):
            raise ValueError("Metadata CSV is missing required columns.")

        for line_number, row in enumerate(reader, start=2):
            key = (row["class_key"].strip(), row["filename"].strip())

            if not all(key):
                raise ValueError(
                    f"Missing class_key or filename at metadata line "
                    f"{line_number}."
                )

            if key in metadata:
                raise ValueError(f"Duplicate metadata record: {key}")

            try:
                parsed_date = date.fromisoformat(
                    row["collection_date"].strip()
                )
            except ValueError as exc:
                raise ValueError(
                    f"Invalid collection date at metadata line "
                    f"{line_number}."
                ) from exc

            if not row["location"].strip():
                raise ValueError(f"Missing location at line {line_number}.")

            if not row["capture_conditions"].strip():
                raise ValueError(
                    f"Missing capture conditions at line {line_number}."
                )

            if not row["verified_by"].strip():
                raise ValueError(
                    f"Missing ground-truth verifier at line {line_number}."
                )

            row["collection_date"] = parsed_date.isoformat()

            for field in METADATA_FIELDS:
                row[field] = row[field].strip()

            metadata[key] = row

    if not metadata:
        raise ValueError("Metadata CSV contains no completed records.")

    return metadata


def main():
    parser = argparse.ArgumentParser(
        description="Build an independent field-image manifest."
    )
    parser.add_argument(
        "--data",
        default="ml/data/external_eval/odisha_field_v1",
    )
    parser.add_argument(
        "--classes",
        default="ml/config/classes.yaml",
    )
    parser.add_argument(
        "--metadata",
        default=(
            "ml/data/external_eval/odisha_field_v1/"
            "collection_metadata_template.csv"
        ),
    )
    parser.add_argument(
        "--output",
        default="ml/data/external_eval/odisha_field_v1/manifest.csv",
    )
    args = parser.parse_args()

    root = Path(args.data)
    output = Path(args.output)

    if not root.is_dir():
        parser.error(f"Dataset directory not found: {root}")

    config = yaml.safe_load(
        Path(args.classes).read_text(encoding="utf-8")
    )
    classes = config["classes"]
    metadata = load_metadata(args.metadata)

    rows = []
    errors = []
    seen_hashes = {}
    used_metadata = set()

    for item in classes:
        class_key = item["key"]
        class_dir = root / class_key

        if not class_dir.is_dir():
            errors.append(f"Missing class directory: {class_dir}")
            continue

        for image_path in sorted(class_dir.rglob("*")):
            if not image_path.is_file():
                continue

            if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue

            metadata_key = (class_key, image_path.name)
            record = metadata.get(metadata_key)

            if record is None:
                errors.append(
                    f"Missing metadata for image: {metadata_key}"
                )
                continue

            used_metadata.add(metadata_key)

            try:
                with Image.open(image_path) as image:
                    image.verify()

                digest = sha256_file(image_path)

                if digest in seen_hashes:
                    errors.append(
                        f"Duplicate image: {image_path} matches "
                        f"{seen_hashes[digest]}"
                    )
                    continue

                seen_hashes[digest] = image_path

                rows.append(
                    {
                        "path": image_path.as_posix(),
                        "filename": image_path.name,
                        "class_id": item["id"],
                        "class_key": class_key,
                        "sha256": digest,
                        "collection_date": record["collection_date"],
                        "location": record["location"],
                        "capture_conditions": record["capture_conditions"],
                        "camera_notes": record["camera_notes"],
                        "verified_by": record["verified_by"],
                    }
                )

            except (UnidentifiedImageError, OSError, ValueError) as exc:
                errors.append(f"Invalid image: {image_path}: {exc}")

    unused_metadata = set(metadata) - used_metadata

    for key in sorted(unused_metadata):
        errors.append(f"Metadata has no matching image: {key}")

    if not rows:
        errors.append("No valid field images found.")

    if errors:
        print("FIELD MANIFEST VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Manifest: {output}")
    print(f"Valid images: {len(rows)}")

    for item in classes:
        count = sum(row["class_key"] == item["key"] for row in rows)
        print(f"{item['key']}: {count}")


if __name__ == "__main__":
    main()
