import argparse
import json
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
import pandas as pd
import yaml

from PIL import Image
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from ml.eval.thresholds import evaluate_thresholds

from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
)


class TestDataset(Dataset):
    def __init__(self, dataframe, transform):
        self.df = dataframe.reset_index(drop=True)
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, index):
        row = self.df.iloc[index]
        path = Path.cwd() / row["path"]

        with Image.open(path) as image:
            image = self.transform(image.convert("RGB"))

        return image.numpy(), int(row["class_id"])


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate KisanLens ONNX model with optional CI thresholds."
    )
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument(
        "--data",
        type=Path,
        default=Path("ml/data/processed/splits_v1"),
    )
    parser.add_argument(
        "--classes",
        type=Path,
        default=Path("ml/config/classes.yaml"),
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--min-accuracy", type=float, default=None)
    parser.add_argument("--min-macro-f1", type=float, default=None)
    args = parser.parse_args()

    for name in ("min_accuracy", "min_macro_f1"):
        value = getattr(args, name)
        if value is not None and not 0.0 <= value <= 1.0:
            parser.error(f"--{name.replace('_', '-')} must be between 0 and 1.")

    if not args.model.is_file():
        parser.error(f"ONNX model not found: {args.model}")

    with open(args.classes, encoding="utf-8") as file:
        config = yaml.safe_load(file)

    classes = sorted(config["classes"], key=lambda x: x["id"])
    class_names = [item["key"] for item in classes]
    num_classes = len(classes)
    image_size = config["image_size"]

    manifest = pd.read_csv(args.data / "manifest.csv")
    test_df = manifest[manifest["split"] == "test"].copy()

    if test_df.empty:
        raise ValueError("Test split is empty.")

    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(image_size),
        transforms.ToTensor(),
        transforms.Normalize(
            [0.485, 0.456, 0.406],
            [0.229, 0.224, 0.225],
        ),
    ])

    dataset = TestDataset(test_df, transform)
    loader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    )

    session = ort.InferenceSession(
        str(args.model),
        providers=["CPUExecutionProvider"],
    )

    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name

    labels = []
    predictions = []

    for images, batch_labels in loader:
        logits = session.run(
            [output_name],
            {input_name: images.numpy().astype(np.float32)},
        )[0]

        predictions.extend(logits.argmax(axis=1).tolist())
        labels.extend(batch_labels.numpy().tolist())

    accuracy = accuracy_score(labels, predictions)

    precision, recall, f1, support = precision_recall_fscore_support(
        labels,
        predictions,
        labels=list(range(num_classes)),
        zero_division=0,
    )

    matrix = confusion_matrix(
        labels,
        predictions,
        labels=list(range(num_classes)),
    )

    macro_precision = float(np.mean(precision))
    macro_recall = float(np.mean(recall))
    macro_f1 = float(np.mean(f1))

    results = {
        "model": str(args.model),
        "test_images": len(test_df),
        "accuracy": float(accuracy),
        "macro_precision": macro_precision,
        "macro_recall": macro_recall,
        "macro_f1": macro_f1,
        "thresholds": {
            "min_accuracy": args.min_accuracy,
            "min_macro_f1": args.min_macro_f1,
        },
        "per_class": {},
        "confusion_matrix": matrix.tolist(),
    }

    for i, name in enumerate(class_names):
        results["per_class"][name] = {
            "precision": float(precision[i]),
            "recall": float(recall[i]),
            "f1": float(f1[i]),
            "support": int(support[i]),
        }

    args.output.mkdir(parents=True, exist_ok=True)

    with open(args.output / "evaluation.json", "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    pd.DataFrame(
        matrix,
        index=class_names,
        columns=class_names,
    ).to_csv(args.output / "confusion_matrix.csv")

    print("\n========== ONNX TEST EVALUATION ==========")
    print("Model:", args.model)
    print("Test images:", len(test_df))
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Macro precision: {macro_precision:.4f}")
    print(f"Macro recall: {macro_recall:.4f}")
    print(f"Macro F1: {macro_f1:.4f}")

    print("\nPer-class results:")
    for i, name in enumerate(class_names):
        print(
            f"{name:25s} "
            f"Precision={precision[i]:.4f} "
            f"Recall={recall[i]:.4f} "
            f"F1={f1[i]:.4f} "
            f"Support={support[i]}"
        )

    print("\nConfusion matrix:")
    print(matrix)
    print("\nResults saved to:", args.output)

    failures = evaluate_thresholds(
        accuracy=accuracy,
        macro_f1=macro_f1,
        min_accuracy=args.min_accuracy,
        min_macro_f1=args.min_macro_f1,
    )

    if failures:
        print("\nCI EVALUATION FAILED:")
        for failure in failures:
            print("-", failure)
        return 1

    if args.min_accuracy is not None or args.min_macro_f1 is not None:
        print("\nCI EVALUATION PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(main())
