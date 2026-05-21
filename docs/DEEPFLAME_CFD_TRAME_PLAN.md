# DeepFlame CFD Viewer Plan: Open WebUI + trame/ParaView

## Goal

Add a DeepFlame CFD workspace to Open WebUI with a CFD-style case tree and an embedded interactive scientific viewer for geometry, mesh, and simulation results.

The recommended architecture is to keep Open WebUI as the orchestration/chat/auth UI and run the CFD visualization stack as a separate trame/ParaView service embedded into Open WebUI.

## Target Architecture

```text
Open WebUI
  └─ DeepFlame CFD sidebar/page
       └─ iframe or routed panel
            └─ trame app
                 └─ ParaView / pvpython / VTK pipeline
                      └─ DeepFlame case data
```

Container-level view:

```text
deepflame-open-webui
  └─ DeepFlame CFD sidebar/page
       └─ iframe: /cfd/viewer?case_id=...&field=...

deepflame-trame-viewer
  ├─ trame UI
  ├─ ParaView / pvpython pipeline
  ├─ VTK/ParaView readers
  └─ mounted case data

case storage
  └─ /data/cases/<case_id>/
       ├─ constant/
       ├─ system/
       ├─ time directories
       ├─ postProcessing/
       └─ converted VTK/VTU/VTM/PVD/XDMF artifacts
```

## Why trame/ParaView

trame is a good fit because it is built around Kitware's VTK/ParaView ecosystem and supports scientific visualization workflows directly in the browser.

Relevant capabilities:

- Mesh visualization
- Geometry/STL/surface visualization
- Scalar field visualization: pressure, temperature, velocity magnitude, species, heat release rate, etc.
- Vector field visualization: velocity glyphs, streamlines
- Thresholds, clips, slices, contours
- Picking/hover inspection
- Time-step/result browsing
- Remote rendering for large data
- Local rendering via vtk.js for lighter data

## Rendering Modes

trame supports multiple useful rendering approaches.

### Local Rendering

Geometry is sent to the browser and rendered with vtk.js.

Pros:

- Server does not need a GPU.
- Good browser-side interaction.
- Good for small and medium geometry/mesh/result data.

Cons:

- Data must be transferred to the browser.
- Large CFD results may be too heavy.

### Remote Rendering

VTK/ParaView renders server-side and sends images to the browser.

Pros:

- Data stays server-side.
- Better for large meshes/results.
- More ParaView-like for heavy post-processing.

Cons:

- Needs more server compute/GPU or software rendering capacity.
- Interaction FPS depends on network latency and image streaming.

### Recommended Direction

Start with local or simple VTK rendering for the first proof of concept, then add ParaView-backed remote rendering for large DeepFlame result data.

## UI Concept

### Open WebUI Sidebar

Add a new entry:

```text
DeepFlame CFD
```

This opens a `/cfd` route or workspace page.

### CFD Case Tree

The DeepFlame CFD workspace should include a CFD-style tree, adapted for agentic workflows rather than copying a desktop CFD UI exactly.

Example:

```text
DeepFlame CFD
  Cases
    bluff_body_flame
      Geometry
        burner.stl
        inlet.stl
        wall.stl
      Mesh
        regions
        patches
        quality
      Setup
        thermophysicalProperties
        chemistry
        boundary conditions
        numerics
      Run
        logs
        residuals
        checkpoints
      Results
        time: 0.001
        time: 0.002
        fields
          U
          p
          T
          Y_CH4
          HRR
```

### Main CFD Workspace Layout

Possible layout:

```text
+--------------------------------------------------+
| Open WebUI sidebar | DeepFlame CFD workspace     |
|                    |-----------------------------|
|                    | Case tree | trame iframe    |
|                    |           |                 |
+--------------------------------------------------+
```

The initial viewer embed can be a simple iframe:

```svelte
<iframe
  src={viewerUrl}
  class="w-full h-full border-0 rounded-xl"
  title="DeepFlame CFD Viewer"
/>
```

## Phase 1: Standalone trame/ParaView POC

Goal: prove we can visualize one DeepFlame/OpenFOAM-style case in a browser.

Suggested folder:

```text
services/trame-viewer/
  Dockerfile
  requirements.txt
  app.py
  sample-data/
  README.md
```

Initial features:

- Load one mounted case or one converted VTK dataset.
- Show mesh/geometry.
- Select field:
  - `p`
  - `T`
  - `U`
  - later: `HRR`, species fields, mixture fraction, etc.
- Select representation:
  - surface
  - wireframe
  - surface with edges
- Reset camera.
- Basic color map.
- Time-step selector if result format supports it.

Important simplification: start with VTK/VTU/VTP/VTM/PVD-style data rather than raw OpenFOAM directory parsing.

Possible conversion path:

```text
OpenFOAM / DeepFlame case → foamToVTK or pvpython reader → .vtu/.vtm/.pvd artifacts
```

This makes browser visualization and caching easier.

## Phase 2: Containerize the Viewer

Build a separate viewer image.

Example runtime:

```bash
docker run -p 8081:8081 \
  -v /path/to/cases:/data/cases \
  deepflame-trame-viewer:dev
```

Viewer URL examples:

```text
http://localhost:8081/?case_id=demo
http://localhost:8081/?case_id=demo&field=T
http://localhost:8081/?case_id=demo&field=U&time=latest
```

## Phase 3: Embed in Open WebUI

Add an Open WebUI route:

```text
/cfd
```

Initial implementation:

- Add sidebar entry: `DeepFlame CFD`.
- Add a `/cfd` page.
- Embed the trame viewer in an iframe.
- Start with a hardcoded local viewer URL:

```text
http://localhost:8081/?case_id=demo
```

Later, move the viewer URL to config/env.

## Phase 4: CFD Case Tree

Add a lightweight case tree in Open WebUI, not inside trame.

The tree should represent CFD concepts and actions:

```text
Demo Case
  Geometry
    surfaces
  Mesh
    internal mesh
    boundary patches
    quality
  Setup
    chemistry
    thermodynamics
    numerics
    boundary conditions
  Run
    logs
    residuals
  Results
    time steps
    fields
      p
      T
      U
      species
```

Clicking tree nodes should change viewer state, initially via iframe URL parameters:

```text
field=T
time=0.005
view=mesh
patch=inlet
```

## Phase 5: Open WebUI ↔ trame/API Bridge

For the first version, iframe URL parameters are enough.

Later add a small API, either in the trame service or a separate DeepFlame CFD API service:

```text
GET  /api/cases
GET  /api/cases/{case_id}/metadata
GET  /api/cases/{case_id}/fields
GET  /api/cases/{case_id}/times
POST /api/cases/{case_id}/convert
```

This API can power the case tree and provide metadata to Open WebUI.

## Phase 6: Agent Integration

Once the viewer works, expose CFD actions as Open WebUI tools or OpenAPI tool-server endpoints.

Candidate tools:

```text
show_case(case_id)
show_field(case_id, field, time)
slice_case(case_id, normal, origin)
compute_mesh_quality(case_id)
plot_residuals(case_id)
show_patch(case_id, patch_name)
compare_cases(case_a, case_b, field, time)
```

A tool can return a viewer URL and summary:

```json
{
  "viewer_url": "http://trame-viewer:8081/?case_id=demo&field=T&time=latest",
  "summary": "Temperature field loaded at latest timestep"
}
```

Open WebUI can display a clickable viewer card or update the `/cfd` workspace.

## Suggested First Sprint

### Task 1: Create trame viewer service

- Use a simple VTK/VTU/VTP file first.
- Prove rendering and field coloring.
- Avoid full OpenFOAM complexity initially.

### Task 2: Add Open WebUI `/cfd` route

- Add a page with an iframe to the trame service.
- Hardcode demo viewer URL for the first pass.

### Task 3: Add sidebar entry

- Add `DeepFlame CFD` to the Open WebUI sidebar.
- Link it to `/cfd`.

### Task 4: Add demo case selector/tree

- Hardcode a small demo case tree.
- Clicking fields updates iframe URL.

## Risks and Mitigations

### ParaView image size and build complexity

Mitigation: start with VTK/trame first. Add ParaView/pvpython once the iframe integration works.

### Large CFD data transfer

Mitigation: use remote rendering for heavy results and local rendering only for previews/small data.

### Authentication and multi-user isolation

Mitigation: keep trame service internal behind Open WebUI or a reverse proxy. Add token/session forwarding later.

### Case storage and permissions

Mitigation: standardize case layout early and mount case data read-only for the viewer where possible.

### Browser iframe restrictions

Mitigation: configure frame/CORS headers explicitly for local and deployed environments.

## Recommendation

Start with the smallest useful milestone:

```text
Open WebUI /cfd page embeds a trame viewer showing one DeepFlame-style result.
```

Only after that works should we invest in full ParaView-backed remote rendering, agent actions, and complex case-tree interactions.
