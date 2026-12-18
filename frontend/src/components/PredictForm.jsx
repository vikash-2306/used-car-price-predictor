/** PredictForm - automotive spec-sheet input controls.
 *
 * Fetches dropdown options from GET /metadata on mount.
 * No hardcoded brand/fuel/transmission/owner lists.
 * Uses `fetch` only (via api.js).
 * Shows loading state during prediction; inline diagnostic error on 422/503.
 */

import { useEffect, useState } from "react";
import { fetchMetadata, predictPrice } from "../api.js";

const INITIAL_FORM = {
  brand: "",
  year: "",
  km_driven: "",
  fuel: "",
  transmission: "",
  owner: "",
  engine_cc: "",
};

const FIELD_SPECS = [
  { name: "brand", label: "Brand", type: "select", placeholder: "Select brand", metaKey: "brands" },
  { name: "year", label: "Year", type: "number", min: 1990, max: 2025, placeholder: "YYYY" },
  { name: "km_driven", label: "Km driven", type: "number", min: 0, placeholder: "0" },
  { name: "fuel", label: "Fuel", type: "select", placeholder: "Select fuel", metaKey: "fuels" },
  { name: "transmission", label: "Transmission", type: "select", placeholder: "Select transmission", metaKey: "transmissions" },
  { name: "owner", label: "Owner", type: "select", placeholder: "Select owner", metaKey: "owners" },
  { name: "engine_cc", label: "Engine CC", type: "number", min: 0, step: "0.1", placeholder: "0.0" },
];

export default function PredictForm({ onResult }) {
  const [metadata, setMetadata] = useState(null);
  const [form, setForm] = useState({ ...INITIAL_FORM });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [submitError, setSubmitError] = useState(null);

  // Fetch dropdown options on mount; no hardcoded lists.
  useEffect(() => {
    fetchMetadata()
      .then((data) => setMetadata(data))
      .catch((err) => {
        console.error("Metadata load failed:", err);
        setSubmitError("Unable to load specification options. Please try again later.");
      });
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => {
        const next = { ...prev };
        delete next[name];
        return next;
      });
    }
    setSubmitError(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    setSubmitError(null);

    const nextErrors = {};
    if (!form.brand) nextErrors.brand = "Brand is required";
    if (!form.year || Number(form.year) < 1990 || Number(form.year) > 2025) {
      nextErrors.year = "Year must be between 1990 and 2025";
    }
    if (!form.km_driven || Number(form.km_driven) < 0) {
      nextErrors.km_driven = "Km driven must be >= 0";
    }
    if (!form.fuel) nextErrors.fuel = "Fuel type is required";
    if (!form.transmission) nextErrors.transmission = "Transmission is required";
    if (!form.owner) nextErrors.owner = "Owner category is required";
    if (!form.engine_cc || Number(form.engine_cc) <= 0) {
      nextErrors.engine_cc = "Engine CC must be > 0";
    }
    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    setLoading(true);

    try {
      const result = await predictPrice({
        brand: form.brand,
        year: Number(form.year),
        km_driven: Number(form.km_driven),
        fuel: form.fuel,
        transmission: form.transmission,
        owner: form.owner,
        engine_cc: Number(form.engine_cc),
      });
      if (onResult) onResult(result);
    } catch (err) {
      if (err.status === 422) {
        setSubmitError("Invalid input. Please check your entries.");
      } else if (err.status === 503) {
        setSubmitError("Prediction service unavailable. Please try again later.");
      } else {
        setSubmitError("Unexpected error. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  if (!metadata) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px]">
        <div className="engine-pulse mb-3" />
        <p className="text-sm text-zinc-500 font-mono">Loading specification options…</p>
      </div>
    );
  }

  const fieldError = (name) => {
    const err = errors[name];
    return err ? (
      <p className="mt-1 text-xs text-red-400 font-mono">{err}</p>
    ) : null;
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid gap-4 lg:grid-cols-2">
        {FIELD_SPECS.map((field) => {
          const isSelect = field.type === "select";
          const options = field.metaKey ? metadata[field.metaKey] : [];
          return (
            <div key={field.name} className="space-y-2 stagger-3">
              <label htmlFor={field.name} className="block text-xs font-semibold text-zinc-400 tracking-wider uppercase">
                {field.label}
              </label>
              {isSelect ? (
                <select
                  id={field.name}
                  name={field.name}
                  value={form[field.name]}
                  onChange={handleChange}
                  className={`spec-select ${errors[field.name] ? "border-red-500/50" : ""}`}
                >
                  <option value="">{field.placeholder}</option>
                  {options.map((o) => (
                    <option key={o} value={o}>
                      {o}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  id={field.name}
                  name={field.name}
                  type={field.type}
                  min={field.min}
                  max={field.max}
                  step={field.step}
                  value={form[field.name]}
                  onChange={handleChange}
                  placeholder={field.placeholder}
                  className={`spec-input ${errors[field.name] ? "border-red-500/50" : ""}`}
                />
              )}
              {fieldError(field.name)}
            </div>
          );
        })}
      </div>

      {submitError && (
        <div className="diagnostic-banner">
          <span className="flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-red-500 animate-chassis-blink" />
            <span className="font-mono">DIAGNOSTIC:</span>
          </span>
          {submitError}
        </div>
      )}

      <button
        type="submit"
        disabled={loading || !metadata}
        className="btn-primary"
      >
        {loading ? (
          <>
            <span className="engine-pulse mr-2" />
            Estimating price…
          </>
        ) : (
          "Estimate Price"
        )}
      </button>
    </form>
  );
}
