# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Single-file static website for **AgroDemeneghi**, an agricultural supply company in Isla, Veracruz, México. The entire site lives in `agrodemeneghi-final.html` — no build tools, no dependencies, no package manager.

## Development

Open the HTML file directly in a browser to preview. No build step required.

```bash
# On Windows, open in browser:
start "C:/Paginas web/agrodemeneghi-final.html"
```

## Architecture

Everything is self-contained in one file with three sections:

1. **`<style>`** — All CSS using CSS custom properties (`--verde`, `--lima`, `--naranja`, `--celeste`, etc.) defined in `:root`. Dark theme with `--negro` (#0f100e) as base.
2. **`<body>`** — Semantic HTML sections: `nav`, `.hero`, `.intro-strip`, `.section-portafolio`, `.section-nosotros`, `.section-marcas`, `.section-cta`, `.section-contacto`, `footer`.
3. **`<script>`** — Vanilla JS for: custom cursor (`#dot`/`#ring`), nav scroll effect, IntersectionObserver reveal (`.rv` → `.in`), and form button feedback.

## Key Design Patterns

- **Color palette** defined as CSS vars in `:root` — always use these variables, never hardcode hex values.
- **Typography**: `Fraunces` serif (headings/display) + `Inter` sans-serif (body). Both loaded from Google Fonts.
- **Reveal animations**: Add class `rv` to any element to get scroll-triggered fade-in. Use `d1`–`d4` for staggered delays.
- **Images**: All from Unsplash with specific `w=` and `q=` params. Background images are applied via utility classes (`.bg-maiz`, `.bg-hortalizas`, etc.).
- **Responsive breakpoints**: `1100px` (tablet) and `720px` (mobile). Nav links hide at 720px; most grids collapse to single column.

## Pending Items

- WhatsApp number: `+52 283 105 5810` → `https://wa.me/522831055810`
- Contact form submit button gives visual feedback only (no backend integration).
- Footer portfolio links (`href="#"`) are unlinked.
