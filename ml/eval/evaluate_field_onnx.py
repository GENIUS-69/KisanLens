"""Evaluate the KisanLens ONNX model on independent field images."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
import yaml
from PIL import Image, UnidentifiedImageError
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)


from ml.eval.thresholds import evaluate_thresholds


def load_classes(path):
    config = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    classes = sorted(config["classes"], key=lambda item: item["id"])

    ids = [item["id"] for item in classes]
    if ids != list(range(len(classes))):
        raise ValueError("Class IDs must be consecutive, starting at zero.")

    return classes



def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest(path, classes):
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(f"Manifest not found: {path}")

    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError("Field manifest contains no images.")

    required = {"path", "class_id", "class_key", "sha256"}
    if not required.issubset(rows[0]):
        raise ValueError("Manifest is missing required columns.")

    root = Path.cwd()
    class_by_key = {item["key"]: item for item in classes}
    seen_hashes = set()
    samples = []

    for row in rows:
        key = row["class_key"]

        if key not in class_by_key:
            raise ValueError(f"Unknown class in manifest: {key}")

        item = class_by_key[key]

        if int(row["class_id"]) != item["id"]:
            raise ValueError(f"Class ID mismatch for {row['path']}")

        digest = row["sha256"]
        if digest in seen_hashes:
            raise ValueError(f"Duplicate image hash: {digest}")
        seen_hashes.add(digest)

        image_path = Path(row["path"])
        if not image_path.is_absolute():
            image_path = root / image_path

        if not image_path.is_file():
            raise FileNotFoundError(f"Image not found: {image_path}")

        try:
            with Image.open(image_path) as image:
                image.verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError(f"Invalid image: {image_path}") from exc

        actual_digest = sha256_file(image_path)
        if actual_digest != digest:
            raise ValueError(
                f"SHA-256 mismatch for {image_path}: "
                "image differs from the manifest"
            )

        samples.append((image_path, item["id"], key))

    return samples


def main():
    from torchvision import transforms

    parser = argparse.ArgumentParser(
        description="Evaluate ONNX model on independent field images."
    )
    parser.add_argument(
        "--model",
        default="ml/artifacts/mobilenetv3_small_colab/model.onnx",
    )
    parser.add_argument(
        "--manifest",
        default="ml/data/external_eval/odisha_field_v1/manifest.csv",
    )
    parser.add_argument(
        "--classes",
        default="ml/config/classes.yaml",
    )
    parser.add_argument(
        "--output",
        default="ml/artifacts/evaluation_field",
    )
    parser.add_argument("--min-accuracy", type=float, default=None)
    parser.add_argument("--min-macro-f1", type=float, default=None)
    args = parser.parse_args()

    classes = load_classes(args.classes)
    samples = load_manifest(args.manifest, classes)

    transform = transforms.Compose(
        [
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ]
    )

    session = ort.InferenceSession(
        args.model,
        providers=["CPUExecutionProvider"],
    )

    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name

    y_true = []
    y_pred = []

    for image_path, class_id, _ in samples:
        with Image.open(image_path) as image:
            tensor = transform(image.convert("RGB"))

        batch = tensor.unsqueeze(0).numpy().astype(np.float32)
        logits = session.run(
            [output_name],
            {input_name: batch},
        )[0]

        y_true.append(class_id)
        y_pred.append(int(np.argmax(logits, axis=1)[0]))

    labels = [item["id"] for item in classes]
    names = [item["key"] for item in classes]

    accuracy = float(accuracy_score(y_true, y_pred))

    precision, recall, f1, support = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=labels,
        zero_division=0,
    )

    macro_precision = float(np.mean(precision))
    macro_recall = float(np.mean(recall))
    macro_f1 = float(np.mean(f1))

    matrix = confusion_matrix(y_true, y_pred, labels=labels)

    report = classification_report(
        y_true,
        y_pred,
        labels=labels,
        target_names=names,
        output_dict=True,
        zero_division=0,
    )

    result = {
        "model": str(args.model),
        "manifest": str(args.manifest),
        "evaluation_images": len(samples),
        "accuracy": accuracy,
        "macro_precision": macro_precision,
        "macro_recall": macro_recall,
        "macro_f1": macro_f1,
        "classes": {
            name: {
                "precision": float(precision[i]),
                "recall": float(recall[i]),
                "f1": float(f1[i]),
                "support": int(support[i]),
            }
            for i, name in enumerate(names)
        },
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "confusion_matrix_labels": names,
    }

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    (output_dir / "evaluation.json").write_text(
        json.dumps(result, indent=2),
        encoding="utf-8",
    )

    with (output_dir / "confusion_matrix.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["actual/predicted", *names])

        for name, values in zip(names, matrix.tolist()):
            writer.writerow([name, *values])

    print(f"Evaluation images: {len(samples)}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Macro precision: {macro_precision:.4f}")
    print(f"Macro recall: {macro_recall:.4f}")
    print(f"Macro F1: {macro_f1:.4f}")

    print("\nPer-class results:")
    for name in names:
        metrics = result["classes"][name]
        print(
            f"{name:24s} "
            f"P={metrics['precision']:.4f} "
            f"R={metrics['recall']:.4f} "
            f"F1={metrics['f1']:.4f} "
            f"Support={metrics['support']}"
        )

    failures = evaluate_thresholds(
        accuracy=accuracy,
        macro_f1=macro_f1,
        min_accuracy=args.min_accuracy,
        min_macro_f1=args.min_macro_f1,
    )

    print(f"\nResults saved to: {output_dir}")

    if failures:
        print("\nFIELD EVALUATION FAILED")
        for failure in failures:
            print(f"- {failure}")
        raise SystemExit(1)

    print("\nFIELD EVALUATION PASSED")


if __name__ == "__main__":
    main()
