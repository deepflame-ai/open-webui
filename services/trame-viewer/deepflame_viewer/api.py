"""Small HTTP metadata API for Open WebUI integration.

The trame UI owns visualization state, but Open WebUI needs lightweight service
metadata for health checks, case discovery, and future case-tree synchronization.
"""

from aiohttp import web


def register_api_routes(wslink_server, metadata_provider):
    """Register JSON endpoints on trame/wslink's aiohttp app.

    Called from trame's ``on_server_bind`` hook before static routes are restored.
    """

    async def health(_request):
        return web.json_response({"status": True, "service": "deepflame-trame-viewer"})

    async def case(_request):
        meta = metadata_provider()
        return web.json_response(meta["case"])

    async def fields(_request):
        meta = metadata_provider()
        return web.json_response({"fields": meta["fields"]})

    app = wslink_server.app
    app.router.add_get("/api/health", health)
    app.router.add_get("/api/case", case)
    app.router.add_get("/api/fields", fields)
