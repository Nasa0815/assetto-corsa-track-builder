# Route and geometry

Use this for a new circuit, geographic road, extension, junction, or elevation correction.

## Route source and profile

- Obtain permitted road centerlines, elevation and terrain data, imagery or measurements. Record source, license/attribution, date, coordinate reference system, units and any manual assumptions. For OpenStreetMap attribution see https://www.openstreetmap.org/copyright. For open elevation data start with USGS or a licensed DEM. Do not redistribute imagery, proprietary map tiles, another mod's meshes, or scraped game assets.
- Choose the actual route by named endpoints and ordered waypoints; inspect connected ways, one-way directions, divided carriageways, service roads and bridges. Preserve bidirectional return legs without merging distinct carriageways. Keep tolls, petrol forecourts, parking and junctions as separate driveable connections where the real topology requires.
- Project geographic coordinates into a suitable local metric CRS and subtract a stable origin; do not fit road widths in latitude/longitude degrees. Record the transform and vertical datum. Profile elevations along the projected route, reconcile bridge/tunnel discontinuities intentionally and smooth DEM noise without flattening real grades or hairpins. Measure the timed route using 3D arc length, separately from staging/optional roads.
- Store a centerline CSV with `x_m,y_m,z_m` (metric Blender-space), optionally `station_m` and `width_m`. Keep carriageways and branches as separate tables with a topology/junction manifest. Run `python scripts/audit_track.py route path/to/centerline.csv` from the skill root. Use `--closed` only for a circuit whose closing segment is intentionally part of the route. Treat grade and heading-change flags as prompts to inspect, not automatic proof of defects.

## Build the driveable mesh

Use an ordered centerline, resampled by distance with extra resolution at curvature/grade changes. Derive left/right and crown/bank offsets from a stable local frame; retain consistent strip winding and exact shared seam coordinates when splitting chunks. Use smooth but bounded camber and grade transitions. Do not collapse the inside edge on hairpins; inspect actual radius, road width and triangle orientation near tight turns. Avoid folding, duplicate overlapping faces, accidental intersections and unconnected side roads. In complex junctions use intentional topology and separate local patches rather than independent overlapping road ribbons.

Conform terrain to the precise road edges, retaining supported shoulders and drivable access. In mountains, separate road deck from terrain around cuts, retaining walls, tunnels and bridges. Keep collision geometry above/below correctly; do not use an arbitrary flat collision plane for elevation-varying roads. Verify road seam continuity, surface normals, clearance and road cross-section in top view, longitudinal profile and at cockpit camera height.

For realism, compare a small representative route section to authorized photos/video and public data. Record visual approximations vs measurements. A mountain road can look right without being a surveyed replica. User feedback about grip warrants geometry inspection first, not blanket friction increases.

## Checkpoint

Record route scope, segment/gate lengths, width ranges, worst grades, abrupt steering/banking transitions, known crossings, transform, source licenses, and unresolved gaps. Save the source profile and a top-view route diagram. Do not begin dense scenery until the road mesh and adjacent terrain are supported and connected.


For older metric centerline tables with x,y,z and optional travel (station distance) and half_width (half the full road width), use the route command with --legacy. Inputs are never modified.
