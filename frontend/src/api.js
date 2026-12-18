/** API client for the Used Car Price Predictor.
 * Uses `fetch` only (no axios). Reads VITE_API_URL from environment.
 */

const API_BASE = import.meta.env.VITE_API_URL || "";

/**
 * Fetch dropdown options from GET /metadata.
 * Returns { brands, fuels, transmissions, owners }.
 */
export async function fetchMetadata() {
  const res = await fetch(`${API_BASE}/metadata`, {
    method: "GET",
    headers: { "Content-Type": "application/json" },
  });
  if (!res.ok) {
    throw new Error(`Failed to load metadata: ${res.status}`);
  }
  return res.json();
}

/**
 * Submit car features to POST /predict.
 * Returns { predicted_price_inr, model_version }.
 */
export async function predictPrice(carInput) {
  const res = await fetch(`${API_BASE}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(carInput),
  });

  if (res.status === 422) {
    const err = await res.json();
    throw { status: 422, detail: err };
  }
  if (res.status === 503) {
    throw { status: 503, detail: "Model not available" };
  }
  if (!res.ok) {
    throw new Error(`Prediction failed: ${res.status}`);
  }

  return res.json();
}
