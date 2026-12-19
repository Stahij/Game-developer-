# Port Royale 2 Android — Roadmap

## M0 — Build infrastructure
- [x] Android application skeleton
- [x] Kotlin + Jetpack Compose startup screen
- [x] Android NDK and CMake integration
- [x] JNI smoke-test endpoint
- [x] GitHub Actions debug APK workflow
- [ ] Verify first CI build and install APK on a physical device

## M1 — Installer inspection and extraction
- [ ] Identify NSIS installer structure and version from the actual uploaded binary
- [ ] Extract installer contents in an isolated CI workspace
- [ ] Generate a complete file inventory with sizes and SHA-256 hashes
- [ ] Classify executables, libraries, archives, scripts, textures, audio and video
- [ ] Keep proprietary game assets out of the public repository

## M2 — Resource format research
- [ ] Determine actual CPR archive structure
- [ ] Identify AIM texture format
- [ ] Locate and inspect Lua scripts, if present
- [ ] Build deterministic parsers and fixture-based tests

## M3 — Native rendering
- [ ] Establish a resource loading interface
- [ ] Select and validate an Android graphics backend
- [ ] Render a test scene using legally supplied original assets

## M4 — Simulation and gameplay
- [ ] Reconstruct economy and trade systems
- [ ] Reconstruct navigation and ship systems
- [ ] Reconstruct combat and city interactions
- [ ] Implement deterministic save/load

## M5 — Integration
- [ ] Integrate UI, audio, input and game systems
- [ ] Validate behavior against the original game

## M6 — Release
- [ ] Device compatibility and performance testing
- [ ] Regression testing
- [ ] Release APK and reproducible build metadata

## Evidence policy
Every reverse-engineering claim must be backed by a reproducible observation, a test fixture, or a cited technical source. Do not treat strings found in a compressed installer as proof that a resource file exists.
