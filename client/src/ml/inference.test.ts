import { beforeEach, describe, expect, it, vi } from 'vitest';

const { create, tensorMock, runMock } = vi.hoisted(() => ({
  create: vi.fn(),
  tensorMock: vi.fn(
    class TensorMock {
      constructor(
        public type: string,
        public data: Float32Array,
        public dims: number[],
      ) {}
    },
  ),
  runMock: vi.fn(),
}));

vi.mock('./runtime', () => ({
  ort: {
    InferenceSession: { create },
    Tensor: tensorMock,
  },
}));

const INPUT_SIZE = 224;
const NUM_CLASSES = 6;

const validInput = () => new Float32Array(3 * INPUT_SIZE * INPUT_SIZE);

function setValidSession(
  logits = new Float32Array([0, 0, 0, 0, 0, 5]),
  inputNames = ['input'],
  outputNames = ['logits'],
) {
  runMock.mockResolvedValue({
    logits: {
      type: 'float32',
      dims: [1, NUM_CLASSES],
      data: logits,
    },
  });

  create.mockResolvedValue({
    inputNames,
    outputNames,
    run: runMock,
  });
}

describe('inference service', () => {
  beforeEach(() => {
    vi.resetModules();
    create.mockReset();
    tensorMock.mockClear();
    runMock.mockReset();
  });

  it('loads the local model and creates the expected input tensor', async () => {
    const inference = await import('./inference');
    setValidSession();

    const result = await inference.predict(validInput());

    expect(create).toHaveBeenCalledOnce();
    expect(create).toHaveBeenCalledWith(
      inference.MODEL_URL,
      expect.objectContaining({
        executionProviders: ['wasm'],
        graphOptimizationLevel: 'all',
        executionMode: 'sequential',
      }),
    );

    expect(tensorMock).toHaveBeenCalledWith(
      'float32',
      expect.any(Float32Array),
      [1, 3, INPUT_SIZE, INPUT_SIZE],
    );

    expect(runMock).toHaveBeenCalledOnce();
    expect(result.className).toBe('healthy');
    expect(result.classIndex).toBe(5);
  });

  it('converts logits into probabilities that sum to one', async () => {
    const inference = await import('./inference');
    setValidSession(new Float32Array([1, 2, 3, 4, 5, 6]));

    const result = await inference.predict(validInput());

    expect(result.probabilities).toHaveLength(NUM_CLASSES);
    expect(
      result.probabilities.reduce((sum, value) => sum + value, 0),
    ).toBeCloseTo(1, 6);
    expect(result.confidence).toBe(result.probabilities[5]);
  });

  it('uses the first class when logits tie', async () => {
    const inference = await import('./inference');
    setValidSession(new Float32Array([2, 2, 1, 0, -1, -2]));

    const result = await inference.predict(validInput());

    expect(result.classIndex).toBe(0);
    expect(result.className).toBe(inference.CLASS_NAMES[0]);
  });

  it('rejects an input tensor with the wrong length', async () => {
    const inference = await import('./inference');
    await expect(inference.predict(new Float32Array(10))).rejects.toThrow(
      'Invalid image tensor',
    );

    expect(create).not.toHaveBeenCalled();
  });

  it('rejects non-finite input values', async () => {
    const inference = await import('./inference');
    const input = validInput();
    input[0] = Number.NaN;

    await expect(inference.predict(input)).rejects.toThrow(
      'Image tensor contains invalid numeric values.',
    );

    expect(create).not.toHaveBeenCalled();
  });

  it('reuses the model session across predictions', async () => {
    const inference = await import('./inference');
    setValidSession();

    await inference.predict(validInput());
    await inference.predict(validInput());

    expect(create).toHaveBeenCalledOnce();
    expect(runMock).toHaveBeenCalledTimes(2);
  });

  it('retries model loading after an initial failure', async () => {
    const inference = await import('./inference');
    create
      .mockRejectedValueOnce(new Error('temporary load failure'))
      .mockResolvedValueOnce({
        inputNames: ['input'],
        outputNames: ['logits'],
        run: runMock,
      });

    runMock.mockResolvedValue({
      logits: {
        type: 'float32',
        dims: [1, NUM_CLASSES],
        data: new Float32Array([0, 0, 0, 0, 0, 1]),
      },
    });

    await expect(inference.predict(validInput())).rejects.toThrow(
      'Unable to load the disease diagnosis model',
    );

    const result = await inference.predict(validInput());

    expect(create).toHaveBeenCalledTimes(2);
    expect(result.className).toBe('healthy');
  });

  it('rejects a model missing the expected input', async () => {
    const inference = await import('./inference');
    setValidSession(undefined, ['images'], ['logits']);

    await expect(inference.predict(validInput())).rejects.toThrow(
      'Model input "input" was not found.',
    );
  });

  it('rejects a model missing the expected output', async () => {
    const inference = await import('./inference');
    setValidSession(undefined, ['input'], ['scores']);

    await expect(inference.predict(validInput())).rejects.toThrow(
      'Model output "logits" was not found.',
    );
  });

  it('rejects an output with an unexpected shape', async () => {
    const inference = await import('./inference');
    setValidSession();

    runMock.mockResolvedValue({
      logits: {
        type: 'float32',
        dims: [1, 5],
        data: new Float32Array([0, 1, 2, 3, 4]),
      },
    });

    await expect(inference.predict(validInput())).rejects.toThrow(
      'Unexpected model output shape: [1, 5].',
    );
  });

  it('rejects an output with the wrong data type', async () => {
    const inference = await import('./inference');
    setValidSession();

    runMock.mockResolvedValue({
      logits: {
        type: 'int32',
        dims: [1, NUM_CLASSES],
        data: new Int32Array(NUM_CLASSES),
      },
    });

    await expect(inference.predict(validInput())).rejects.toThrow(
      'Model output is missing or is not float32.',
    );
  });

  it('rejects non-finite model output values', async () => {
    const inference = await import('./inference');
    setValidSession(new Float32Array([0, 1, 2, 3, 4, Number.NaN]));

    await expect(inference.predict(validInput())).rejects.toThrow(
      'The model returned a non-finite output.',
    );
  });
});
