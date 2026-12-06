# Catalog ordering and discovery contract

- The five READMEs are generated from `data.json`, `descriptions.json`, `images.json`, `stars.json`, `target_systems.json`, and the shared renderer. Edit sources, then run `python render.py` and `python validate.py`.
- Catalog Image cells may overlay official **target-system** icons on a render-time copy of the cover (`images/badged/`). Icons mark where the remake/port currently runs (for example Windows and Linux), not the original host (Switch 2, N64, PS1, arcade). Original cover files are not overwritten. Missing runtime evidence means no icon. Trademark credits: [`images/systems/CREDITS.md`](images/systems/CREDITS.md).
- Source platform still determines the game **category**. A PC recompilation of a Switch game belongs under Switch, not PC. Switch 2 is explicitly prioritized editorially; no measured trending claim is implied.
- `stars.json` is an inherited cumulative snapshot without a recorded capture timestamp. Do not present it as live heat or invent a collection date. Missing values are unknown, not zero. Record source and timestamp before adding future trend claims.
- Each category/subcategory shows up to 15 entries, with the rest in a native GitHub disclosure. Nothing is removed. All languages share the same records and order.
- The hero is original editorial artwork. Cover provenance stays in `images.json` and is not rendered as a catalog table column; neither a repository listing nor CC0 on this catalog grants rights to upstream code, game assets, cover art, ROMs or trademarks. Verify upstream terms before redistribution.
- The repository license applies to this catalog, not the software and media it links to. Project viability and legal usability must be checked at each original source.
- Clear titles, localized descriptions and stable anchors help readers and machine retrieval. They do not guarantee search rankings, AI citations or stars.
