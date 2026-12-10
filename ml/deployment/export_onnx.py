import argparse
import json
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
import torch
from torchvision import models
import yaml


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument(
        "--classes",
        type=Path,
        default=Path("ml/config/classes.yaml"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ml/artifacts/mobilenetv3_small_colab/model.onnx"),
    )
    args = parser.parse_args()

    checkpoint = torch.load(
        args.checkpoint,
        map_location="cpu",
        weights_only=True,
    )

    with open(args.classes, encoding="utf-8") as file:
        config = yaml.safe_load(file)

    classes = [
        item["key"]
        for item in sorted(config["classes"], key=lambda x: x["id"])
    ]

    if checkpoint["class_names"] != classes:
        raise ValueError("Checkpoint class order mismatch.")

    num_classes = checkpoint["num_classes"]
    image_size = checkpoint["image_size"]

    if num_classes != len(classes) or image_size != config["image_size"]:
        raise ValueError("Checkpoint configuration mismatch.")

    model = models.mobilenet_v3_small(weights=None)
    model.classifier[3] = torch.nn.Linear(
        model.classifier[3].in_features,
        num_classes,
    )
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    model.eval()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    dummy = torch.randn(1, 3, image_size, image_size)

    with torch.inference_mode():
        torch.onnx.export(
            model,
            dummy,
            str(args.output),
            export_params=True,
            opset_version=18,
            do_constant_folding=True,
            input_names=["input"],
            output_names=["logits"],
            dynamic_axes={
                "input": {0: "batch_size"},
                "logits": {0: "batch_size"},
            },
            dynamo=False,
        )

    onnx_model = onnx.load(str(args.output))
    onnx.checker.check_model(onnx_model)

    serialized_size = len(onnx_model.SerializeToString())
    disk_size = args.output.stat().st_size

    if disk_size != serialized_size:
        raise RuntimeError(
            f"File size mismatch: disk={disk_size}, "
            f"serialized={serialized_size}"
        )

    session = ort.InferenceSession(
        str(args.output),
        providers=["CPUExecutionProvider"],
    )

    sample = np.random.default_rng(42).standard_normal(
        (2, 3, image_size, image_size)
    ).astype(np.float32)

    with torch.inference_mode():
        torch_logits = model(torch.from_numpy(sample)).numpy()

    onnx_logits = session.run(
        ["logits"],
        {"input": sample},
    )[0]

    max_diff = float(np.max(np.abs(torch_logits - onnx_logits)))
    mean_diff = float(np.mean(np.abs(torch_logits - onnx_logits)))
    predictions_match = bool(
        np.array_equal(
            torch_logits.argmax(1),
            onnx_logits.argmax(1),
        )
    )

    metadata = {
        "architecture": "MobileNetV3-Small",
        "input_size": image_size,
        "input_color": "RGB",
        "normalization": {
            "mean": [0.485, 0.456, 0.406],
            "std": [0.229, 0.224, 0.225],
        },
        "class_names": classes,
        "num_classes": num_classes,
        "opset": 18,
        "max_abs_difference": max_diff,
        "mean_abs_difference": mean_diff,
        "predictions_match": predictions_match,
        "model_size_bytes": disk_size,
    }

    metadata_path = args.output.with_suffix(".json")
    metadata_path.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    print("\n========== ONNX EXPORT ==========")
    print("Disk size:", disk_size, "bytes")
    print("Serialized size:", serialized_size, "bytes")
    print("Opset:", onnx_model.opset_import[0].version)
    print("Graph nodes:", len(onnx_model.graph.node))
    print("Initializers:", len(onnx_model.graph.initializer))
    print(f"Max absolute difference: {max_diff:.8f}")
    print(f"Mean absolute difference: {mean_diff:.8f}")
    print("Predictions match:", predictions_match)
    print("Metadata:", metadata_path)

    if not predictions_match or max_diff > 1e-4:
        raise RuntimeError("ONNX parity check failed.")

    print("\nONNX EXPORT AND INTEGRITY CHECK PASSED")


if __name__ == "__main__":
    main()
