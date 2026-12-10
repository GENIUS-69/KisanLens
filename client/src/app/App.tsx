
function App() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-surface p-4 sm:p-6">

      <section className="kisan-card w-full max-w-[520px] text-center">

        <div className="mb-3 text-5xl" aria-hidden="true">
          🌾
        </div>

        <p className="font-bold text-primary">
          KisanLens Edge
        </p>

        <h1
          lang="or"
          className="mt-6 text-2xl font-bold leading-relaxed text-text"
        >
          ନମସ୍କାର, କୃଷକ ଭାଇ ଓ ଭଉଣୀ
        </h1>

        <p
          lang="or"
          className="mt-4 text-lg leading-loose text-muted"
        >
          ଆପଣଙ୍କ ଧାନ ଫସଲର ସ୍ୱାସ୍ଥ୍ୟ ଯାଞ୍ଚ
          କରିବା ପାଇଁ KisanLens କୁ ସ୍ୱାଗତ।
        </p>

        <div className="kisan-status mx-auto mt-6 w-fit bg-green-50 text-confidence-high">

          <span
            className="h-2.5 w-2.5 rounded-full bg-confidence-high"
            aria-hidden="true"
          />

          <span lang="or">
            ଆପ୍ ପ୍ରସ୍ତୁତ
          </span>

        </div>

        <p className="mt-6 text-sm text-muted">
          KisanLens Edge is successfully initialized.
        </p>

      </section>

    </main>
  );
}

export default App;
