/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          bg: '#050816',
          card: '#111827',
          blue: '#38BDF8',
          purple: '#8B5CF6',
          darkBlue: '#0a0f2b',
        },
        agent: {
          50: '#f0f9ff',
          100: '#e0f2fe',
          500: '#0ea5e9',
          600: '#0284c7',
          700: '#0369a1',
          900: '#0c4a6e',
        },
      },
      boxShadow: {
        'glow-blue': '0 0 15px rgba(56, 189, 248, 0.3)',
        'glow-purple': '0 0 15px rgba(139, 92, 246, 0.3)',
        'glow-combined': '0 0 20px rgba(56, 189, 248, 0.2), 0 0 20px rgba(139, 92, 246, 0.2)',
      },
    },
  },
  plugins: [],
}
