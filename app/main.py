"""Static file server for the built OPENWELD R1 site.

Serves the Vite build output (`dist/`) - index.html at `/`, hashed files under
`/assets/`. Nothing else in the repo is reachable over HTTP.
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("SITE_DIR", ROOT / "dist"))

if not (SITE / "index.html").is_file():
    raise RuntimeError(
        f"{SITE}/index.html not found - run `npm run build` first (or `make build`)."
    )

# Vite emits hashed filenames -> safe to cache for a year
ASSET_CACHE = "public, max-age=31536000, immutable"
DOC_CACHE = "no-cache"

app = FastAPI(
    title="OPENWELD R1",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.add_middleware(GZipMiddleware, minimum_size=1024)


@app.middleware("http")
async def cache_and_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers["Cache-Control"] = (
        ASSET_CACHE if request.url.path.startswith("/assets/") else DOC_CACHE
    )
    return response


@app.get("/healthz", include_in_schema=False)
async def healthz() -> JSONResponse:
    return JSONResponse({"status": "ok"})


@app.get("/robots.txt", include_in_schema=False)
async def robots() -> PlainTextResponse:
    return PlainTextResponse("User-agent: *\nAllow: /\n")


# static site last: everything not matched above is a file in dist/
app.mount("/", StaticFiles(directory=SITE, html=True), name="site")
