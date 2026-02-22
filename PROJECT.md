# Lesssgooo — Project Overview & Technical Reference

A comprehensive document covering what the project is, why it exists, how it works, and all technical details needed to understand, run, and extend it. No implementation-specific or hardcoded behaviors are documented here; see code and other docs for those.

---

## 1. What & Why — The Pitch

### What it is

**Lesssgooo** is a **LEGO build instruction generator**. Users provide:

1. **An image** of their available LEGO bricks (e.g. a photo of a pile or sorted bricks).
2. **A text description** of what they want to build (e.g. “chair”, “mug”, “race car”).

The system returns **layer-by-layer build instructions**: which brick type goes at which grid position and rotation for each layer, so they can build the described object with their actual inventory.

### Why it matters

- **Bridging idea and execution** — People often know what they want to build but not how to map that to the bricks they have. This automates that mapping.
- **Inventory-aware** — Instructions are constrained by the bricks detected in the user’s image, so the result is buildable with what they own.
- **End-to-end** — From natural language + image to a structured, layer-by-layer plan in one flow.

### How it works (user-facing)

1. User opens the app and lands on the **home** / **landing** flow.
2. They **upload an image** of their bricks and enter (or choose) a **description** of the object.
3. They submit; the app shows a **loading** experience (e.g. a minigame) while the backend runs the pipeline.
4. When the backend responds, the app shows **results**: a build view with layers, 3D-style previews, and optional high-res 3D preview where applicable. Users can step through layers and inspect the plan.

All of this is driven by the **same pipeline**: image → brick inventory, description → 3D model → voxel grid → build instructions. No special cases are assumed in this document.

---

## 2. High-Level Architecture

### Pipeline flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│   Web App ──POST /build──▶ Server                                            │
│                              │                                                │
│                              ├──[parallel]──▶ Classifier (image → bricks)   │
│                              │                                                │
│                              └──[parallel]──▶ Meshy (description → OBJ)      │
│                                                │                              │
│                                                ▼                              │
│                                            Voxelizer (OBJ → voxel grid)       │
│                                                │                              │
│                                                ▼                              │
│                                            Builder (voxels + bricks →         │
│                                                     layer instructions)       │
│                                                │                              │
│                              ◀────────────────┘                               │
│                              │                                                │
│   Web App ◀──JSON response──┘                                                 │
└─────────────────────────────────────────────────────────────────────────────┘
```

- **Classifier** and **Meshy** run in parallel (brick inventory + 3D model).
- **Voxelizer** turns the 3D model (OBJ) into a voxel grid.
- **Builder** turns the voxel grid + brick inventory into layer instructions.
- **Server** orchestrates the pipeline and returns a single JSON response.

### Tech stack

| Layer        | Technology |
|-------------|------------|
| Frontend    | Vue 3, Vue Router, Vite |
| 3D / visuals| Three.js (e.g. GLB preview) |
| Backend     | FastAPI, Uvicorn |
| Pipeline    | Python (NumPy, Trimesh, httpx, etc.) |
| Brick detection | YOLO + Brickognize (see `model/`) |
| 3D generation   | Optional external API (e.g. Meshy); cache-only mode when no API key |

---

## 3. Repository Structure (relevant to the pipeline and app)

```
lesssgooo/
├── server/                 # FastAPI app, /build and /health
├── pipeline/
│   ├── classifier/         # Image → brick inventory
│   ├── meshy/               # Description → OBJ (API + cache)
│   ├── voxelizer/           # OBJ → voxel grid
│   └── builder/             # Voxel grid + bricks → layer instructions
├── web/                     # Vue 3 frontend (Vite)
│   ├── src/
│   │   ├── pages/           # Routes: home, landing, loading, results (building)
│   │   ├── components/     # UI and 3D components
│   │   ├── store.js        # Global state (image, description, build result)
│   │   ├── router.js       # Vue Router config
│   │   └── main.js, App.vue
│   ├── public/              # Static assets
│   └── vite.config.js       # Dev server, proxy /build and /health to backend
├── model/                   # YOLO + Brickognize (brick detection), see model/README.md
├── AGENTS.md                # Agent coordination, interfaces, running
├── .env.example             # Environment variables template
└── requirements.txt         # Python dependencies (root or server)
```

---

## 4. Interface Contracts (shared across pipeline and server)

### Brick types (shared constant)

```python
VALID_BRICK_TYPES = ["1x1", "1x2", "1x3", "1x4", "1x6", "2x2", "2x3", "2x4", "2x6"]
```

### Classifier

- **Input:** `image_bytes: bytes`
- **Output:** `dict[str, int]` — e.g. `{"2x4": 20, "1x1": 50, "2x2": 25, ...}`

### Meshy (3D generation)

- **Input:** `description: str`, `output_dir`, `art_style`, `timeout`, `mode`
- **Output:** Path to an OBJ file (string).

Modes (e.g. via `MESHY_MODE`): `test` (cache only), `cache`, `prod`, `mock`. Without an API key, the app can run in a cache-only mode so no paid calls are made.

### Voxelizer

- **Input:** `obj_path: str`, `size: int` (largest grid dimension).
- **Output:** `np.ndarray` of shape `(width, depth, height)`, `dtype=bool`.  
  - `voxels[:, :, 0]` = bottom layer; `voxels[:, :, z]` = layer at height `z`.

### Builder

- **Input:** `voxel_grid: np.ndarray`, `available_bricks: dict[str, int]`
- **Output:**
  ```python
  {
      "success": bool,
      "layers": [[{"type": "2x4", "x": 0, "y": 0, "rotation": 0}, ...], ...],
      "error": str | None
  }
  ```
  Rotation: `0` = length along X; `90` = length along Y (per backend convention).

### Server response (API)

- **Endpoint:** `POST /build` (multipart: image file; description can be in query or form).
- **Response model:**
  ```python
  {
      "success": bool,
      "layers": list[list[dict]] | None,
      "error": str | None,
      "metadata": {
          "voxel_dimensions": [w, d, h],
          "total_bricks": int,
          "attempts": int
      }
  }
  ```
  All error responses are JSON (no HTML); middleware and exception handlers enforce this.

---

## 5. Backend (Server) — Responsibilities

- **Request handling:** Parse multipart form (image + optional description from form or query), validate inputs (non-empty description, max length 600, valid image size).
- **Pipeline orchestration:** Run classifier and Meshy in parallel; then voxelize the OBJ and run the builder. Dynamic voxel size can be derived from total brick volume.
- **Response:** Always return `BuildResponse` (JSON). Use a minimum response time so the loading experience (e.g. minigame) is visible; exact behavior is in code.
- **Optional CLI:** e.g. `--bricks-json` to supply a fixed brick inventory from a file instead of classifying an image.
- **CORS:** Configured for local dev (e.g. ports 8080, 5173).
- **Health:** `GET /health` returns `{"status": "ok"}`.

No special cases (e.g. specific descriptions or hardcoded builds) are specified here; the design is “one pipeline for all requests.”

---

## 6. Frontend (Web App) — Overview

- **Router:** `/` (home), `/app` (landing/input), `/loading`, `/game`, `/results` (building/results page).
- **State (`store.js`):** Image file, preview URL, description, build result, build error, loading flag, build promise; optional dominant color from image for brick display.
- **Build request:** `POST` to `/build` with image in body and description (e.g. in query). Response is parsed as JSON; non-JSON or 5xx are handled with a clear error message (e.g. “Server error or backend not running”).
- **Vite proxy:** In dev, `/build` and `/health` are proxied to the backend (e.g. `http://localhost:8000`).
- **Results page:** Shows build layers (layer list + current layer grid), 3D-style layer view, optional 3D preview component, stats (dimensions, total bricks, layers), and controls. Brick color can be driven by dominant color from the uploaded image where applicable; exact logic is in components.
- **Components:** Include but are not limited to: LayerViewer (2D grid per layer), SideView (3D isometric layer view), PreviewPanel (target, 3D preview, stats, controls), GLBPreview (Three.js), ImageUploader, DescriptionInput, GenerateButton, InventorySidebar, MiniGame (loading experience).

---

## 7. Environment & Running

### Environment variables

- **`.env`:** Copy from `.env.example`.  
- **Optional:** `MESHY_API_KEY` for 3D generation API. If unset, the app can run in cache-only (test) mode so no external API is called.
- **Optional:** `MESHY_MODE` (e.g. `test`, `cache`, `prod`, `mock`) to control cache vs API behavior.
- **Optional:** `YOLO_MODEL_PATH` (or model under `model/`) for brick detection; see `model/README.md`.

### Backend

```bash
cd /path/to/lesssgooo
# Use venv if available
PYTHONPATH=. uvicorn server.main:app --reload --port 8000
```

Dependencies: e.g. `pip install -r requirements.txt` (or `server/requirements.txt` if present). Key packages include FastAPI, uvicorn, python-multipart, httpx, trimesh, numpy.

### Frontend

```bash
cd web
npm install
npm run dev
```

Default dev URL (e.g. http://localhost:5173). Use the same origin for the app; `/build` and `/health` are proxied to the backend.

### Full flow

1. Start backend on port 8000.
2. Start frontend (e.g. port 5173).
3. Open the app URL, upload an image, set a description, submit.
4. Wait for the loading experience; then view results on the results page.

---

## 8. Adding New Buildable Objects (generic)

- **UI:** Add a new suggestion or input option (e.g. in `DescriptionInput.vue`) so the user can send a new description (e.g. a new “object” label).
- **Backend:** No change required for the pipeline; it uses whatever description and image are sent. For cache-only mode, the 3D model for that description must exist in the cache (or be provided by a script/mapping). How cache keys and mappings are generated is defined in the codebase (e.g. hash of description + style).
- **Optional:** A high-res 3D preview (e.g. GLB) for the results page can be added under `web/public/` and wired in the preview component; the exact path and conditions are implementation details.

See `ADDING_OBJECTS.md` and `MANUAL_OBJ_GUIDE.md` for concrete workflows (e.g. cache mappings, OBJ installation); this document does not prescribe specific objects or hardcoded paths.

---

## 9. Testing the Pipeline in Isolation

```python
# Voxelizer
from pipeline.voxelizer import voxelize_mesh
voxels = voxelize_mesh("/path/to/model.obj", size=16)
print(voxels.shape)

# Builder
from pipeline.builder import generate_build_instructions
import numpy as np
voxels = np.ones((4, 4, 2), dtype=bool)
bricks = {"2x4": 10, "1x1": 20}
result = generate_build_instructions(voxels, bricks)
print(result)
```

Classifier and Meshy can be tested similarly using their public interfaces.

---

## 10. Summary

- **What:** LEGO build instruction generator from image + description.
- **Why:** Automate “what to build” → “how to build it” with the user’s actual bricks.
- **How:** Classifier (image → bricks) + Meshy (description → OBJ) in parallel → Voxelizer → Builder → JSON layers. Vue frontend for upload, loading, and layer-by-layer results.
- **Tech:** Vue 3, Vite, Three.js, FastAPI, Python pipeline (classifier, meshy, voxelizer, builder). Optional API key; cache-only mode supported.
- **Running:** Backend on 8000, frontend on 5173; proxy and CORS set for local dev. Env vars and dependencies as above.

This document is the single place for the “what, why, and how” and for technical contracts and structure, without describing hardcoded or implementation-specific behaviors.
