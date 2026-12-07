# Isomer Room

A four-case spatial chemistry game for PICO. Rotate two molecular models and identify the connectivity that defines an alcohol, ether, aldehyde or ester. Each pair has the same molecular formula. The game reveals both names and a short chemical explanation after the choice. Play again for a new arrangement.

![Opening case in the browser edition, with two rotatable C3H8O isomers.](media/browser-preview.png)

## Play

On a headset, aim at a molecule and press the trigger to select it. Aim, hold grip and turn your wrist to rotate the model. Select the hydrogen label or press A/X to toggle hydrogen atoms. Press B/Y to bring the board back in front of you. Aim at Next Case and press the trigger to advance.

On a desktop use a mouse. Drag to rotate and click to choose. The 1 and 2 keys choose models, H toggles hydrogens, and Enter advances. Four answers produce a score out of four. The browser build uses the same scene and case logic.

## Reproduce

Use the Godot 4.4.1 Standard editor. Download the Godot OpenXR Vendors 4.2.2-stable add-on from the GodotVR release page and copy the archive's asset/addons/godotopenxrvendors directory to addons/godotopenxrvendors beside project.godot. Use a Java 17 JDK and Android SDK platform 34 / build-tools 34.0.0. Install the matching Godot export templates. Configure the Android SDK and Java SDK in the editor settings. From this directory:

    godot --headless --xr-mode off --editor --import
    godot --headless --xr-mode off --script tools/check_game.gd
    mkdir -p build
    godot --headless --xr-mode off --install-android-build-template --export-debug PICO build/IsomerRoom-PICO.apk

The Android debug build uses the PICO vendor loader and targets arm64. To try it on an authorized PICO device or the official emulator, install the APK with adb install -r, then open Isomer Room in the launcher. Launch, controller aiming, grip rotation, both answer paths, final score, replay and recentering should be checked on the actual target before entering the contest.

For the competition, use the official PICO emulator. On Windows, start the emulator, make adb available on PATH, put the APK in the current folder and run the PowerShell helper in tools/record-pico.ps1. It installs and launches the APK, waits for you to start the demonstration and captures up to 75 seconds. Review the recording for visible gameplay before sharing it.

To rebuild the standalone browser edition, use a copy of the project without the optional Android add-on, disable openxr/enabled in that copy, and run the Browser export. Place the Web export outside the project directory so it cannot be reimported. The packer bundles the engine and the models into one locally playable file.

    mkdir -p ../isomer-web
    godot --headless --xr-mode off --export-release Browser ../isomer-web/index.html
    python tools/pack_web.py ../isomer-web IsomerRoom.html

## Verification

The four-case game was played through in Chromium from a single local HTML file with network access disabled. The automated scene test covers correct and incorrect answers, ray selection, toggling hydrogens, preventing a second score for the same answer, and replay. The v0.1.0 ARM64 Android APK passed Android v2 signature verification. Testing input and recording gameplay in the official PICO emulator remain pending.

## Molecules and authorship

All eight molecules are small teaching examples with explicit hydrogen atoms. The generator in tools/make_rounds.py uses RDKit 2026.09.3 and NumPy. ETKDGv3 creates one 3D conformer per molecule and MMFF minimizes it. Other conformations are possible. The generator checks the formula and distinct canonical SMILES for each pair. The saved coordinates and bond orders are in rounds.json and power all builds.

A project for Xiaofan Wang's portfolio. OpenAI Codex selected the examples and built and tested the software at her request. No experimental measurements or third-party research results are claimed for this game.

The Godot engine and Godot OpenXR Vendors plugin retain their respective upstream licenses. Engine attribution: https://godotengine.org/license/ . Plugin: https://github.com/GodotVR/godot_openxr_vendors/releases/tag/4.2.2-stable .
