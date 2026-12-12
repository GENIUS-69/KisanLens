import type { Prediction } from './inference';

interface InferenceResponse {
  id: number;
  result?: Prediction;
  error?: string;
}

interface PendingRequest {
  resolve: (prediction: Prediction) => void;
  reject: (error: Error) => void;
}

let worker: Worker | null = null;
let nextRequestId = 1;

const pendingRequests = new Map<number, PendingRequest>();

function failWorker(error: Error): void {
  worker?.terminate();
  worker = null;

  for (const request of pendingRequests.values()) {
    request.reject(error);
  }

  pendingRequests.clear();
}

function getWorker(): Worker {
  if (worker) return worker;

  const instance = new Worker(
    new URL('./inference.worker.ts', import.meta.url),
    { type: 'module' },
  );

  instance.onmessage = (event: MessageEvent<InferenceResponse>) => {
    const response = event.data;
    const pending = pendingRequests.get(response.id);

    if (!pending) return;

    pendingRequests.delete(response.id);

    if (response.error) {
      pending.reject(new Error(response.error));
    } else if (response.result) {
      pending.resolve(response.result);
    } else {
      pending.reject(new Error('The inference worker returned an invalid response.'));
    }
  };

  instance.onerror = (event: ErrorEvent) => {
    event.preventDefault();
    failWorker(new Error(event.message || 'The inference worker failed.'));
  };

  instance.onmessageerror = () => {
    failWorker(new Error('Unable to read the inference worker response.'));
  };

  worker = instance;
  return instance;
}

export function predict(inputData: Float32Array): Promise<Prediction> {
  if (!(inputData.buffer instanceof ArrayBuffer)) {
    return Promise.reject(
      new Error('The image tensor must use a transferable ArrayBuffer.'),
    );
  }

  const id = nextRequestId++;

  return new Promise((resolve, reject) => {
    pendingRequests.set(id, { resolve, reject });

    try {
      getWorker().postMessage(
        { id, inputData },
        [inputData.buffer],
      );
    } catch (error) {
      pendingRequests.delete(id);
      reject(
        error instanceof Error
          ? error
          : new Error('Unable to send the image to the inference worker.'),
      );
    }
  });
}
