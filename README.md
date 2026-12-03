# OPENWELD // R1 — web

Statická jednostránková prezentácia open-source zváracieho robota.
Celý front-end je lokálny: žiadne CDN, žiadne externé fonty ani obrázky.

## Štruktúra

```
index.html              stránka (jediný zdroj pravdy)
assets/
  css/tailwind.css      vygenerovaný Tailwind build (minifikovaný)
  css/site.css          vlastné CAD štýly (lens, karusel, tabuľka)
  css/fonts.css         @font-face na lokálne fonty
  fonts/*.woff2         Inter + JetBrains Mono (variabilné, latin + latin-ext)
  img/*.png|gif         CAD render, detail záber, GIF cyklu
  favicon.svg
app/main.py             FastAPI static server (/, /assets/, /healthz, 404)
src/input.css           vstup pre Tailwind
tailwind.config.js      téma (farby cad-*, fonty)
scripts/fetch-fonts.py  stiahne fonty a vygeneruje fonts.css
scripts/migrate-html.py jednorazový prevod pôvodného HTML (legacy/)
legacy/website.html     pôvodný jeden súbor, len pre referenciu
```

## Lokálne spustenie

```bash
make install     # venv + pip + npm
make dev         # Tailwind watch + server s reloadom → http://localhost:8090
```

`npm run dev` spúšťa dve veci naraz: `tailwindcss --watch` (prebuildí CSS pri zmene
`index.html`) a `uvicorn --reload`. Host a port sa zadávajú štandardne cez `--`:

```bash
npm run dev                                  # 0.0.0.0:8090
npm run dev -- --host 0.0.0.0 --port 5555
make dev PORT=5555
```

Predvolené 8090 (8080 zaberá newsss log-telegram-service). Samotný server: `npm run serve`.

## Docker

```bash
docker compose up -d --build     # http://localhost:8090
docker compose down
```

Kontajner beží na internom porte 8080, navonok 8090; healthcheck na `/healthz`.

## Úpravy

- **HTML/text** — priamo v `index.html`.
- **Tailwind triedy** — po pridaní nových class treba prebuildiť CSS:
  `npm run watch:css` (alebo `make css`).
- **Obrázky** — `assets/img/`; potom upraviť `src` v `index.html`.
- **Farby/fonty** — `tailwind.config.js`.

## Poznámky

- Všetky obrázky sú z pôvodného zadania, premenované na ASCII názvy bez medzier
  (`image2_2.png` → `robot-cad.png` a pod.).
- Tlačidlá „Stiahnuť .STL / BOM“ sú v pôvodnom návrhu len demo — zobrazia toast,
  žiadny súbor sa nesťahuje. Keď budú reálne balíky, patria do `assets/downloads/`
  a handler na konci `index.html` (`[data-download-file]`) sa prepne na `<a download>`.
- `assets/img/robot-cycle.gif` má 2,1 MB. Ak bude treba, dá sa prekódovať na
  WebM/MP4 a nahradiť `<img>` za `<video autoplay muted loop playsinline>`.

## Server

`app/main.py` sprístupňuje iba `/`, `/assets/*` a `/healthz` — build nástroje
(`app/`, `scripts/`, `node_modules/`) nie sú cez HTTP dostupné. HTML má
`Cache-Control: no-cache`, assety `max-age=86400`.
