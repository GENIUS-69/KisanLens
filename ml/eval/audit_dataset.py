"""Audit a class-folder image dataset before model training."""

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml
from PIL import Image

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp",
    ".webp", ".tif", ".tiff",
}


def normalize_name(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())


def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def load_classes(config_path):
    with config_path.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    classes = config["classes"]

    if len(classes) != config["num_classes"]:
        raise ValueError("Configured class count does not match classes list.")

    return classes


def audit_dataset(root, classes):
    if not root.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {root}")

    aliases = {}

    for item in classes:
        names = [
            item["key"],
            item["display_name"],
            *item.get("dataset_aliases", []),
        ]

        for name in names:
            aliases[normalize_name(name)] = item

    class_images = defaultdict(list)

    for directory in root.rglob("*"):
        if not directory.is_dir():
            continue

        class_info = aliases.get(normalize_name(directory.name))

        if class_info is None:
            continue

        for image_path in directory.rglob("*"):
            if (
                image_path.is_file()
                and image_path.suffix.lower() in IMAGE_EXTENSIONS
            ):
                class_images[class_info["key"]].append(image_path)

    results = {}
    corrupt_images = []
    duplicate_images = []
    hashes = {}

    for item in classes:
        class_key = item["key"]
        paths = sorted(set(class_images[class_key]))

        valid_count = 0
        corrupt_count = 0

        for path in paths:
            relative_path = str(path.relative_to(root))

            try:
                with Image.open(path) as image:
                    image.verify()

                file_hash = sha256_file(path)
                valid_count += 1

                if file_hash in hashes:
                    first_class, first_path = hashes[file_hash]

                    duplicate_images.append({
                        "sha256": file_hash,
                        "first_class": first_class,
                        "first_path": first_path,
                        "duplicate_class": class_key,
                        "duplicate_path": relative_path,
                        "cross_class": first_class != class_key,
                    })
                else:
                    hashes[file_hash] = (class_key, relative_path)

            except (OSError, ValueError) as error:
                corrupt_count += 1
                corrupt_images.append({
                    "class": class_key,
                    "path": relative_path,
                    "error": str(error),
                })

        results[class_key] = {
            "display_name": item["display_name"],
            "total_images": len(paths),
            "valid_images": valid_count,
            "corrupt_images": corrupt_count,
        }

    missing_classes = [
        item["key"]
        for item in classes
        if results[item["key"]]["valid_images"] == 0
    ]

    return {
        "dataset_root": str(root),
        "num_classes_expected": len(classes),
        "classes": results,
        "total_images": sum(
            item["total_images"] for item in results.values()
        ),
        "total_valid_images": sum(
            item["valid_images"] for item in results.values()
        ),
        "total_corrupt_images": len(corrupt_images),
        "total_duplicate_images": len(duplicate_images),
        "cross_class_duplicates": sum(
            item["cross_class"] for item in duplicate_images
        ),
        "missing_classes": missing_classes,
        "corrupt_image_details": corrupt_images,
        "duplicate_image_details": duplicate_images,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Audit a paddy disease image dataset."
    )

    parser.add_argument(
        "--root",
        type=Path,
        required=True,
        help="Extracted dataset directory.",
    )

    parser.add_argument(
        "--classes",
        type=Path,
        default=Path("ml/config/classes.yaml"),
        help="Class configuration YAML.",
    )

    parser.add_argument(
        "--report",
        type=Path,
        default=Path("ml/data/processed/dataset_audit.json"),
        help="Output JSON report path.",
    )

    args = parser.parse_args()

    try:
        classes = load_classes(args.classes)
        report = audit_dataset(args.root, classes)

        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )

        print("\n========== DATASET AUDIT ==========")
        print(f"Dataset: {args.root}")
        print(f"Expected classes: {report['num_classes_expected']}")
        print(f"Total images: {report['total_images']}")
        print(f"Valid images: {report['total_valid_images']}")
        print(f"Corrupt images: {report['total_corrupt_images']}")
        print(f"Duplicates: {report['total_duplicate_images']}")
        print(f"Cross-class duplicates: {report['cross_class_duplicates']}")

        print("\nClass distribution:")

        for key, item in report["classes"].items():
            print(
                f"  {key}: {item['valid_images']} valid, "
                f"{item['corrupt_images']} corrupt"
            )

        print("\nMissing classes:", report["missing_classes"])
        print(f"\nJSON report saved to: {args.report}")

        if report["missing_classes"] or report["total_corrupt_images"]:
            print("\nAUDIT FAILED: Fix missing classes or corrupt images.")
            return 1

        if report["cross_class_duplicates"]:
            print("\nWARNING: Cross-class duplicates require manual review.")

        print("\nAUDIT PASSED: Basic image integrity checks completed.")
        return 0

    except (OSError, ValueError, KeyError, yaml.YAMLError) as error:
        print(f"Audit error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
