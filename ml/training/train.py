"""Train MobileNetV3-Small for KisanLens rice disease classification."""

import argparse
import csv
import json
import random
from pathlib import Path

import numpy as np
import torch
import yaml
from PIL import Image
from sklearn.metrics import accuracy_score, f1_score
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms


SEED = 42
IMAGE_SIZE = 224


def set_seed():
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)


class PaddyDataset(Dataset):
    def __init__(self, manifest, split, transform):
        self.samples = []
        self.transform = transform

        with Path(manifest).open(
            encoding="utf-8", newline=""
        ) as file:
            for row in csv.DictReader(file):
                if row["split"] == split:
                    self.samples.append(
                        (Path(row["path"]), int(row["class_id"]))
                    )

        if not self.samples:
            raise ValueError(f"No images found for {split}")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        path, label = self.samples[index]

        with Image.open(path) as image:
            image = image.convert("RGB")
            image = self.transform(image)

        return image, label


def get_transforms():
    normalize = transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
    )

    train_transform = transforms.Compose([
        transforms.RandomResizedCrop(
            IMAGE_SIZE, scale=(0.75, 1.0)
        ),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(
            brightness=0.15,
            contrast=0.15,
            saturation=0.10,
        ),
        transforms.ToTensor(),
        normalize,
    ])

    eval_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(IMAGE_SIZE),
        transforms.ToTensor(),
        normalize,
    ])

    return train_transform, eval_transform


def evaluate(model, loader, criterion, device):
    model.eval()
    total_loss = 0.0
    predictions = []
    targets = []

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            labels = labels.to(device)

            outputs = model(images)
            loss = criterion(outputs, labels)

            total_loss += loss.item() * labels.size(0)
            predictions.extend(outputs.argmax(1).cpu().tolist())
            targets.extend(labels.cpu().tolist())

    return {
        "loss": total_loss / len(targets),
        "accuracy": accuracy_score(targets, predictions),
        "macro_f1": f1_score(
            targets, predictions,
            average="macro", zero_division=0,
        ),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Train KisanLens MobileNetV3-Small."
    )
    parser.add_argument(
        "--data",
        default="ml/data/processed/splits_v1",
    )
    parser.add_argument(
        "--classes",
        default="ml/config/classes.yaml",
    )
    parser.add_argument(
        "--output",
        default="ml/artifacts/mobilenetv3_small",
    )
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--patience", type=int, default=4)
    args = parser.parse_args()

    if args.epochs < 1 or args.batch_size < 1 or args.patience < 1:
        parser.error("epochs, batch-size and patience must be positive")

    set_seed()
    torch.set_num_threads(4)
    device = torch.device("cpu")

    data_dir = Path(args.data)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    with Path(args.classes).open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    classes = sorted(config["classes"], key=lambda item: item["id"])
    class_names = [item["key"] for item in classes]
    num_classes = len(classes)

    if [item["id"] for item in classes] != list(range(num_classes)):
        raise ValueError("Class IDs must be consecutive starting at zero")

    train_transform, eval_transform = get_transforms()
    manifest = data_dir / "manifest.csv"

    train_dataset = PaddyDataset(
        manifest, "train", train_transform
    )
    val_dataset = PaddyDataset(
        manifest, "val", eval_transform
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=0,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    )

    print("Loading pretrained MobileNetV3-Small weights...")
    weights = models.MobileNet_V3_Small_Weights.DEFAULT
    model = models.mobilenet_v3_small(weights=weights)

    model.classifier[3] = nn.Linear(
        model.classifier[3].in_features,
        num_classes,
    )
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=0.0001,
        weight_decay=0.0001,
    )

    best_f1 = -1.0
    patience_counter = 0
    history = []

    print("\n========== TRAINING CONFIGURATION ==========")
    print(f"Architecture: MobileNetV3-Small")
    print(f"Device: {device}")
    print(f"Image size: {IMAGE_SIZE}")
    print(f"Classes: {class_names}")
    print(f"Training images: {len(train_dataset)}")
    print(f"Validation images: {len(val_dataset)}")
    print(f"Maximum epochs: {args.epochs}")

    for epoch in range(1, args.epochs + 1):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * labels.size(0)
            correct += (outputs.argmax(1) == labels).sum().item()
            total += labels.size(0)

        train_loss = running_loss / total
        train_accuracy = correct / total

        val_metrics = evaluate(
            model, val_loader, criterion, device
        )

        record = {
            "epoch": epoch,
            "train_loss": train_loss,
            "train_accuracy": train_accuracy,
            "val_loss": val_metrics["loss"],
            "val_accuracy": val_metrics["accuracy"],
            "val_macro_f1": val_metrics["macro_f1"],
        }
        history.append(record)

        print(
            f"Epoch {epoch:02d}/{args.epochs} | "
            f"train_loss={train_loss:.4f} | "
            f"train_acc={train_accuracy:.4f} | "
            f"val_loss={val_metrics['loss']:.4f} | "
            f"val_acc={val_metrics['accuracy']:.4f} | "
            f"val_macro_f1={val_metrics['macro_f1']:.4f}"
        )

        if val_metrics["macro_f1"] > best_f1:
            best_f1 = val_metrics["macro_f1"]
            patience_counter = 0

            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "class_names": class_names,
                    "num_classes": num_classes,
                    "image_size": IMAGE_SIZE,
                    "architecture": "mobilenet_v3_small",
                    "best_val_macro_f1": best_f1,
                    "seed": SEED,
                },
                output_dir / "best_model.pt",
            )
            print("  Saved best checkpoint.")
        else:
            patience_counter += 1

        if patience_counter >= args.patience:
            print("Early stopping triggered.")
            break

    with (output_dir / "history.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(history, file, indent=2)

    print("\n========== TRAINING COMPLETE ==========")
    print(f"Best validation macro-F1: {best_f1:.4f}")
    print(f"Checkpoint: {output_dir / 'best_model.pt'}")
    print(f"History: {output_dir / 'history.json'}")


if __name__ == "__main__":
    main()
