"""Tests for the KisanLens dataset auditor."""

from pathlib import Path

from PIL import Image

from ml.eval.audit_dataset import audit_dataset, load_classes


CLASSES_FILE = Path("ml/config/classes.yaml")


def create_dataset(root: Path, classes: list) -> None:
    """Create a small synthetic dataset with one image per class."""
    for index, item in enumerate(classes):
        folder = root / item["display_name"]
        folder.mkdir(parents=True)

        Image.new(
            "RGB",
            (64, 64),
            (index * 30, 100, 150),
        ).save(folder / "sample.png")


def test_audit_detects_all_configured_classes(tmp_path):
    classes = load_classes(CLASSES_FILE)
    create_dataset(tmp_path, classes)

    report = audit_dataset(tmp_path, classes)

    assert len(report["classes"]) == 6
    assert report["total_valid_images"] == 6
    assert report["total_corrupt_images"] == 0
    assert report["missing_classes"] == []


def test_audit_detects_corrupt_images(tmp_path):
    classes = load_classes(CLASSES_FILE)
    create_dataset(tmp_path, classes)

    corrupt_path = tmp_path / "Healthy" / "corrupt.png"
    corrupt_path.write_bytes(b"Not a valid image")

    report = audit_dataset(tmp_path, classes)

    assert report["total_corrupt_images"] == 1
    assert report["total_valid_images"] == 6


def test_audit_detects_cross_class_duplicates(tmp_path):
    classes = load_classes(CLASSES_FILE)
    create_dataset(tmp_path, classes)

    source = tmp_path / "Bacterial Leaf Blight" / "sample.png"
    duplicate = tmp_path / "Brown Spot" / "duplicate.png"

    duplicate.write_bytes(source.read_bytes())

    report = audit_dataset(tmp_path, classes)

    assert report["total_duplicate_images"] == 1
    assert report["cross_class_duplicates"] == 1


def test_audit_reports_missing_classes(tmp_path):
    classes = load_classes(CLASSES_FILE)
    create_dataset(tmp_path, classes)

    missing_folder = tmp_path / "Rice Tungro"
    for image_path in missing_folder.iterdir():
        image_path.unlink()
    missing_folder.rmdir()

    report = audit_dataset(tmp_path, classes)

    assert "tungro" in report["missing_classes"]
    assert report["total_valid_images"] == 5
