/** App - Automotive Telemetry / Garage Spec-Sheet layout.
 *
 * Visual hierarchy:
 *  - Header: muted supporting text (secondary)
 *  - Main: spec-sheet form (primary input zone) + result card with gauge (primary output zone)
 *  - Primary action: "Estimate Price" button (unmistakable focal point)
 *  - Footer: muted disclaimer
 * Palette: asphalt/garage dark base + single amber/tachometer accent.
 */

import { useState } from "react";
import PredictForm from "./components/PredictForm";
import ResultCard from "./components/ResultCard";

export default function App() {
  const [predictedPrice, setPredictedPrice] = useState(null);
  const [modelVersion, setModelVersion] = useState(null);

  return (
    <div className="min-h-screen bg-garage-900 text-zinc-100 relative overflow-hidden">
      {/* Telemetry grid background */}
      <div className="telemetry-grid" />
      <div className="telemetry-scan animate-telemetry-scan" />

      {/* Header section */}
      <header className="relative z-10 max-w-5xl mx-auto px-6 py-8 sm:px-8 lg:px-10 stagger-1">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded border border-zinc-700 bg-zinc-800 flex items-center justify-center">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="accent" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="8" />
                <line x1="12" y1="8" x2="12" y2="16" />
                <line x1="8" y1="12" x2="16" y2="12" />
              </svg>
            </div>
            <div>
              <h1 className="text-xl font-bold text-zinc-100 tracking-tight">GARAGE SPEC</h1>
              <p className="text-xs text-zinc-500 tracking-widest uppercase">Used Car Price Predictor — India</p>
            </div>
          </div>
          <div className="flex items-center gap-2 text-xs text-zinc-500">
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-accent animate-chassis-blink" />
              System online
            </span>
          </div>
        </div>
        <p className="mt-4 text-sm text-zinc-500 max-w-md lg:max-w-lg">
          Submit vehicle specifications to receive an estimated asking price in INR.
          All spec fields are required.
        </p>
      </header>

      <main className="relative z-10 max-w-5xl mx-auto px-6 pb-16 sm:px-8 lg:px-10">
        <div className="grid gap-8 lg:grid-cols-[1fr_420px] stagger-2">
          {/* Spec sheet form */}
          <section className="flex flex-col gap-4">
            <PredictForm onResult={(result) => {
              setPredictedPrice(result.predicted_price_inr);
              setModelVersion(result.model_version);
            }} />
          </section>

          {/* Result card */}
          <ResultCard
            predictedPrice={predictedPrice}
            modelVersion={modelVersion}
            sticky
          />
        </div>
      </main>

      {/* Footer */}
      <footer className="relative z-10 max-w-5xl mx-auto px-6 py-8 sm:px-8 lg:px-10 stagger-3">
        <div className="border-t border-zinc-800 pt-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <p className="text-xs text-zinc-500">
            Indicative estimate only, not a market valuation. Demo-grade production
            template — no authentication. Predictions logged to SQLite.
          </p>
          <div className="flex items-center gap-2 text-[10px] text-zinc-600">
            <span className="w-1 h-1 rounded-full bg-zinc-500" />
            v1.0.0 &nbsp;|&nbsp; Ridge regression on log₁(price)
          </div>
        </div>
      </footer>
    </div>
  );
}
