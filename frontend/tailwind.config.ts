import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        background: "var(--background)",
        foreground: "var(--foreground)",
        border: "var(--border)",
        card: "var(--card)",
        "card-foreground": "var(--card-foreground)",
        primary: {
          DEFAULT: "#00f2fe",
          dark: "#4facfe",
        },
        secondary: {
          DEFAULT: "#1e293b",
          dark: "#0f172a",
        },
        accent: {
          green: "#00e676",
          red: "#ff1744",
          orange: "#ff9100",
          purple: "#d500f9"
        }
      },
      backgroundImage: {
        "gradient-premium": "linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #020617 100%)",
        "gradient-glow": "linear-gradient(90deg, #4facfe 0%, #00f2fe 100%)",
      },
      animation: {
        "pulse-fast": "pulse 1.2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "fade-in": "fadeIn 0.3s ease-out forwards",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0", transform: "translateY(5px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        }
      }
    },
  },
  plugins: [],
};
export default config;
