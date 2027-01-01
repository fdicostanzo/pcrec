# draw

## Findings
### DRAW-1 (doc/design, low) SUSPECTED-minor: gen_pop71.py `seen` silently disables the unseen filter if OUT is outside REPO
`seen()` passes `':!' + relpath(OUT, REPO)` to `git grep`. With OUT outside REPO the pathspec is `:!../../..`; git exits
"fatal: ... is outside repository" (reproduced on a like pathspec), stdout empty, so `seen` returns False for EVERY pattern and no
row is filtered (the lane's own run had OUT inside REPO, so its draw is unaffected; verified: my in-repo re-run reproduced the shas).
Docstring says REPO must be the checkout but not that OUT must be inside it. Effort: one assert/returncode check. Blast: none on this draw.


## PROBED-AND-HELD
- Order (a): commit times a90c5c60c 21:13:02 (form) < 270c497a5 21:13:18 (draw script) < 1d6ba6445 21:15:21 (draw). Form commit
  touches no draw file; 270c497a5 adds only gen_pop71.py + movers71.py. `git diff --stat a90c5c60c 0d1d0763d -- src lib cli memfn/src`
  is EMPTY: no byte moved there after the form. (Committer timestamps, which are rewritable; ordering is consistent with parent chain.)
- Reproduction: drawrepo @ 270c497a5 (rev-parse verified), subject build/pcrec, each draw run ONCE (~312 x 2 compiles, within budget):
  fresh71.tsv 64 rows / 144 draws / seed 7120261231 sha256 bccfd217...a81eb; fresh71_i.tsv 64 rows / 168 draws / seed 7120261232
  sha256 fb617289...ec80e. Both equal the rule's shas AND `git show 1d6ba6445:` of the committed files (4 shas compared).
- Population (b): pop.tsv 684 data rows (685 lines); rows 1-556 == R-70 be94f8968 pop.tsv byte for byte (head -557 cmp: equal).
  Src counts 14/fresh/fresh_i/corpus:414 etc.; ids 684 unique, (set,enc,icase,pattern) 684 unique.
- Fresh rows' set/enc/icase vs draw flags (units rule: --no-captures -> nocap, utf8, -i): 128/128 match, pattern_esc equal; R-70's own
  fresh/fresh_i rows follow the identical derivation (128/128, 0 mismatches), so conventions agree.
- Counts from pop.tsv using text_set's rule (6 always + none if fill + dense,shdense if words): 5,902 cells a leg; 1,150 on fresh
  rows; 127 rows without words, 1 fresh; 0 without fill. All equal the rule.
- Unseen filter can fail: run from drawrepo (HEAD 270c497a5), `seen` returned True for 555 of R-70's 556 patterns (the one miss is
  a utf8 pattern my latin-1/unicode_escape round-trip mangled, my decode artifact, not the lane's); control pattern False; the 128
  fresh patterns are all unseen at HEAD with own path excluded, and the exclusion is only the draw's own output path.
## End
CRITIC COMPLETE
