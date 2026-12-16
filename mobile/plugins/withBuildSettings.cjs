const {
  withGradleProperties,
  withAppBuildGradle,
} = require("expo/config-plugins");
module.exports = function withBuildSettings(config) {
  config = withGradleProperties(config, (result) => {
    const values = {
      "android.cmakeVersion": "3.31.6",
      "expo.android.cmakeObjectPathMax": "240",
      "org.gradle.workers.max": "1",
      "kotlin.compiler.execution.strategy": "in-process",
    };
    for (const [key, value] of Object.entries(values)) {
      result.modResults = result.modResults.filter(
        (item) => item.type !== "property" || item.key !== key,
      );
      result.modResults.push({ type: "property", key, value });
    }
    return result;
  });
  return withAppBuildGradle(config, (result) => {
    if (
      !result.modResults.contents.includes("// PBL4 bounded native compilation")
    ) {
      result.modResults.contents +=
        '\n// PBL4 bounded native compilation\nandroid { defaultConfig { externalNativeBuild { cmake { arguments "-DCMAKE_JOB_POOLS=compile=1", "-DCMAKE_JOB_POOL_COMPILE=compile" } } } }\n';
    }
    return result;
  });
};
