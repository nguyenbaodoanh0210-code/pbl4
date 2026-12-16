const {
  withAndroidManifest,
  withDangerousMod,
} = require("expo/config-plugins");
const fs = require("node:fs");
const path = require("node:path");

// Keep plaintext exceptions narrow: only the explicitly configured demo host.
module.exports = function withLocalNetwork(config) {
  const input = process.env.EXPO_PUBLIC_API_URL;
  let host;
  if (input) {
    const url = new URL(input);
    if (url.protocol === "http:") {
      host = url.hostname;
      if (
        !/^(localhost|127\.0\.0\.1|10\.(\d{1,3}\.){2}\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|[a-zA-Z0-9-]+\.local)$/.test(
          host,
        )
      ) {
        throw new Error(
          "HTTP demo host must be a private LAN address. Use HTTPS for remote access.",
        );
      }
    }
  }
  config = withAndroidManifest(config, (result) => {
    result.modResults.manifest.application[0].$[
      "android:networkSecurityConfig"
    ] = "@xml/pbl_network_security";
    return result;
  });
  return withDangerousMod(config, [
    "android",
    async (result) => {
      const folder = path.join(
        result.modRequest.platformProjectRoot,
        "app/src/main/res/xml",
      );
      fs.mkdirSync(folder, { recursive: true });
      fs.writeFileSync(
        path.join(folder, "pbl_network_security.xml"),
        `<?xml version="1.0" encoding="utf-8"?>\n<network-security-config>\n  <base-config cleartextTrafficPermitted="false" />\n${host ? `  <domain-config cleartextTrafficPermitted="true"><domain includeSubdomains="false">${host}</domain></domain-config>\n` : ""}</network-security-config>\n`,
      );
      return result;
    },
  ]);
};
