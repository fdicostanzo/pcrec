#!/bin/bash
# mkplant.sh TREE OUT : a SCRATCH copy of TREE's HEAD (git archive) with 3d-B's ADMISSION modelled
# for the mover census only (stamps, never answers): RESEED declines on nothing (3d-B admits every
# primed machine; the census intersects with the s0-fresh fact afterwards), the two DFA-hat rows decline
# on a primed machine (REVISION 12.2's HAT_RESEED, modelled with WINDOW_RESEED's bit, which is
# DFACT_PRIMED), the handoff re-entry admitted at K < 0 on a primed machine (`req_k_reentry_sound`'s
# primed half) and its internal error lifted there. The plant's reseed TEXT is not 3d-B's (it emits the
# one-byte seed or nothing): its artifacts are read for their stamps, never run.
set -eu
TREE=$1; OUT=$2
rm -rf "$OUT"; mkdir -p "$OUT"
git -C "$TREE" archive HEAD | tar -x -C "$OUT"
python3 -I - "$OUT" <<'PY'
import sys, os
o = sys.argv[1]
def sub(path, old, new, count=1):
    p = os.path.join(o, path); t = open(p).read()
    n = t.count(old)
    if n != count: sys.exit("mkplant: %s: %r found %d times, want %d" % (path, old, n, count))
    open(p, "w").write(t.replace(old, new))
sub("src/ir/dfa.c", '[PCREC_DSITE_RESEED]        = { "reseed",        DFACT_PRIMED,',
                    '[PCREC_DSITE_RESEED]        = { "reseed",        0,')
hat = '      CAND_DECLINE_RESEED, .u.pf = { .emit_tables = pf_tables_first, .emit_define = pf_define_find_bounded,'
sub("src/gen/emit_dfa.c", hat, hat.replace("CAND_DECLINE_RESEED", ".decline = { PCREC_DSITE_WINDOW_RESEED, CDR_SEL }"), 2)
sub("src/gen/emit_dfa.c", 'cand_oracle_fail("table-reseed-decline", r->c.name, n->name, "selfcheck");', ';')
sub("src/gen/emit_dfa.c", '    if (!req_k_reentry_sound(k)) return false;\n    return req_landmark_admits(s, k);',
                          '    if (!req_k_reentry_sound(k) && !pcrec_dfa_primed(s->d)) return false;\n    return req_landmark_admits(s, k);')
sub("src/gen/emit_dfa.c", '    if (pcrec_bound_negative(kb))\n        pcrec_ctx_fail(cx, 0, "internal error: the forward scan\'s handoff "',
                          '    if (pcrec_bound_negative(kb) && !pcrec_dfa_primed(f->d))\n        pcrec_ctx_fail(cx, 0, "internal error: the forward scan\'s handoff "')
print("mkplant: 5 edits applied")
PY
cd "$OUT" && nice -n 19 make -j8 build/pcrec-harness > make.log 2>&1 && echo "mkplant: built $OUT/build/pcrec-harness"
