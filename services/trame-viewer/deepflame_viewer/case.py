"""OpenFOAM/DeepFlame case loading helpers.

This module is intentionally small: it handles filesystem discovery and field
metadata extraction, while VTK pipeline construction remains in the application
until the next refactor stage.
"""

import os
from pathlib import Path

from .config import DEFAULT_CASE_PATH, PREFERRED_FIELDS


def find_foam_file(case_path: Path) -> Path:
    """Return an existing .foam marker or create one for vtkOpenFOAMReader."""
    foam_files = sorted(case_path.glob("*.foam"))
    if foam_files:
        return foam_files[0]
    marker = case_path / f"{case_path.name}.foam"
    marker.touch(exist_ok=True)
    return marker


def array_names(selection):
    """Return VTK array selection names as a Python list."""
    return [selection.GetArrayName(i) for i in range(selection.GetNumberOfArrays())]


def get_case_path() -> Path:
    """Resolve the case path from CASE_PATH or the service default."""
    return Path(os.environ.get("CASE_PATH", DEFAULT_CASE_PATH)).resolve()


def list_dataset_arrays(ds):
    """Collect point and cell array names from a VTK dataset."""
    names = []
    for data in [ds.GetPointData(), ds.GetCellData()]:
        for i in range(data.GetNumberOfArrays()):
            name = data.GetArrayName(i)
            if name and name not in names:
                names.append(name)
    return names


def sort_fields_for_deepflame(fields):
    """Put common DeepFlame combustion fields first, then all others alphabetically."""
    return [f for f in PREFERRED_FIELDS if f in fields] + [f for f in sorted(fields) if f not in PREFERRED_FIELDS]
