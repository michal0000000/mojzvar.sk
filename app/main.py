"""Static file server for the OPENWELD R1 page.

Serves index.html at `/` and the project's `assets/` tree under `/assets/`.
Only those two paths are exposed - build tooling (app/, scripts/, node_modules/)
is never reachable over HTTP.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
ASSETS = ROOT / "assets"

ASSET_CACHE = "public, max-age=86400, stale-while-revalidate=604800"

app = FastAPI(
    title="OPENWELD R1",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.mount("/assets", StaticFiles(directory=ASSETS), name="assets")
app.add_middleware(GZipMiddleware, minimum_size=1024)


@app.middleware("http")
async def cache_and_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    if request.url.path.startswith("/assets/"):
        response.headers["Cache-Control"] = ASSET_CACHE
    elif response.status_code == 200 and response.headers.get("content-type", "").startswith("text/html"):
        # always revalidate the document so deploys show up immediately
        response.headers["Cache-Control"] = "no-cache"
    return response


@app.api_route("/", include_in_schema=False, methods=["GET", "HEAD"])
async def index() -> FileResponse:
    return FileResponse(INDEX, media_type="text/html; charset=utf-8")


@app.get("/healthz", include_in_schema=False)
async def healthz() -> JSONResponse:
    return JSONResponse({"status": "ok"})


@app.exception_handler(404)
async def not_found(request: Request, exc) -> HTMLResponse:
    return HTMLResponse(
        "<!DOCTYPE html><html lang='sk'><head><meta charset='utf-8'>"
        "<title>404 — OPENWELD R1</title>"
        "<style>body{margin:0;height:100vh;display:grid;place-items:center;"
        "background:#f6f8fb;color:#111315;font:14px/1.6 ui-monospace,monospace}"
        "a{color:#84A92C}</style></head><body><main>"
        "<p>404 — stránka neexistuje</p><p><a href='/'>← späť na OPENWELD R1</a></p>"
        "</main></body></html>",
        status_code=404,
    )
