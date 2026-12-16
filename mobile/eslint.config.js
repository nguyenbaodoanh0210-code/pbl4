const { defineConfig } = require("eslint/config");
const expoConfig = require("eslint-config-expo/flat");

module.exports = defineConfig([
  {
    ignores: [
      "dist/**",
      "dist-ios/**",
      "android/**",
      "ios/**",
      "artifacts/**",
      ".expo/**",
    ],
  },
  expoConfig,
]);
