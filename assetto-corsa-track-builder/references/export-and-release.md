# Export and release

Use this for KN5/FBX, game packaging, installation and handoff.

## Toolchain and coordinate proof

Discover installed Blender, Python and actual AC SDK/ksEditor or a compatible authorized exporter. Check Blender CLI/API for the installed version (https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html and https://docs.blender.org/api/current/bpy.ops.export_scene.html). AC Tools is a useful optional reference (https://extensions.blender.org/add-ons/ac-tools/). Check the repository/version and license before using third-party code. Do not run unreviewed installers.

Round-trip a tiny asymmetric metric strip with a directional dummy, road/kerb and texture through FBX and exporter. A common conversion from Blender ENU (+X east,+Y north,+Z up) to AC Y-up is (x,z,-y), but exporter import settings may already implement this: prove with the marker and known distance, not a second blind transform. Verify winding, UV orientation, material keys, shader, collision proxy flags and marker transform. Preserve packed textures in the editable scene; export only intended game geometry and required materials.

If using a custom serializer, keep its license and provenance; verify binary against an independent parser and load in game. Possible reference implementations include https://github.com/unadamlar/tuzla-karting-ac (license must be checked for chosen files) and https://github.com/nazariyKul/kn5-blender-tools (check license before reuse). This skill includes neither these libraries nor a KN5 writer. The SDK/authorized exporter is separate.

## Track folder preflight

For a common single layout, stage `content/tracks/<new_track_id>/` containing model KN5 file(s), `models.ini` (if appropriate), `data/surfaces.ini`, `ui/ui_track.json`, and required map/preview assets. Multi-layout structures differ; verify their actual conventions and use appropriate `models_<layout>.ini` and UI/data paths. Track IDs, layout, pitboxes and timing must match package and server. Never overwrite a previous installed version by accident.

Run from this skill's root:

```
python scripts/audit_track.py track /path/to/staged/track
python scripts/audit_track.py track /path/to/staged/track --minimum-pits 8
```

The helper checks conventional single-layout plaintext packaging, KN5 references, surface definitions, UI metadata and declared pit capacity. It does not parse KN5 internals, establish actual spawn capacity, or validate packed data and nonstandard layouts. For those use the SDK/local examples and separate validators. A missing models.ini fallback may be supported by the actual game; verify it rather than claiming the helper defines the game spec.

## Release checkpoint

- Keep prior source/release hashes and verify unchanged. Version the source, track ID, game ZIP, editable ZIP, and documentation separately. Don't publish or install elsewhere without user authorization.
- Package only required game files, not game binaries, proprietary SDK installers, other maps, credentials, personal folders or caches. Include source Blend, scripts, parameters, original permitted raw inputs/provenance, textures and any license notices. Use paths relative to the project root and document external requirements. Include data attribution and clearly label estimated geometry.
- List archive entries, test ZIP integrity, hash the final archives (SHA-256). Verify extraction in an empty directory. Guard against paths escaping the intended root. Compare actual named model files, UI data, map and preview. Round-trip FBX or independent KN5 parser and compare bounds/geometry where available.
- Record game load, real driving, multiplayer and FPS separately as pass/fail/not run. State what remains before deployment. Installation instructions must name exact track ID/layout, path relative to AC game root and versioned files; maximum clients depends on independently verified pit slots, not only a JSON value.
