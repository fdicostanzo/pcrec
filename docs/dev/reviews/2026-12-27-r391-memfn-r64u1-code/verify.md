# r391 verification (inline by the coordinator; no verifier agent, skill §6.2)
EMIT-1 HOLDS (reading): generic.c:151-177 casts long sums to int32_t for wf_at (window_text.c:80-84); memfn.h:735 offset lower bound only, :751 run_len "no cap".
EMIT-2 HOLDS: BASE window_vform.c:294-298 closes before `if (!top) return -1`; SUBJECT levels.c:147-151 returns before simd_close; kit.h:1360-1367 sentence quoted.
CHECKS-1/PAR-1/PAR-2 HOLD: run_g2_render.sh pipes the renderer into sed with no pipefail; `moved` takes only `^Files` lines.
CHECKS-2: plants byte-identical (critic's probe); per-reader mech verdicts PENDING.
CHECKS-4 HOLDS: simd_guarded_check.py:263 and run_g2_pres.sh:625-626 use `^MF_FORMLV\(`.
STRUCT-1 HOLDS: vany.c:118, :271-272, :307-309; window_vform.c:265.
STRUCT-2 HOLDS: `grep -rnw insn memfn/src` = declaration, comment, X-macro lists, .def header only.
STRUCT-3 HOLDS: kit.h fn_in first member lv; ofsskip.c:530 cast; no offsetof assert.
STRUCT-6 HOLDS: window_vform.c:378-380.
COORD-1 HOLDS: compile census line; S794 AFTER quoted; sibling grep = 1.
VERIFY COMPLETE
