# Addendum: the memfn kit (`memfn/`)

Seed only. The kit's own rules are in `memfn/CLAUDE.md`; read it and do not
restate it here. Adds to `../architecture.md`.

## Facts, not methods, across the pcrec->memfn boundary
pcrec sends facts about the pattern or site; the kit chooses the method. Never
say how the kit "would" use a fact. **Why:** a method-shaped field freezes one
method into the contract. **Source:** D157, D146. Detail: `../architecture.md`.

## Delegated sites are the kit's
A site delegated to the kit is emitted by the kit; both layers (scalar, SIMD)
are read when changing search or scan emission. **Source:** D146, D147,
`memfn/CLAUDE.md`.

## A kit byte move is a pcrec abi event
A change to bytes the kit returns that land in emitted INTERFACE or scaffolding
bumps the abi, with the identity re-pin and spec hunk, in the same commit; one
that only alters search code is program-only: a re-pin, no abi step (D207). **Source:** D76/D94,
`coding.md` §3.1, root `CLAUDE.md` situation index.

## One table per slot
The kit's declared FIND (Table B) is the ONE find mechanism. A private smaller
copy beside it is the failure mode: extend the table and call it.
**Source:** 2026-10-23 S3 code review (E-find); `../architecture.md`.

## A new search method adds its measurement card in the same change
Any new find, scan, skip or verify method adds its card to the measurement
script in the same change; until a box is re-measured the row reads UNMEASURED
visibly. **Why:** a priced choice over methods is only as good as its cost
rows; a method without a card is priced by a guess. **Source:** D176.

## Prices are fixed-point integers, independent of compiler options
The kit's method prices are higher-resolution fixed-point integers, so a pick is
deterministic on every host and compiler, and the prior's rates are never
collapsed. A cost changes under an option only through a visible key column or
another row of the measurement set. **Why:** float evaluation rules and hidden
adjustments made picks depend on the build. **Source:** D176 (Q1, Q5).

## Within-noise prices tie through tie rows
Prices within the measurement-noise band count as a tie and are decided by the
existing declared tie rows, never by which price happens to be lower.
**Why:** an argmin over noise is an arbitrary pick that moves with a re-measure.
**Source:** D176 (Q5).

## A change that adds an emitted LINE KIND re-runs every REACH that counts it
A change that adds a kind of emitted line (R-69's PLACE CLAUSE: a second `#undef` at a WL site) can break a row's
REACH anchored in another function, its anchor unchanged. Before delivery, run `REACH_ONLY=1` over EVERY row whose
REACH greps that line kind at the touched level (`git grep 'grep -c "^#undef' tests/mech`), not only the change's
own rows; and a REACH counts the one name it means (`^#undef RX_MF[0-9]*_WV$`), never the whole kind. **Why:**
S5892 read UNREACHED on the clean tree, the same EXTRA-PAIR as its plant, so its row certified nothing.
**Source:** review r448 ROWS-3 (2027-01-01).

## A hard gate ships with a per-clause table: each clause red through its own control, at every layout it guards
Every clause of a hard gate (and of the lint beside it) has a planted control whose red comes from THAT clause (its
red set declared and held exactly, so deleting the clause fails its control even where another clause also reds),
run at each layout the clause guards: at a vector level as well as the portable one. Prove the table by deleting
each clause in turn. **Why:** the walk-loop gate was red on its planted row S6075 and still had five clauses no
control reached, one of them the mend's own fear class (the bound written from d in every arm). r56's lesson,
re-learned. **Source:** review r448 SHAPE-1..SHAPE-5, ROWS-4 (2027-01-01); the table in
`tests/memfn/wrap_shape_check.py` (WL_CLAUSES) and `simd_floor_check.py` (WL_PLANTS).
