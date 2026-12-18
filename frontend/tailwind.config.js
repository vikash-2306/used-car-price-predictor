/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        accent: "#F59E0B", // tachometer amber
        "accent-hover": "#D97706",
        garage: {
          900: "#0B0C0F", // asphalt base
          800: "#14161B", // panel surface
          700: "#1F2329", // elevated surface
          600: "#2A2F38", // hairline
        },
      },
      fontFamily: {
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
      fontWeight: {
        hairline: "100",
        thin: "200",
      },
      keyframes: {
        "gauge-sweep": {
          "0%": { transform: "rotate(-135deg)" },
          "100%": { transform: "rotate(var(--to-deg))" },
        },
        "count-up": {
          "0%": { transform: "translateY(10px)", opacity: "0" },
          "100%": { transform: "translateY(0)", opacity: "1" },
        },
        "engine-pulse": {
          "0%, 100%": { opacity: "0.6", transform: "scale(1)" },
          "50%": { opacity: "1", transform: "scale(1.02)" },
        },
        "telemetry-scan": {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(100%)" },
        },
        "fade-in-up": {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "chassis-blink": {
          "0%, 100%": { opacity: "0.4" },
          "50%": { opacity: "1" },
        },
      },
      animation: {
        "gauge-sweep": "gauge-sweep 0.8s cubic-bezier(0.23, 1, 0.32, 1) forwards",
        "count-up": "count-up 0.6s ease-out forwards",
        "engine-pulse": "engine-pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "telemetry-scan": "telemetry-scan 3s linear infinite",
        "fade-in-up": "fade-in-up 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards",
        "chassis-blink": "chassis-blink 2s ease-in-out infinite",
      },
      transitionTimingFunction: {
        "spring": "cubic-bezier(0.34, 1.56, 0.64, 1)",
      },
    },
  },
  plugins: [],
};
