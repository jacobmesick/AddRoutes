# AddRoutes (Blender 5.3 extension fork)

A Blender add-on that lets MIDI, OSC and the Blemote Android app control Blender in realtime.
Originally by JPfeP (http://www.jpfep.net/pages/addroutes/); this fork updates it for
Blender 5.1+ / Python 3.13 and packages it as a Blender extension.

## Install
1. Download the release zip (or build it, below).
2. Blender: Edit > Preferences > Get Extensions > arrow menu > **Install from Disk...**
3. Restart Blender, then pick your controller in the sidebar: **AddR Config > System In**.

Remove any older AddRoutes add-on first; two copies conflict.

## Build the zip yourself
Zip the contents of this repository (not the folder itself), without `.git`:

    git archive --format=zip -o AddRoutes-windows-x64.zip HEAD

The manifest targets `windows-x64`: `wheels/` holds the Windows Python 3.13 wheels
(mido, oscpy, ifaddr, supriya-midi, packaging, typing_extensions) and `win_dlls/` holds
the C++ runtime DLL that supriya-midi needs (Blender's installer skips its `.libs` folder).

## What's new in this fork
See `ChangeLog` (v0.37 onwards), highlights:
- Extension packaging with bundled wheels; MIDI backend falls back to supriya-midi on Python 3.13
- MIDI Learn, route rename / auto-name, colour tags
- Extra targets: one route drives several properties, each with its own Low/High
- Target eyedropper (right-click any value > "Use as target #n") and a modifier / Geometry Nodes input picker
- Custom-property paths such as `["hue"]` work as targets
- Route panel reorganised: 1 Signal, 2 Targets, 3 Values, 4 Processing

License: GPL-2.0-or-later (see `LICENSE`).
