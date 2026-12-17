/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        forest: {
          50: '#F2F6F2',
          100: '#E1EAE2',
          200: '#C3D5C5',
          500: '#3D6B42',
          600: '#2F5233',
          700: '#244028',
          800: '#1B301E',
          900: '#142416',
        },
        olive: {
          100: '#ECEFE8',
          300: '#B5C2A8',
          500: '#6B7F5E',
          600: '#56674A',
        },
        beige: {
          50: '#FAF8F4',
          100: '#F6F3EC',
          200: '#EBE4D5',
          300: '#DDD2BC',
          400: '#C7B89B',
        },
        harvest: {
          100: '#FBEBD9',
          400: '#E59445',
          500: '#D97724',
          600: '#C25E00',
        },
        soil: {
          700: '#3E3A32',
          900: '#1F2922',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
