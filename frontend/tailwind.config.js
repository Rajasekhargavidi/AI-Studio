/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        bg:       "#080812",
        surface:  "rgba(255,255,255,0.04)",
        border:   "rgba(255,255,255,0.08)",
        accent:   "#7c3aed",
        "accent-blue": "#2563eb",
        muted:    "rgba(248,250,252,0.55)",
      },
      backgroundImage: {
        "radial-glow":
          "radial-gradient(ellipse 80% 60% at 50% -10%, rgba(124,58,237,0.25), transparent)",
        "gradient-cta":
          "linear-gradient(135deg, #7c3aed 0%, #2563eb 100%)",
      },
      keyframes: {
        "fade-up": {
          "0%":   { opacity: 0, transform: "translateY(16px)" },
          "100%": { opacity: 1, transform: "translateY(0)" },
        },
        pulse_soft: {
          "0%,100%": { opacity: 1 },
          "50%":     { opacity: 0.6 },
        },
      },
      animation: {
        "fade-up":    "fade-up 0.4s ease both",
        pulse_soft:   "pulse_soft 2s ease infinite",
      },
    },
  },
  plugins: [],
};
