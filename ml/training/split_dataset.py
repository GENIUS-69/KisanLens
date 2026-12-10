"""Create a reproducible, stratified train/validation/test split."""

import argparse
import csv
import json
import re
import shutil
from collections import Counter
from pathlib import Path

import yaml
from sklearn.model_selection import train_test_split


IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"
}

RANDOM_SEED = 42


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def load_class_folders(root: Path, config_path: Path):
    with config_path.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    class_items = config["classes"]
    directories = [p for p in root.iterdir() if p.is_dir()]

    resolved = []

    for item in class_items:
        aliases = {
            normalize(item["key"]),
            normalize(item["display_name"]),
        }

        aliases.update(
            normalize(alias)
            for alias in item.get("dataset_aliases", [])
        )

        matches = [
            folder for folder in directories
            if normalize(folder.name) in aliases
        ]

        if len(matches) != 1:
            raise ValueError(
                f"Expected exactly one folder for {item['key']}; "
                f"found {[p.name for p in matches]}"
            )

        resolved.append((item, matches[0]))

    return resolved


def main():
    parser = argparse.ArgumentParser(
        description="Create stratified dataset splits."
    )
    parser.add_argument("--root", required=True)
    parser.add_argument("--classes", default="ml/config/classes.yaml")
    parser.add_argument(
        "--output",
        default="ml/data/processed/splits_v1",
    )
    args = parser.parse_args()

    source_root = Path(args.root)
    output_root = Path(args.output)
    config_path = Path(args.classes)

    if not source_root.is_dir():
        raise FileNotFoundError(source_root)

    if output_root.exists() and any(output_root.iterdir()):
        raise FileExistsError(
            f"Output directory is not empty: {output_root}. "
            "Choose a new output directory rather than overwriting it."
        )

    class_folders = load_class_folders(source_root, config_path)

    manifest = []
    summary = {
        "random_seed": RANDOM_SEED,
        "ratios": {
            "train": 0.70,
            "val": 0.15,
            "test": 0.15,
        },
        "classes": {},
        "total_images": 0,
    }

    for item, folder in class_folders:
        images = sorted(
            p for p in folder.rglob("*")
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
        )

        if len(images) < 3:
            raise ValueError(
                f"Not enough images for class {item['key']}"
            )

        train_images, remaining = train_test_split(
            images,
            test_size=0.30,
            random_state=RANDOM_SEED,
            shuffle=True,
        )

        val_images, test_images = train_test_split(
            remaining,
            test_size=0.50,
            random_state=RANDOM_SEED,
            shuffle=True,
        )

        split_images = {
            "train": train_images,
            "val": val_images,
            "test": test_images,
        }

        class_counts = {}

        for split_name, selected_images in split_images.items():
            class_counts[split_name] = len(selected_images)

            for source in selected_images:
                relative = source.relative_to(folder)
                target = (
                    output_root
                    / split_name
                    / item["key"]
                    / relative
                )

                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)

                manifest.append({
                    "path": target.as_posix(),
                    "source": source.as_posix(),
                    "class_id": item["id"],
                    "class_key": item["key"],
                    "split": split_name,
                })

        summary["classes"][item["key"]] = {
            "total": len(images),
            **class_counts,
        }
        summary["total_images"] += len(images)

    output_root.mkdir(parents=True, exist_ok=True)

    manifest_path = output_root / "manifest.csv"
    with manifest_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "path", "source", "class_id",
                "class_key", "split",
            ],
        )
        writer.writeheader()
        writer.writerows(manifest)

    summary_path = output_root / "summary.json"
    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)

    print("\n========== SPLIT SUMMARY ==========")

    totals = Counter()

    for class_key, counts in summary["classes"].items():
        print(
            f"{class_key:30} "
            f"train={counts['train']:4} "
            f"val={counts['val']:4} "
            f"test={counts['test']:4} "
            f"total={counts['total']:4}"
        )

        for split_name in ("train", "val", "test"):
            totals[split_name] += counts[split_name]

    print("\nOverall:")
    print(f"Train: {totals['train']}")
    print(f"Validation: {totals['val']}")
    print(f"Test: {totals['test']}")
    print(f"Total: {sum(totals.values())}")
    print(f"\nManifest: {manifest_path}")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
PYcat > ml/training/split_dataset.py <<'PY'
"""Create a reproducible, stratified train/validation/test split."""

import argparse
import csv
import json
import re
import shutil
from collections import Counter
from pathlib import Path

import yaml
from sklearn.model_selection import train_test_split


IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"
}

RANDOM_SEED = 42


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def load_class_folders(root: Path, config_path: Path):
    with config_path.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    class_items = config["classes"]
    directories = [p for p in root.iterdir() if p.is_dir()]

    resolved = []

    for item in class_items:
        aliases = {
            normalize(item["key"]),
            normalize(item["display_name"]),
        }

        aliases.update(
            normalize(alias)
            for alias in item.get("dataset_aliases", [])
        )

        matches = [
            folder for folder in directories
            if normalize(folder.name) in aliases
        ]

        if len(matches) != 1:
            raise ValueError(
                f"Expected exactly one folder for {item['key']}; "
                f"found {[p.name for p in matches]}"
            )

        resolved.append((item, matches[0]))

    return resolved


def main():
    parser = argparse.ArgumentParser(
        description="Create stratified dataset splits."
    )
    parser.add_argument("--root", required=True)
    parser.add_argument("--classes", default="ml/config/classes.yaml")
    parser.add_argument(
        "--output",
        default="ml/data/processed/splits_v1",
    )
    args = parser.parse_args()

    source_root = Path(args.root)
    output_root = Path(args.output)
    config_path = Path(args.classes)

    if not source_root.is_dir():
        raise FileNotFoundError(source_root)

    if output_root.exists() and any(output_root.iterdir()):
        raise FileExistsError(
            f"Output directory is not empty: {output_root}. "
            "Choose a new output directory rather than overwriting it."
        )

    class_folders = load_class_folders(source_root, config_path)

    manifest = []
    summary = {
        "random_seed": RANDOM_SEED,
        "ratios": {
            "train": 0.70,
            "val": 0.15,
            "test": 0.15,
        },
        "classes": {},
        "total_images": 0,
    }

    for item, folder in class_folders:
        images = sorted(
            p for p in folder.rglob("*")
            if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
        )

        if len(images) < 3:
            raise ValueError(
                f"Not enough images for class {item['key']}"
            )

        train_images, remaining = train_test_split(
            images,
            test_size=0.30,
            random_state=RANDOM_SEED,
            shuffle=True,
        )

        val_images, test_images = train_test_split(
            remaining,
            test_size=0.50,
            random_state=RANDOM_SEED,
            shuffle=True,
        )

        split_images = {
            "train": train_images,
            "val": val_images,
            "test": test_images,
        }

        class_counts = {}

        for split_name, selected_images in split_images.items():
            class_counts[split_name] = len(selected_images)

            for source in selected_images:
                relative = source.relative_to(folder)
                target = (
                    output_root
                    / split_name
                    / item["key"]
                    / relative
                )

                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)

                manifest.append({
                    "path": target.as_posix(),
                    "source": source.as_posix(),
                    "class_id": item["id"],
                    "class_key": item["key"],
                    "split": split_name,
                })

        summary["classes"][item["key"]] = {
            "total": len(images),
            **class_counts,
        }
        summary["total_images"] += len(images)

    output_root.mkdir(parents=True, exist_ok=True)

    manifest_path = output_root / "manifest.csv"
    with manifest_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "path", "source", "class_id",
                "class_key", "split",
            ],
        )
        writer.writeheader()
        writer.writerows(manifest)

    summary_path = output_root / "summary.json"
    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)

    print("\n========== SPLIT SUMMARY ==========")

    totals = Counter()

    for class_key, counts in summary["classes"].items():
        print(
            f"{class_key:30} "
            f"train={counts['train']:4} "
            f"val={counts['val']:4} "
            f"test={counts['test']:4} "
            f"total={counts['total']:4}"
        )

        for split_name in ("train", "val", "test"):
            totals[split_name] += counts[split_name]

    print("\nOverall:")
    print(f"Train: {totals['train']}")
    print(f"Validation: {totals['val']}")
    print(f"Test: {totals['test']}")
    print(f"Total: {sum(totals.values())}")
    print(f"\nManifest: {manifest_path}")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
