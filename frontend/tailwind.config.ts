import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./hooks/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        critical: "#E5484D",
        high: "#F5A623",
        medium: "#F5D90A",
        low: "#30A46C",
        primary: "#4F8CFF",
      },
    },
  },
  plugins: [],
};

export default config;
