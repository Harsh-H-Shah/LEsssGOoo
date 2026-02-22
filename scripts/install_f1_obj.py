#!/usr/bin/env python3
"""
One-time install: use a proper 3D F1 car model (OBJ or GLB) in the app.

Usage:
  ./venv/bin/python scripts/install_f1_obj.py /path/to/your/f1_car.obj
  ./venv/bin/python scripts/install_f1_obj.py /path/to/model.glb

Get a free F1 model:
  - Sketchfab: https://sketchfab.com/3d-models/basic-lowpoly-f1-car-v1-b4c6a1cfe0154f4d86b39ff3b7f955a1
    (free account → Download → OBJ or GLB)
  - Or search "low poly F1 car" on Sketchfab / Free3D / OpenGameArt
"""

import hashlib
import json
import sys
from pathlib import Path

import trimesh

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_ROOT / "pipeline" / "meshy" / "cache"
DESCRIPTION = "(low poly, cartoon) f1 car"
ART_STYLE = "sculpture"


def get_cache_key(description: str, art_style: str) -> str:
    return hashlib.md5(f"{description}|{art_style}".encode()).hexdigest()


def main():
    if len(sys.argv) != 2:
        print("Usage: python scripts/install_f1_obj.py <path-to-OBJ-or-GLB>")
        print("Example: python scripts/install_f1_obj.py ~/Downloads/f1_car.obj")
        sys.exit(1)

    path = Path(sys.argv[1]).expanduser().resolve()
    if not path.exists():
        print(f"Error: file not found: {path}")
        sys.exit(1)

    suffix = path.suffix.lower()
    if suffix not in (".obj", ".glb", ".gltf", ".stl"):
        print("Error: file must be .obj, .glb, .gltf, or .stl")
        sys.exit(1)

    print(f"Loading: {path}")
    mesh = trimesh.load(path)

    if isinstance(mesh, trimesh.Scene):
        if len(mesh.geometry) == 0:
            print("Error: no geometry in file")
            sys.exit(1)
        mesh = trimesh.util.concatenate(list(mesh.geometry.values()))

    if not hasattr(mesh, "vertices") or len(mesh.vertices) == 0:
        print("Error: no vertices in mesh")
        sys.exit(1)
    if not hasattr(mesh, "faces") or len(mesh.faces) == 0:
        print("Error: no faces in mesh")
        sys.exit(1)

    # Center and scale to a reasonable size for the voxelizer
    mesh.vertices -= mesh.centroid
    bounds = mesh.bounds
    size = (bounds[1] - bounds[0]).max()
    if size <= 0:
        print("Error: mesh has zero size")
        sys.exit(1)
    scale = 3.0 / size
    mesh.vertices *= scale

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_key = get_cache_key(DESCRIPTION, ART_STYLE)
    obj_path = CACHE_DIR / f"{cache_key}.obj"
    meta_path = CACHE_DIR / f"{cache_key}.json"

    mesh.export(str(obj_path))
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

    print("\nDone. Restart the app and choose 'F1 Car' — it will use this model.")


if __name__ == "__main__":
    main()
