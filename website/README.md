# website

Static Vite and TypeScript site for this study. Every number on the page comes from claims.json display_values through build/project_data.py.

- `npm ci`, then `npm run build` writes dist/. `SITE_BASE` sets the base path (default `./`).
- `npm run check` runs build/check_projection.py, which compares each shown field with results/extension/metrics.json.
- `python3 tools/check_export.py <exported.json>` checks a record exported by the predictor bench.
- `npm run preview` serves dist/ on 127.0.0.1.
