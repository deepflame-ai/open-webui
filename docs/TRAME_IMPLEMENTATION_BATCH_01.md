# trame Viewer Implementation Batch 01

This batch implements MVP versions of the highest-priority ParaView/OpenFOAM post-processing features inside `services/trame-viewer/`, while keeping ParaViewWeb Visualizer as a fallback.

## Scope

Implemented as a single active analysis object at a time with a lightweight pipeline browser:

1. Scalar bar / range / opacity
2. Pipeline browser MVP
3. Slice
4. Threshold
5. Contour / iso-surface
6. Clip
7. Plot Over Line + CSV export
8. Cell Centers + Glyph
9. Streamlines + Tube
10. Calculator-derived fields

## Design compromise

This is an MVP, not a full ParaView clone. The first version uses one active filter/view object at a time:

```text
OpenFOAM source
  └─ active analysis object
       source | slice | threshold | contour | clip | plotLine | glyph | streamlines | calculator
```

The pipeline browser shows the source plus the active analysis object, with visibility and selection controls. Future work can extend this to arbitrary parent-child filter trees.

## DeepFlame-specific UX direction

The generic ParaView filter names are exposed with CFD-oriented labels:

- Slice -> Cross-section
- Threshold -> Region by field range
- Contour -> Iso-surface
- Clip -> Crop domain
- Plot Over Line -> Probe line/profile
- Glyph -> Velocity vectors
- Streamlines -> Flow paths
- Calculator -> Derived field

## Next hardening tasks

- Multiple persistent pipeline objects, not only one active filter.
- Better patch/region/block selection from OpenFOAM reader metadata.
- More robust vector component handling.
- Proper downloadable CSV route instead of data URI for large line samples.
- More calculator expressions beyond magnitude and component extraction.
- Open WebUI ↔ trame state synchronization.
