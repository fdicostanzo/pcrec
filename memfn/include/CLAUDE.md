# memfn/include/ — the kit's one public header

The only kit header pcrec's sources include; it names no ISA (C4). `MF_SITE_ABI`, `MF_VOCAB` and `MF_CLASS_V` live here.

Editing here: read ../NOTES.md first ("memfn/include: CLAUDE.md before the D209 reshape": the number-by-number ABI history and the header's own conventions; no NOTES.md sits in this directory because C16 holds every file here to a PROVENANCE row).

- `memfn.h` — the ONLY file pcrec's sources include from the kit (R4a, integration.md §8.2/§8.3/§14.0): the site description, sink, arena, hooks, result and per-artifact state, the entry points, the option registry's view, the reference functions, `MF_NS(name)`.
