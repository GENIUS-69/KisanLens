import { predict } from './inference';

interface WorkerRequest {
  id: number;
  inputData: Float32Array;
}

interface WorkerResponse {
  id: number;
  result?: Awaited<ReturnType<typeof predict>>;
  error?: string;
}

self.onmessage = async (event: MessageEvent<WorkerRequest>) => {
  const { id, inputData } = event.data;

  try {
    const result = await predict(inputData);

    const response: WorkerResponse = { id, result };
    self.postMessage(response);
  } catch (error) {
    const response: WorkerResponse = {
      id,
      error:
        error instanceof Error
          ? error.message
          : 'Unknown inference error.',
    };

    self.postMessage(response);
  }
};
