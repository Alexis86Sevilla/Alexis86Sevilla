#!/usr/bin/env python3
"""Generate the profile README SVG assets (light and dark variants).

Usage: python3 scripts/build_assets.py
Writes to assets/. Fonts are embedded as base64 so the SVGs render the same
inside GitHub's <img> sandbox, which blocks external resources.
"""
import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "scripts" / "fonts"
OUT = ROOT / "assets"
FONT_WEIGHTS = (400, 600, 800)  # one file per weight in scripts/fonts

THEMES = {
    "light": {
        "bg": "#FFFFFF",
        "ink": "#12204A",
        "muted": "#55607F",
        "line": "#D8DDEA",
        "cobalt": "#1C3F94",
        "albero": "#D9A23A",
        "cal": "#FFFFFF",
        "chip": "#EEF1F8",
    },
    "dark": {
        "bg": "#0E1630",
        "ink": "#F3F1EA",
        "muted": "#A9B1CC",
        "line": "#26325A",
        "cobalt": "#2D56B8",
        "albero": "#E6B04A",
        "cal": "#0E1630",
        "chip": "#18224A",
    },
}

PROJECTS = [
    {
        "slug": "sevilla-sin-luz",
        "name": "Sevilla Sin Luz",
        "lines": ["Registro público de los cortes de luz", "de Sevilla, con datos abiertos y avisos", "por Telegram."],
        "stack": ["Angular", "Spring Boot", "PostgreSQL"],
    },
    {
        "slug": "urban-oasis",
        "name": "Urban Oasis",
        "lines": ["Buscador de refugios climáticos", "en Sevilla para los días de calor."],
        "stack": ["Angular", "Spring Boot"],
    },
    {
        "slug": "brujula",
        "name": "Brújula",
        "lines": ["Plugin de Claude Code para equipos", "en Azure DevOps: tarjetas, backlogs,", "ADRs y revisión de código."],
        "stack": ["TypeScript", "Node 22"],
    },
    {
        "slug": "padelinea",
        "name": "Padelinea",
        "lines": ["App para capitanes y jugadores de ligas", "de pádel por equipos: convocatorias,", "alineaciones y resultados."],
        "stack": ["Angular", "Spring Boot", "PostgreSQL"],
    },
]


def font_face(weights=FONT_WEIGHTS):
    rules = []
    for w in weights:
        data = base64.b64encode((FONTS / f"bricolage-{w}.woff2").read_bytes()).decode()
        rules.append(
            "@font-face{font-family:'Bricolage';font-weight:%d;"
            "src:url(data:font/woff2;base64,%s) format('woff2');}" % (w, data)
        )
    return "".join(rules)


def tile(x, y, size, t):
    """One azulejo tile: cobalt ground, albero eight-point star, cal centre,
    quarter circles in the corners that join into circles across tiles."""
    s = size
    c = s / 2
    r = s * 0.34
    q = s * 0.22
    sq = r * 0.72
    return f"""
  <g transform="translate({x} {y})">
    <rect width="{s}" height="{s}" fill="{t['cobalt']}"/>
    <path d="M0 0h{q}A{q} {q} 0 0 1 0 {q}Z M{s} 0v{q}A{q} {q} 0 0 1 {s - q} 0Z M{s} {s}h{-q}A{q} {q} 0 0 1 {s} {s - q}Z M0 {s}v{-q}A{q} {q} 0 0 1 {q} {s}Z" fill="{t['albero']}"/>
    <g transform="translate({c} {c})">
      <rect x="{-sq}" y="{-sq}" width="{2 * sq}" height="{2 * sq}" fill="{t['albero']}"/>
      <rect x="{-sq}" y="{-sq}" width="{2 * sq}" height="{2 * sq}" fill="{t['albero']}" transform="rotate(45)"/>
      <circle r="{r * 0.62}" fill="{t['cal']}"/>
      <circle r="{r * 0.26}" fill="{t['cobalt']}"/>
    </g>
  </g>"""


def hero(t):
    w, h = 1200, 380
    size = 95
    cols, rows = 3, 4
    gx = w - cols * size
    tiles = "".join(tile(gx + i * size, j * size, size, t) for j in range(rows) for i in range(cols))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
  <title id="title">Alexis GM, desarrollador frontend orientado a producto, Sevilla</title>
  <style>{font_face()}
    text{{font-family:'Bricolage',Segoe UI,Helvetica,Arial,sans-serif;}}
  </style>
  <rect width="{w}" height="{h}" rx="20" fill="{t['bg']}"/>
  <clipPath id="c"><rect width="{w}" height="{h}" rx="20"/></clipPath>
  <g clip-path="url(#c)">
    <g class="tiles">{tiles}</g>
    <rect x="{gx}" y="0" width="6" height="{h}" fill="{t['albero']}"/>
  </g>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="{t['line']}"/>
  <text x="64" y="120" font-size="28" font-weight="600" fill="{t['muted']}">Hola, soy</text>
  <text x="60" y="210" font-size="104" font-weight="800" letter-spacing="-3" fill="{t['ink']}">Alexis GM</text>
  <rect x="64" y="236" width="88" height="8" rx="4" fill="{t['albero']}"/>
  <text x="64" y="296" font-size="28" font-weight="400" fill="{t['ink']}">Desarrollador frontend orientado a producto.</text>
  <text x="64" y="336" font-size="28" font-weight="400" fill="{t['muted']}">Angular, Spring Boot y datos de uso reales. Desde Sevilla.</text>
</svg>
"""


def card(p, t):
    w, h = 600, 300
    size = 64
    corner = tile(w - size, 0, size, t)
    desc = "".join(
        f'<text x="40" y="{132 + i * 34}" font-size="23" fill="{t["muted"]}">{escape(line)}</text>'
        for i, line in enumerate(p["lines"])
    )
    chips, x = [], 40
    for s in p["stack"]:
        # Approximate chip width: 22px padding + ~10.5px per glyph at 18px/600.
        cw = 22 + len(s) * 10.5
        chips.append(
            f'<rect x="{x}" y="{h - 64}" width="{cw}" height="34" rx="17" fill="{t["chip"]}"/>'
            f'<text x="{x + cw / 2}" y="{h - 41}" font-size="18" font-weight="600" text-anchor="middle" fill="{t["ink"]}">{escape(s)}</text>'
        )
        x += cw + 10
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
  <title id="title">{escape(p['name'])}: {escape(' '.join(p['lines']))}</title>
  <style>{font_face()}
    text{{font-family:'Bricolage',Segoe UI,Helvetica,Arial,sans-serif;}}
  </style>
  <clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>
  <g clip-path="url(#c)">
    <rect width="{w}" height="{h}" fill="{t['bg']}"/>
    {corner}
  </g>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{t['line']}"/>
  <text x="40" y="82" font-size="42" font-weight="800" letter-spacing="-1" fill="{t['ink']}">{escape(p['name'])}</text>
  {desc}
  {''.join(chips)}
</svg>
"""


def main():
    OUT.mkdir(exist_ok=True)
    written = 0
    for name, t in THEMES.items():
        (OUT / f"hero-{name}.svg").write_text(hero(t), encoding="utf-8")
        written += 1
        for p in PROJECTS:
            (OUT / f"project-{p['slug']}-{name}.svg").write_text(card(p, t), encoding="utf-8")
            written += 1
    print("wrote", written, "files to", OUT)


if __name__ == "__main__":
    main()
