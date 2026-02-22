#!/usr/bin/env python3
"""
Create a blocky LEGO-style F1 car OBJ and install it into the Meshy cache.
No API key or paid tools needed. The result will be used when the user
selects "F1 Car" in the app (cache-only mode).

Based on a typical LEGO F1: long green body, front/rear wings, four black wheels.
"""

import hashlib
import json
import sys
from pathlib import Path

import trimesh
import numpy as np

# Project root and cache
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_ROOT / "pipeline" / "meshy" / "cache"
DESCRIPTION = "(low poly, cartoon) f1 car"
ART_STYLE = "sculpture"


def get_cache_key(description: str, art_style: str) -> str:
    content = f"{description}|{art_style}"
    return hashlib.md5(content.encode()).hexdigest()


def make_lego_f1_car() -> trimesh.Trimesh:
    """
    Build a chunky LEGO-style F1 car so it voxelizes to a recognizable shape.
    All parts overlap so we keep one connected component. Proportions are
    balanced so no dimension is too thin (aim for ~8+ voxels on each axis).
    """
    meshes = []

    # ---- Main body (chunky in all 3 axes so voxel grid isn't a thin slice)
    body = trimesh.creation.box(extents=[1.6, 2.0, 1.15])
    body.apply_translation([0, 0, 0.575])
    meshes.append(body)

    # ---- Nose (front, lower - overlaps body)
    nose = trimesh.creation.box(extents=[1.1, 0.55, 0.65])
    nose.apply_translation([0, -1.1, 0.325])
    meshes.append(nose)

    # ---- Cockpit (raised cabin - overlaps body)
    cockpit = trimesh.creation.box(extents=[1.1, 0.8, 0.55])
    cockpit.apply_translation([0, 0.1, 0.925])
    meshes.append(cockpit)

    # ---- Front wing (wide, overlaps nose)
    front_wing = trimesh.creation.box(extents=[2.0, 0.5, 0.3])
    front_wing.apply_translation([0, -1.35, 0.15])
    meshes.append(front_wing)

    # ---- Rear wing (wide, raised - overlaps body)
    rear_wing = trimesh.creation.box(extents=[1.7, 0.5, 0.3])
    rear_wing.apply_translation([0, 1.2, 0.95])
    meshes.append(rear_wing)

    # ---- Four wheels (overlap body so same connected component)
    wheel_radius = 0.35
    wheel_height = 0.3
    wheel = trimesh.creation.cylinder(radius=wheel_radius, height=wheel_height, sections=10)
    R = np.eye(4)
    R[:3, :3] = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]
    for x, y, z in [(-0.65, -0.9, 0.35), (0.65, -0.9, 0.35), (-0.65, 0.9, 0.35), (0.65, 0.9, 0.35)]:
        w = wheel.copy()
        w.apply_transform(R)
        w.apply_translation([x, y, z])
        meshes.append(w)

    combined = trimesh.util.concatenate(meshes)
    combined.vertices -= combined.centroid
    scale = 2.2
    combined.vertices *= scale
    return combined


def main():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_key = get_cache_key(DESCRIPTION, ART_STYLE)

    print("Building LEGO-style F1 car mesh...")
    car = make_lego_f1_car()
    obj_path = CACHE_DIR / f"{cache_key}.obj"
    meta_path = CACHE_DIR / f"{cache_key}.json"

    car.export(str(obj_path))
    print(f"Exported: {obj_path}")

    metadata = {
        "description": DESCRIPTION,
        "art_style": ART_STYLE,
        "task_id": cache_key,
        "original_path": f"/tmp/lesssgooo/{cache_key}.obj",
    }
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Metadata: {meta_path}")

    print("\nDone. The app will use this OBJ when you select 'F1 Car' (no API key needed).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
