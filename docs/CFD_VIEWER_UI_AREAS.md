# CFD viewer UI areas

This note records the current simplification direction for the DeepFlame CFD workspace and embedded trame viewer.

## Design references searched

Recent dashboard/workspace guidance converges on a few practical rules:

- Use a persistent workspace shell when users need multiple regions visible while working.
- Keep the primary canvas dominant; panels should support the canvas, not compete with it.
- Prefer stable areas over controls that jump around.
- Use global controls sparingly; move object-specific controls into an inspector/properties area.
- Avoid decorative chrome and overloaded panels.
- Add loading, empty, and error states near the panel where they occur.
- Toolbars can be compact, but icon buttons need accessible names/tooltips.

## Current page areas

### 1. Open WebUI `/cfd` shell

Purpose: select which viewer service is embedded and provide a fallback path.

Current areas:

- Thin top header
  - active viewer name
  - trame / ParaViewWeb switch
  - open viewer in new tab
- Single full-size iframe viewer

Removed for now:

- The separate Open WebUI case-tree panel titled `DeepFlame CFD / OpenFOAM / ParaViewWeb workspace`.

Reason: the trame viewer already has a ParaView-like pipeline/properties dock. Two side panels made the page crowded and reduced visualization area.

### 2. trame viewer shell

Purpose: ParaView-like CFD visualization workspace.

Current areas:

- Desktop menu bar
- Compact global toolbar
- Display/color/camera toolbar
- Left dock
  - Pipeline Browser
  - Properties / Information
- RenderView area
- Bottom status strip

## Subtraction-first next steps

1. Keep `/cfd` as an embedding shell only.
2. Avoid duplicating case tree and properties in both Open WebUI and trame.
3. In trame, progressively remove or collapse controls that are not frequently used.
4. Move advanced controls behind collapsible groups in Properties.
5. Keep hover tooltips on icon buttons.
6. Later, add a single collapsible Open WebUI case drawer only if it controls multi-case workflow rather than duplicating visualization state.
