import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        lab: {
          50: "#f0f9ff",
          100: "#e0f2fe",
          200: "#bae6fd",
          300: "#7dd3fc",
          400: "#38bdf8",
          500: "#0ea5e9",
          600: "#0284c7",
          700: "#0369a1",
          800: "#075985",
          900: "#0c4a6e",
        },
        well: {
          empty: "#f3f4f6",
          sample: "#3b82f6",
          reagent: "#10b981",
          control: "#f59e0b",
          reserved: "#6b7280",
          completed: "#22c55e",
          failed: "#ef4444",
          "in-progress": "#eab308",
          invalid: "#dc2626",
        },
      },
      spacing: {
        well: "1.75rem",
        "well-sm": "1rem",
      },
    },
  },
  plugins: [],
};

export default config;
