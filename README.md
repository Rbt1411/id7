# M Performance Diesel – BMW G31 LCI 520d (B47)

This repository packages the `idv7lol` cluster application with one bundled theme: **M Performance Diesel**. The visual design is based on the supplied floating BMW M instrument-cluster reference, with a diesel tachometer scaled from 0–6000 rpm and the red band beginning at 4500 rpm. The app reads vehicle signals and draws through the existing `cluster-render` integration.

## Build and installation

Upload the repository to GitHub. The included GitHub Actions workflow compiles the theme against the pinned upstream `idv7lol` release and publishes a build artifact named `M-Performance-Diesel-MGU-source`. The MGU Store build path uses the SDK available on the vehicle; proprietary BMW SDK files are deliberately not included in this repository.

The app keeps the existing internal component ID `idv7lol` because the renderer and deployment integration are registered against that ID. The visible app/theme name is M Performance Diesel. The cluster display remains off by default; enable it only after installation and verify it while stationary. The app does not write to vehicle ECUs.

## Vehicle-specific scope

Target: BMW 5 Series G31 LCI, 520d B47, 190 PS, iDrive 7 / MGU, 12.3-inch instrument cluster. This target is based on the supplied vehicle details and has not been validated on the user's vehicle. Signal availability, gear decoding, gauge alignment, needle pivot, and renderer compatibility must be confirmed in the car before normal driving.

## Included / excluded

- One built-in theme: M Performance Diesel.
- Live speed, engine rpm, fuel level, oil temperature, gear, range, drive mode and outside temperature where the vehicle exposes the corresponding signals.
- No separate engine-sound app is declared in `mgu-repo.json`. No engine-sound package is bundled here.
- Iconix-related files from the supplied repository are not changed.

## Licensing

The application retains its upstream GPL-3.0-or-later license and existing third-party notices. The MGU Styles package is not copied or redistributed; its package is marked UNLICENSED. The theme uses user-supplied reference imagery and assets.
