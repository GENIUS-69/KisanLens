function App() {
  return (
    <main className="app-container">
      <section className="welcome-card">
        <div className="brand-icon" aria-hidden="true">
          🌾
        </div>

        <p className="brand-name">
          KisanLens Edge
        </p>

        <h1 lang="or">
          ନମସ୍କାର, କୃଷକ ଭାଇ ଓ ଭଉଣୀ
        </h1>

        <p className="welcome-description" lang="or">
          ଆପଣଙ୍କ ଧାନ ଫସଲର ସ୍ୱାସ୍ଥ୍ୟ ଯାଞ୍ଚ
          କରିବା ପାଇଁ KisanLens କୁ ସ୍ୱାଗତ।
        </p>

        <div className="status-indicator">
          <span className="status-dot" />

          <span lang="or">
            ଆପ୍ ପ୍ରସ୍ତୁତ
          </span>
        </div>

        <p className="setup-message">
          KisanLens Edge is successfully initialized.
        </p>
      </section>
    </main>
  );
}

export default App;
