module.exports = {
  content: { relative: true, files: ["../*.py"] },
  prefix: "tw-",
  important: true,
  corePlugins: { preflight: false },
  theme: {
    extend: {
      colors: {
        tinta: { DEFAULT: "#1E1B26", lemah: "#6B6878" },
        garis: "#E6E4EA",
        ungu: { 50: "#F1EAF8", 700: "#6B2FA0" },
        rose: { 50: "#FDF1F4", 200: "#F0C9D5", 700: "#A3264A", 800: "#7E1C39" },
      },
    },
  },
};
