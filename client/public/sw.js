const CACHE_VERSION = 'kisanlens-v2';
const APP_CACHE = `${CACHE_VERSION}-app`;
// Keep the model cache independent from app-shell updates.
const MODEL_CACHE = 'kisanlens-v1-model';

// Copy the ONNX model to this public URL when preparing a deployment.
const MODEL_URL = '/models/model.onnx';

const RUNTIME_ASSETS = [
  '/ort/ort-wasm-simd-threaded.mjs',
  '/ort/ort-wasm-simd-threaded.wasm',
];

const APP_SHELL = [
  '/',
  '/manifest.webmanifest',
  '/icons/icon-192.png',
  '/icons/icon-512.png',
  ...RUNTIME_ASSETS,
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(APP_CACHE).then((cache) => cache.addAll(APP_SHELL)),
  );

  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter(
              (key) =>
                key.startsWith('kisanlens-') &&
                key !== APP_CACHE &&
                key !== MODEL_CACHE,
            )
            .map((key) => caches.delete(key)),
        ),
      ),
  );

  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  const request = event.request;

  if (request.method !== 'GET') return;

  const url = new URL(request.url);

  // Never cache cross-origin requests.
  if (url.origin !== self.location.origin) return;

  // Cache the ONNX model separately from the app shell.
  if (url.pathname === MODEL_URL) {
    event.respondWith(
      caches.open(MODEL_CACHE).then(async (cache) => {
        const cached = await cache.match(request);
        if (cached) return cached;

        const response = await fetch(request);

        if (response.ok) {
          await cache.put(request, response.clone());
        }

        return response;
      }),
    );
    return;
  }

  // Navigation: try network first, then fall back to the cached app shell.
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request).catch(async () => {
        const cache = await caches.open(APP_CACHE);
        return (await cache.match('/')) || Response.error();
      }),
    );
    return;
  }

  // Built assets, icons, and manifest: cache first.
  if (
    url.pathname.startsWith('/assets/') ||
    url.pathname.startsWith('/icons/') ||
    url.pathname.startsWith('/ort/') ||
    url.pathname === '/manifest.webmanifest'
  ) {
    event.respondWith(
      caches.match(request).then(async (cached) => {
        if (cached) return cached;

        const response = await fetch(request);

        if (response.ok) {
          const cache = await caches.open(APP_CACHE);
          await cache.put(request, response.clone());
        }

        return response;
      }),
    );
  }
});
