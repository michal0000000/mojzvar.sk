# OPENWELD // R1 — web

Statická jednostránková prezentácia open-source zváracieho robota.
Vite dev server + Tailwind (PostCSS), produkcia = `dist/` servírovaný FastAPI.
Žiadne CDN, žiadne externé fonty ani obrázky.

## Štruktúra

```
index.html              stránka (jediný zdroj pravdy)
src/styles.css          Tailwind vstup (@tailwind base/components/utilities)
assets/
  css/site.css          vlastné CAD štýly (lens, karusel, tabuľka)
  css/fonts.css         @font-face na lokálne fonty
  fonts/*.woff2         Inter + JetBrains Mono (variabilné, latin + latin-ext)
  img/*.png|gif         CAD render, detail záber, GIF cyklu
public/                 kopíruje sa do dist/ bez zmeny (favicon, og-cover, 404)
app/main.py             FastAPI static server (dist/, /healthz, /robots.txt)
vite.config.mjs         dev server + build
postcss.config.cjs      tailwindcss + autoprefixer
tailwind.config.js      téma (farby cad-*, fonty)
scripts/fetch-fonts.py  stiahne fonty a vygeneruje fonts.css
scripts/migrate-html.py jednorazový prevod pôvodného HTML (legacy/)
legacy/website.html     pôvodný jeden súbor, len pre referenciu
```

## Lokálne spustenie

```bash
make install     # venv + pip + npm
make dev         # Vite dev server → http://localhost:8090
```

`npm run dev` je obyčajný `vite`, takže flagy fungujú normálne:

```bash
npm run dev
npm run dev -- --host 0.0.0.0 --port 5555
make dev PORT=5555
```

Tailwind beží cez PostCSS priamo vo Vite — netreba samostatný watcher ani build CSS.
Predvolený port 8090 (8080 zaberá newsss log-telegram-service).

## Produkcia

```bash
make build       # vite build → dist/
make serve       # FastAPI nad dist/ → http://localhost:8090
make preview     # vite preview nad dist/
```

## Docker

```bash
docker compose up -d --build     # http://localhost:8090
docker compose down
```

Multi-stage build: `node:22-slim` postaví `dist/`, `python:3.11-slim` ho servíruje.
Kontajner beží na internom porte 8080 (navonok 8090), healthcheck na `/healthz`.

## Úpravy

- **HTML/text** — `index.html`; zmena sa v dev režime prejaví hneď (HMR/reload).
- **Tailwind triedy** — nič netreba prebuildovať, Vite ich skompiluje.
- **Obrázky** — `assets/img/` (dev ich servíruje priamo, build im dá hash).
- **Farby/fonty** — `tailwind.config.js`.
- **Súbory bez hashu** (favicon, og:image, 404) — `public/`.

## Poznámky

- Obrázky sú z pôvodného zadania, premenované na ASCII názvy bez medzier
  (`image2_2.png` → `robot-cad.png` a pod.).
- `robot-cad.png` a `effector-flange.png` majú vyrezané SolidWorks štúdio
  (`scripts/cutout-bg.py` – flood fill pozadia z okrajov, priehľadná alfa), takže
  render „pláva" na gradientovom pozadí stránky. Carouselové detaily
  (`base-screws`, `welds`, `cable-routing`) si pozadie nechávajú – slúžia ako
  orámované CAD dosky s popisom v svetlej časti záberu.
- Tlačidlá „Stiahnuť .STL / BOM“ sú len demo — zobrazia toast, žiadny súbor sa
  nesťahuje. Reálne balíky patria do `public/downloads/` a handler na konci
  `index.html` (`[data-download-file]`) sa prepne na `<a download>`.
- `assets/img/robot-cycle.gif` má 2,1 MB. Dá sa prekódovať na WebM/MP4 a nahradiť
  `<img>` za `<video autoplay muted loop playsinline>`.

## Server

`app/main.py` servíruje iba `dist/` — build nástroje (`app/`, `scripts/`,
`node_modules/`, `assets/` zdroje) nie sú cez HTTP dostupné. HTML má
`Cache-Control: no-cache`, hashované assety `max-age=31536000, immutable`.
# mojzvar.sk
