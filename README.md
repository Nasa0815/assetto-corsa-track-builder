# Assetto Corsa Track Builder — Codex skill

A lean, reusable agent skill for original Assetto Corsa track and road projects: real-world alignment, Blender geometry, road physics, scenery, multiplayer spawns, export and release QA. It packages a workflow and portable checks, not a map, game, asset library, exporter or Blender installation.

## Install

Copy the entire `assetto-corsa-track-builder` folder into your Codex skills directory (typically `~/.codex/skills/`, or `$CODEX_HOME/skills/` if configured). On Windows the default is `%USERPROFILE%\.codex\skills\`. Start a new Codex session and invoke:

> Use $assetto-corsa-track-builder to plan and build an original Assetto Corsa mountain road. Preserve prior versions and prove a short playable strip before scaling up.

For project-only use, place the folder in the project's `.agents/skills/` directory. No dependencies are installed automatically. The preflight helper uses Python 3.9+ standard library. Building a track requires your own Blender and compatible AC SDK/exporter, legally acquired game, and authorized assets/data.

## Use the static QA helper

```
python assetto-corsa-track-builder/scripts/audit_track.py route centerline.csv
python assetto-corsa-track-builder/scripts/audit_track.py track staged/content/tracks/my_track --minimum-pits 8
python -m unittest discover -s tests -v
```

Route input is a CSV containing `x_m,y_m,z_m` with optional `width_m,station_m`; leave the columns absent if unknown. The audit checks finite coordinates, coincident adjacent points, station progression, plausible lengths and flagged high grades/heading changes. Track mode checks the common single-layout plaintext staging structure and declared metadata, not KN5 geometry or actual game behavior.

The skill separates structural checks from runtime testing. No claimed accuracy, performance, or multiplayer validation without actual evidence. No private map assets, game files, scraped imagery, or third-party code are bundled.


For older metric centerline tables with x,y,z and optional travel (station distance) and half_width (half the full road width), use the route command with --legacy. Inputs are never modified.
