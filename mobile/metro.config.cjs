const { getDefaultConfig } = require('expo/metro-config');
const config = getDefaultConfig(__dirname);
// Keep development/export usable on the shared laptop without spawning many workers.
config.maxWorkers = 2;
module.exports = config;
