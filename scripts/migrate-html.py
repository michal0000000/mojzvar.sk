#!/usr/bin/env python3
"""Turn the original single-file mock (website.html) into the project index.html.

* points <img> tags at the project asset paths
* drops the Tailwind CDN + Google Fonts + placeholder-image fallbacks
* links the local CSS bundles (fonts.css, tailwind.css, site.css)
* adds meta/OG/favicon tags and image loading hints

One-shot migration helper; index.html is the source of truth afterwards.
"""
from __future__ import annotations

import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "legacy" / "website.html"
OUT = ROOT / "index.html"

IMAGE_MAP = {
    "image2_2.png": "assets/img/robot-cad.png",
    "srubz_2.png": "assets/img/base-screws.png",
    "zvary.png": "assets/img/welds.png",
    "vedenie na kable.png": "assets/img/cable-routing.png",
    "flexibilny nadstavec na efektor_2.png": "assets/img/effector-flange.png",
}

HEAD_LINKS = """  <meta name="description" content="OPENWELD R1 - prvý open-source zvárací robot. 6 osí, 42 tlačených dielov, štandardné metrické skrutky, otvorený STEP a STL balík." />
  <meta name="theme-color" content="#111315" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="sk_SK" />
  <meta property="og:title" content="OPENWELD // R1 — Prvý open-source zvárací robot" />
  <meta property="og:description" content="6 osí, 42 tlačených dielov, štandardné metrické skrutky. Celý návrh otvorený." />
  <meta property="og:image" content="assets/img/robot-cad.png" />
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml" />

  <!-- Stylesheets: self-hosted fonts, compiled Tailwind, page-specific CSS -->
  <link rel="preload" href="assets/fonts/inter-normal-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="assets/img/robot-cad.png" as="image" />
  <link rel="stylesheet" href="assets/css/fonts.css" />
  <link rel="stylesheet" href="assets/css/tailwind.css" />
  <link rel="stylesheet" href="assets/css/site.css" />
"""


def strip_head_assets(html: str) -> str:
    # Tailwind CDN + inline tailwind.config
    html = re.sub(r"\s*<!-- Tailwind CSS -->\s*<script src=\"https://cdn\.tailwindcss\.com\"></script>\s*", "\n", html)
    html = re.sub(r"\s*<script>\s*tailwind\.config = \{.*?\};\s*</script>\s*", "\n", html, flags=re.S)
    # Google Fonts preconnect + stylesheet
    html = re.sub(r"\s*<!-- Google Fonts: Inter & JetBrains Mono -->\s*", "\n", html)
    html = re.sub(r"\s*<link rel=\"preconnect\"[^>]*>\s*", "\n", html)
    html = re.sub(r"\s*<link\s*\n?\s*href=\"https://fonts\.googleapis\.com[^\"]*\"\s*\n?\s*rel=\"stylesheet\"\s*\n?\s*/>\s*", "\n", html, flags=re.S)
    # inline <style> block, now shipped as assets/css/site.css
    html = re.sub(r"\s*<style>.*?</style>\s*", "\n", html, flags=re.S)
    return html


def wire_images(html: str) -> str:
    for original, replacement in IMAGE_MAP.items():
        html = html.replace(f'src="{original}"', f'src="{replacement}"')
    html = html.replace(
        'src="http://googleusercontent.com/generated_animated_image/18127486896511786113"',
        'src="assets/img/robot-cycle.gif"',
    )
    # placeholder.co fallbacks: the real assets are part of the project now
    html = re.sub(r'\n\s*onerror="[^"]*placehold\.co[^"]*"', "", html)
    # gif error handler in the inline JS
    html = html.replace(
        """        gifEl.addEventListener('error', () => {
          gifEl.src = 'https://placehold.co/960x640/ffffff/111315?text=Animacia+zvaracieho+robota+(GIF)';
          showGif();
        });""",
        """        gifEl.addEventListener('error', () => {
          gifEl.alt = 'Animácia robota sa nepodarilo načítať';
          showGif();
        });""",
    )
    return html


def add_image_hints(html: str) -> str:
    # intrinsic sizes (prevents layout shift) + async decoding
    html = html.replace(
        'src="assets/img/robot-cad.png"\n                alt="Open-source zvárací robot — 3D CAD bočný pohľad"',
        'src="assets/img/robot-cad.png"\n                width="1138"\n                height="771"\n                decoding="async"\n                fetchpriority="high"\n                alt="Open-source zvárací robot — 3D CAD bočný pohľad"',
    )
    for name, size in {
        "base-screws.png": (1822, 862),
        "welds.png": (1315, 841),
        "cable-routing.png": (1653, 842),
        "effector-flange.png": (968, 860),
    }.items():
        html = html.replace(
            f'<img\n                  src="assets/img/{name}"',
            f'<img\n                  src="assets/img/{name}"\n                  width="{size[0]}"\n                  height="{size[1]}"\n                  loading="lazy"\n                  decoding="async"',
        )
    html = html.replace(
        'src="assets/img/robot-cycle.gif"',
        'src="assets/img/robot-cycle.gif"\n              width="640"\n              height="360"\n              loading="lazy"\n              decoding="async"',
    )
    return html


def main() -> None:
    html = SRC.read_text(encoding="utf-8")

    html = strip_head_assets(html)
    html = wire_images(html)
    html = add_image_hints(html)

    # insert the new head links right after the title
    html = re.sub(
        r"(<title>.*?</title>)\n",
        r"\1\n\n" + HEAD_LINKS,
        html,
        count=1,
    )

    OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
