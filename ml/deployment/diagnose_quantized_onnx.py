import argparse
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
import pandas as pd
import yaml
from PIL import Image
from torchvision import transforms


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("ml/data/processed/splits_v1"))
    parser.add_argument("--classes", type=Path, default=Path("ml/config/classes.yaml"))
    parser.add_argument("--fp32", type=Path, required=True)
    parser.add_argument("--int8", type=Path, required=True)
    args = parser.parse_args()

    with open(args.classes, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    class_names = [
        item["key"] for item in sorted(config["classes"], key=lambda x: x["id"])
    ]

    manifest = pd.read_csv(args.data / "manifest.csv")
    test_df = manifest[manifest["split"] == "test"].copy()

    # One deterministic test image from each class.
    samples = (
        test_df.groupby("class_id", group_keys=False)
        .head(2)
        .reset_index(drop=True)
    )

    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(config["image_size"]),
        transforms.ToTensor(),
        transforms.Normalize(
            [0.485, 0.456, 0.406],
            [0.229, 0.224, 0.225],
        ),
    ])

    fp32_session = ort.InferenceSession(
        str(args.fp32), providers=["CPUExecutionProvider"]
    )
    int8_session = ort.InferenceSession(
        str(args.int8), providers=["CPUExecutionProvider"]
    )

    fp32_input = fp32_session.get_inputs()[0].name
    int8_input = int8_session.get_inputs()[0].name
    fp32_output = fp32_session.get_outputs()[0].name
    int8_output = int8_session.get_outputs()[0].name

    print("FP32 providers:", fp32_session.get_providers())
    print("INT8 providers:", int8_session.get_providers())

    differences = []

    print("\n========== OUTPUT COMPARISON ==========")

    for _, row in samples.iterrows():
        image_path = Path.cwd() / row["path"]

        with Image.open(image_path) as image:
            tensor = transform(image.convert("RGB")).unsqueeze(0).numpy().astype(np.float32)

        fp32_logits = fp32_session.run(
            [fp32_output], {fp32_input: tensor}
        )[0][0]

        int8_logits = int8_session.run(
            [int8_output], {int8_input: tensor}
        )[0][0]

        fp32_pred = int(np.argmax(fp32_logits))
        int8_pred = int(np.argmax(int8_logits))
        max_diff = float(np.max(np.abs(fp32_logits - int8_logits)))
        differences.append(max_diff)

        print(
            f"True={class_names[int(row['class_id'])]:24s} "
            f"FP32={class_names[fp32_pred]:24s} "
            f"INT8={class_names[int8_pred]:24s} "
            f"max_abs_diff={max_diff:.6f}"
        )

    model = onnx.load(str(args.int8))
    op_counts = {}

    for node in model.graph.node:
        op_counts[node.op_type] = op_counts.get(node.op_type, 0) + 1

    print("\n========== QUANTIZED GRAPH ==========")
    for op in ("QuantizeLinear", "DequantizeLinear", "QLinearConv", "Conv", "MatMul"):
        print(f"{op}: {op_counts.get(op, 0)}")

    print("\nMean max-logit difference:", f"{np.mean(differences):.6f}")
    print("Largest max-logit difference:", f"{np.max(differences):.6f}")


if __name__ == "__main__":
    main()
