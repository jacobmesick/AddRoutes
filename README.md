# AddRoutes (Blender 5.3 extension fork, Windows and macOS)

A Blender add-on that lets MIDI, OSC and the Blemote Android app control Blender in realtime.
Originally by JPfeP (http://www.jpfep.net/pages/addroutes/); this fork updates it for
Blender 5.1+ / Python 3.13 and packages it as a Blender extension.

## Quick start guide
**[AddRoutes Quick Start (PDF)](docs/AddRoutes_Quick_Start.pdf)**: installing, connecting a
controller, making routes, extra targets and troubleshooting, in two pages.

## Install
1. Download the zip for your computer (or build them, below):
   `windows_x64` for Windows, `macos_arm64` for Apple Silicon Macs (M1 and newer), `macos_x64` for Intel Macs.
2. Remove any older AddRoutes add-on first (Preferences > Add-ons); two copies conflict.
3. Blender: Edit > Preferences > Get Extensions > arrow menu > **Install from Disk...**, then restart Blender.
4. In the 3D Viewport sidebar (N): **AddR Config > System In** = your controller, then **Save Preferences**.

## First route
1. **Routes** tab > **Add route**, set it to **Receive**.
2. **1. Signal**: click **Learn from MIDI controller** and move a knob.
3. **2. Targets**: click the eyedropper on **#1**, right-click any value in Blender > **Use as target #1**.
   For modifiers / Geometry Nodes inputs use the modifier icon next to Property path.
   **Add target #2**, #3... to drive more properties from the same knob.
4. **3. Values**: rescale mode **Wrap**; set **Low/High** for each numbered target.

## Build the zips yourself
Use Blender's own extension builder from this folder; it makes one zip per platform and
puts only that platform's MIDI wheel in each:

    blender --command extension build --split-platforms --output-dir dist

`wheels/` holds the Python 3.13 wheels (mido, oscpy, ifaddr, packaging, typing_extensions and
supriya-midi for Windows, macOS arm64 and macOS x64). `win_dlls/` holds the C++ runtime DLL the
Windows supriya-midi build needs, because Blender's installer skips its `.libs` folder
(it is ignored on macOS). `docs/` is excluded from the zips by the manifest's `[build]` section.

## What's new in this fork
See `ChangeLog` (v0.37 onwards), highlights:
- Extension packaging with bundled wheels for Windows and macOS (Apple Silicon and Intel);
  MIDI backend falls back to supriya-midi on Python 3.13
- MIDI Learn, route rename / auto-name, colour tags
- Extra targets: one route drives several properties, each with its own Low/High
- Target eyedropper (right-click any value > "Use as target #n") and a modifier / Geometry Nodes input picker
- Custom-property paths such as `["hue"]` work as targets
- Route panel reorganised: 1 Signal, 2 Targets, 3 Values, 4 Processing

License: GPL-2.0-or-later (see `LICENSE`).
