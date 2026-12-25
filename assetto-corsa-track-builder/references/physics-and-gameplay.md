# Physics, spawn slots and gameplay

Use this when improving handling, collision, multi-car support, timing, traffic, or game validation.

## Physical surface and road contact

AC uses physical mesh names matched to configured surface keys, rather than visual shader names. Inspect actual SDK/authorized track conventions. For common single-layout exports, numbered physical prefixes such as `1ROAD_...` and `1PIT_...` pair with `KEY=ROAD` / `KEY=PIT` in `data/surfaces.ini`; verify the naming rules and body collision conventions in the target toolchain. Preserve keys through triangulation and export. Walls are often reserved collision geometry, not tire surfaces.

Keep road, pit, parking, kerb, grass and gravel semantics distinct. Choose friction tuning deliberately. A multiplier is not a measured coefficient of a real surface. Hairpin grip complaints: reproduce with the specified car/setup and weather if possible; inspect turn radius, width, grade, bank, discontinuities, bumps, surface key, overlap and invisible collision. Fix geometry before trying a small documented friction change. No guarantee that any particular car can safely take every tight turn at a given speed.

For mesh QA, sample wheel paths across both lanes and shoulder joins along the full route. Cast down from above each sample against the exported physical triangles (not just the Blender preview). Flag missing support, incorrect face normals, inconsistent multiple hits at the same heights, mesh seam gaps, and unexpected interior boundaries. Exempt intentional multi-level geometry only when its actual road deck is identified. Record sampling density and error bounds. A geometric wheel-ray pass does not simulate vehicle dynamics.

## Markers and multiplayer

Discover actual AC_START_*, AC_PIT_*, hotlap and timing gate naming/orientation rules from the SDK or trusted local examples. Create distinct, consecutive needed markers for the declared capacity. Plot marker position and direction on road/parking, ray-check support, check clearance from barriers, nearby cars and terrain, and verify heading in-game. A decorative parking bay does not count as a pit slot. Declare UI pitboxes from verified capacity; match server max clients and track/layout ID. Include identical package hashes for host and clients. Test a second car and the requested maximum when possible; single-car practice is not proof of multiplayer.

For point-to-point maps keep separate timing endpoints and a useful return or free-drive path as requested. For circuit layouts test lap gate crossing and the closed seam. A disabled or absent AI line should be clearly documented rather than faked.

## Optional traffic / weather

Treat player starts and AI traffic as different systems. Verify installed AC, CSP or server capabilities before promising AI. Use original lane paths at measured offsets, direction, junction transitions, spawn/despawn, spacing and control rules; test two-way traffic on bends and intersections separately from player spawns. Do not import another map's proprietary traffic files. Standard AC AI lanes and CSP/third-party traffic may differ.

Configure lighting/time, streetlights, fog, rain and wet response only through supported game/CSP features; check version and compatibility. Dry friction tuning alone does not implement wet physics.

## Test log

Mark each as pass/fail/not run, with version/hardware/car: load; pit/grid/hotlap; entire route both requested directions; kerbs/shoulders/parking/junctions; hairpin handling; reset/return; timing; two-car and capacity multiplayer; AI traffic; dry/wet, day/night; FPS/frame time at representative dense scenes. Report static checks separately from actual driving and AI tests.
