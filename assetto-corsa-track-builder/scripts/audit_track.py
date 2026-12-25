#!/usr/bin/env python3
"""Read-only preflight for original track projects; not an AC game validator."""
import argparse
import configparser
import csv
import json
import math
from pathlib import Path
import sys


def report(kind, path):
    return {"kind": kind, "path": str(path), "errors": [], "warnings": [],
            "metrics": {}, "runtime_verified": False}


def finite(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("non-finite value")
    return number


def route(path, closed=False, warn_grade=25.0, warn_turn=60.0, legacy=False):
    result = report("route", path)
    errors, warnings, metrics = (result[k] for k in ("errors", "warnings", "metrics"))
    rows, widths, stations = [], [], []
    try:
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            coordinates = ("x", "y", "z") if legacy else ("x_m", "y_m", "z_m")
            if not set(coordinates).issubset(reader.fieldnames or []):
                raise ValueError(f"CSV must have {coordinates} columns in metres")
            for line, row in enumerate(reader, 2):
                try:
                    p = tuple(finite(row[k]) for k in coordinates)
                    width = (2 * finite(row["half_width"]) if legacy and "half_width" in row
                             else finite(row["width_m"]) if "width_m" in row else None)
                    station_key = "travel" if legacy else "station_m"
                    station = finite(row[station_key]) if station_key in row else None
                    if width is not None and width <= 0:
                        raise ValueError("non-positive width")
                    rows.append(p)
                    if width is not None:
                        widths.append(width)
                    if station is not None:
                        stations.append(station)
                except (KeyError, ValueError, TypeError) as exc:
                    errors.append(f"CSV line {line}: {exc}")
    except (OSError, ValueError, csv.Error) as exc:
        errors.append(str(exc))
        return result
    if len(rows) < (3 if closed else 2):
        errors.append("Not enough valid points")
        return result
    if closed and rows[0] == rows[-1]:
        rows.pop()  # Explicit closing duplicate is conventional, not an interior defect.
        if widths:
            widths.pop()
        if stations:
            stations.pop()
    if len(rows) < (3 if closed else 2):
        errors.append("Not enough distinct route points")
        return result
    if stations and any(b <= a for a, b in zip(stations, stations[1:])):
        errors.append("station_m values must increase strictly")
    pairs = list(zip(rows, rows[1:]))
    if closed:
        pairs.append((rows[-1], rows[0]))
    length, horizontal, grades, dirs, duplicates, vertical = 0.0, 0.0, [], [], [], []
    for i, (a, b) in enumerate(pairs, 1):
        dx, dy, dz = (b[j] - a[j] for j in range(3))
        planar = math.hypot(dx, dy)
        dist = math.hypot(planar, dz)
        length += dist
        horizontal += planar
        if dist < 1e-6:
            duplicates.append(i)
            dirs.append(None)
        elif planar < 1e-6:
            vertical.append(i)
            dirs.append(None)
        else:
            grades.append(abs(dz / planar * 100))
            dirs.append((dx / planar, dy / planar))
    if duplicates:
        errors.append(f"Coincident adjacent points at {len(duplicates)} segments; first: {duplicates[:10]}")
    if vertical:
        errors.append(f"Vertical-only road segments: {vertical[:10]}")
    turns = []
    direction_pairs = list(zip(dirs, dirs[1:]))
    if closed:
        direction_pairs.append((dirs[-1], dirs[0]))
    for a, b in direction_pairs:
        if a is not None and b is not None:
            dot = max(-1.0, min(1.0, a[0]*b[0]+a[1]*b[1]))
            turns.append(math.degrees(math.acos(dot)))
    if grades and max(grades) > warn_grade:
        warnings.append(f"Inspect {sum(g > warn_grade for g in grades)} steep segments (>{warn_grade:g}% absolute grade)")
    if turns and max(turns) > warn_turn:
        warnings.append(f"Inspect {sum(t > warn_turn for t in turns)} abrupt headings (>{warn_turn:g} degrees); may be valid hairpins")
    metrics.update(points=len(rows), closed=closed, length_3d_m=round(length, 3),
                   horizontal_m=round(horizontal, 3), max_grade_percent=round(max(grades, default=0), 3),
                   max_heading_change_deg=round(max(turns, default=0), 3),
                   duplicate_segments=len(duplicates), vertical_segments=len(vertical))
    if widths:
        metrics.update(min_width_m=min(widths), max_width_m=max(widths))
    if stations:
        metrics["station_span_m"] = round(stations[-1]-stations[0], 3)
    return result


def ini_read(path):
    ini = configparser.ConfigParser(interpolation=None, strict=True)
    with path.open(encoding="utf-8-sig") as f:
        ini.read_file(f)
    return ini


def safe_local_file(root, name):
    # A model reference must stay within the staged track, even through symlinks.
    if not name or Path(name).is_absolute() or ":" in name or ".." in name.replace("\\", "/").split("/"):
        raise ValueError(f"Unsafe relative model reference: {name!r}")
    target = (root / name.replace("\\", "/")).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        raise ValueError(f"Model reference leaves track directory: {name!r}")
    return target


def track(root, minimum_pits=1):
    result = report("single-layout plaintext track", root)
    errors, warnings, metrics = (result[k] for k in ("errors", "warnings", "metrics"))
    if not root.is_dir():
        errors.append("Track directory does not exist")
        return result
    models = []
    models_ini = root / "models.ini"
    if models_ini.is_file():
        try:
            cfg = ini_read(models_ini)
            for section in cfg.sections():
                if section.upper().startswith("MODEL_"):
                    name = cfg.get(section, "FILE", fallback="").strip()
                    try:
                        p = safe_local_file(root, name)
                        if p.suffix.lower() != ".kn5":
                            raise ValueError(f"Not a KN5 reference: {name}")
                        if not p.is_file() or p.stat().st_size == 0:
                            raise ValueError(f"Missing or empty referenced model: {name}")
                        models.append(p)
                    except (OSError, ValueError) as exc:
                        errors.append(str(exc))
            if not models:
                errors.append("models.ini contains no usable model references")
        except (OSError, UnicodeError, configparser.Error) as exc:
            errors.append(f"models.ini: {exc}")
    else:
        default_model = root / (root.name + ".kn5")
        if default_model.is_file() and default_model.stat().st_size:
            models.append(default_model)
            warnings.append("No models.ini: conventional track-ID KN5 found; verify loader behavior")
        else:
            errors.append("No models.ini or nonempty conventional track-ID KN5; inspect actual layout")
    metrics["model_files"] = len(set(models))
    metrics["model_bytes"] = sum(p.stat().st_size for p in set(models))
    try:
        ui = json.loads((root / "ui" / "ui_track.json").read_text(encoding="utf-8-sig"))
        if not isinstance(ui, dict):
            raise ValueError("UI metadata must be a JSON object")
        if not isinstance(ui.get("name"), str) or not ui["name"].strip():
            errors.append("UI name is missing or empty")
        raw = ui.get("pitboxes")
        if isinstance(raw, bool) or not str(raw).strip().isdigit():
            raise ValueError("UI pitboxes must be a non-negative integer")
        pits = int(raw)
        metrics["declared_pitboxes"] = pits
        if pits < minimum_pits:
            errors.append(f"Declared pitboxes {pits} below required {minimum_pits}")
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f"ui/ui_track.json: {exc}")
    surface_path = root / "data" / "surfaces.ini"
    if not surface_path.is_file() and (root / "data.acd").is_file():
        warnings.append("Packed data.acd is outside this helper's scope; inspect with authorized tools")
        metrics["surfaces_checked"] = False
    else:
        try:
            cfg = ini_read(surface_path)
            keys = set()
            for section in cfg.sections():
                if not section.upper().startswith("SURFACE_"):
                    continue
                key = cfg.get(section, "KEY", fallback="").strip().upper()
                if not key or key in keys:
                    errors.append(f"Missing or duplicate surface key in {section}: {key!r}")
                keys.add(key)
                try:
                    friction = finite(cfg.get(section, "FRICTION", fallback=""))
                    if friction <= 0:
                        raise ValueError("friction must be positive")
                except ValueError as exc:
                    errors.append(f"{section} FRICTION: {exc}")
            if not keys:
                errors.append("No SURFACE_* sections")
            metrics["surface_keys"] = sorted(keys)
            metrics["surfaces_checked"] = True
        except (OSError, UnicodeError, configparser.Error) as exc:
            errors.append(f"data/surfaces.ini: {exc}")
    for item in ("map.png", "ui/outline.png", "ui/preview.png"):
        if not (root / item).is_file():
            warnings.append(f"Optional/common UI asset not present: {item}")
    warnings.append("Declared pitboxes are metadata only; physical markers, wheel support and game load require separate tests.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    r = sub.add_parser("route", help="metric centerline CSV")
    r.add_argument("path", type=Path)
    r.add_argument("--closed", action="store_true")
    r.add_argument("--legacy", action="store_true", help="metric x,y,z; optional travel and half_width")
    r.add_argument("--warn-grade", type=float, default=25.0)
    r.add_argument("--warn-turn", type=float, default=60.0)
    t = sub.add_parser("track", help="single-layout plaintext track folder")
    t.add_argument("path", type=Path)
    t.add_argument("--minimum-pits", type=int, default=1)
    args = parser.parse_args()
    if args.mode == "route":
        if not (math.isfinite(args.warn_grade) and args.warn_grade > 0 and 0 < args.warn_turn <= 180):
            parser.error("grade threshold must be positive and heading threshold 0–180")
        result = route(args.path, args.closed, args.warn_grade, args.warn_turn, args.legacy)
    else:
        if args.minimum_pits < 0:
            parser.error("minimum pits cannot be negative")
        result = track(args.path, args.minimum_pits)
    result["status"] = "fail" if result["errors"] else ("pass_with_warnings" if result["warnings"] else "pass")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
