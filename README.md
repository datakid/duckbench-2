# Duckbench 3 — web edition

Browser-local data preparation based on [Duckbench 2](https://github.com/datakid/duckbench-2), MIT. Serve this folder over HTTPS or localhost; no build step. This project contains the web app, not the Tauri desktop package. No public deployment configured here.

## Entry points

- `index.html`: import CSV/TSV, Excel, OpenDocument, JSON/JSONL and Parquet. Visual transformations, virtual grid, column profiling, SQL, undo/redo, recipes, batch processing and exports.
- `index.html?demo&notour`: open sample data without the guided tour. `#r=` carries shared recipe steps, including any literals entered, not input rows.
- `tests.html`: engine regression suite. `parity.html`: JavaScript vs DuckDB-WASM comparisons. Both are also available from the engine menu.

## Changes

- Light-first interface with a dark toggle, new duck/bar favicon, custom drop-zone artwork, responsive quick actions and color-coded ribbon.
- JavaScript: key sets for existence joins, typed linked row indices for expanding joins, sparse seeded sampling for small selections, cached quality counts on shared immutable columns and bounded ranking buffers for profiles and distinct lists.
- DuckDB: Arrow vectors write directly into preallocated result columns. Supported joins can return per-left-row match counts. Keep last, remove last, stride and range removal now have SQL plans. Remove a range starts at a 1-based row and removes up to N rows.
- Seeded samples and unsupported transforms still run in JavaScript. Large DuckDB sources can be preview-limited; inspect step badges and export warnings. Non-ASCII loose matching still requires fallback.

## Storage and dependencies

Browser storage remains compatible with the upstream web app on the same origin: preferences in localStorage, sessions and small files in IndexedDB, large files via file handles or OPFS where supported. Different origins do not share sessions. No project database or file upload service. Recipe files are JSON. DuckDB-WASM and Parquet libraries load on demand from jsDelivr; extensions may load from extensions.duckdb.org. SheetJS and Geist fonts are bundled. Third-party assets retain their own licenses.

## Release checks outstanding

Run both browser suites and check mobile and desktop imports, session resume, SQL, export and preview warnings. Benchmark large multi-batch files, high-cardinality profiles and duplicate-heavy joins against the upstream version on identical hardware before publishing performance numbers.
