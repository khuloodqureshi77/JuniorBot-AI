/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui'],
        display: ['Poppins', 'sans-serif'],
      },
      colors: {
        sidebar: '#1f1f1f',
        card: '#2b2b2b',
        glow: '#00ff88',
        neonPink: '#ff00ff',
        neonBlue: '#00ffff',
        lightBg: '#f9fafb',
        darkBg: '#111827',
      },
      backgroundImage: {
        'neon-gradient': 'linear-gradient(to right, #ff00ff, #00ffff)',
      },
      boxShadow: {
        neon: '0 0 10px rgba(0,255,136,0.6)',
        pinkGlow: '0 0 15px rgba(255, 0, 255, 0.5)',
        blueGlow: '0 0 15px rgba(0, 255, 255, 0.5)',
      },
      borderRadius: {
        xl: '1rem',
        '2xl': '1.25rem',
        full: '9999px',
      },
      transitionProperty: {
        spacing: 'margin, padding',
        colors: 'color, background-color, border-color',
      },
      animation: {
        pulseSlow: 'pulse 3s infinite',
        float: 'float 3s ease-in-out infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-5px)' },
        },
      },
    },
  },
  plugins: [],
}

