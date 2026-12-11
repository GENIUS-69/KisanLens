import { ort } from './runtime';

export const MODEL_URL = '/models/model.onnx';
export const INPUT_NAME = 'input';
export const OUTPUT_NAME = 'logits';
export const INPUT_SIZE = 224;
export const NUM_CLASSES = 6;

export const CLASS_NAMES = [
  'bacterial_leaf_blight',
  'brown_spot',
  'leaf_blast',
  'tungro',
  'sheath_blight',
  'healthy',
] as const;

export type DiseaseClass = (typeof CLASS_NAMES)[number];

export interface Prediction {
  className: DiseaseClass;
  classIndex: number;
  confidence: number;
  probabilities: number[];
}

type Session = Awaited<
  ReturnType<typeof ort.InferenceSession.create>
>;

let sessionPromise: Promise<Session> | null = null;

async function getSession(): Promise<Session> {
  if (!sessionPromise) {
    sessionPromise = ort.InferenceSession.create(MODEL_URL, {
      executionProviders: ['wasm'],
      graphOptimizationLevel: 'all',
      executionMode: 'sequential',
    }).catch((error: unknown) => {
      sessionPromise = null;
      throw new Error(
        `Unable to load the disease diagnosis model: ${
          error instanceof Error ? error.message : String(error)
        }`,
      );
    });
  }

  return sessionPromise;
}

function softmax(logits: Float32Array): number[] {
  if (logits.length !== NUM_CLASSES) {
    throw new Error(
      `Expected ${NUM_CLASSES} model outputs, received ${logits.length}.`,
    );
  }

  for (const value of logits) {
    if (!Number.isFinite(value)) {
      throw new Error('The model returned a non-finite output.');
    }
  }

  const maximum = Math.max(...logits);
  const exponentials = Array.from(
    logits,
    (value) => Math.exp(value - maximum),
  );
  const total = exponentials.reduce((sum, value) => sum + value, 0);

  if (!Number.isFinite(total) || total <= 0) {
    throw new Error('Unable to calculate prediction probabilities.');
  }

  return exponentials.map((value) => value / total);
}

export async function predict(
  inputData: Float32Array,
): Promise<Prediction> {
  const expectedLength = 3 * INPUT_SIZE * INPUT_SIZE;

  if (inputData.length !== expectedLength) {
    throw new Error(
      `Invalid image tensor: expected ${expectedLength} values, received ${inputData.length}.`,
    );
  }

  for (const value of inputData) {
    if (!Number.isFinite(value)) {
      throw new Error('Image tensor contains invalid numeric values.');
    }
  }

  const session = await getSession();

  if (!session.inputNames.includes(INPUT_NAME)) {
    throw new Error(`Model input "${INPUT_NAME}" was not found.`);
  }

  if (!session.outputNames.includes(OUTPUT_NAME)) {
    throw new Error(`Model output "${OUTPUT_NAME}" was not found.`);
  }

  const inputTensor = new ort.Tensor(
    'float32',
    inputData,
    [1, 3, INPUT_SIZE, INPUT_SIZE],
  );

  const results = await session.run({
    [INPUT_NAME]: inputTensor,
  });

  const output = results[OUTPUT_NAME];

  if (!output || output.type !== 'float32') {
    throw new Error('Model output is missing or is not float32.');
  }

  if (
    output.dims.length !== 2 ||
    output.dims[0] !== 1 ||
    output.dims[1] !== NUM_CLASSES
  ) {
    throw new Error(
      `Unexpected model output shape: [${output.dims.join(', ')}].`,
    );
  }

  const probabilities = softmax(output.data as Float32Array);

  let classIndex = 0;

  for (let index = 1; index < probabilities.length; index += 1) {
    if (probabilities[index]! > probabilities[classIndex]!) {
      classIndex = index;
    }
  }

  return {
    className: CLASS_NAMES[classIndex]!,
    classIndex,
    confidence: probabilities[classIndex]!,
    probabilities,
  };
}
