param(
    [string]$ApiUrl,
    [string]$AndroidSdk = $env:ANDROID_HOME,
    [string]$JavaHome = $env:JAVA_HOME
)
$ErrorActionPreference = 'Stop'
$mobileRoot = Split-Path $PSScriptRoot -Parent
$projectRoot = Split-Path $mobileRoot -Parent
$cacheRoot = Join-Path $projectRoot '.taste-skill'
if (-not $AndroidSdk) { $AndroidSdk = Join-Path $cacheRoot 'android-sdk' }
if (-not (Test-Path -LiteralPath $AndroidSdk)) { throw 'Cần cài Android SDK và đặt ANDROID_HOME trước.' }
if (-not $JavaHome -or -not (Test-Path -LiteralPath (Join-Path $JavaHome 'bin/java.exe'))) { throw 'Cần đặt JAVA_HOME tới JDK 17 hoặc phiên bản tương thích Expo.' }
$env:ANDROID_HOME = $AndroidSdk
$env:ANDROID_SDK_ROOT = $AndroidSdk
$env:JAVA_HOME = $JavaHome
$env:PATH = "$JavaHome\bin;$env:PATH"
$env:GRADLE_USER_HOME = Join-Path $cacheRoot 'gradle'
$env:npm_config_cache = Join-Path $cacheRoot 'npm-cache'
$env:TEMP = Join-Path $cacheRoot 'mobile-tmp'
$env:TMP = $env:TEMP
$env:NODE_OPTIONS = '--max-old-space-size=1536'
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
if ($ApiUrl) { $env:EXPO_PUBLIC_API_URL = $ApiUrl }
Push-Location $mobileRoot
try {
    & npm.cmd run lint
    if ($LASTEXITCODE) { throw 'Kiểm tra lint chưa qua.' }
    & npm.cmd run typecheck
    if ($LASTEXITCODE) { throw 'TypeScript chưa qua kiểm tra.' }
    & npm.cmd test
    if ($LASTEXITCODE) { throw 'Kiểm thử chưa qua.' }
    & npx.cmd expo prebuild --platform android --no-install --no-clean
    if ($LASTEXITCODE) { throw 'Không tạo được dự án Android.' }
    $env:NODE_ENV = 'production'
    Push-Location (Join-Path $mobileRoot 'android')
    try {
        & .\gradlew.bat :app:assembleRelease '-PreactNativeArchitectures=arm64-v8a' '-Pandroid.enableMinifyInReleaseBuilds=false' '-Pkotlin.compiler.execution.strategy=in-process' '-Dorg.gradle.jvmargs=-Xmx1536m -XX:MaxMetaspaceSize=512m' --max-workers=1 --no-daemon --console=plain
        if ($LASTEXITCODE) { throw 'Build APK thất bại; xem lỗi bên trên.' }
    } finally { Pop-Location }
    $artifacts = Join-Path $mobileRoot 'artifacts'
    New-Item -ItemType Directory -Path $artifacts -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $mobileRoot 'android/app/build/outputs/apk/release/app-release.apk') -Destination (Join-Path $artifacts 'PBL4-SmartGarden-demo.apk') -Force
    Write-Output "APK demo: $artifacts\PBL4-SmartGarden-demo.apk"
} finally { Pop-Location }
