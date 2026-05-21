# trame viewer refactor plan

`services/trame-viewer/app.py` is currently intentionally monolithic so early viewer experiments could move quickly. It now contains enough stable concepts that the next cleanup should split it into focused modules.

## Goals

- Make rendering, data loading, filter construction, callbacks, and UI layout easier to review independently.
- Keep code comments aligned with product concepts: OpenFOAM source, analysis object, display properties, floating canvas UI.
- Make future DeepFlame-specific workflows easier to add without growing one large file.

## Proposed structure

```text
services/trame-viewer/
  app.py                    # app entrypoint: create server, wire modules, start
  deepflame_viewer/
    __init__.py
    config.py               # env vars, defaults, color maps, preferred fields
    case.py                 # case path discovery, OpenFOAM reader setup, metadata
    pipeline.py             # VTK source/filter objects and active-filter switching
    rendering.py            # renderer, actors, mapper, scalar bar, camera helpers
    state.py                # trame state initialization and state defaults
    callbacks.py            # @state.change handlers and controller methods
    ui.py                   # floating-canvas layout and reusable UI widgets
    export.py               # plot-over-line CSV export helpers
```

## Commenting conventions

Each module should start with a short product-oriented docstring, for example:

- `case.py`: "OpenFOAM/DeepFlame case loading and field metadata."
- `pipeline.py`: "ParaView-inspired analysis objects backed by VTK filters."
- `ui.py`: "Canvas-first trame/Vuetify layout with floating overlays."

Inside callbacks and filters, comments should explain why a CFD user cares about the operation, not just what the VTK call does.

## Refactor order

1. Extract constants and small pure helpers to `config.py` and `case.py`.
2. Extract rendering setup and camera helpers to `rendering.py`.
3. Extract VTK filter objects and `update_pipeline()` to `pipeline.py`.
4. Extract CSV generation to `export.py`.
5. Extract state initialization and callbacks.
6. Move the floating layout builder into `ui.py`.
7. Keep `app.py` as a short orchestration file.

## Guardrails

- Refactor without changing behavior first.
- Keep container health check passing after each stage.
- Avoid introducing frontend build tooling; this remains a Python/trame service.
- Keep the legacy ParaViewWeb service separate as fallback.
