# Run from a directory containing the APK, with one authorized device/emulator visible to adb.
param([string]$Apk = ".\IsomerRoom-PICO.apk", [string]$Adb = "adb", [string]$Output = ".\IsomerRoom-PICO-demo.mp4")
$ErrorActionPreference = 'Stop'
if (-not (Test-Path $Apk)) { throw "APK not found: $Apk" }
& $Adb get-state
if ($LASTEXITCODE -ne 0) { throw "Connect one PICO device or start the official PICO emulator first." }
& $Adb install -r $Apk
if ($LASTEXITCODE -ne 0) { throw "APK installation failed." }
& $Adb shell am start -n 'io.github.lindaa283.isomerroom/com.godot.game.GodotApp'
if ($LASTEXITCODE -ne 0) { throw "Launch failed." }
Read-Host "Put the game in view, then press Enter to record a 75-second demonstration"
$remote = "/sdcard/isomer-room-$([DateTimeOffset]::UtcNow.ToUnixTimeSeconds()).mp4"
& $Adb shell screenrecord --time-limit 75 $remote
if ($LASTEXITCODE -ne 0) { throw "The target could not capture this surface. Use the PICO casting or emulator recording control." }
& $Adb pull $remote $Output
if ($LASTEXITCODE -ne 0) { throw "Capture remains on the device at $remote." }
Write-Host "Saved $Output. Check that the recording shows gameplay before uploading."
