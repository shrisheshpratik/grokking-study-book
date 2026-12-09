# Build + release a new Android APK and publish the in-app update manifest.
# Prereqs (one-time): scripts\setup_android.ps1 done; mobile\release.keystore + mobile\android\keystore.properties exist.
# Usage: powershell -File scripts\publish-app.ps1 -VersionName "1.1" -VersionCode 2 -Notes "What changed"
param(
  [Parameter(Mandatory=$true)][string]$VersionName,
  [Parameter(Mandatory=$true)][int]$VersionCode,
  [string]$Notes = "Book update"
)
$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot '..'
Set-Location $root
$gh = "C:\Program Files\GitHub CLI\gh.exe"

# 1) Bump embedded app version so the update checker compares correctly (write WITHOUT BOM — Gradle/JS chokes on BOM)
$appJs = Join-Path $root 'scripts\engine\app.js'
$appContent = (Get-Content $appJs -Raw -Encoding UTF8) -replace 'const APP_VERSION_CODE = \d+;', "const APP_VERSION_CODE = $VersionCode;" -replace 'const APP_VERSION_NAME = "[^"]+";', "const APP_VERSION_NAME = `"$VersionName`";"
[System.IO.File]::WriteAllText($appJs, $appContent, (New-Object System.Text.UTF8Encoding $false))

# 2) Build site -> sync into APK www
node scripts\build.mjs
Copy-Item site\index.html mobile\www\index.html -Force
Push-Location mobile
npx cap sync android
Pop-Location

# 3) Stamp gradle versions (no BOM — Gradle fails on BOM)
$gradle = Join-Path $root 'mobile\android\app\build.gradle'
$gradleContent = (Get-Content $gradle -Raw -Encoding UTF8) -replace 'versionCode \d+', "versionCode $VersionCode" -replace 'versionName "[^"]+"', "versionName `"$VersionName`""
[System.IO.File]::WriteAllText($gradle, $gradleContent, (New-Object System.Text.UTF8Encoding $false))

# 4) Toolchain env + release build
$jdk = Get-ChildItem "C:\Program Files\Eclipse Adoptium" -Directory | Sort-Object Name -Descending | Select-Object -First 1
$env:JAVA_HOME = $jdk.FullName
$env:ANDROID_HOME = "C:\Android\Sdk"
$env:Path = "$env:JAVA_HOME\bin;$env:ANDROID_HOME\platform-tools;$env:Path"
Push-Location mobile\android
.\gradlew.bat assembleRelease
Pop-Location

# 5) GitHub Release with the APK
$apkSrc = Join-Path $root 'mobile\android\app\build\outputs\apk\release\app-release.apk'
$apkDst = Join-Path $root 'mobile\grokking-study.apk'
Copy-Item $apkSrc $apkDst -Force
& $gh release create "v$VersionName" $apkDst --title "Grokking DSA v$VersionName" --notes $Notes
$apkUrl = "https://github.com/shrisheshpratik/grokking-study-book/releases/download/v$VersionName/grokking-study.apk"

# 6) Update manifest on Pages + site, commit everything
$manifest = @{ versionCode = $VersionCode; versionName = $VersionName; apkUrl = $apkUrl; notes = $Notes } | ConvertTo-Json
[System.IO.File]::WriteAllText((Join-Path $root 'docs\version.json'), $manifest, (New-Object System.Text.UTF8Encoding $false))
Copy-Item site\index.html docs\index.html -Force
git add -A
git commit -m "Release app v$VersionName"
git push
Write-Host "Released v$VersionName. APK: $apkUrl"
Write-Host "In-app update check reads docs/version.json after Pages redeploys (~1 min)."
