import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const workers: MockWorker[] = [];

class MockWorker {
  onmessage: ((event: MessageEvent) => void) | null = null;
  onerror: ((event: ErrorEvent) => void) | null = null;
  onmessageerror: (() => void) | null = null;

  postMessage = vi.fn();
  terminate = vi.fn();

  constructor(
    public readonly url: URL,
    public readonly options: WorkerOptions,
  ) {
    workers.push(this);
  }

  respond(data: unknown) {
    this.onmessage?.({ data } as MessageEvent);
  }

  crash(message = 'Worker crashed') {
    this.onerror?.({
      message,
      preventDefault: vi.fn(),
    } as unknown as ErrorEvent);
  }
}

vi.stubGlobal('Worker', MockWorker);

function validInput() {
  return new Float32Array(3 * 224 * 224);
}

function prediction() {
  return {
    className: 'healthy' as const,
    classIndex: 5,
    confidence: 0.9,
    probabilities: [0.02, 0.02, 0.02, 0.02, 0.02, 0.9],
  };
}

describe('inference worker client', () => {
  beforeEach(() => {
    vi.resetModules();
    workers.length = 0;
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('creates a module worker and transfers the tensor buffer', async () => {
    const { predict: predictInWorker } = await import('./worker-client');
    const input = validInput();
    const buffer = input.buffer;

    const resultPromise = predictInWorker(input);

    expect(workers).toHaveLength(1);
    expect(workers[0]!.options).toEqual({ type: 'module' });

    expect(workers[0]!.postMessage).toHaveBeenCalledWith(
      { id: 1, inputData: input },
      [buffer],
    );

    workers[0]!.respond({ id: 1, result: prediction() });

    await expect(resultPromise).resolves.toEqual(prediction());
  });

  it('reuses one worker for multiple predictions', async () => {
    const { predict: predictInWorker } = await import('./worker-client');

    const first = predictInWorker(validInput());
    const second = predictInWorker(validInput());

    expect(workers).toHaveLength(1);

    workers[0]!.respond({ id: 2, result: prediction() });
    workers[0]!.respond({ id: 1, result: prediction() });

    await expect(Promise.all([first, second])).resolves.toEqual([
      prediction(),
      prediction(),
    ]);
  });

  it('rejects a prediction when the worker returns an error', async () => {
    const { predict: predictInWorker } = await import('./worker-client');

    const result = predictInWorker(validInput());

    workers[0]!.respond({
      id: 1,
      error: 'Model loading failed.',
    });

    await expect(result).rejects.toThrow('Model loading failed.');
  });

  it('rejects invalid worker responses', async () => {
    const { predict: predictInWorker } = await import('./worker-client');

    const result = predictInWorker(validInput());

    workers[0]!.respond({ id: 1 });

    await expect(result).rejects.toThrow(
      'The inference worker returned an invalid response.',
    );
  });

  it('rejects pending requests and recreates a crashed worker', async () => {
    const { predict: predictInWorker } = await import('./worker-client');

    const pending = predictInWorker(validInput());
    const firstWorker = workers[0]!;

    firstWorker.crash();

    await expect(pending).rejects.toThrow('Worker crashed');
    expect(firstWorker.terminate).toHaveBeenCalledOnce();

    const retry = predictInWorker(validInput());

    expect(workers).toHaveLength(2);

    workers[1]!.respond({ id: 2, result: prediction() });

    await expect(retry).resolves.toEqual(prediction());
  });

  it('rejects a prediction if posting the message fails', async () => {
    const { predict: predictInWorker } = await import('./worker-client');

    const first = predictInWorker(validInput());
    const worker = workers[0]!;

    worker.postMessage.mockImplementationOnce(() => {
      throw new Error('Transfer failed.');
    });

    const result = predictInWorker(validInput());

    await expect(result).rejects.toThrow('Transfer failed.');

    worker.respond({ id: 1, result: prediction() });
    await expect(first).resolves.toEqual(prediction());
  });

  it('rejects tensors without a transferable ArrayBuffer', async () => {
    const { predict: predictInWorker } = await import('./worker-client');

    const input = new Float32Array(3 * 224 * 224);
    const sharedInput = new Float32Array(
      new SharedArrayBuffer(input.byteLength),
    );

    await expect(predictInWorker(sharedInput)).rejects.toThrow(
      'The image tensor must use a transferable ArrayBuffer.',
    );

    expect(workers).toHaveLength(0);
  });
});
