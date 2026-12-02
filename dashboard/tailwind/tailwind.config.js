module.exports = {
  content: { relative: true, files: ["../*.py"] },
  prefix: "tw-",
  important: true,
  corePlugins: { preflight: false },
  theme: {
    extend: {
      colors: {
        tinta: { DEFAULT: "#2E2640", lemah: "#6D6484" },
        garis: "#EADFF5",
        ungu: { 50: "#F4EEFC", 100: "#E7DEF6", 300: "#C9B8F2", 500: "#8A6CD1", 700: "#5B3FA0" },
        rose: { 50: "#FFF1F3", 100: "#FFE0E6", 200: "#F8C6D0", 700: "#C0344D", 800: "#9A2238" },
      },
    },
  },
};
