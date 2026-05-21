# DeepFlame CFD Viewer Strategy

## Decision

Keep the two CFD viewer implementations as separate services for now, and switch between them from the Open WebUI `/cfd` workspace.

```text
Open WebUI /cfd
  ├─ DeepFlame trame Viewer          http://localhost:8081
  └─ ParaViewWeb Visualizer fallback http://localhost:8093
```

## Why not merge into one container now

It is technically possible to run both viewers in one image, but the dependency stacks are mismatched:

- `services/paraview-visualizer/` uses the legacy Kitware ParaViewWeb image:
  ```text
  kitware/paraviewweb:pvw-v5.6.0-osmesa
  ```
- `services/trame-viewer/` uses a modern Python/trame/VTK stack:
  ```text
  trame 3.x
  vtk 9.5.x
  python 3.11
  ```

Combining them now would couple an old ParaViewWeb/wslink frontend to a modern trame app and make upgrades/debugging harder.

## Roles

### DeepFlame trame Viewer

Primary long-term viewer.

Use it for:

- DeepFlame-specific CFD workflows
- custom case tree interactions
- field/time/patch controls
- slice/clip/threshold/contour/glyph/streamline controls
- tighter integration with Open WebUI agents
- modern trame/VTK development

Service path:

```text
services/trame-viewer/
```

URL:

```text
http://localhost:8081
```

### ParaViewWeb Visualizer

Backward-compatible fallback and reference viewer.

Use it for:

- full legacy ParaView-like browser UI
- comparison/reference behavior
- fallback when trame lacks a feature
- validating that a dataset loads in ParaViewWeb

Service path:

```text
services/paraview-visualizer/
```

URL:

```text
http://localhost:8093
```

## Open WebUI integration

The `/cfd` page should own the user workflow and provide a viewer-mode switch:

```text
Viewer: [DeepFlame trame] [ParaViewWeb Visualizer]
```

The embedded iframe changes between:

```text
http://localhost:8081
http://localhost:8093
```

The Open WebUI case tree remains outside the iframe so it can later drive either viewer via URL parameters, postMessage, or a small API.

## Near-term implementation plan

1. Keep both viewer services.
2. Make trame the default viewer in `/cfd`.
3. Add a viewer-mode toggle to `/cfd`.
4. Keep ParaViewWeb Visualizer available as fallback.
5. Continue enhancing `services/trame-viewer/` with modern DeepFlame controls.

## Future optional combined-container plan

Only after the trame viewer matures, consider a combined image:

```text
services/cfd-viewer/
  Dockerfile
  docker-compose.yml
  start.sh
  trame-viewer/
  paraview-visualizer/
```

Potential routes/ports:

```text
/trame       or :8081
/visualizer  or :8093
```

This should be treated as a packaging optimization, not the development architecture.
