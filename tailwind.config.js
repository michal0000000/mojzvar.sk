/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      colors: {
        cad: {
          ink: '#111315',
          muted: '#374151',
          slate: '#64748B',
          line: 'rgba(15, 23, 42, 0.12)',
          surface: '#F4F6F8',
          lime: 'rgb(var(--accent-status-rgb) / <alpha-value>)',
          orange: 'rgb(var(--accent-action-rgb) / <alpha-value>)',
        },
      },
    },
  },
  plugins: [],
};
