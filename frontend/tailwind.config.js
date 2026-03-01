/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        'pulse-purple': '#7C3AED',
        'pulse-cyan': '#06B6D4',
        'pulse-green': '#10B981',
        'pulse-red': '#EF4444',
        'pulse-dark': '#0F0F23',
        'pulse-card': '#1A1A35',
        'pulse-border': '#2D2D55',
      },
      fontFamily: {
        display: ['Rajdhani', 'sans-serif'],
        body: ['Inter', 'sans-serif'],
      },
      animation: {
        'pulse-glow': 'pulseGlow 2s ease-in-out infinite',
      },
      keyframes: {
        pulseGlow: {
          '0%, 100%': { boxShadow: '0 0 8px rgba(124, 58, 237, 0.4)' },
          '50%': { boxShadow: '0 0 24px rgba(124, 58, 237, 0.9)' },
        },
      },
    },
  },
  plugins: [],
}
