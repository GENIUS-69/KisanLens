import argparse
from pathlib import Path

import onnx
from onnxruntime.quantization.shape_inference import quant_pre_process


def main():
    parser = argparse.ArgumentParser(
        description="Preprocess KisanLens ONNX model before quantization."
    )
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    if not args.model.is_file():
        parser.error(f"Input model not found: {args.model}")

    args.output.parent.mkdir(parents=True, exist_ok=True)

    quant_pre_process(
        input_model=str(args.model),
        output_model_path=str(args.output),
        skip_optimization=False,
        skip_onnx_shape=False,
        skip_symbolic_shape=False,
        verbose=1,
    )

    model = onnx.load(str(args.output))
    onnx.checker.check_model(model)

    print("\n========== ONNX PREPROCESSING ==========")
    print("Original size:", f"{args.model.stat().st_size / 1048576:.2f} MB")
    print("Processed size:", f"{args.output.stat().st_size / 1048576:.2f} MB")
    print("Graph nodes:", len(model.graph.node))
    print("ONNX checker: PASSED")
    print("Output:", args.output)


if __name__ == "__main__":
    main()
