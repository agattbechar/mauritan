# Mauritan — The Third Glass

A reading piece released on 28 November 2026, the sixty-sixth anniversary of the Mauritanian republic.

- `site/` — Quarto source (minimal mode, no framework, no JavaScript). `quarto preview site` to work locally.
- `scripts/charts.py` (data charts, first glass) and `scripts/figures.py` (plates: the zeros, the strata, the loop, the three regulators, the Almoravid road) write inline-SVG includes into `site/charts/` and `site/figures/`. Standard library only; inputs in `data/`.
- `notes/` — verified facts and VPS setup.
- Every push to `main` renders the site and rsyncs it to the VPS (`/srv/nocturne/site`).
