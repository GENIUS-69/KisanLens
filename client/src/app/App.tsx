import { useEffect, useRef, useState, type ChangeEvent } from 'react';
import { useOnlineStatus } from '../hooks/useOnlineStatus';
import { preprocessImage } from '../ml/preprocessing';
import { predict } from '../ml/worker-client';
import type { Prediction } from '../ml/inference';

type Language = 'or' | 'en';

const content = {
  or: {
    greeting: 'ନମସ୍କାର, କୃଷକ ଭାଇ ଓ ଭଉଣୀ',
    description: 'ଆପଣଙ୍କ ଧାନ ଫସଲର ସ୍ୱାସ୍ଥ୍ୟ ଯାଞ୍ଚ କରିବା ପାଇଁ KisanLens କୁ ସ୍ୱାଗତ।',
    ready: 'ଆପ୍ ପ୍ରସ୍ତୁତ',
    online: 'ଇଣ୍ଟରନେଟ୍ ସଂଯୋଗ ଅଛି',
    offline: 'ଅଫଲାଇନ୍ — ଇଣ୍ଟରନେଟ୍ ସଂଯୋଗ ନାହିଁ',
    language: 'English',
    upload: 'ଧାନ ପତ୍ରର ଫଟୋ ବାଛନ୍ତୁ',
    imageHelp: 'ସ୍ପଷ୍ଟ ଭାବରେ ରୋଗ ଲକ୍ଷଣ ଦେଖାଯାଉଥିବା ଫଟୋ ବାଛନ୍ତୁ।',
    analyze: 'ଯାଞ୍ଚ କରନ୍ତୁ',
    analyzing: 'ଯାଞ୍ଚ ଚାଲିଛି…',
    changeImage: 'ଅନ୍ୟ ଫଟୋ ବାଛନ୍ତୁ',
    result: 'ଯାଞ୍ଚ ଫଳାଫଳ',
    confidence: 'ମଡେଲ୍ ବିଶ୍ୱାସ ସ୍କୋର',
    error: 'ଫଟୋ ଯାଞ୍ଚ କରିହେଲା ନାହିଁ। ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ।',
    invalidFile: 'ଦୟାକରି ଏକ ଛବି ଫାଇଲ୍ ବାଛନ୍ତୁ।',
    disclaimer:
      'ଏହି ଫଳାଫଳ କେବଳ ପ୍ରାଥମିକ ଯାଞ୍ଚ ପାଇଁ। ଏହା ନିଶ୍ଚିତ ରୋଗ ନିର୍ଣ୍ଣୟ ନୁହେଁ। ଆବଶ୍ୟକ ହେଲେ କୃଷି ବିଶେଷଜ୍ଞଙ୍କ ପରାମର୍ଶ ନିଅନ୍ତୁ।',
    diseases: {
      bacterial_leaf_blight: 'ଜୀବାଣୁଜନିତ ପତ୍ରପୋଡ଼ା',
      brown_spot: 'ବାଦାମୀ ଦାଗ',
      leaf_blast: 'ପତ୍ରପୋଡ଼ା ରୋଗ',
      tungro: 'ଟୁଙ୍ଗ୍ରୋ ରୋଗ',
      sheath_blight: 'ଖୋଳପୋଡ଼ା ରୋଗ',
      healthy: 'ସୁସ୍ଥ ଧାନ ଗଛ',
    },
  },
  en: {
    greeting: 'Hello, farmers!',
    description:
      'Welcome to KisanLens. Check the health of your paddy crop with ease.',
    ready: 'App is ready',
    online: 'Internet connection available',
    offline: 'Offline — no internet connection',
    language: 'ଓଡ଼ିଆ',
    upload: 'Choose a paddy leaf photo',
    imageHelp:
      'Choose a clear photo showing the leaf and any visible symptoms.',
    analyze: 'Analyze image',
    analyzing: 'Analyzing…',
    changeImage: 'Choose another image',
    result: 'Analysis result',
    confidence: 'Model confidence score',
    error: 'The image could not be analyzed. Please try again.',
    invalidFile: 'Please choose a valid image file.',
    disclaimer:
      'This result is for preliminary screening only, not a confirmed diagnosis. Consult an agricultural expert when needed.',
    diseases: {
      bacterial_leaf_blight: 'Bacterial Leaf Blight',
      brown_spot: 'Brown Spot',
      leaf_blast: 'Leaf Blast',
      tungro: 'Rice Tungro',
      sheath_blight: 'Sheath Blight',
      healthy: 'Healthy rice plant',
    },
  },
};

function App() {
  const [language, setLanguage] = useState<Language>('or');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const previewUrlRef = useRef<string | null>(null);
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const isOnline = useOnlineStatus();
  const text = content[language];

  useEffect(() => {
    return () => {
      if (previewUrlRef.current) {
        URL.revokeObjectURL(previewUrlRef.current);
      }
    };
  }, []);

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.currentTarget.files?.[0] ?? null;

    setPrediction(null);
    setError(null);

    if (previewUrlRef.current) {
      URL.revokeObjectURL(previewUrlRef.current);
      previewUrlRef.current = null;
    }
    setPreviewUrl(null);

    if (file && !file.type.startsWith('image/')) {
      setSelectedFile(null);
      setError(text.invalidFile);
      event.currentTarget.value = '';
      return;
    }

    if (file) {
      const url = URL.createObjectURL(file);
      previewUrlRef.current = url;
      setPreviewUrl(url);
    }

    setSelectedFile(file);
  }

  async function handleAnalyze() {
    if (!selectedFile || isAnalyzing) return;

    setIsAnalyzing(true);
    setError(null);
    setPrediction(null);

    try {
      const tensor = await preprocessImage(selectedFile);
      const result = await predict(tensor);
      setPrediction(result);
    } catch {
      setError(text.error);
    } finally {
      setIsAnalyzing(false);
    }
  }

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

        <p lang={language} className="mt-4 text-lg leading-loose text-muted">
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
          <span lang={language}>{isOnline ? text.online : text.offline}</span>
        </div>

        <div className="kisan-status mx-auto mt-3 w-fit bg-green-50 text-confidence-high">
          <span lang={language}>{text.ready}</span>
        </div>

        <div className="mt-8 border-t border-slate-200 pt-6 text-left">
          <label
            htmlFor="paddy-image"
            lang={language}
            className="block font-semibold text-text"
          >
            {text.upload}
          </label>

          <p lang={language} className="mt-2 text-sm text-muted">
            {text.imageHelp}
          </p>

          <input
            id="paddy-image"
            type="file"
            accept="image/*"
            capture="environment"
            onChange={handleFileChange}
            className="mt-4 block w-full text-sm text-text file:mr-3 file:rounded-lg file:border-0 file:bg-green-50 file:px-4 file:py-2 file:font-semibold file:text-primary"
          />

          {selectedFile && previewUrl && (
            <img
              src={previewUrl}
              alt={
                language === 'or'
                  ? 'ବଛାଯାଇଥିବା ଧାନ ପତ୍ରର ଫଟୋ'
                  : 'Selected paddy leaf'
              }
              className="mx-auto mt-5 max-h-64 w-full rounded-xl object-contain"
            />
          )}

          {selectedFile && (
            <button
              type="button"
              onClick={handleAnalyze}
              disabled={isAnalyzing}
              lang={language}
              className="kisan-button-primary mt-5 w-full disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isAnalyzing ? text.analyzing : text.analyze}
            </button>
          )}

          {selectedFile && !isAnalyzing && (
            <button
              type="button"
              onClick={() => {
                setSelectedFile(null);
                setPrediction(null);
                setError(null);
              }}
              lang={language}
              className="kisan-button-secondary mt-3 w-full"
            >
              {text.changeImage}
            </button>
          )}

          {isAnalyzing && (
            <p
              role="status"
              aria-live="polite"
              lang={language}
              className="mt-4 text-sm text-muted"
            >
              {text.analyzing}
            </p>
          )}

          {error && (
            <p
              role="alert"
              lang={language}
              className="mt-4 text-sm text-red-700"
            >
              {error}
            </p>
          )}

          {prediction && (
            <section
              aria-live="polite"
              className="mt-6 rounded-xl border border-green-200 bg-green-50 p-4 text-left"
            >
              <h2 lang={language} className="font-bold text-text">
                {text.result}
              </h2>

              <p
                lang={language}
                className="mt-3 text-lg font-semibold text-primary"
              >
                {text.diseases[prediction.className]}
              </p>

              <p lang={language} className="mt-2 text-sm text-muted">
                {text.confidence}: {(prediction.confidence * 100).toFixed(1)}%
              </p>

              <p
                lang={language}
                className="mt-4 text-xs leading-relaxed text-muted"
              >
                {text.disclaimer}
              </p>
            </section>
          )}
        </div>

        <p className="mt-6 text-sm text-muted">
          KisanLens Edge is successfully initialized.
        </p>
      </section>
    </main>
  );
}

export default App;
