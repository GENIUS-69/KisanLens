import { useState } from 'react';
import { useOnlineStatus } from '../hooks/useOnlineStatus';

type Language = 'or' | 'en';

const content = {
  or: {
    greeting: 'ନମସ୍କାର, କୃଷକ ଭାଇ ଓ ଭଉଣୀ',
    description:
      'ଆପଣଙ୍କ ଧାନ ଫସଲର ସ୍ୱାସ୍ଥ୍ୟ ଯାଞ୍ଚ କରିବା ପାଇଁ KisanLens କୁ ସ୍ୱାଗତ।',
    ready: 'ଆପ୍ ପ୍ରସ୍ତୁତ',
    online: 'ଇଣ୍ଟରନେଟ୍ ସଂଯୋଗ ଅଛି',
    offline: 'ଅଫଲାଇନ୍ — ଇଣ୍ଟରନେଟ୍ ସଂଯୋଗ ନାହିଁ',
    language: 'English',
  },
  en: {
    greeting: 'Hello, farmers!',
    description:
      'Welcome to KisanLens. Check the health of your paddy crop with ease.',
    ready: 'App is ready',
    online: 'Internet connection available',
    offline: 'Offline — no internet connection',
    language: 'ଓଡ଼ିଆ',
  },
};

function App() {
  const [language, setLanguage] = useState<Language>('or');
  const isOnline = useOnlineStatus();
  const text = content[language];

  return (
    <main className="flex min-h-screen items-center justify-center bg-surface p-4 sm:p-6">
      <section className="kisan-card w-full max-w-130 text-center">
        <div className="mb-3 text-5xl" aria-hidden="true">
          🌾
        </div>

        <p className="font-bold text-primary">KisanLens Edge</p>

        <div className="mt-5 flex justify-center">
          <button
            type="button"
            className="kisan-button-secondary"
            onClick={() =>
              setLanguage((current) => (current === 'or' ? 'en' : 'or'))
            }
            aria-label={`Switch language to ${text.language}`}
          >
            {text.language}
          </button>
        </div>

        <h1
          lang={language}
          className="mt-6 text-2xl font-bold leading-relaxed text-text"
        >
          {text.greeting}
        </h1>

        <p
          lang={language}
          className="mt-4 text-lg leading-loose text-muted"
        >
          {text.description}
        </p>

        <div
          className={`kisan-status mx-auto mt-6 w-fit ${
            isOnline
              ? 'bg-green-50 text-confidence-high'
              : 'bg-slate-100 text-offline'
          }`}
          role="status"
          aria-live="polite"
        >
          <span
            className={`h-2.5 w-2.5 rounded-full ${
              isOnline ? 'bg-confidence-high' : 'bg-offline'
            }`}
            aria-hidden="true"
          />
          <span lang={language}>
            {isOnline ? text.online : text.offline}
          </span>
        </div>

        <div className="kisan-status mx-auto mt-3 w-fit bg-green-50 text-confidence-high">
          <span lang={language}>{text.ready}</span>
        </div>

        <p className="mt-6 text-sm text-muted">
          KisanLens Edge is successfully initialized.
        </p>
      </section>
    </main>
  );
}

export default App;
