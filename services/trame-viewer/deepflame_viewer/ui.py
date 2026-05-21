"""trame/Vuetify floating-canvas user interface.

The UI keeps the VTK RenderView full-screen and exposes ParaView-inspired
pipeline/properties/toolbox controls as draggable translucent overlays. This
module should stay product-facing: it describes workspace areas and interaction
patterns, while VTK data processing remains in pipeline/rendering modules.
"""

from trame.ui.vuetify import SinglePageLayout
from trame.widgets import html
from trame.widgets import vtk as vtk_widgets
from trame.widgets import vuetify
from trame_client.widgets import trame


def build_ui(server, state, ctrl, render_window, view_interact):
    # Design intent:
    #   * The RenderView owns the full iframe/viewport.
    #   * Pipeline/properties/toolbox are overlays, not layout-consuming columns.
    #   * The page itself never scrolls; only long overlay panels scroll internally.
    #   * Buttons keep compact icon labels, while browser title tooltips provide names.
    def floating_button(label, callback, tooltip, width=34):
        """Small translucent toolbar button used by floating overlays."""
        return vuetify.VBtn(
            label,
            x_small=True,
            depressed=True,
            tile=True,
            click=callback,
            title=tooltip,
            style=(
                f"min-width:{width}px;width:{width}px;height:28px;padding:0;margin:0 2px;"
                "background:rgba(255,255,255,0.82);border:1px solid rgba(80,80,80,0.28);"
                "box-shadow:0 1px 4px rgba(0,0,0,0.12);font-size:11px;color:#1f2933;"
            ),
        )


    PANEL_STYLE = (
        "position:absolute;z-index:20;background:rgba(248,250,252,0.86);"
        "backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);"
        "border:1px solid rgba(120,120,120,0.35);box-shadow:0 10px 30px rgba(0,0,0,0.22);"
        "border-radius:10px;color:#111827;"
    )

    with SinglePageLayout(server) as layout:
        layout.title.set_text("DeepFlame CFD Viewer")
        # Hide trame chrome; Open WebUI already provides the outer shell.
        # Vuetify's VMain may still reserve app-bar/footer space, so force the
        # trame iframe to be a true edge-to-edge canvas with no page scrolling.
        layout.toolbar.hide()
        layout.footer.hide()
        layout.content["style"] = "padding:0 !important; margin:0 !important; height:100vh; overflow:hidden;"
        trame.Style("""
            html, body, #app, .v-application, .v-application--wrap {
                height: 100% !important;
                margin: 0 !important;
                overflow: hidden !important;
                font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
            }
            .v-application, .v-application button, .v-application input, .v-application textarea, .v-application .v-select {
                font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
            }
            .v-main {
                padding: 0 !important;
                margin: 0 !important;
                height: 100vh !important;
            }
            .v-main__wrap {
                height: 100vh !important;
                overflow: hidden !important;
            }
            .df-floating-panel {
                user-select: none;
            }
            .df-drag-handle {
                cursor: move;
                user-select: none;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                min-width: 18px;
                height: 22px;
                margin-right: 6px;
                color: #64748b;
                font-weight: 700;
            }
            .df-drag-handle:hover {
                color: #0f62fe;
            }
        """)
        # Minimal client-side dragging for floating panels. This intentionally does
        # not sync to Python state yet; it is a lightweight layout affordance for the
        # current session. Later we can persist positions or add snapping/resizing.
        trame.Script("""
            (() => {
                if (window.__deepflameDragPanelsInstalled) return;
                window.__deepflameDragPanelsInstalled = true;
                window.deepflameDragPanelDebug = () => ({
                    installed: window.__deepflameDragPanelsInstalled,
                    panels: document.querySelectorAll('.df-floating-panel').length,
                    handles: document.querySelectorAll('.df-drag-handle').length,
                });
                console.info('[DeepFlame] draggable floating panels installed');
                let active = null;
                let startX = 0;
                let startY = 0;
                let startLeft = 0;
                let startTop = 0;

                document.addEventListener('mousedown', (event) => {
                    const handle = event.target.closest('.df-drag-handle');
                    if (!handle) return;
                    const panel = handle.closest('.df-floating-panel');
                    if (!panel) return;
                    event.preventDefault();
                    event.stopPropagation();
                    const rect = panel.getBoundingClientRect();
                    active = panel;
                    startX = event.clientX;
                    startY = event.clientY;
                    startLeft = rect.left;
                    startTop = rect.top;
                    panel.style.left = `${rect.left}px`;
                    panel.style.top = `${rect.top}px`;
                    panel.style.right = 'auto';
                    panel.style.bottom = 'auto';
                    panel.style.transform = 'none';
                });

                document.addEventListener('mousemove', (event) => {
                    if (!active) return;
                    const maxLeft = window.innerWidth - active.offsetWidth;
                    const maxTop = window.innerHeight - active.offsetHeight;
                    const nextLeft = Math.max(0, Math.min(maxLeft, startLeft + event.clientX - startX));
                    const nextTop = Math.max(0, Math.min(maxTop, startTop + event.clientY - startY));
                    active.style.left = `${nextLeft}px`;
                    active.style.top = `${nextTop}px`;
                });

                document.addEventListener('mouseup', () => { active = null; });
            })();
        """)

        with layout.content:
            with vuetify.VContainer(
                fluid=True,
                classes="pa-0",
                style="height:100vh;max-width:100%;overflow:hidden;position:relative;background:#555d73;",
            ):
                # Full-space visualization canvas. Everything else floats above it.
                with vtk_widgets.VtkLocalView(
                    render_window,
                    ref="view",
                    interactor_settings=("interactor_settings", view_interact),
                    style="position:absolute;inset:0;width:100%;height:100%;z-index:1;",
                ) as view:
                    ctrl.view_update = lambda **kwargs: view.update(orientation_axis=1 if state.show_orientation_axes else 0)
                    ctrl.view_push_camera = view.push_camera

                # Compact top-left launcher. This is the only always-visible UI chrome.
                with vuetify.VSheet(
                    classes="df-floating-panel d-flex align-center px-2 py-1",
                    style=(
                        "position:absolute;left:12px;top:10px;z-index:30;gap:4px;"
                        "background:rgba(245,247,250,0.76);backdrop-filter:blur(10px);"
                        "border:1px solid rgba(120,120,120,0.30);border-radius:10px;"
                        "box-shadow:0 6px 18px rgba(0,0,0,0.18);"
                    ),
                ):
                    html.Span("⋮⋮", classes="df-drag-handle", title="Drag panel")
                    floating_button("☰", ctrl.toggle_toolbox, "Show/hide main toolbox")
                    floating_button("Pipeline", ctrl.toggle_pipeline_panel, "Show/hide Pipeline Browser", width=74)
                    floating_button("Props", ctrl.toggle_properties_panel, "Show/hide Properties panel", width=58)
                    floating_button("Color", ctrl.toggle_display_strip, "Show/hide display/color controls", width=58)

                # Main toolbox with source/filter creation actions. It floats under the launcher
                # and can be hidden to maximize canvas space.
                with vuetify.VSheet(
                    v_show=("show_toolbox",),
                    classes="df-floating-panel pa-2",
                    style=PANEL_STYLE + "left:356px;top:58px;width:330px;",
                ):
                    with vuetify.VSheet(classes="d-flex align-center mb-2", color="transparent"):
                        html.Span("⋮⋮", classes="df-drag-handle", title="Drag toolbox")
                        html.Span("DeepFlame tools", style="font-weight:600;font-size:13px")
                        vuetify.VSpacer()
                        floating_button("×", ctrl.toggle_toolbox, "Hide toolbox", width=28)
                    with vuetify.VSheet(classes="d-flex flex-wrap", color="transparent", style="gap:4px;"):
                        for label, cb, tip in [
                            ("Source", ctrl.set_source, "Show OpenFOAM source"),
                            ("Slice", ctrl.set_slice, "Cross-section / Slice"),
                            ("Thresh", ctrl.set_threshold, "Region by field range / Threshold"),
                            ("Contour", ctrl.set_contour, "Iso-surface / Contour"),
                            ("Clip", ctrl.set_clip, "Crop domain / Clip"),
                            ("Plot", ctrl.set_plot_line, "Plot over line with CSV export"),
                            ("Glyph", ctrl.set_glyph, "Cell centers + vector glyphs"),
                            ("Stream", ctrl.set_streamlines, "Streamlines + tube"),
                            ("Calc", ctrl.set_calculator, "Calculator-derived field"),
                        ]:
                            floating_button(label, cb, tip, width=68)

                # Pipeline overlay. Eventually this should become a real object tree;
                # for now it mirrors the active source + one active filter MVP.
                with vuetify.VSheet(
                    v_show=("show_pipeline_panel",),
                    classes="df-floating-panel pa-3",
                    style=PANEL_STYLE + "left:12px;top:58px;width:320px;max-height:calc(100vh - 140px);overflow:auto;",
                ):
                    with vuetify.VSheet(classes="d-flex align-center mb-2", color="transparent"):
                        html.Span("⋮⋮", classes="df-drag-handle", title="Drag Pipeline Browser")
                        html.Span("Pipeline Browser", style="font-weight:600;font-size:13px")
                        vuetify.VSpacer()
                        floating_button("×", ctrl.toggle_pipeline_panel, "Hide Pipeline Browser", width=28)
                    vuetify.VTextarea(
                        v_model=("pipeline_summary", "OpenFOAM case source"),
                        rows=6,
                        readonly=True,
                        hide_details=True,
                        solo=True,
                        flat=True,
                        no_resize=True,
                        style="font-size:12px;background:rgba(255,255,255,0.55);border-radius:8px;",
                    )
                    html.Div("{{ case_name }}", style="font-size:12px;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;")
                    html.Div("{{ mesh_stats }}", style="font-size:12px;color:#4b5563;")

                # Properties/Information overlay. Hidden by default so the canvas stays dominant.
                with vuetify.VSheet(
                    v_show=("show_properties_panel",),
                    classes="df-floating-panel pa-3",
                    style=PANEL_STYLE + "right:12px;top:58px;width:360px;max-height:calc(100vh - 120px);overflow:auto;",
                ):
                    with vuetify.VSheet(classes="d-flex align-center mb-2", color="transparent"):
                        html.Span("⋮⋮", classes="df-drag-handle", title="Drag Properties")
                        html.Span("Properties", style="font-weight:600;font-size:13px")
                        html.Span(" / Information", style="font-size:13px;color:#6b7280")
                        vuetify.VSpacer()
                        floating_button("×", ctrl.toggle_properties_panel, "Hide Properties", width=28)
                    html.Div("{{ status }}", style="font-size:12px;color:#374151;margin-bottom:8px;")

                    # Object-specific controls. v_if keeps the panel task-focused.
                    vuetify.VSelect(v_if="active_filter === 'slice'", v_model=("slice_axis", "z"), items=("['x','y','z']",), label="Slice Axis", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'slice'", v_model=("slice_origin", state.slice_origin), label="Slice Origin", type="number", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'threshold'", v_model=("threshold_min", 0), label="Lower Threshold", type="number", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'threshold'", v_model=("threshold_max", 1), label="Upper Threshold", type="number", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'contour'", v_model=("contour_value", 1000), label="Iso Value", type="number", dense=True, outlined=True)
                    vuetify.VSelect(v_if="active_filter === 'clip'", v_model=("clip_axis", "z"), items=("['x','y','z']",), label="Clip Axis", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'clip'", v_model=("clip_origin", state.clip_origin), label="Clip Origin", type="number", dense=True, outlined=True)
                    vuetify.VSwitch(v_if="active_filter === 'clip'", v_model=("clip_inside_out", False), label="Inside Out", dense=True)
                    vuetify.VTextField(v_if="active_filter === 'glyph'", v_model=("glyph_scale", 0.005), label="Glyph Scale", type="number", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'streamlines'", v_model=("stream_max_length", 0.4), label="Stream Max Length", type="number", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'streamlines'", v_model=("tube_radius", 0.001), label="Tube Radius", type="number", dense=True, outlined=True)
                    vuetify.VSelect(v_if="active_filter === 'calculator'", v_model=("calculator_expression", "mag(U)"), items=("['mag(U)','U_X','U_Y','U_Z','field copy']",), label="Expression", dense=True, outlined=True)
                    vuetify.VTextField(v_if="active_filter === 'calculator'", v_model=("calculator_result", "calcResult"), label="Result Array Name", dense=True, outlined=True)
                    with vuetify.VContainer(v_if="active_filter === 'plot_line'", classes="pa-0"):
                        vuetify.VTextField(v_model=("line_resolution", 200), label="Resolution", type="number", dense=True, outlined=True)
                        vuetify.VTextarea(v_model=("plot_csv_preview", ""), label="CSV Preview", rows=7, readonly=True, dense=True, outlined=True)
                        vuetify.VBtn("Save Data CSV", href=("plot_csv_data_uri",), download="plot_over_line.csv", small=True, color="primary")

                    vuetify.VDivider(classes="my-2")
                    html.Div("Display", style="font-weight:600;font-size:13px;margin:6px 0")
                    vuetify.VSlider(v_model=("opacity", 1.0), min=0, max=1, step=0.05, label="Opacity", dense=True)
                    vuetify.VSelect(v_model=("background", "paraview"), items=("backgrounds",), label="Background", dense=True, outlined=True)
                    vuetify.VSwitch(v_model=("show_axes", True), label="Cube Axes", dense=True)
                    vuetify.VSwitch(v_model=("show_orientation_axes", True), label="Orientation Axes", dense=True)

                # Display strip: field/color/range controls. It floats along the bottom so it
                # stays close to the scalar bar while preserving the top of the viewport.
                with vuetify.VSheet(
                    v_show=("show_display_strip",),
                    classes="df-floating-panel d-flex align-center px-2 py-1",
                    style=PANEL_STYLE + "right:12px;bottom:12px;max-width:calc(100vw - 430px);gap:6px;",
                ):
                    html.Span("⋮⋮", classes="df-drag-handle", title="Drag display strip")
                    vuetify.VSelect(v_model=("field", state.field), items=("fields",), label="Color By", dense=True, hide_details=True, outlined=True, title="Choose scalar/vector field", style="width:170px;")
                    vuetify.VSelect(v_model=("representation", "surface"), items=("representations",), label="Representation", dense=True, hide_details=True, outlined=True, title="Surface, edges, wireframe, outline", style="width:185px;")
                    vuetify.VSelect(v_model=("colormap", "viridis"), items=("colormaps",), label="Map", dense=True, hide_details=True, outlined=True, title="Color map", style="width:135px;")
                    vuetify.VTextField(v_model=("range_min", 0.0), label="Min", type="number", dense=True, hide_details=True, outlined=True, title="Scalar range minimum", style="width:95px;")
                    vuetify.VTextField(v_model=("range_max", 1.0), label="Max", type="number", dense=True, hide_details=True, outlined=True, title="Scalar range maximum", style="width:95px;")
                    vuetify.VSwitch(v_model=("auto_range", True), label="Auto", dense=True, hide_details=True, title="Auto range", classes="mt-0")
                    vuetify.VSwitch(v_model=("show_scalar_bar", True), label="Legend", dense=True, hide_details=True, title="Show legend", classes="mt-0")
                    floating_button("×", ctrl.toggle_display_strip, "Hide color strip", width=28)

                # Camera cluster: often used, but compact and out of the way.
                with vuetify.VSheet(
                    classes="df-floating-panel d-flex align-center px-2 py-1",
                    style=PANEL_STYLE + "right:12px;top:10px;gap:3px;",
                ):
                    html.Span("⋮⋮", classes="df-drag-handle", title="Drag camera controls")
                    for label, cb, tip in [
                        ("+X", ctrl.set_view_px, "View from +X"), ("-X", ctrl.set_view_nx, "View from -X"),
                        ("+Y", ctrl.set_view_py, "View from +Y"), ("-Y", ctrl.set_view_ny, "View from -Y"),
                        ("+Z", ctrl.set_view_pz, "View from +Z"), ("-Z", ctrl.set_view_nz, "View from -Z"),
                        ("⟲", ctrl.rotate_ccw, "Roll camera 90° counter-clockwise"), ("⟳", ctrl.rotate_cw, "Roll camera 90° clockwise"),
                        ("⌖", ctrl.reset_camera, "Reset camera"),
                    ]:
                        floating_button(label, cb, tip, width=32)

                # Small status chip. Keep useful run/case feedback visible without creating
                # another fixed bottom bar.
                with vuetify.VSheet(
                    classes="df-floating-panel px-3 py-1",
                    style=PANEL_STYLE + "left:12px;bottom:12px;max-width:360px;font-size:12px;",
                ):
                    html.Span("⋮⋮", classes="df-drag-handle", title="Drag status chip")
                    html.Div("{{ field }} · {{ status }}", style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;")
                    html.Div("{{ mesh_stats }}", style="color:#4b5563;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;")
