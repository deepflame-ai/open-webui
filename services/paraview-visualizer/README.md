# DeepFlame ParaViewWeb Visualizer Service

Container-first ParaViewWeb **Visualizer** service for the real DeepFlame/OpenFOAM POC case.

This is the full ParaViewWeb/Visualizer-style viewer path. It is intentionally separate from the lightweight custom trame POC in `services/trame-viewer/`.

## Base image

```text
kitware/paraviewweb:pvw-v5.6.0-osmesa
```

This image includes Linux ParaView, ParaViewWeb Visualizer, `pvpython`, and Web dependencies. It uses OSMesa/software rendering, so it does not require an NVIDIA GPU.

## Default case

Host path mounted into the container:

```text
D:/u_deepflame_agent/Resources/ajhc_exp_data/results/fields/HM10k03_200mm_turb_kEpsilonC1p44_airInternal_AR_unconfinedWallOutlet_final_selected_0p06
```

Container path:

```text
/data/case
```

Loaded file:

```text
HM10k03_kEpsilonC1p44_final_0p06.foam
```

## Start

From WSL with Docker Desktop:

```bash
cd /home/xk/Projects/open-webui/services/paraview-visualizer
docker.exe compose up -d --build
```

Open:

```text
http://localhost:8093
```

## Stop

```bash
cd /home/xk/Projects/open-webui/services/paraview-visualizer
docker.exe compose down
```

## Logs

```bash
docker.exe logs -f deepflame-paraview-visualizer
```

## Use another case

Use a Docker Desktop-visible host path. On this WSL setup, Windows-style `D:/...` paths work best:

```bash
CASE_HOST_PATH='D:/path/to/openfoam/case' docker.exe compose up -d --build
```

If the `.foam` marker has a different filename, override `LOAD_FILE` in `docker-compose.yml` or at runtime.

## Notes

- This service runs entirely in a Linux container; it no longer depends on Windows ParaView or Windows `pvpython.exe`.
- The upstream trame Visualizer is currently not publicly released as a ready package; this service uses the public legacy ParaViewWeb Visualizer that ships in the Kitware ParaViewWeb image.
- The image is older, but it successfully starts a full Visualizer-style UI for this OpenFOAM case and is a better baseline than hand-reimplementing ParaView controls.
