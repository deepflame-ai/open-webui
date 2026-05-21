# DeepFlame trame Viewer

Browser-based DeepFlame/OpenFOAM visualization service for the Open WebUI CFD workspace.

The viewer reads an OpenFOAM case with `vtkOpenFOAMReader`, renders it with VTK/trame, and exposes a canvas-first UI with draggable floating panels for pipeline, properties, camera, and field controls.

## Role in the stack

```text
Open WebUI /cfd
  embeds http://localhost:8081 in an iframe

services/trame-viewer
  owns visualization state, VTK filters, and post-processing controls
```

The Open WebUI shell should stay lightweight. The trame viewer owns rendering and ParaView-like interactions.

## Quick start with Docker Compose

From WSL + Docker Desktop, use `docker.exe`:

```bash
cd services/trame-viewer
cp .env.example .env
# edit CASE_HOST_PATH if needed
docker.exe compose up -d --build
```

Native Linux Docker:

```bash
cd services/trame-viewer
cp .env.example .env
# edit CASE_HOST_PATH to a Linux path
docker compose up -d --build
```

Open:

```text
http://localhost:8081
```

## Local Python development

```bash
cd services/trame-viewer
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

CASE_PATH=/path/to/openfoam/case \
PORT=8081 \
TRAME_HOST=0.0.0.0 \
python app.py --server --host 0.0.0.0 --port 8081
```

## Default case used in development

```text
/mnt/d/u_deepflame_agent/Resources/ajhc_exp_data/results/fields/HM10k03_200mm_turb_kEpsilonC1p44_airInternal_AR_unconfinedWallOutlet_final_selected_0p06
```

The Docker compose file maps the corresponding Windows-visible path by default:

```text
D:/u_deepflame_agent/Resources/ajhc_exp_data/results/fields/HM10k03_200mm_turb_kEpsilonC1p44_airInternal_AR_unconfinedWallOutlet_final_selected_0p06
```

## Metadata API

The service exposes lightweight JSON endpoints for Open WebUI integration and team checks:

```bash
curl --noproxy '*' http://localhost:8081/api/health
curl --noproxy '*' http://localhost:8081/api/case
curl --noproxy '*' http://localhost:8081/api/fields
```

Expected health response:

```json
{"status": true, "service": "deepflame-trame-viewer"}
```

## Current UI

- Full-window VTK `RenderView`.
- Draggable translucent floating panels.
- Pipeline Browser overlay.
- Properties/Information overlay.
- Toolbox overlay for analysis filters.
- Display strip for field, representation, colormap, scalar range, legend.
- Camera cluster for axis-aligned views and reset.
- Status chip with field/range/mesh summary.

Drag panels using the `⋮⋮` handle.

Browser debug helper:

```js
window.deepflameDragPanelDebug()
```

## Current post-processing features

- OpenFOAM source surface display.
- Scalar/vector field coloring.
- Scalar bar / legend.
- Manual and automatic scalar range.
- Opacity.
- Slice / cross-section.
- Threshold by field range.
- Contour / iso-surface.
- Clip.
- Plot over line with CSV preview/download.
- Cell centers + glyph vectors.
- Streamlines + tube.
- Calculator-derived fields: `mag(U)`, `U_X`, `U_Y`, `U_Z`.

## Code structure

```text
app.py                       # app entrypoint and current VTK pipeline/callbacks
deepflame_viewer/
  config.py                  # defaults, colors, colormaps, interaction settings
  case.py                    # case path, .foam marker, field metadata helpers
  api.py                     # /api/health, /api/case, /api/fields
  ui.py                      # floating-canvas trame/Vuetify layout
```

`app.py` still contains the main VTK pipeline and callbacks. See `docs/TRAME_VIEWER_REFACTOR_PLAN.md` for the next split into rendering/pipeline/callback modules.

## Verification checklist

```bash
cd services/trame-viewer
python -m py_compile app.py deepflame_viewer/*.py
docker.exe compose up -d --build
curl --noproxy '*' http://localhost:8081/api/health
curl --noproxy '*' http://localhost:8081/api/case
curl --noproxy '*' http://localhost:8081/api/fields
```

## Team development notes

- Keep viewer-specific changes under `services/trame-viewer/` when possible.
- Keep Open WebUI `/cfd` as an embedding shell until the viewer API stabilizes.
- Prefer container-first testing so teammates see the same runtime.
- Avoid adding frontend build tooling to this service; trame UI is Python-driven.
