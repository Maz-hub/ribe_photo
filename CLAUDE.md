# Ribe Photo — Claude Code Instructions

## Design System (mandatory)

**Before implementing or redesigning any page or component, read `DESIGN_SYSTEM.md`.**

- Use SCSS variables from `DESIGN_SYSTEM.md` for all colours, spacing, and typography.
- Do not introduce hardcoded hex values or sizes that duplicate existing tokens.
- Do not change design token values without updating `DESIGN_SYSTEM.md` first.

## Theming

- Light pages: apply `body.page-home` (homepage) or `body.page-light` (future pages) via the `body_class` Jinja block.
- Dark pages: apply `body.page-dark` via the `body_class` block.
- The footer is always anthracite — do not scope it to any theme class.

## Build

After every SCSS edit, compile and restore Bootstrap:

```bash
npm run sass:build
git checkout HEAD -- static/css/bootstrap.css
```

## Commits and attribution

- Do not include Claude Code co-author trailers, signatures, or attribution in commits or pull requests.
- Do not add `~/.claude/settings.json` to the repository.

## Photography (non-negotiable)

- Always preserve the original photographic aspect ratio and composition.
- Never crop, stretch, or distort photographs.
- Never force photographs into square or fixed-aspect-ratio containers.
- Use `width: 100%; height: auto;` on `<img>` elements. If a layout slot needs a constrained height, use `object-fit: contain` — never `cover` — unless the photographer has explicitly approved the crop.
- This rule applies to all sports and nature photography galleries, feature images, archive thumbnails, and contact sheets.

## Security

- Do not display secret values (environment variables, API keys).
- Escape all user input at system boundaries.
