# docs/dev/design_dirs/ — the docs/design subdirectory reorganisation (owner direction design-dirs, 2026-12-06)

- `map_2026-12-06.md` — lane designmap: proposed families, load-bearing readers, risks, pilot and batch order.
- `entries_2026-12-06.tsv` — per-entry reference counts by kind (the grep is in the map).
- `code_map_2026-12-11.md` — lane dirmap: the same map for the code and test trees (src/gen, core, parse, opt; tests, tests/memfn, tests/lookaround; kit-owned memfn/src and memfn/tests): families, readers, emitted-byte check, tool needs, pilots.
- `code_map_2026-12-11_census.tsv`, `code_map_census.py` — its per-entry reader counts and the read-only script that produced them.
