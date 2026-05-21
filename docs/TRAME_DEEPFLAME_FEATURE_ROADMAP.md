# DeepFlame trame Viewer Feature Roadmap

## Source-grounded motivation

A quick survey of ParaView/OpenFOAM post-processing tutorials and documentation shows that the commonly used workflow is centered around:

- OpenFOAM reader case setup: mesh parts, patches, volume fields, point fields, zones/sets, refresh times, skip zero time.
- Pipeline Browser: tree of source/filter objects, selection, show/hide eye, delete, parent-child filter structure.
- Properties/Information panels: selected object properties, display properties, mesh/field statistics.
- Field rendering: solid color, scalar fields, vector magnitude/components, color legend, edit colormap, rescale range.
- Mesh display: surface, surface with edges, wireframe, outline, cube axes, orientation axes.
- Camera controls: reset camera, axis-aligned views, rotate 90°, parallel projection for CFD.
- Core filters: Calculator, Slice, Clip, Contour, Threshold, Cell Centers, Glyph, Stream Tracer, Tube, Warp.
- Analysis/probing: Plot Over Line, probes, selection/extract selection, save plotted data as CSV.
- Output: screenshots, animation frame export, save/reload state.

The goal is not to clone ParaView, but to reinterpret those features as a DeepFlame CFD workflow in trame.

## UX principle

```text
Generic ParaView feature -> DeepFlame CFD task
```

Examples:

```text
Pipeline Browser -> CFD analysis tree with source/filter objects
Plot Over Line   -> Probe line: centerline/radial/axial profiles
Threshold        -> Flame/high-temperature/heat-release region
Contour          -> Iso-surface of T, Qdot, mixture fraction, species
Stream Tracer    -> Flow paths from inlet/seed line
```

## Priority feature groups

### 1. Pipeline and object browser

Implement a ParaViewWeb-like but CFD-specific pipeline browser in the trame viewer and mirror key state in Open WebUI.

Core object types:

```text
CaseSource
  MeshSurface
  Slice
  Clip
  Threshold
  Contour/IsoSurface
  CellCenters
  Glyphs
  Streamlines
  PlotOverLine
  ExtractPatch
```

Required controls:

- tree indentation showing parent/child relationship
- active object selection
- show/hide eye toggle
- delete filter object
- duplicate/reload source
- rename object
- object badges: source/filter/plot
- object summary: field, range, plane, threshold, etc.

DeepFlame-oriented tree example:

```text
HM10k03 case
  Mesh / patches
  Results @ 0.06
    T surface
    Qdot iso-surface > 1e6
    X-center slice colored by T
    Centerline plot: T, U, CH4
    Inlet streamlines colored by |U|
```

### 2. Properties and information panel

When a pipeline object is selected, show context-specific controls.

For source/case:

- time selector
- mesh parts/patches
- field arrays
- point/cell data mode
- stats: points, cells, bounds, available fields

For display:

- representation: surface, surface with edges, wireframe, outline
- field coloring
- vector component: magnitude, X/Y/Z
- colormap preset
- scalar range min/max
- rescale to current data
- opacity
- scalar bar visibility

For filters:

- Slice: origin, normal, axis preset, offset values
- Clip: plane/box/sphere/scalar, inside-out toggle
- Threshold: field, lower/upper range
- Contour: field, iso-values, number of contours/range
- Glyph: vector field, scale factor, max glyph count, glyph type
- Streamlines: seed type, seed points/line, max propagation, step length
- Plot Over Line: point1, point2, resolution, selected fields

### 3. Field visualization parity

Near-term additions to `services/trame-viewer/`:

- scalar bar / legend
- manual scalar range controls
- rescale range to data
- opacity slider
- vector component selector for `U`
- better field presets:
  - thermal: `T`, inferno-like map
  - heat release: `Qdot`, hot map
  - velocity: `U` magnitude, blue-red or viridis
  - species: CH4/O2/CO2/H2O/NO

### 4. Mesh and OpenFOAM reader controls

OpenFOAM-specific features to expose:

- internal mesh visibility
- boundary patch visibility
- patch names/list
- zones/sets if available
- refresh time/field metadata
- skip zero time option where relevant
- mesh stats and bounds
- surface with edges/wireframe modes

### 5. Core CFD post-processing operators

Implement in this order:

1. Slice plane
2. Threshold
3. Contour / iso-surface
4. Clip
5. Cell Centers + Glyph
6. Stream Tracer + optional Tube
7. Plot Over Line
8. Calculator-derived fields
9. Extract Selection / Extract Patch

### 6. Plotting and data analysis

Implement plotting as a first-class DeepFlame workflow, not an afterthought.

Important plots:

- Plot over line:
  - axial centerline
  - radial profile at chosen axial location
  - arbitrary two-point line
- Time history where multi-time cases exist
- Residual/log plots from solver logs later
- Field min/max summaries
- Export sampled data as CSV

Plot Over Line UI:

```text
Probe Line
  Preset: axial centerline | radial cut | custom
  Start:  x y z
  End:    x y z
  Samples: 200
  Fields: T, U, Qdot, CH4, O2
  [Update Plot] [Export CSV]
```

### 7. Camera/view/output controls

Already partially implemented. Continue with:

- parallel projection toggle, default on for CFD
- reset camera to selected object
- zoom to selected object
- screenshot export
- later: animation export for multi-time cases
- save/load viewer state JSON

## Open WebUI integration

Open WebUI should own workflow-level actions and the case tree, while trame owns visualization and data processing.

Near-term `/cfd` layout:

```text
Open WebUI sidebar | CFD case/pipeline tree | trame iframe | properties/plot panel
```

Viewer mode remains:

```text
trame default | ParaViewWeb fallback
```

Future communication options:

1. URL params for simple actions.
2. `postMessage` for iframe interaction.
3. trame-side REST/WebSocket API for robust state sync.

## Implementation milestones

### Milestone 1: trame display parity

- scalar bar
- scalar range controls
- opacity
- vector component selector
- pipeline object model skeleton

### Milestone 2: pipeline browser MVP

- source object
- active object selection
- visibility toggle
- delete filter
- selected-object properties panel

### Milestone 3: slice/threshold/contour

- add filter creation buttons
- pipeline tree child objects
- field-aware properties

### Milestone 4: plotting

- Plot Over Line filter
- matplotlib or vtk chart output in trame
- CSV export

### Milestone 5: vector flow tools

- Cell Centers
- Glyphs
- Streamlines
- Tube styling

### Milestone 6: Open WebUI sync

- dynamic tree from trame metadata API
- click fields/filters in Open WebUI to update trame
- viewer state persistence

## Compatibility rule

Keep `services/paraview-visualizer/` as a fallback until trame has at least:

- field coloring
- scalar range and legend
- pipeline/object browser
- slice
- clip
- threshold
- contour
- plot over line
- glyph/streamlines
- screenshot/export basics
