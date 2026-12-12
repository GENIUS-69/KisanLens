import argparse
from pathlib import Path

import numpy as np
import onnx
import pandas as pd
from PIL import Image
from torchvision import transforms
from onnxruntime.quantization import (
    CalibrationDataReader,
    CalibrationMethod,
    QuantFormat,
    QuantType,
    quantize_static,
)


class PaddyCalibrationReader(CalibrationDataReader):
    def __init__(self, dataframe, image_size):
        self.dataframe = dataframe.reset_index(drop=True)
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(
                [0.485, 0.456, 0.406],
                [0.229, 0.224, 0.225],
            ),
        ])
        self.index = 0

    def get_next(self):
        if self.index >= len(self.dataframe):
            return None

        row = self.dataframe.iloc[self.index]
        self.index += 1

        image_path = Path.cwd() / row["path"]

        with Image.open(image_path) as image:
            tensor = self.transform(image.convert("RGB"))

        return {
            "input": tensor.unsqueeze(0).numpy().astype(np.float32)
        }

    def rewind(self):
        self.index = 0


def main():
    parser = argparse.ArgumentParser(
        description="Static INT8 quantization for KisanLens ONNX."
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
    parser.add_argument("--samples-per-class", type=int, default=50)
    parser.add_argument(
        "--calibration-method",
        choices=["minmax", "entropy", "percentile"],
        default="minmax",
        help="Activation calibration method.",
    )
    parser.add_argument(
        "--op-types-to-quantize",
        nargs="+",
        choices=["Conv", "MatMul", "Gemm"],
        default=["Conv", "MatMul", "Gemm"],
        help="ONNX operator types to quantize.",
    )
    args = parser.parse_args()

    if not args.model.is_file():
        parser.error(f"Model not found: {args.model}")

    import yaml

    with open(args.classes, encoding="utf-8") as file:
        config = yaml.safe_load(file)

    class_ids = [
        item["id"]
        for item in sorted(config["classes"], key=lambda x: x["id"])
    ]

    manifest = pd.read_csv(args.data / "manifest.csv")
    train_df = manifest[manifest["split"] == "train"].copy()

    calibration_parts = []

    for class_id in class_ids:
        class_df = train_df[train_df["class_id"] == class_id]

        if len(class_df) < args.samples_per_class:
            raise ValueError(
                f"Not enough training images for class ID {class_id}."
            )

        calibration_parts.append(
            class_df.sample(
                n=args.samples_per_class,
                random_state=42,
            )
        )

    calibration_df = pd.concat(
        calibration_parts,
        ignore_index=True,
    )

    reader = PaddyCalibrationReader(
        calibration_df,
        config["image_size"],
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)

    calibration_methods = {
        "minmax": CalibrationMethod.MinMax,
        "entropy": CalibrationMethod.Entropy,
        "percentile": CalibrationMethod.Percentile,
    }

    quantize_static(
        model_input=str(args.model),
        model_output=str(args.output),
        calibration_data_reader=reader,
        op_types_to_quantize=args.op_types_to_quantize,
        quant_format=QuantFormat.QDQ,
        per_channel=True,
        activation_type=QuantType.QUInt8,
        weight_type=QuantType.QInt8,
        calibrate_method=calibration_methods[args.calibration_method],
        extra_options={
            "ActivationSymmetric": False,
            "WeightSymmetric": True,
        },
    )

    quantized_model = onnx.load(str(args.output))
    onnx.checker.check_model(quantized_model)

    original_size = args.model.stat().st_size
    quantized_size = args.output.stat().st_size
    reduction = (1 - quantized_size / original_size) * 100

    print("\n========== INT8 QUANTIZATION ==========")
    print("Calibration images:", len(calibration_df))
    print("Images per class:", args.samples_per_class)
    print("Original size:", f"{original_size / (1024 * 1024):.2f} MB")
    print("INT8 size:", f"{quantized_size / (1024 * 1024):.2f} MB")
    print("Size reduction:", f"{reduction:.2f}%")
    print("Quantized graph nodes:", len(quantized_model.graph.node))
    print("ONNX checker: PASSED")
    print("Output:", args.output)


if __name__ == "__main__":
    main()
