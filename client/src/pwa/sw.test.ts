import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import * as vm from 'node:vm';
import { describe, expect, it, vi } from 'vitest';

type MockResponse = {
  url?: string;
  cached?: boolean;
  ok?: boolean;
  isError?: boolean;
  clone?: () => MockResponse;
};

type CacheRequest = string | { url: string };

type MockCache = {
  addAll: (urls: string[]) => Promise<void>;
  match: (request: CacheRequest) => Promise<MockResponse | undefined>;
  put: (request: CacheRequest, response: MockResponse) => Promise<void>;
};

type InstallEvent = {
  waitUntil: (promise: Promise<unknown>) => void;
};

type ActivateEvent = {
  waitUntil: (promise: Promise<unknown>) => void;
};

type FetchEvent = {
  request: {
    method: string;
    mode: string;
    url: string;
  };
  respondWith: (promise: Promise<MockResponse | undefined>) => void;
};

type WorkerEvents = {
  install: InstallEvent;
  activate: ActivateEvent;
  fetch: FetchEvent;
};

const serviceWorkerSource = readFileSync(
  resolve(process.cwd(), 'public/sw.js'),
  'utf-8',
);

function createHarness() {
  const handlers: {
    [K in keyof WorkerEvents]?: (event: WorkerEvents[K]) => void;
  } = {};

  const cacheStores = new Map<string, Map<string, MockResponse>>();
  const addAllCalls: string[][] = [];

  const cacheFor = (name: string): MockCache => {
    if (!cacheStores.has(name)) {
      cacheStores.set(name, new Map<string, MockResponse>());
    }

    const store = cacheStores.get(name)!;

    return {
      addAll: async (urls: string[]) => {
        addAllCalls.push(urls);
        urls.forEach((url) => store.set(url, { url }));
      },
      match: async (request: CacheRequest) =>
        store.get(typeof request === 'string' ? request : request.url),
      put: async (request: CacheRequest, response: MockResponse) => {
        store.set(
          typeof request === 'string' ? request : request.url,
          response,
        );
      },
    };
  };

  const caches = {
    open: vi.fn(async (name: string) => cacheFor(name)),
    keys: vi.fn(async () => [...cacheStores.keys()]),
    delete: vi.fn(async (name: string) => cacheStores.delete(name)),
    match: vi.fn(async (request: CacheRequest) => {
      for (const name of cacheStores.keys()) {
        const found = await cacheFor(name).match(request);
        if (found) return found;
      }
      return undefined;
    }),
  };

  const networkFetch = vi.fn(async (): Promise<MockResponse> => {
    throw new Error('Unexpected network request');
  });

  const self = {
    location: { origin: 'https://kisanlens.test' },
    addEventListener: <K extends keyof WorkerEvents>(
      name: K,
      callback: (event: WorkerEvents[K]) => void,
    ) => {
      handlers[name] = callback as never;
    },
    skipWaiting: vi.fn(),
    clients: { claim: vi.fn() },
  };

  vm.runInNewContext(serviceWorkerSource, {
    self,
    caches,
    fetch: networkFetch,
    URL,
    Response: { error: (): MockResponse => ({ isError: true }) },
  });

  return { handlers, caches, cacheStores, addAllCalls, networkFetch, self };
}

describe('KisanLens service worker', () => {
  it('pre-caches the app shell during installation', async () => {
    const harness = createHarness();
    let installPromise: Promise<unknown> | undefined;

    harness.handlers.install!({
      waitUntil: (promise) => {
        installPromise = promise;
      },
    });

    await installPromise;

    expect(harness.caches.open).toHaveBeenCalledWith('kisanlens-v2-app');
    expect(harness.addAllCalls[0]).toContain('/');
    expect(harness.addAllCalls[0]).toContain('/manifest.webmanifest');
    expect(harness.addAllCalls[0]).toContain('/ort/ort-wasm-simd-threaded.mjs');
    expect(harness.addAllCalls[0]).toContain(
      '/ort/ort-wasm-simd-threaded.wasm',
    );
    expect(harness.self.skipWaiting).toHaveBeenCalled();
  });

  it('removes caches from older versions during activation', async () => {
    const harness = createHarness();
    harness.cacheStores.set('kisanlens-old-app', new Map());
    harness.cacheStores.set('kisanlens-v1-app', new Map());
    harness.cacheStores.set('kisanlens-v2-app', new Map());
    harness.cacheStores.set('kisanlens-v1-model', new Map());

    let activatePromise: Promise<unknown> | undefined;

    harness.handlers.activate!({
      waitUntil: (promise) => {
        activatePromise = promise;
      },
    });

    await activatePromise;

    expect(harness.cacheStores.has('kisanlens-old-app')).toBe(false);
    expect(harness.cacheStores.has('kisanlens-v1-app')).toBe(false);
    expect(harness.cacheStores.has('kisanlens-v2-app')).toBe(true);
    expect(harness.cacheStores.has('kisanlens-v1-model')).toBe(true);
    expect(harness.self.clients.claim).toHaveBeenCalled();
  });

  it('serves the cached app shell when navigation fails offline', async () => {
    const harness = createHarness();
    const cachedShell: MockResponse = { cached: true };

    harness.cacheStores.set('kisanlens-v2-app', new Map([['/', cachedShell]]));
    harness.networkFetch.mockRejectedValue(new Error('Offline'));

    let responsePromise: Promise<MockResponse | undefined> | undefined;

    harness.handlers.fetch!({
      request: {
        method: 'GET',
        mode: 'navigate',
        url: 'https://kisanlens.test/',
      },
      respondWith: (promise) => {
        responsePromise = promise;
      },
    });

    await expect(responsePromise).resolves.toBe(cachedShell);
  });

  it('caches the ONNX model after a successful network response', async () => {
    const harness = createHarness();
    const modelResponse: MockResponse = {
      ok: true,
      clone: () => modelResponse,
    };

    harness.networkFetch.mockResolvedValue(modelResponse);

    let responsePromise: Promise<MockResponse | undefined> | undefined;

    harness.handlers.fetch!({
      request: {
        method: 'GET',
        mode: 'cors',
        url: 'https://kisanlens.test/models/model.onnx',
      },
      respondWith: (promise) => {
        responsePromise = promise;
      },
    });

    await expect(responsePromise).resolves.toBe(modelResponse);

    const modelCache = harness.cacheStores.get('kisanlens-v1-model');
    expect(modelCache?.has('https://kisanlens.test/models/model.onnx')).toBe(
      true,
    );
  });

  it('serves the cached ONNX model when offline', async () => {
    const harness = createHarness();
    const cachedModel: MockResponse = { cached: true };

    harness.cacheStores.set(
      'kisanlens-v1-model',
      new Map([['https://kisanlens.test/models/model.onnx', cachedModel]]),
    );

    harness.networkFetch.mockRejectedValue(new Error('Offline'));

    let responsePromise: Promise<MockResponse | undefined> | undefined;

    harness.handlers.fetch!({
      request: {
        method: 'GET',
        mode: 'cors',
        url: 'https://kisanlens.test/models/model.onnx',
      },
      respondWith: (promise) => {
        responsePromise = promise;
      },
    });

    await expect(responsePromise).resolves.toBe(cachedModel);
    expect(harness.networkFetch).not.toHaveBeenCalled();
  });

  it('does not intercept external or non-GET requests', () => {
    const harness = createHarness();
    const respondWith = vi.fn();

    harness.handlers.fetch!({
      request: {
        method: 'GET',
        mode: 'cors',
        url: 'https://example.com/image.jpg',
      },
      respondWith,
    });

    harness.handlers.fetch!({
      request: {
        method: 'POST',
        mode: 'cors',
        url: 'https://kisanlens.test/api',
      },
      respondWith,
    });

    expect(respondWith).not.toHaveBeenCalled();
  });
});
