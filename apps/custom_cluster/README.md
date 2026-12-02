# Rendering-Fix 1.0.7

Aktuell wird der V5-Hintergrund über `tools/bake_classic_face.py` offline gerendert und als `hud/faces/classic_m.json` verpackt. `rtpointers` rendert die Zeiger und die RPM-Beleuchtung separat. `tools/preview_classic.py` und `tools/studio_classic.py` verwenden diese zwei Teile. Die nachfolgenden V5-Angaben sind historisch.

# Custom Cluster – Classic M v5 (1.0.4-dev)

Experimental BMW iDrive 7 development source, based on jsbaughman/apps (https://github.com/jsbaughman/apps), itself based on bimmer-lab/apps. Original MIT and third-party notices retained. Only Classic M and BMW Original are selectable. Original display is default; autostart is disabled. This is not a validated vehicle release.

## Preview / Vorschau
Open `Classic_M_Studio.html` locally in a WebGL-enabled browser. The page uses the actual app shader, layout coordinates and bitmap glyph atlases. It falls back to a stationary PNG if WebGL is unavailable. The values in this preview are simulated. The lower 80px are intentionally reserved for BMW's OEM display. The displayed traffic-sign limit and original fuel-consumption figure from the reference photograph were not implemented: there is no verified signal source in this template. The lower rail instead shows average speed and oil temperature from supported tokens. The right edge of the reference is partly cut off, so the oil gauge geometry is approximated. Fuel tank setting is adjustable (default 66 L, confirm on your car); the redline is configurable (default 5500 rpm, visual setting only, not a change to the real engine limiter).

## Bench (Linux / WSL / macOS)
`node bench/server.js custom_cluster` and open http://localhost:8078. Select Classic M in the center screen simulator. Requires Node.js and Python 3; browser with WebGL. See the upstream `bench/README.md`. The bench generates a fake SDK for simulation. Never install a package built using the bench stub on a car.

## Source files
- `apps/custom_cluster/hud/layouts/classic_m.json`: geometry and labels
- `tools/gen_classic.py`: generates layout and glyph atlases (Python, Pillow)
- `shared/shaders.js`: `RT_FACE`, all main and side gauges, decorative elements
- `shared/hud.js`: signal-to-uniform mapping
- `tools/preview_classic.py`: renders actual shader with headless desktop Mesa EGL/OpenGL and app glyphs (Linux with Pillow and Mesa)
- `tools/studio_classic.py`: creates the standalone WebGL preview
- `mgu-repo.json`: Store build configuration, unchanged format from upstream

## Validation
V5: sculpted chrome bevels, radial relief and illuminated side instruments inspired by the generated concept image. Speed labels every 30 km/h; minor ticks every 5 km/h. Desktop Mesa GLSL and Mesa OpenGL ES rendering succeeded; build succeeded with simulator stub. Shader budget estimate: 6690 inlined tokens, zero texture reads. Geometry check confirms all 19 speed/RPM labels align with their needle angles. This is a source-only development ZIP; bench SDK and test build excluded. The real BMW GPU, warnings, browser and vehicle behavior remain unverified. No simulated speed limit, seat-belt warning or consumption value is drawn.

V4 changes the face shader only (radially divided satin graphite dials and RPM illumination); geometry and signals are unchanged. Desktop Mesa rendering and simulator-stub package build succeeded; vehicle and WebGL testing remain outstanding.

Previous V3 baseline: V3 build succeeded in Bench; simulated activation produced 38 widgets, 7 layers (1 effect + 6 image sheets) and 10.4 MiB of 16 MiB pixel memory, no layer over cap. V3 uses a 330 km/h scale and a sculpted graphite shader. The v3 shader budget reports 6690 tokens and zero texture reads. Actual shader successfully compiled and rendered on Mesa desktop GLSL 1.20 (ES precision declaration removed for the desktop test). Browser/WebGL end-to-end rendering and vehicle GLES driver behavior remain unverified. HTML JavaScript syntax checked. No real-car verification, no check of all original warnings or speed-limit/ADAS overlays. The upstream hood check warns that the full-size face layer overlaps the hood mask; the real car may obscure parts of the layout. Test only while stationary. Do not drive with a modified cluster that hides required information or reports incorrect data. Original warning behavior is not guaranteed. Do not publish/install the simulated build; use a genuine compatible on-car SDK and renderer only after further validation.

See `LICENSE`, `apps/custom_cluster/NOTICE`, `kit/LICENSE`.
