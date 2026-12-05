# Render-time cover overlays

Files in this folder are **generated catalog thumbnails**: a copy of the project's cover (or an icon strip when there is no cover) with official target-system icons composited at the bottom-right.

- Original cover files under `images/` and upstream URLs are not overwritten.
- Icons come from [`images/systems/`](../systems/CREDITS.md). At compose time the raster fill may be modestly retinted against the local cover color, then given a hard dual stroke (saturated complement inner ring + black or white outer hook). Source SVGs are not rewritten.
- These derivatives are for catalog identification in the README. They are not a new license grant over the cover art or the trademarks.
