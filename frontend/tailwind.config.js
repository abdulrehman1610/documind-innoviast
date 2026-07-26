/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './index.html',
    './src/**/*.{vue,js,ts,jsx,tsx}',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Base (dark theme) — Design.md
        'bg-base': '#0B0E14',
        'surface-1': '#12151F',
        'surface-2': '#1A1E2A',
        'border-div': '#242836',
        'text-primary': '#F2F3F7',
        'text-secondary': '#8B90A0',
        'text-muted': '#5C6070',

        // Brand
        'brand-purple': '#7C6CF0',
        'brand-magenta': '#C864D8',
        'brand-coral': '#F0708F',
        'accent': '#8C7CF5',

        // Semantic
        'grounded': '#3FCF8E',
        'fallback': '#F0A857',
        'error': '#F0616B',
        'info': '#5FA8F0',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      borderRadius: {
        'sm-card': '8px',
        'md-card': '12px',
        'lg-card': '24px',
        'pill': '9999px',
      },
      boxShadow: {
        'card-hover': '0 8px 24px rgba(140,124,245,0.12)',
        'orb-glow': '0 0 40px rgba(200,100,216,0.35)',
        'modal': '0 16px 48px rgba(0,0,0,0.5)',
      },
      spacing: {
        '4.5': '18px',
      },
    },
  },
  plugins: [],
}
