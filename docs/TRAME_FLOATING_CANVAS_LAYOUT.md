# trame floating-canvas layout direction

## Goal

Make the trame viewer feel less like a crowded desktop clone and more like a modern visualization workspace:

- The central `RenderView` owns the full available viewport.
- Page/body should not scroll; panels scroll internally only when needed.
- Pipeline, properties, menus, and toolboxes become floating overlays.
- Floating panels are expandable/collapsible and slightly transparent.
- The default state is minimal; advanced controls are available on demand.

## Feasibility

This is feasible in trame with the current stack.

Implementation building blocks:

- `SinglePageLayout` with hidden default toolbar/footer.
- `VContainer` or `VSheet` as a `position: relative; height: 100vh; overflow: hidden` canvas shell.
- `VtkLocalView` filling the shell with `width: 100%; height: 100%`.
- Floating Vuetify panels using `position: absolute`, `z-index`, `rgba(...)` background, `backdrop-filter`, and internal `overflow-y: auto`.
- Compact toggle buttons with browser `title` attributes or Vuetify `VTooltip`.
- trame reactive state for panel visibility, e.g. `show_pipeline`, `show_properties`, `show_toolbar`, `show_menu`.

We already used the same basic absolute overlay technique earlier in this viewer with the floating `DeepFlame CFD` card on top of the render view, so this is not a risky architectural change.

## Exa/web findings

Searches reviewed recent dashboard/workspace and trame examples.

Relevant patterns found:

1. Visualization/canvas apps commonly use one dominant canvas plus overlay controls.
   - Floating context menus and overlay cards are common in graph/canvas applications.
   - The overlay is positioned in view coordinates and uses `pointer-events` selectively.

2. trame examples use the same low-level ingredients we need.
   - Kitware trame examples put `VtkLocalView` inside a `SinglePageLayout` content container with `position: relative`.
   - trame supports regular Vuetify widgets over/around VTK views.
   - trame examples also use drawer/toolbars, but they are not required; absolute overlay panels are standard web layout and work inside trame layouts.

3. Modern dashboard/workspace guidance favors subtraction.
   - Keep the primary work area dominant.
   - Avoid duplicate persistent panels.
   - Use stable, minimal global controls.
   - Put secondary controls in contextual or collapsible panels.
   - Preserve accessibility with tooltips/labels and keyboard focus.

## Proposed viewer areas

```text
┌──────────────────────────────────────────────────────────────┐
│ full-window RenderView                                       │
│                                                              │
│  [☰] [Pipeline] [Properties] [Tools]             [camera]    │
│                                                              │
│  ┌ floating Pipeline Browser ┐                               │
│  │ semi-transparent           │                               │
│  │ collapsible                │                               │
│  └───────────────────────────┘                               │
│                                                              │
│                           ┌ floating Properties Inspector ┐   │
│                           │ object-specific controls       │   │
│                           └───────────────────────────────┘   │
│                                                              │
│  status chip / time / field / range                          │
└──────────────────────────────────────────────────────────────┘
```

## Default state

Recommended initial state:

- RenderView visible full screen.
- Top-left compact toolbox visible.
- Pipeline panel collapsed or narrow.
- Properties panel hidden until a filter/object is selected.
- Camera controls as a small top-right cluster.
- Field/color controls as a compact bottom or top floating strip.

## Subtraction plan from current trame layout

1. Remove fixed desktop menu bar.
2. Remove fixed full-width toolbar rows.
3. Remove fixed left dock.
4. Make the VTK view fill `100vh`.
5. Re-add controls as floating overlays:
   - top-left menu/tool buttons
   - left floating pipeline panel
   - right floating properties panel
   - top or bottom display/color strip
   - top-right camera strip
6. Add `title`/tooltip labels for icon buttons.
7. Keep only internal panel scrolling, not page scrolling.

## Notes

This direction keeps the ParaView mental model (pipeline + properties + render view), but no longer copies ParaView desktop chrome literally. It should fit Open WebUI better because the embedded iframe becomes canvas-first and responsive.
