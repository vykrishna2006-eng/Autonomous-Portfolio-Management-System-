/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Dark institutional theme
        'dark-bg': '#0a0e1a',
        'dark-surface': '#131824',
        'dark-border': '#1f2937',
        'electric-blue': '#3b82f6',
        'emerald': '#10b981',
        'amber': '#f59e0b',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
