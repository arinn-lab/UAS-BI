module.exports = {
  content: { relative: true, files: ["../*.py"] },
  prefix: "tw-",
  important: true,
  corePlugins: { preflight: false },
  theme: {
    extend: {
      colors: {
        tinta: { DEFAULT: "#1C1430", lemah: "#5C5470" },
        garis: "#E4E0EC",
        ungu: { 50: "#F1EDFB", 100: "#E9E2FB", 300: "#C9BCF0", 500: "#7B61C9", 600: "#6A4FC0", 700: "#4B3596" },
        rose: { 50: "#FEF3F2", 200: "#FECDCA", 700: "#B42318", 800: "#912018" },
      },
      boxShadow: { kartu: "0 12px 30px -16px rgba(28, 20, 48, 0.45)" },
    },
  },
};
