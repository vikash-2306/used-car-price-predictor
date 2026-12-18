/** ResultCard - automotive gauge + odometer readout.
 *
 * Displays the predicted price prominently via an animated odometer count-up
 * and a tachometer gauge arc that sweeps to the estimated price bracket.
 * Spec summary badges styled like chassis badges.
 */

import { useEffect, useState, useRef } from "react";

const GAUGE_MAX = 1500000; // ₹15L max on gauge
const GAUGE_START_DEG = -135;
const GAUGE_END_DEG = 135;
const GAUGE_SWEEP = GAUGE_END_DEG - GAUGE_START_DEG; // 270 degrees

export default function ResultCard({ predictedPrice, modelVersion }) {
  const [animatedPrice, setAnimatedPrice] = useState(0);
  const [gaugeDeg, setGaugeDeg] = useState(GAUGE_START_DEG);
  const rafRef = useRef(null);

  useEffect(() => {
    if (predictedPrice == null) {
      setAnimatedPrice(0);
      setGaugeDeg(GAUGE_START_DEG);
      return;
    }

    // Count-up animation for price
    let startTime = null;
    const startVal = 0;
    const endVal = predictedPrice;
    const duration = 900;

    const step = (now) => {
      if (!startTime) startTime = now;
      const progress = Math.min((now - startTime) / duration, 1);
      // ease-out-cubic
      const ease = 1 - Math.pow(1 - progress, 3);
      setAnimatedPrice(startVal + (endVal - startVal) * ease);
      if (progress < 1) {
        rafRef.current = requestAnimationFrame(step);
      }
    };
    rafRef.current = requestAnimationFrame(step);

    // Gauge needle sweep
    const pct = Math.min(Math.max(endVal / GAUGE_MAX, 0), 1);
    const targetDeg = GAUGE_START_DEG + pct * GAUGE_SWEEP;
    setGaugeDeg(targetDeg);

    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [predictedPrice]);

  if (predictedPrice == null) {
    return null;
  }

  const formattedPrice = predictedPrice.toLocaleString("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  });

  const formattedAnimated = animatedPrice.toLocaleString("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  });

  const priceBracket =
    predictedPrice < 300000
      ? "Entry"
      : predictedPrice < 700000
        ? "Mid"
        : predictedPrice < 1200000
          ? "Premium"
          : "Luxury";

  const bracketLabel =
    priceBracket === "Entry"
      ? "ENTRY LEVEL"
      : priceBracket === "Mid"
        ? "MID RANGE"
        : priceBracket === "Premium"
          ? "PREMIUM"
          : "LUXURY";

  return (
    <section className="flex flex-col gap-4 lg:sticky lg:top-24">
      <div className="result-card relative group">
        {/* Gauge header */}
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-xs font-bold text-zinc-400 tracking-widest uppercase">
              Valuation gauge
            </h2>
            <span className="mt-1 text-xs text-accent font-mono font-bold">
              {bracketLabel}
            </span>
          </div>
          <span className="text-xs text-zinc-500 font-mono uppercase tracking-wider">
            Model v{modelVersion}
          </span>
        </div>

        {/* SVG Tachometer */}
        <div className="gauge-wrap">
          <svg
            className="gauge-svg"
            viewBox="0 0 200 140"
            xmlns="http://www.w3.org/2000/svg"
          >
            <defs>
              <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#B45309" />
                <stop offset="50%" stopColor="#F59E0B" />
                <stop offset="100%" stopColor="#B45309" />
              </linearGradient>
            </defs>
            {/* Gauge arc background */}
            <path
              d="M 30 100 A 70 70 0 0 1 170 100"
              fill="none"
              stroke="zinc-800"
              strokeWidth="14"
              strokeLinecap="round"
            />
            {/* Gauge arc progress */}
            <path
              id="gauge-arc"
              d="M 30 100 A 70 70 0 0 1 170 100"
              fill="none"
              stroke="url(#gaugeGradient)"
              strokeWidth="14"
              strokeLinecap="round"
              strokeDasharray="220"
              strokeDashoffset="220"
              className="gauge-arc-animate"
            />
            {/* Center pivot */}
            <circle cx="100" cy="100" r="6" fill="accent" />
            {/* Needle */}
            <path
              className={`gauge-needle ${
                predictedPrice != null ? "sweeping" : ""
              }`}
              d="M 100 92 L 100 30 L 106 32 L 106 90 Z"
              fill="accent"
            />
            {/* Tick marks */}
            {[0, 1, 2, 3, 4, 5].map((i) => {
              const deg = GAUGE_START_DEG + (i / 5) * GAUGE_SWEEP;
              const rad = (deg * Math.PI) / 180;
              const x1 = 100 + 68 * Math.cos(rad);
              const y1 = 100 + 68 * Math.sin(rad);
              const x2 = 100 + 78 * Math.cos(rad);
              const y2 = 100 + 78 * Math.sin(rad);
              return (
                <line
                  key={i}
                  x1={x1}
                  y1={y1}
                  x2={x2}
                  y2={y2}
                  stroke="zinc-700"
                  strokeWidth="2"
                  strokeLinecap="round"
                />
              );
            })}
            {/* Labels */}
            <text x="30" y="125" fill="zinc-500" fontSize="10" fontFamily="monospace" textAnchor="start">
              ₹0
            </text>
            <text x="100" y="125" fill="zinc-500" fontSize="10" fontFamily="monospace" textAnchor="middle">
              ₹7.5L
            </text>
            <text x="170" y="125" fill="zinc-500" fontSize="10" fontFamily="monospace" textAnchor="end">
              ₹15L
            </text>
          </svg>
        </div>

        {/* Odometer price readout */}
        <div className="mt-6 flex items-baseline gap-2">
          <span className="text-5xl font-hairline text-zinc-100 font-mono tabular-nums animate-count-up">
            ₹{Math.floor(animatedPrice).toLocaleString("en-IN")}
          </span>
          <span className="text-sm text-zinc-500 font-mono align-baseline">estimated asking price</span>
        </div>

        <p className="mt-1 text-xs text-zinc-500">
          Based on submitted vehicle specifications. Actual market prices may vary.
        </p>
      </div>

      {/* Spec summary badges */}
      <div className="spec-sheet">
        <div className="spec-row">
          <span className="spec-label">Price bracket</span>
          <span className="spec-badge">
            <span className="spec-icon" aria-hidden="true">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="2" y="7" width="20" height="14" rx="2" ry="2" />
                <line x1="7" y1="7" x2="7" y2="14" />
                <line x1="12" y1="17" x2="12" y2="21" />
                <line x1="17" y1="17" x2="17" y2="21" />
              </svg>
            </span>
            <span className="spec-val">{bracketLabel}</span>
          </span>
        </div>
        <div className="spec-row">
          <span className="spec-label">Gauge position</span>
          <span className="spec-badge">
            <span className="spec-icon" aria-hidden="true">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10" />
                <polyline points="12 6 12 18 16 14" />
              </svg>
            </span>
            <span className="spec-val">
              {((Math.min(Math.max(predictedPrice / GAUGE_MAX, 0), 1)) * 100).toFixed(0)}%
            </span>
          </span>
        </div>
      </div>
    </section>
  );
}
