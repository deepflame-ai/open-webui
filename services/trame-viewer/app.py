"""
DeepFlame CFD trame viewer.

MVP OpenFOAM/DeepFlame post-processing viewer with a ParaView-inspired but
CFD-oriented pipeline browser and common analysis operators.
"""

import base64
import csv
import io
import math
import os

from trame.app import get_server

from deepflame_viewer.api import register_api_routes
from deepflame_viewer.case import (
    array_names,
    find_foam_file,
    get_case_path,
    list_dataset_arrays,
    sort_fields_for_deepflame,
)
from deepflame_viewer.config import (
    BACKGROUND_COLORS,
    COLORMAPS,
    FIELD_ASSOCIATION_POINTS,
    VIEW_INTERACT,
)
from deepflame_viewer.ui import build_ui

from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonColor import vtkNamedColors
from vtkmodules.vtkCommonDataModel import vtkPlane, vtkLine
from vtkmodules.vtkFiltersCore import (
    vtkArrayCalculator,
    vtkCellCenters,
    vtkClipPolyData,
    vtkContourFilter,
    vtkCutter,
    vtkGlyph3D,
    vtkProbeFilter,
    vtkThreshold,
    vtkTubeFilter,
)
from vtkmodules.vtkFiltersFlowPaths import vtkStreamTracer
from vtkmodules.vtkFiltersGeometry import vtkCompositeDataGeometryFilter, vtkGeometryFilter
from vtkmodules.vtkFiltersSources import vtkArrowSource, vtkLineSource
from vtkmodules.vtkIOGeometry import vtkOpenFOAMReader
from vtkmodules.vtkRenderingAnnotation import vtkCubeAxesActor, vtkScalarBarActor
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkColorTransferFunction,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)
from vtkmodules.vtkInteractionStyle import vtkInteractorStyleSwitch  # noqa: F401
from vtkmodules.vtkRenderingFreeType import vtkFreeTypeTools  # noqa: F401
from vtkmodules.vtkRenderingOpenGL2 import vtkOpenGLRenderer  # noqa: F401

server = get_server(client_type="vue2")
server.client_type = "vue2"
state, ctrl = server.state, server.controller

# -----------------------------------------------------------------------------
# OpenFOAM source
# -----------------------------------------------------------------------------
case_path = get_case_path()
foam_file = find_foam_file(case_path)

reader = vtkOpenFOAMReader()
reader.SetFileName(str(foam_file))
reader.SetCreateCellToPoint(True)
reader.EnableAllCellArrays()
reader.EnableAllPointArrays()
reader.UpdateInformation()
reader.Update()

source_surface = vtkCompositeDataGeometryFilter()
source_surface.SetInputConnection(reader.GetOutputPort())
source_surface.Update()

source_ds = source_surface.GetOutput()
cell_fields = array_names(reader.GetCellDataArraySelection())
point_fields = array_names(reader.GetPointDataArraySelection())
fields = list(dict.fromkeys([*cell_fields, *point_fields, *list_dataset_arrays(source_ds)]))
fields_sorted = sort_fields_for_deepflame(fields)

# -----------------------------------------------------------------------------
# Reusable filter objects
# -----------------------------------------------------------------------------
calculator = vtkArrayCalculator()
slice_plane = vtkPlane()
slice_filter = vtkCutter()
slice_filter.SetCutFunction(slice_plane)

threshold_filter = vtkThreshold()
threshold_geometry = vtkGeometryFilter()
threshold_geometry.SetInputConnection(threshold_filter.GetOutputPort())

contour_filter = vtkContourFilter()

clip_plane = vtkPlane()
clip_filter = vtkClipPolyData()
clip_filter.SetClipFunction(clip_plane)

line_source = vtkLineSource()
probe_filter = vtkProbeFilter()
probe_filter.SetInputConnection(line_source.GetOutputPort())
probe_filter.SetSourceConnection(source_surface.GetOutputPort())

cell_centers = vtkCellCenters()
cell_centers.SetInputConnection(source_surface.GetOutputPort())
arrow_source = vtkArrowSource()
glyph_filter = vtkGlyph3D()
glyph_filter.SetInputConnection(cell_centers.GetOutputPort())
glyph_filter.SetSourceConnection(arrow_source.GetOutputPort())
glyph_filter.OrientOn()
glyph_filter.SetVectorModeToUseVector()
glyph_filter.SetScaleModeToScaleByVector()

stream_seed = vtkLineSource()
stream_filter = vtkStreamTracer()
stream_filter.SetInputConnection(source_surface.GetOutputPort())
stream_filter.SetSourceConnection(stream_seed.GetOutputPort())
stream_filter.SetMaximumPropagation(0.4)
stream_filter.SetInitialIntegrationStep(0.002)
stream_filter.SetIntegrationDirectionToBoth()
stream_tube = vtkTubeFilter()
stream_tube.SetInputConnection(stream_filter.GetOutputPort())
stream_tube.SetRadius(0.001)
stream_tube.SetNumberOfSides(10)

# -----------------------------------------------------------------------------
# Rendering
# -----------------------------------------------------------------------------
mapper = vtkPolyDataMapper()
mapper.SetInputConnection(source_surface.GetOutputPort())
mapper.SetColorModeToMapScalars()
mapper.InterpolateScalarsBeforeMappingOn()

actor = vtkActor()
actor.SetMapper(mapper)
actor.GetProperty().SetRepresentationToSurface()

scalar_bar = vtkScalarBarActor()
scalar_bar.SetLookupTable(mapper.GetLookupTable())
scalar_bar.SetTitle("")
scalar_bar.SetNumberOfLabels(5)
scalar_bar.SetVisibility(True)

colors = vtkNamedColors()
renderer = vtkRenderer()
renderer.SetBackground(BACKGROUND_COLORS["paraview"])
renderer.AddActor(actor)
renderer.AddActor2D(scalar_bar)

cube_axes_actor = vtkCubeAxesActor()
cube_axes_actor.SetBounds(source_ds.GetBounds())
cube_axes_actor.SetCamera(renderer.GetActiveCamera())
cube_axes_actor.SetXTitle("X")
cube_axes_actor.SetYTitle("Y")
cube_axes_actor.SetZTitle("Z")
cube_axes_actor.SetFlyModeToStaticTriad()
cube_axes_actor.SetVisibility(True)
renderer.AddActor(cube_axes_actor)
renderer.ResetCamera()

render_window = vtkRenderWindow()
render_window.SetOffScreenRendering(1)
render_window.AddRenderer(renderer)

interactor = vtkRenderWindowInteractor()
interactor.SetRenderWindow(render_window)
interactor.GetInteractorStyle().SetCurrentStyleToTrackballCamera()

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
def get_output_ds():
    alg = mapper.GetInputConnection(0, 0).GetProducer()
    alg.Update()
    return alg.GetOutputDataObject(0)


def camera_bounds():
    bounds = actor.GetBounds()
    center = (0.5 * (bounds[0] + bounds[1]), 0.5 * (bounds[2] + bounds[3]), 0.5 * (bounds[4] + bounds[5]))
    dx, dy, dz = bounds[1] - bounds[0], bounds[3] - bounds[2], bounds[5] - bounds[4]
    radius = 0.5 * math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    return bounds, center, radius


def field_range(field_name):
    ds = get_output_ds()
    arr = ds.GetPointData().GetArray(field_name) or ds.GetCellData().GetArray(field_name)
    if arr is None:
        return [0.0, 1.0]
    return list(arr.GetRange(-1))


def make_colormap(name, rng):
    ctf = vtkColorTransferFunction()
    colors_ = COLORMAPS.get(name, COLORMAPS["viridis"])
    lo, hi = float(rng[0]), float(rng[1])
    if hi <= lo:
        hi = lo + 1.0
    for idx, color in enumerate(colors_):
        t = idx / max(1, len(colors_) - 1)
        ctf.AddRGBPoint(lo + t * (hi - lo), *color)
    return ctf


def update_pipeline_browser():
    active = state.active_filter
    items = [{"id": "source", "label": "▾ OpenFOAM case source", "visible": True}]
    if active != "source":
        labels = {
            "slice": "  └─ Cross-section / Slice",
            "threshold": "  └─ Region by field range / Threshold",
            "contour": "  └─ Iso-surface / Contour",
            "clip": "  └─ Crop domain / Clip",
            "plot_line": "  └─ Probe line / Plot Over Line",
            "glyph": "  └─ Velocity vectors / Glyph",
            "streamlines": "  └─ Flow paths / Streamlines + Tube",
            "calculator": "  └─ Derived field / Calculator",
        }
        items.append({"id": active, "label": labels.get(active, active), "visible": state.object_visible})
    state.pipeline_objects = items
    state.pipeline_summary = "\n".join([item["label"] for item in items])


def set_input_array(alg, field_name, association=FIELD_ASSOCIATION_POINTS):
    alg.SetInputArrayToProcess(0, 0, 0, association, field_name)


def apply_coloring():
    field = state.field
    if not field or field == "solid":
        mapper.ScalarVisibilityOff()
        scalar_bar.SetVisibility(False)
        state.status = "Solid color"
        return

    ds = get_output_ds()
    point_arr = ds.GetPointData().GetArray(field)
    cell_arr = ds.GetCellData().GetArray(field)
    if point_arr is not None:
        mapper.SetScalarModeToUsePointFieldData()
    elif cell_arr is not None:
        mapper.SetScalarModeToUseCellFieldData()
    else:
        mapper.ScalarVisibilityOff()
        scalar_bar.SetVisibility(False)
        state.status = f"Field not found on active object: {field}"
        return

    rng = field_range(field)
    if not state.auto_range:
        rng = [state.range_min, state.range_max]
    state.active_range = rng
    state.range_min, state.range_max = float(rng[0]), float(rng[1])
    lut = make_colormap(state.colormap, rng)
    mapper.SetLookupTable(lut)
    mapper.SelectColorArray(field)
    mapper.SetScalarRange(rng)
    mapper.ScalarVisibilityOn()
    scalar_bar.SetLookupTable(lut)
    scalar_bar.SetTitle(field)
    scalar_bar.SetVisibility(state.show_scalar_bar)
    state.status = f"{field}: [{rng[0]:.4g}, {rng[1]:.4g}]"


def apply_representation():
    prop = actor.GetProperty()
    prop.SetOpacity(float(state.opacity))
    prop.EdgeVisibilityOff()
    if state.representation == "wireframe":
        prop.SetRepresentationToWireframe()
    elif state.representation == "outline":
        prop.SetRepresentationToWireframe()
    else:
        prop.SetRepresentationToSurface()
        if state.representation == "surface_edges":
            prop.EdgeVisibilityOn()


def update_plot_csv():
    probe_filter.Update()
    out = probe_filter.GetOutput()
    pd = out.GetPointData()
    fields_to_write = [f for f in [state.field, "T", "U", "Qdot", "CH4", "O2"] if pd.GetArray(f)]
    buf = io.StringIO()
    writer = csv.writer(buf)
    header = ["s", "x", "y", "z"] + fields_to_write
    writer.writerow(header)
    n = out.GetNumberOfPoints()
    p0 = out.GetPoint(0) if n else (0, 0, 0)
    cumulative = 0.0
    prev = p0
    for i in range(n):
        p = out.GetPoint(i)
        if i:
            cumulative += math.dist(prev, p)
        row = [cumulative, *p]
        for name in fields_to_write:
            arr = pd.GetArray(name)
            if arr.GetNumberOfComponents() == 1:
                row.append(arr.GetValue(i))
            else:
                row.append(arr.GetTuple(i))
        writer.writerow(row)
        prev = p
    csv_text = buf.getvalue()
    state.plot_csv_preview = "\n".join(csv_text.splitlines()[:12])
    state.plot_csv_data_uri = "data:text/csv;base64," + base64.b64encode(csv_text.encode()).decode()


def update_pipeline():
    active = state.active_filter
    source_port = source_surface.GetOutputPort()

    if active == "calculator":
        calculator.SetInputConnection(source_port)
        calculator.SetResultArrayName(state.calculator_result)
        calculator.RemoveAllVariables()
        if state.calculator_expression == "mag(U)":
            calculator.AddVectorArrayName("U")
            calculator.SetFunction("mag(U)")
        elif state.calculator_expression in ["U_X", "U_Y", "U_Z"]:
            calculator.AddVectorArrayName("U")
            calculator.SetFunction({"U_X": "U_X", "U_Y": "U_Y", "U_Z": "U_Z"}[state.calculator_expression])
        else:
            calculator.AddScalarArrayName(state.field)
            calculator.SetFunction(state.field)
        mapper.SetInputConnection(calculator.GetOutputPort())
        state.field = state.calculator_result

    elif active == "slice":
        bounds, center, _ = camera_bounds()
        axis = state.slice_axis
        normal = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
        origin = list(center)
        idx = {"x": 0, "y": 1, "z": 2}[axis]
        origin[idx] = float(state.slice_origin)
        slice_plane.SetOrigin(origin)
        slice_plane.SetNormal(normal)
        slice_filter.SetInputConnection(source_port)
        mapper.SetInputConnection(slice_filter.GetOutputPort())

    elif active == "threshold":
        threshold_filter.SetInputConnection(source_port)
        set_input_array(threshold_filter, state.field)
        if hasattr(threshold_filter, "ThresholdBetween"):
            threshold_filter.ThresholdBetween(float(state.threshold_min), float(state.threshold_max))
        else:
            threshold_filter.SetLowerThreshold(float(state.threshold_min))
            threshold_filter.SetUpperThreshold(float(state.threshold_max))
            threshold_filter.SetThresholdFunction(vtkThreshold.THRESHOLD_BETWEEN)
        mapper.SetInputConnection(threshold_geometry.GetOutputPort())

    elif active == "contour":
        contour_filter.SetInputConnection(source_port)
        set_input_array(contour_filter, state.field)
        contour_filter.SetValue(0, float(state.contour_value))
        mapper.SetInputConnection(contour_filter.GetOutputPort())

    elif active == "clip":
        _, center, _ = camera_bounds()
        axis = state.clip_axis
        normal = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
        origin = list(center)
        idx = {"x": 0, "y": 1, "z": 2}[axis]
        origin[idx] = float(state.clip_origin)
        clip_plane.SetOrigin(origin)
        clip_plane.SetNormal(normal)
        clip_filter.SetInputConnection(source_port)
        clip_filter.SetInsideOut(bool(state.clip_inside_out))
        mapper.SetInputConnection(clip_filter.GetOutputPort())

    elif active == "plot_line":
        line_source.SetPoint1(float(state.line_x1), float(state.line_y1), float(state.line_z1))
        line_source.SetPoint2(float(state.line_x2), float(state.line_y2), float(state.line_z2))
        line_source.SetResolution(int(state.line_resolution))
        mapper.SetInputConnection(probe_filter.GetOutputPort())
        update_plot_csv()

    elif active == "glyph":
        set_input_array(glyph_filter, "U")
        glyph_filter.SetScaleFactor(float(state.glyph_scale))
        mapper.SetInputConnection(glyph_filter.GetOutputPort())
        state.field = "U"

    elif active == "streamlines":
        stream_seed.SetPoint1(float(state.seed_x1), float(state.seed_y1), float(state.seed_z1))
        stream_seed.SetPoint2(float(state.seed_x2), float(state.seed_y2), float(state.seed_z2))
        stream_seed.SetResolution(int(state.seed_resolution))
        set_input_array(stream_filter, "U")
        stream_filter.SetMaximumPropagation(float(state.stream_max_length))
        stream_tube.SetRadius(float(state.tube_radius))
        mapper.SetInputConnection(stream_tube.GetOutputPort())
        state.field = "U"

    else:
        mapper.SetInputConnection(source_port)

    update_pipeline_browser()
    apply_representation()
    apply_coloring()
    cube_axes_actor.SetBounds(actor.GetBounds())


def render_update():
    update_pipeline()
    ctrl.view_update()


# -----------------------------------------------------------------------------
# State
# -----------------------------------------------------------------------------
state.trame__title = "DeepFlame CFD Viewer"
state.case_name = case_path.name
state.case_path = str(case_path)
state.foam_file = str(foam_file)
state.fields = [{"text": "Solid", "value": "solid"}] + [{"text": f, "value": f} for f in fields_sorted]
state.field = "T" if "T" in fields_sorted else (fields_sorted[0] if fields_sorted else "solid")
state.active_filter = "source"
state.object_visible = True
state.pipeline_objects = []
state.pipeline_summary = "OpenFOAM case source"
state.representation = "surface"
state.representations = [
    {"text": "Surface", "value": "surface"},
    {"text": "Surface with edges", "value": "surface_edges"},
    {"text": "Wireframe", "value": "wireframe"},
    {"text": "Outline", "value": "outline"},
]
state.background = "paraview"
state.backgrounds = [{"text": k.replace("_", " ").title(), "value": k} for k in BACKGROUND_COLORS]
state.colormap = "viridis"
state.colormaps = [{"text": k.replace("_", "/").title(), "value": k} for k in COLORMAPS]
state.opacity = 1.0
state.show_axes = True
state.show_orientation_axes = True
state.show_scalar_bar = True
# Floating-canvas UI state. Keep the RenderView dominant and expose
# ParaView-like controls as translucent overlays that can be hidden quickly.
state.show_pipeline_panel = True
state.show_properties_panel = False
state.show_display_strip = True
state.show_toolbox = False
state.auto_range = True
state.active_range = [0, 1]
state.range_min = 0.0
state.range_max = 1.0
state.status = "Ready"
state.mesh_stats = f"points={source_ds.GetNumberOfPoints():,}, cells={source_ds.GetNumberOfCells():,}"
state.times = [reader.GetTimeValues().GetValue(i) for i in range(reader.GetTimeValues().GetNumberOfTuples())] if reader.GetTimeValues() else []
state.time_value = state.times[-1] if state.times else None

# Filter defaults from bounds
bounds = source_ds.GetBounds()
center = (0.5 * (bounds[0] + bounds[1]), 0.5 * (bounds[2] + bounds[3]), 0.5 * (bounds[4] + bounds[5]))
state.slice_axis = "z"
state.slice_origin = center[2]
state.clip_axis = "z"
state.clip_origin = center[2]
state.clip_inside_out = False
state.threshold_min = 0.0
state.threshold_max = 1.0
state.contour_value = 1000.0
state.line_x1, state.line_y1, state.line_z1 = bounds[0], center[1], center[2]
state.line_x2, state.line_y2, state.line_z2 = bounds[1], center[1], center[2]
state.line_resolution = 200
state.plot_csv_preview = ""
state.plot_csv_data_uri = "data:text/csv;base64,"
state.glyph_scale = 0.005
state.seed_x1, state.seed_y1, state.seed_z1 = bounds[0], bounds[2], center[2]
state.seed_x2, state.seed_y2, state.seed_z2 = bounds[0], bounds[3], center[2]
state.seed_resolution = 50
state.stream_max_length = 0.4
state.tube_radius = 0.001
state.calculator_expression = "mag(U)"
state.calculator_result = "calcResult"

update_pipeline()

# -----------------------------------------------------------------------------
# Callbacks
# -----------------------------------------------------------------------------
@state.change("active_filter")
def _active_filter(**_):
    render_update()


@state.change("field", "colormap", "auto_range", "range_min", "range_max", "show_scalar_bar")
def _color(**_):
    render_update()


@state.change("representation", "opacity")
def _repr(**_):
    render_update()


@state.change("background")
def _background(background, **_):
    renderer.SetBackground(BACKGROUND_COLORS.get(background, BACKGROUND_COLORS["white"]))
    ctrl.view_update()


@state.change("show_axes")
def _axes(show_axes, **_):
    cube_axes_actor.SetVisibility(bool(show_axes))
    ctrl.view_update()


@state.change(
    "slice_axis", "slice_origin", "threshold_min", "threshold_max", "contour_value", "clip_axis", "clip_origin", "clip_inside_out",
    "line_x1", "line_y1", "line_z1", "line_x2", "line_y2", "line_z2", "line_resolution",
    "glyph_scale", "seed_x1", "seed_y1", "seed_z1", "seed_x2", "seed_y2", "seed_z2", "seed_resolution", "stream_max_length", "tube_radius",
    "calculator_expression", "calculator_result",
)
def _filter_params(**_):
    render_update()


@state.change("time_value")
def _time(time_value, **_):
    if time_value is not None:
        reader.UpdateTimeStep(float(time_value))
        source_surface.Update()
        state.mesh_stats = f"points={source_surface.GetOutput().GetNumberOfPoints():,}, cells={source_surface.GetOutput().GetNumberOfCells():,}"
        render_update()


def set_filter(name):
    state.active_filter = name


def reset_range():
    state.auto_range = True
    render_update()


def reset_camera():
    _, center_, _ = camera_bounds()
    renderer.ResetCamera()
    renderer.ResetCameraClippingRange()
    ctrl.view_push_camera(center_of_rotation=center_)


def set_view_direction(axis):
    _, center_, radius = camera_bounds()
    directions = {
        "px": ((1, 0, 0), (0, 0, 1)), "nx": ((-1, 0, 0), (0, 0, 1)),
        "py": ((0, 1, 0), (0, 0, 1)), "ny": ((0, -1, 0), (0, 0, 1)),
        "pz": ((0, 0, 1), (0, 1, 0)), "nz": ((0, 0, -1), (0, 1, 0)),
    }
    direction, view_up = directions[axis]
    distance = 3.0 * radius
    camera = renderer.GetActiveCamera()
    camera.SetFocalPoint(center_)
    camera.SetPosition(center_[0] + direction[0] * distance, center_[1] + direction[1] * distance, center_[2] + direction[2] * distance)
    camera.SetViewUp(view_up)
    camera.SetParallelProjection(True)
    camera.SetParallelScale(radius)
    renderer.ResetCameraClippingRange()
    ctrl.view_push_camera(center_of_rotation=center_)


def rotate_camera(angle):
    camera = renderer.GetActiveCamera()
    camera.Roll(float(angle))
    camera.OrthogonalizeViewUp()
    ctrl.view_push_camera()


ctrl.set_source = lambda: set_filter("source")
ctrl.set_slice = lambda: set_filter("slice")
ctrl.set_threshold = lambda: set_filter("threshold")
ctrl.set_contour = lambda: set_filter("contour")
ctrl.set_clip = lambda: set_filter("clip")
ctrl.set_plot_line = lambda: set_filter("plot_line")
ctrl.set_glyph = lambda: set_filter("glyph")
ctrl.set_streamlines = lambda: set_filter("streamlines")
ctrl.set_calculator = lambda: set_filter("calculator")
ctrl.reset_range = reset_range
ctrl.reset_camera = reset_camera
ctrl.set_view_px = lambda: set_view_direction("px")
ctrl.set_view_nx = lambda: set_view_direction("nx")
ctrl.set_view_py = lambda: set_view_direction("py")
ctrl.set_view_ny = lambda: set_view_direction("ny")
ctrl.set_view_pz = lambda: set_view_direction("pz")
ctrl.set_view_nz = lambda: set_view_direction("nz")
ctrl.rotate_ccw = lambda: rotate_camera(-90)
ctrl.rotate_cw = lambda: rotate_camera(90)
ctrl.toggle_pipeline_panel = lambda: setattr(state, "show_pipeline_panel", not state.show_pipeline_panel)
ctrl.toggle_properties_panel = lambda: setattr(state, "show_properties_panel", not state.show_properties_panel)
ctrl.toggle_display_strip = lambda: setattr(state, "show_display_strip", not state.show_display_strip)
ctrl.toggle_toolbox = lambda: setattr(state, "show_toolbox", not state.show_toolbox)

# -----------------------------------------------------------------------------
# HTTP metadata API for Open WebUI and team integration checks
# -----------------------------------------------------------------------------
def metadata_provider():
    """Return lightweight service/case metadata for JSON endpoints."""
    return {
        "case": {
            "name": state.case_name,
            "path": state.case_path,
            "foam_file": state.foam_file,
            "mesh_stats": state.mesh_stats,
            "time_value": state.time_value,
            "times": state.times,
            "active_filter": state.active_filter,
            "active_field": state.field,
        },
        "fields": [item["value"] for item in state.fields if item["value"] != "solid"],
    }


ctrl.on_server_bind.add(lambda wslink_server: register_api_routes(wslink_server, metadata_provider))

# -----------------------------------------------------------------------------
# UI - floating canvas workspace
# -----------------------------------------------------------------------------
build_ui(server, state, ctrl, render_window, VIEW_INTERACT)

ctrl.on_server_ready.add(ctrl.view_update)

if __name__ == "__main__":
    server.start(host=os.environ.get("TRAME_HOST", "0.0.0.0"), port=int(os.environ.get("PORT", "8081")))
