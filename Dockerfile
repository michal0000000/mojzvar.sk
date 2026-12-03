# --- build the site -------------------------------------------------------
FROM node:22-slim AS web

WORKDIR /build

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY index.html vite.config.mjs tailwind.config.js postcss.config.cjs ./
COPY src ./src
COPY assets ./assets
COPY public ./public

RUN npm run build

# --- serve it -------------------------------------------------------------
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    SITE_DIR=/srv/openweld/site

WORKDIR /srv/openweld

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY --from=web /build/dist ./site

RUN adduser --system --uid 10001 --group site \
    && chown -R site:site /srv/openweld
USER site

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2).status==200 else 1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--proxy-headers"]
