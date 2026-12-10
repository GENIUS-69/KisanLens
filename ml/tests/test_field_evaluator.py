import csv
import hashlib

import pytest
import yaml
from PIL import Image

from ml.eval.evaluate_field_onnx import load_classes, load_manifest


def create_fixture(tmp_path):
    root = tmp_path / "field_data"
    class_dir = root / "healthy"
    class_dir.mkdir(parents=True)

    image_path = class_dir / "leaf.jpg"
    Image.new("RGB", (32, 32), "green").save(image_path)

    classes_path = tmp_path / "classes.yaml"
    classes_path.write_text(
        yaml.safe_dump(
            {
                "classes": [
                    {
                        "id": 0,
                        "key": "healthy",
                        "display_name": "Healthy",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
    manifest_path = tmp_path / "manifest.csv"

    with manifest_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["path", "class_id", "class_key", "sha256"],
        )
        writer.writeheader()
        writer.writerow(
            {
                "path": str(image_path),
                "class_id": 0,
                "class_key": "healthy",
                "sha256": digest,
            }
        )

    return classes_path, manifest_path, image_path


def test_valid_manifest_is_loaded(tmp_path):
    classes_path, manifest_path, image_path = create_fixture(tmp_path)

    classes = load_classes(classes_path)
    samples = load_manifest(manifest_path, classes)

    assert len(samples) == 1
    assert samples[0][0] == image_path
    assert samples[0][1] == 0
    assert samples[0][2] == "healthy"


def test_modified_image_fails_hash_verification(tmp_path):
    classes_path, manifest_path, image_path = create_fixture(tmp_path)
    Image.new("RGB", (32, 32), "brown").save(image_path)

    classes = load_classes(classes_path)

    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        load_manifest(manifest_path, classes)


def test_empty_manifest_is_rejected(tmp_path):
    classes_path, manifest_path, _ = create_fixture(tmp_path)
    manifest_path.write_text(
        "path,class_id,class_key,sha256\n",
        encoding="utf-8",
    )

    classes = load_classes(classes_path)

    with pytest.raises(ValueError, match="contains no images"):
        load_manifest(manifest_path, classes)


def test_missing_image_is_rejected(tmp_path):
    classes_path, manifest_path, image_path = create_fixture(tmp_path)
    image_path.unlink()

    classes = load_classes(classes_path)

    with pytest.raises(FileNotFoundError):
        load_manifest(manifest_path, classes)
