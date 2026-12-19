# Port Royale 2 — Android Port

Research and native Android reimplementation project for Port Royale 2.

## Development status

The repository is being initialized. The first milestone is a reproducible Android build and a native C++ engine bootstrap. Original game assets are not stored in this repository.

## Goals

- Inspect the original Windows installer and document its actual contents.
- Extract and document game resource formats where legally permitted.
- Build a native Android runtime with Kotlin, Jetpack Compose, C++ and the Android NDK.
- Reimplement game systems incrementally, validating behavior against the original game.

## Important distinction

This project targets a native Android implementation. Running the Windows executable through Wine/Winlator is not considered a native port.

## Build

The Android debug APK is built by GitHub Actions. See `.github/workflows/android-build.yml` after the CI bootstrap milestone is committed.

## Asset policy

Do not commit the commercial installer, executable, proprietary game archives, or other copyrighted game assets. Store them privately and use local/authorized CI inputs for analysis.
