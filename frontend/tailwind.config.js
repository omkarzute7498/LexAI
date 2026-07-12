/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: {
          950: '#0B0E13',
          900: '#0E1116',
          800: '#161B22',
          700: '#1E252E',
          600: '#2A323D',
        },
        paper: {
          50: '#FAF8F3',
          100: '#F3EFE6',
          200: '#E8E6E1',
        },
        seal: {
          DEFAULT: '#B3441E',
          light: '#CC5A30',
          dark: '#8A3216',
        },
        gilt: {
          DEFAULT: '#C9A227',
          light: '#DDBE55',
        },
        muted: '#8B93A1',
      },
      fontFamily: {
        display: ['"Source Serif 4"', 'Georgia', 'serif'],
        sans: ['"Manrope"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      backdropBlur: {
        xs: '2px',
      },
      boxShadow: {
        glass: '0 8px 32px 0 rgba(0, 0, 0, 0.28)',
        seal: '0 0 0 1px rgba(179, 68, 30, 0.35)',
      },
      borderRadius: {
        xl2: '1.25rem',
      },
    },
  },
  plugins: [],
}
