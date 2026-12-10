import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml

from PIL import Image
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix,
)


IMAGE_SIZE = 224
PROJECT_ROOT = Path.cwd()


class PaddyTestDataset(Dataset):
    def __init__(self, dataframe, transform):
        self.df = dataframe.reset_index(drop=True)
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, index):
        row = self.df.iloc[index]
        image_path = PROJECT_ROOT / row["path"]

        with Image.open(image_path) as image:
            image = image.convert("RGB")
            image = self.transform(image)

        return image, int(row["class_id"])


def load_checkpoint(path, device):
    checkpoint = torch.load(
        path,
        map_location=device,
        weights_only=True
    )

    if isinstance(checkpoint, dict):
        for key in ("model_state_dict", "state_dict"):
            if key in checkpoint:
                return checkpoint[key]

    return checkpoint


def evaluate(args):
    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    with open(args.classes, encoding="utf-8") as file:
        config = yaml.safe_load(file)

    classes = sorted(config["classes"], key=lambda item: item["id"])
    class_names = [item["key"] for item in classes]
    num_classes = len(classes)

    if config["image_size"] != IMAGE_SIZE:
        raise ValueError("Unexpected image size in class configuration.")

    manifest = pd.read_csv(args.data / "manifest.csv")
    test_df = manifest[manifest["split"] == "test"].copy()

    if test_df.empty:
        raise ValueError("Test split is empty.")

    if not set(test_df["class_id"]).issubset(set(range(num_classes))):
        raise ValueError("Invalid class IDs found in test manifest.")

    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(IMAGE_SIZE),
        transforms.ToTensor(),
        transforms.Normalize(
            [0.485, 0.456, 0.406],
            [0.229, 0.224, 0.225]
        ),
    ])

    dataset = PaddyTestDataset(test_df, transform)

    loader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    )

    model = models.mobilenet_v3_small(weights=None)
    model.classifier[3] = torch.nn.Linear(
        model.classifier[3].in_features,
        num_classes,
    )

    state_dict = load_checkpoint(args.checkpoint, device)
    model.load_state_dict(state_dict, strict=True)
    model = model.to(device)
    model.eval()

    all_labels = []
    all_predictions = []

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            outputs = model(images)
            predictions = outputs.argmax(dim=1)

            all_labels.extend(labels.numpy().tolist())
            all_predictions.extend(predictions.cpu().numpy().tolist())

    accuracy = accuracy_score(all_labels, all_predictions)

    precision, recall, f1, support = precision_recall_fscore_support(
        all_labels,
        all_predictions,
        labels=list(range(num_classes)),
        zero_division=0,
    )

    matrix = confusion_matrix(
        all_labels,
        all_predictions,
        labels=list(range(num_classes)),
    )

    report = classification_report(
        all_labels,
        all_predictions,
        labels=list(range(num_classes)),
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )

    results = {
        "checkpoint": str(args.checkpoint),
        "test_images": len(test_df),
        "device": str(device),
        "accuracy": float(accuracy),
        "macro_precision": float(np.mean(precision)),
        "macro_recall": float(np.mean(recall)),
        "macro_f1": float(np.mean(f1)),
        "per_class": {},
        "confusion_matrix": matrix.tolist(),
        "classification_report": report,
    }

    for index, name in enumerate(class_names):
        results["per_class"][name] = {
            "precision": float(precision[index]),
            "recall": float(recall[index]),
            "f1": float(f1[index]),
            "support": int(support[index]),
        }

    args.output.mkdir(parents=True, exist_ok=True)

    result_path = args.output / "evaluation.json"
    matrix_path = args.output / "confusion_matrix.csv"

    with open(result_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    pd.DataFrame(
        matrix,
        index=class_names,
        columns=class_names,
    ).to_csv(matrix_path)

    print("\n========== TEST EVALUATION ==========")
    print("Checkpoint:", args.checkpoint)
    print("Device:", device)
    print("Test images:", len(test_df))
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Macro precision: {np.mean(precision):.4f}")
    print(f"Macro recall: {np.mean(recall):.4f}")
    print(f"Macro F1: {np.mean(f1):.4f}")

    print("\nPer-class results:")
    for index, name in enumerate(class_names):
        print(
            f"{name:25s} "
            f"Precision={precision[index]:.4f} "
            f"Recall={recall[index]:.4f} "
            f"F1={f1[index]:.4f} "
            f"Support={support[index]}"
        )

    print("\nConfusion matrix:")
    print(matrix)

    print("\nSaved:", result_path)
    print("Saved:", matrix_path)


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate KisanLens MobileNetV3-Small on test data."
    )

    parser.add_argument(
        "--checkpoint",
        type=Path,
        required=True,
    )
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
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
    )

    args = parser.parse_args()

    if not args.checkpoint.is_file():
        parser.error(f"Checkpoint not found: {args.checkpoint}")

    if args.batch_size < 1:
        parser.error("Batch size must be positive.")

    evaluate(args)


if __name__ == "__main__":
    main()
