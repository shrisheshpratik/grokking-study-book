# One-time Android toolchain setup: JDK 17 + Android cmdline-tools + SDK packages.
$ErrorActionPreference = 'Stop'
winget install --id EclipseAdoptium.Temurin.17.JDK -e --accept-source-agreements --accept-package-agreements --silent | Out-Null
$jdk = Get-ChildItem "C:\Program Files\Eclipse Adoptium" -Directory | Sort-Object Name -Descending | Select-Object -First 1
$env:JAVA_HOME = $jdk.FullName
Write-Host "JAVA_HOME=$($env:JAVA_HOME)"
$root = "C:\Android\Sdk"
New-Item -ItemType Directory -Force "$root\cmdline-tools" | Out-Null
$zip = "$env:TEMP\cmdtools.zip"
if (-not (Test-Path "$root\cmdline-tools\latest\bin\sdkmanager.bat")) {
  Invoke-WebRequest -Uri "https://dl.google.com/android/repository/commandlinetools-win-11076708_latest.zip" -OutFile $zip
  Expand-Archive $zip -DestinationPath "$env:TEMP\cmdtools-extract" -Force
  New-Item -ItemType Directory -Force "$root\cmdline-tools\latest" | Out-Null
  Copy-Item "$env:TEMP\cmdtools-extract\cmdline-tools\*" "$root\cmdline-tools\latest" -Recurse -Force
}
$env:Path = "$env:JAVA_HOME\bin;$root\cmdline-tools\latest\bin;$root\platform-tools;$env:Path"
"y" | & "$root\cmdline-tools\latest\bin\sdkmanager.bat" --licenses | Out-Null
& "$root\cmdline-tools\latest\bin\sdkmanager.bat" "platform-tools" "platforms;android-34" "build-tools;34.0.0"
Write-Host "ANDROID SETUP DONE"
