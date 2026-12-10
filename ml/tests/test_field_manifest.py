import csv
import sys

import pytest
import yaml
from PIL import Image

from ml.eval.build_field_manifest import main


METADATA_FIELDS = [
    "filename",
    "class_key",
    "collection_date",
    "location",
    "capture_conditions",
    "camera_notes",
    "verified_by",
]


def setup_dataset(tmp_path, monkeypatch):
    root = tmp_path / "field_data"
    class_dir = root / "healthy"
    class_dir.mkdir(parents=True)

    classes = tmp_path / "classes.yaml"
    classes.write_text(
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

    metadata = tmp_path / "metadata.csv"
    output = tmp_path / "manifest.csv"

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "build_field_manifest",
            "--data", str(root),
            "--classes", str(classes),
            "--metadata", str(metadata),
            "--output", str(output),
        ],
    )

    return class_dir, metadata, output


def write_metadata(path, records):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=METADATA_FIELDS)
        writer.writeheader()
        writer.writerows(records)


def record(filename="leaf.jpg", **overrides):
    values = {
        "filename": filename,
        "class_key": "healthy",
        "collection_date": "2026-12-10",
        "location": "Sambalpur, Odisha",
        "capture_conditions": "Outdoor, cloudy",
        "camera_notes": "Mobile phone, close-up",
        "verified_by": "Agricultural expert",
    }
    values.update(overrides)
    return values


def test_valid_images_create_manifest_with_metadata(tmp_path, monkeypatch):
    class_dir, metadata, output = setup_dataset(tmp_path, monkeypatch)

    Image.new("RGB", (32, 32), "green").save(class_dir / "leaf.jpg")
    write_metadata(metadata, [record()])

    main()

    with output.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["class_key"] == "healthy"
    assert rows[0]["filename"] == "leaf.jpg"
    assert len(rows[0]["sha256"]) == 64
    assert rows[0]["location"] == "Sambalpur, Odisha"
    assert rows[0]["verified_by"] == "Agricultural expert"


def test_missing_image_metadata_is_rejected(tmp_path, monkeypatch):
    class_dir, metadata, output = setup_dataset(tmp_path, monkeypatch)

    Image.new("RGB", (32, 32), "green").save(class_dir / "leaf.jpg")
    write_metadata(metadata, [])

    with pytest.raises(ValueError, match="no completed records"):
        main()

    assert not output.exists()


def test_invalid_collection_date_is_rejected(tmp_path, monkeypatch):
    class_dir, metadata, _ = setup_dataset(tmp_path, monkeypatch)

    Image.new("RGB", (32, 32), "green").save(class_dir / "leaf.jpg")
    write_metadata(
        metadata,
        [record(collection_date="2026-99-99")],
    )

    with pytest.raises(ValueError, match="Invalid collection date"):
        main()


def test_duplicate_images_are_rejected(tmp_path, monkeypatch):
    class_dir, metadata, output = setup_dataset(tmp_path, monkeypatch)

    image = class_dir / "leaf.jpg"
    Image.new("RGB", (32, 32), "green").save(image)
    (class_dir / "leaf_copy.jpg").write_bytes(image.read_bytes())

    write_metadata(
        metadata,
        [
            record("leaf.jpg"),
            record("leaf_copy.jpg"),
        ],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    assert not output.exists()


def test_corrupt_image_is_rejected(tmp_path, monkeypatch):
    class_dir, metadata, output = setup_dataset(tmp_path, monkeypatch)

    (class_dir / "broken.jpg").write_bytes(b"not an image")
    write_metadata(metadata, [record("broken.jpg")])

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    assert not output.exists()


def test_metadata_without_matching_image_is_rejected(tmp_path, monkeypatch):
    _, metadata, output = setup_dataset(tmp_path, monkeypatch)
    write_metadata(metadata, [record("missing.jpg")])

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    assert not output.exists()
