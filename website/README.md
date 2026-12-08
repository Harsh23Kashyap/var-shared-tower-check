# website

Static site for the shared-tower check, built with Vite and TypeScript.

- `npm ci`, then `npm run build` (runs build/project_data.py, which copies the per-rate rows from results/extension/primary.json into the site data and asserts every string is a claims.json display value), then `npm run check` (build/check_projection.py).
- `SITE_BASE` sets the base path (default `./`).
- tools/check_export.py checks an exported comparison against the built data: `python3 tools/check_export.py <export json>`.
- UI-SPEC.md is the design spec; UNSLOP_REVIEW.md is the design review record.
