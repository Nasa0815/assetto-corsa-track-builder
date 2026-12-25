---
name: assetto-corsa-track-builder
description: Build, extend, optimize, export and validate original Assetto Corsa road, hillclimb, circuit or freeroam maps with Blender and the game SDK. Use for playable track geometry, routes, terrain, road physics, spawn slots, scenery, traffic or KN5 packaging; not for cars or unrelated Blender scenes.
license: MIT
---

# Assetto Corsa track builder

Build an original, editable, reproducible track for the intended version of Assetto Corsa. Prioritize drivable geometry, accurate scope, and game verification over beautiful previews.

## Begin with the right deliverable

- Establish AC version, real or fictional route, circuit or point-to-point, exact endpoints/branches, target hardware, layout, weather/traffic requirements, number of pit/grid slots, and available source data. For real routes, preserve measured distance rather than rescaling to an arbitrary target. Ask only for unknown decisions that materially change deliverables.
- Locate installed Blender, Python, the game and SDK/exporter; confirm versions. Reuse compatible scripts, an authorized local test track, and official documentation. Do not install arbitrary add-ons or pull a third-party track without permission.
- For an existing map, keep the original untouched. Create a separate versioned workspace and track ID, record source hashes, and build from a defined baseline. Do not overwrite live track folders.
- Prove a short strip end-to-end before constructing a large route: metric geometry, distinct physical surfaces, spawn marker, FBX reimport, KN5 export and game load if possible. Confirm the actual axis, winding and marker orientation. Do not treat a successful Blender export as a playable game test.

## Build in checkpointed passes

1. **Route and terrain:** For geographically accurate maps read [route-and-geometry.md](references/route-and-geometry.md). Save raw provenance, a projected metric centerline and station distances, editable route profile and an inexpensive blockout. Verify elevation, widths, banking, junctions and elevation transitions before scenery.
2. **Physics and spawns:** Use distinct semantic physical surfaces and intentional collision proxies independent of visual shaders. Read [physics-and-gameplay.md](references/physics-and-gameplay.md) for hairpins, wheel support, pit/grid validation, optional traffic and timed layouts. Keep road mesh, collision and terrain joins consistent.
3. **Scenery and performance:** Read [scenery-and-performance.md](references/scenery-and-performance.md) for vegetation, buildings, materials, LODs and lighting. Prioritize recognizable landmarks and cockpit sightlines; measure the output, do not assume an instance is free.
4. **Export and deliver:** Read [export-and-release.md](references/export-and-release.md) for FBX/KN5, package structure, source licenses, versioned releases, and structural vs actual in-game evidence. Use the included `scripts/audit_track.py` for inexpensive repeatable package and route preflight before larger QA.

Keep a short checkpoint file with completed phases, source paths and hashes, next steps, commands, metrics, and unfixed defects. Resume from checkpoints rather than regenerating the whole map. Read only the reference required for the current phase; use installed Blender-specific skills selectively when their exact capability is needed.

## Evidence standard

Release editable Blender source, generator inputs/scripts, required licensed textures, game package, installation instructions, attribution, and QA summary separately. Explicitly distinguish **structural preflight**, **geometry/visual validation**, **game loading**, **full-route driving**, **multiplayer**, and **performance**. Never claim any test you did not run. Fix unsupported wheel contact, unsafe spawn positions and broken seams before optional scenery. Confirm whether original is Assetto Corsa or a different game before assuming formats.
