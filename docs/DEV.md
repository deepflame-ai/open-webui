# DeepFlame Open WebUI Development

This fork tracks upstream Open WebUI and adds DeepFlame-specific UI and agent-service work.

## Repository setup

```bash
git clone https://github.com/deepflame-ai/open-webui.git
cd open-webui
git remote add upstream https://github.com/open-webui/open-webui.git
```

Keep feature work on branches:

```bash
git checkout -b ui/<short-feature-name>
```

Sync with upstream regularly:

```bash
git fetch upstream
git rebase upstream/main
```

## Container-first development loop

This fork should be developed and inspected as a container, matching the planned container-service deployment model.

- source: this Git checkout
- image: `deepflame-open-webui:dev`, built locally from `Dockerfile`
- container: `open-webui-dev`
- UI: `http://localhost:3000`

### 1. Use Node 22

Open WebUI currently supports Node `>=18.13.0 <=22.x.x`.

```bash
nvm install 22
nvm use 22
node -v
npm -v
```

### 2. Build and run the local container

```bash
docker compose -f docker-compose.container-dev.yml up -d --build
```

Open:

```text
http://localhost:3000
```

The first signup becomes the admin user for the local dev database.

Watch logs:

```bash
docker logs -f open-webui-dev
```

Reset local container data if needed:

```bash
docker compose -f docker-compose.container-dev.yml down -v
```

## Optional split frontend/backend loop

Optional: copy the sample env file if you want persistent local values.

```bash
cp dev.env.example .env
# edit .env and add OPENAI_API_KEY or OLLAMA_BASE_URL if needed
```

Start backend:

```bash
docker compose -f docker-compose.dev.yml up -d
```

Watch backend logs:

```bash
docker logs -f open-webui-backend-dev
```

Reset local backend data if needed:

```bash
docker compose -f docker-compose.dev.yml down -v
```

If Docker is unavailable, the fallback is to run the backend from source. This is slower to set up and installs many Python dependencies, so prefer Docker when possible.

```bash
uv venv --python 3.11 .venv-backend
source .venv-backend/bin/activate
uv pip install -r backend/requirements.txt
cd backend
WEBUI_SECRET_KEY=dev-secret-change-me \
CORS_ALLOW_ORIGIN='http://localhost:5173;http://127.0.0.1:5173' \
OFFLINE_MODE=true \
sh dev.sh
```

### Start the frontend

```bash
npm run dev
```

Open:

```text
http://localhost:5173
```

## Useful checks

```bash
# Upstream currently has many type-check warnings/errors, so use build as the primary smoke test.
npm run check

# The production build can exceed Node's default heap on some machines.
NODE_OPTIONS=--max-old-space-size=8192 npm run build
```

Run formatting before larger PRs:

```bash
npm run format
```

## Main UI code locations

```text
src/routes/                  SvelteKit pages and layouts
src/lib/components/          reusable UI components
src/lib/apis/                frontend API wrappers
src/lib/stores/              global client state
src/lib/constants.ts         app constants and dev backend URL
static/static/custom.css     quick CSS overrides
```

## Backend development later

For initial UI work, use the Docker backend. If a change requires backend code, switch to running `backend/open_webui` from source and keep the backend changes in the same branch as the matching UI change.

## Agent-service development later

Prefer external services over forking Open WebUI core:

- OpenAPI tool servers for production agent tools
- MCP Streamable HTTP servers for MCP integrations
- Pipelines for heavy or isolated agent workers

Wire those services through Open WebUI Admin Settings instead of hard-coding endpoints in UI code when possible.
