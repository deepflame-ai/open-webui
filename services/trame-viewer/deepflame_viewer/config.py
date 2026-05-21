"""Configuration constants for the DeepFlame trame viewer.

Keep product defaults here so deployment-specific choices are visible and easy
for teammates to override via environment variables or compose files.
"""

DEFAULT_CASE_PATH = "/data/cases/HM10k03_200mm_turb_kEpsilonC1p44_airInternal_AR_unconfinedWallOutlet_final_selected_0p06"

PREFERRED_FIELDS = [
    "T", "Qdot", "U", "p", "rho", "CH4", "O2", "CO2", "H2O", "mixfrac", "k", "epsilon",
]

BACKGROUND_COLORS = {
    "paraview": (0.31, 0.34, 0.44),
    "white": (1.0, 1.0, 1.0),
    "light_gray": (0.86, 0.88, 0.90),
    "dark": (0.02, 0.025, 0.03),
    "navy": (0.02, 0.04, 0.10),
    "black": (0.0, 0.0, 0.0),
}

COLORMAPS = {
    "viridis": [(0.267, 0.005, 0.329), (0.128, 0.567, 0.551), (0.993, 0.906, 0.144)],
    "inferno": [(0.002, 0.001, 0.014), (0.735, 0.216, 0.330), (0.988, 0.998, 0.645)],
    "coolwarm": [(0.230, 0.299, 0.754), (0.865, 0.865, 0.865), (0.706, 0.016, 0.150)],
    "blue_red": [(0.000, 0.125, 0.376), (1.000, 1.000, 1.000), (0.545, 0.000, 0.000)],
    "rainbow": [(0.000, 0.000, 1.000), (0.000, 1.000, 1.000), (0.000, 1.000, 0.000), (1.000, 1.000, 0.000), (1.000, 0.000, 0.000)],
    "gray": [(0.050, 0.050, 0.050), (0.950, 0.950, 0.950)],
}

VIEW_INTERACT = [
    {"button": 1, "action": "Rotate"},
    {"button": 2, "action": "Pan"},
    {"button": 3, "action": "Zoom", "scrollEnabled": True},
    {"button": 1, "action": "Pan", "shift": True},
    {"button": 1, "action": "Zoom", "control": True},
]

FIELD_ASSOCIATION_POINTS = 0
FIELD_ASSOCIATION_CELLS = 1
