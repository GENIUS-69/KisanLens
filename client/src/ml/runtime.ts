import * as ort from 'onnxruntime-web/wasm';

const WASM_PATH = '/ort/';

ort.env.wasm.wasmPaths = WASM_PATH;
ort.env.wasm.numThreads = 1;
ort.env.wasm.proxy = false;

export { ort };
