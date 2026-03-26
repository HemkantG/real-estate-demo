/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,jsx}',
    './components/**/*.{js,jsx}',
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50:  '#faf6ef',
          100: '#f3e8d0',
          200: '#e5d0a3',
          300: '#d4b476',
          400: '#c4995a',
          500: '#b8924f',
          600: '#a07a3e',
          700: '#856334',
          800: '#6d502c',
          900: '#5a4226',
        },
        accent: {
          50:  '#faf6ef',
          100: '#f3e8d0',
          200: '#e5d0a3',
          300: '#d4b476',
          400: '#c4995a',
          500: '#b8924f',
        },
        luxury: {
          gold:       '#c6a55a',
          goldLight:  '#e0cc91',
          goldSoft:   '#d4be7e',
          goldDim:    '#8a7244',
          goldDeep:   '#a08842',
          cream:      '#f5f0e8',
          champagne:  '#f7f2ea',
          ivory:      '#faf8f4',
          charcoal:   '#18181f',
          midnight:   '#08080c',
          surface:    '#101014',
          surfaceAlt: '#141419',
          pearl:      '#ede8df',
          onyx:       '#0d0d12',
          platinum:   '#9c9a93',
        },
      },
      fontFamily: {
        display: ['var(--font-display)', 'Georgia', 'serif'],
        editorial: ['var(--font-editorial)', 'Georgia', 'serif'],
        body: ['var(--font-body)', 'system-ui', 'sans-serif'],
        accent: ['var(--font-accent)', 'Georgia', 'serif'],
      },
      letterSpacing: {
        'ultra-wide': '0.25em',
        'luxe': '0.35em',
      },
      animation: {
        'float': 'float 8s ease-in-out infinite',
        'float-slow': 'float 12s ease-in-out infinite',
        'glow': 'glow 3s ease-in-out infinite alternate',
        'glow-subtle': 'glow-subtle 4s ease-in-out infinite alternate',
        'pulse-ring': 'pulse-ring 2s cubic-bezier(0.215, 0.61, 0.355, 1) infinite',
        'shimmer': 'shimmer 2.5s linear infinite',
        'slide-up': 'slide-up 0.6s cubic-bezier(0.16, 1, 0.3, 1)',
        'scale-in': 'scale-in 0.4s cubic-bezier(0.16, 1, 0.3, 1)',
        'fade-in': 'fade-in 0.8s ease-out',
        'fade-up': 'fade-up 0.8s cubic-bezier(0.16, 1, 0.3, 1)',
        'orb-breathe': 'orb-breathe 4s ease-in-out infinite',
        'wave': 'wave 1.5s ease-in-out infinite',
        'gold-shine': 'gold-shine 3s linear infinite',
        'ken-burns': 'ken-burns 25s ease-in-out infinite alternate',
        'border-glow': 'border-glow 3s ease-in-out infinite alternate',
        'reveal': 'reveal 1s cubic-bezier(0.16, 1, 0.3, 1)',
        'translate-blink': 'translate-blink 2s ease-in-out infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-20px)' },
        },
        glow: {
          '0%': { boxShadow: '0 0 20px rgba(198, 165, 90, 0.2)' },
          '100%': { boxShadow: '0 0 50px rgba(198, 165, 90, 0.4), 0 0 100px rgba(198, 165, 90, 0.1)' },
        },
        'glow-subtle': {
          '0%': { boxShadow: '0 0 15px rgba(198, 165, 90, 0.08)' },
          '100%': { boxShadow: '0 0 40px rgba(198, 165, 90, 0.15), 0 0 80px rgba(198, 165, 90, 0.05)' },
        },
        'pulse-ring': {
          '0%': { transform: 'scale(0.8)', opacity: '1' },
          '80%, 100%': { transform: 'scale(2.4)', opacity: '0' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        'slide-up': {
          '0%': { transform: 'translateY(30px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        'scale-in': {
          '0%': { transform: 'scale(0.9)', opacity: '0' },
          '100%': { transform: 'scale(1)', opacity: '1' },
        },
        'fade-in': {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        'fade-up': {
          '0%': { opacity: '0', transform: 'translateY(30px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        'orb-breathe': {
          '0%, 100%': { transform: 'scale(1)', boxShadow: '0 0 30px rgba(198, 165, 90, 0.3)' },
          '50%': { transform: 'scale(1.06)', boxShadow: '0 0 60px rgba(198, 165, 90, 0.5)' },
        },
        wave: {
          '0%, 100%': { transform: 'scaleY(0.5)' },
          '50%': { transform: 'scaleY(1.5)' },
        },
        'gold-shine': {
          '0%': { backgroundPosition: '200% center' },
          '100%': { backgroundPosition: '-200% center' },
        },
        'ken-burns': {
          '0%': { transform: 'scale(1)' },
          '100%': { transform: 'scale(1.12)' },
        },
        'border-glow': {
          '0%': { borderColor: 'rgba(198, 165, 90, 0.08)' },
          '100%': { borderColor: 'rgba(198, 165, 90, 0.2)' },
        },
        reveal: {
          '0%': { clipPath: 'inset(0 100% 0 0)' },
          '100%': { clipPath: 'inset(0 0 0 0)' },
        },
        'translate-blink': {
          '0%, 100%': { opacity: '0.35' },
          '50%': { opacity: '1' },
        },
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
      },
      boxShadow: {
        'luxury': '0 25px 60px -12px rgba(0, 0, 0, 0.6), 0 0 40px rgba(198, 165, 90, 0.04)',
        'luxury-hover': '0 35px 80px -12px rgba(0, 0, 0, 0.7), 0 0 60px rgba(198, 165, 90, 0.08)',
        'luxury-gold': '0 0 50px rgba(198, 165, 90, 0.1), 0 25px 50px -12px rgba(0, 0, 0, 0.5)',
        'inner-glow': 'inset 0 1px 0 0 rgba(198, 165, 90, 0.06)',
      },
    },
  },
  plugins: [],
};
