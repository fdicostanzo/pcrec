#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (G2's window family, lane
#   wsc1, D172 S2 commit 1).
#
# memfn/tests/run_g2_win.sh — G2'S WINDOW FAMILY (docs/design/memfn/
# window_site.md rev 3.2; the kit's window family, memfn/src/window.c,
# every art's since D172 S2 commit 6). run_g2.sh's section
# 4w; runnable alone.
#
#   1. g2/g2_win_gen.c against the kit (LIB, default build/libpcrec.a; the
#      generator alone includes memfn.h): GENERATED window sites, the phase-1
#      reply, the phase-2 text in every frame Table E serves, and the lever's
#      CONTROLS (no decision and no spans-only render without the preview);
#   2. g2/g2_win_run.c, the driver, over the generated text: DECIDE (the reply
#      against g2/g2_win_ref.c's decision, written from the design), PLAN,
#      BIND, COMPL and READS (guard pages at s + n and at s + F, and
#      SENTINEL-padded buffers: review S2) per (subject, lo, F), built plain
#      and with ASan+UBSan;
#   3. W1: the reference's own planted defects (--ref-defect 2..5) must turn
#      the driver red;
#   4. the floors (K35), literals below, sharing no source with the family.
#
#   --reach        the mech row S3012's probe: the in-run sites render (a REACH token)
#   --v            section V alone (G2-V unit and whole, below; the mech suite `g2v`)
#   --wv           section WV alone (G2-WV, the walk form's level bodies; the mech suite `g2wv`)
#   --plant NAME   the same run over a COPY of memfn/src with one planted
#                  defect (the table below): the run must go red. --plants
#                  runs them all. Writes only the work directory.
#                  THE PASS FORM (lane s3012fix): a DETECTED plant prints `PLANT <id>
#                  RED   (driver passed failed: P F): <a FAIL line>` (its plant_expect
#                  line where it names one); the run exits 0 only when every plant
#                  named is detected. `PLANT <id> GREEN (NOT DETECTED; ...)` means NOT
#                  DETECTED, as does `RED BUT NOT BY ITS DETECTOR`: either makes the
#                  run exit 1. GREEN is the FAILING answer here, never a pass. A setup
#                  failure prints `FAIL: ...` and exits 1.
#
# G2W_TRACE=1 (plan_frame.md 3.0b, run by run_g2.sh against
# libpcrec_mftrace.a): the TRACED pass. LIB is an MF_TRACE kit, the plant
# path's kit_objs compile -DMF_TRACE, and the kit's agreement at every window
# define (compose.c define_sel) runs on G2's sites; a disagreement refuses the
# render (a generator FAIL). Its populations, the window defines per Table E
# row read off the generator's MFTRACE END records, are floored.
#
# Env: CC (tests/lib/cc_resolve.sh's), LIB, TMPDIR, G2W_SITES, G2W_SEED (and the
# appended streams' sizes: G2W_S3_SITES, G2W_C1_SITES, G2W_R2_SITES, G2W_H2_SITES,
# G2W_K3_SITES, the in-run sites under the lever run-tie-left).
set -u
export LC_ALL=C
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
. "$ROOT/tests/lib/list_files.sh"    # pop_pin: EXACT population pins (D209 item 4; tests/lib/populations.tsv)
. "$ROOT/tests/lib/cc_resolve.sh"
. "$ROOT/tests/lib/timeout_bin.sh"
LIB="${LIB:-$ROOT/build/libpcrec.a}"
G2="$ROOT/memfn/tests/g2"
NSITES="${G2W_SITES:-1500}"
SEED="${G2W_SEED:-20261022}"

# --- the floors (K35): hand-written literals, measured 2026-10-22 on the
# Linux dev box (seed 20261022, 1500 sites, lane wsc1), less ~10%. Raise them
# when the space grows; never lower one to make a run pass. D172 S3 (lane s3,
# 2026-10-22) appended 400 DENSE REPORT sites from their own stream (the 1500
# before them unchanged) and moved the S2 sites E-find renders off the floor:
# wf-floor's floor fell with them (792 -> 486 measured; pinned AT 486, the
# seeded space's deterministic count, at the S3 review), window-search's is new.
# Code review r1 (lane s3, 2026-10-23) appended 300 CASELESS REPORT sites from
# a stream of their own (G2W_C1_SITES; the 1900 before them unchanged): the
# population of Table B's PAIR in E-find, both renderers. Code review r2 (lane
# s3pair, 2026-10-23) appended 300 TWO-BYTE REPORT sites from a stream of their
# own (G2W_R2_SITES; the 2200 before them unchanged): the widened PAIR's
# population, any two bytes at any position.
FLOOR_SITES=2500                # every generated site renders (no refusal)
FLOOR_CONTROLS=207              # the controls, the NOP and REPORT refusals (230 measured, r37 H6; BASE 222 + the 8 lever rows)
FLOOR_QUERIES=1500              # mf_ask equal to a same-phase define, every site
FLOOR_TWO_RUNS=77               # alternatives stating two R-shaped spans, refused (F-8 ruling; 86, lane wsc2)
FLOOR_CALLS=3300000             # answer calls, each in four layouts (3745812)
FLOOR_HITS=550000               # (622264)
PATH_FLOORS="empty:175 parked:285 reseed:105 mass:670 floor:110"
MARGIN_FLOORS="reseed:105 parked:135"
FLOOR_PINNED=34                 # (39)
# R-38 Part D's moved populations ([r3pd FIX-9]; g2_win.h r_yes/r_wide), of the
# chosen alternative, by the reference's decision: R beside a spelled verify-YES
# span with R the member (plant p16 reds DECIDE on it), and R holding a wide
# position with an exact member (plant p8 reds DECIDE on it)
FLOOR_R_YES=94                  # (105; lane partd 2026-11-13, less ~10%)
FLOOR_R_WIDE=116                # (129)
FLOOR_RESEED_BIT=230            # (257)
TIE_FLOORS="mass:230 model:55"
CELL_FLOORS="edge_rejects:22000 core_off:1600000 noncore_off:490000 neg_reads:920000 nop_empty:130000"
FORM_FLOORS="window-search:630 wf-floor:486 generic:380 pf_memchr:215 ofsskip:27 pf_walk:15"
# D172 S3: E-find's reach by its text's parts (the generator's census of the
# kit's own text, a population count, never a verdict): B's LIBC and WALK
# forms, D-hors, a C-run compare, a stop below the candidate, REPORT sites;
# and the REPORT sites E-find cannot render, each refused (measured 357 220
# 124 129 110 413 19); code review r1: PAIR in the loop (B-pair) and through
# the offset-skip function (B-fn) (measured 141 54, with the caseless sites).
# Code review r2 R2-1 (PAIR widened to any two bytes): on the SAME 2200 sites
# 103 stops moved from the walk to PAIR (walk 217 -> 114, pair 141 -> 244,
# libc 598 -> 701: B-pair calls memchr), a JUDGED TRADE, not a lowered bar: the
# walk's floor follows its population to PAIR (pinned 103, the 114 measured
# less ~10%); with the two-byte sites pair measures 352 (floor 316).
# The S3 final review (lane s3fix, 2026-10-24): 100 BELOW-WINDOW sites appended from their own
# stream (G2W_H2_SITES; the 2500 before them unchanged): `hwin`, every site whose stop window lies
# wholly below the candidate (D-hors's scope, the generator's own census; measured 163), and the
# two-stream sites' LONG SUBJECTS (`long pair`, measured 406), each floor the measure less ~10%.
EFIND_FLOORS="libc:320 walk:103 hors:110 run:115 below:95 report:370 refused:17 pair:316 fn:48 hwin:146"
FLOOR_LONG_PAIR=365             # two-stream sites given the long subjects (406)
# R-45's span forms (lane forms, 2026-11-17, seed 20261022, less ~10%): the
# repeated-class sites (G2W_RC_SITES, 150, their own stream) and every other
# site whose window reaches offset 12 get the planted subjects (63); per head
# pass, the sites whose text loops, per family (measured at 0: mass 34, report
# 199, random 17, repeated 59; at 8: mass 1, random 3, repeated 24; at 24:
# repeated 9). A family with no loop at a head has no floor there.
FLOOR_PLANTED=56
# MEASURED (lane formsfixb, 2026-11-17, seed 20261022, the dev box; each a K35 floor ~90% of its measured count,
# at least 1): the span loops per (family, head) incl. the repeated-class family and its MIXED sites (F13, F16),
# the head passes' exactly pinned sites (F14), the deterministic breaks (F17), the long rows (F12, F15).
GRID_HEADS="0 1 2 4 8 16 24 32 64"   # asserted equal to cards.py's GRID below (r36 G13)
G2W_SHIPPED_HEAD=64                  # the SHIPPED head, a literal (r36 G1): pinned in g2_win_gen.c's default pass
FLOOR_WR_RENDERED=54 FLOOR_WR_PAST64=32     # the wide REPORT stream (K35, r36 G9; measured 60 / 36, less ~10%)
LOOP_FLOORS_DEF="parked:4 pair:5 mass:5 mline:5 part:6 report:7 random:5 repeated:12 mixed:8"
FLOOR_LONG_RENDERED_DEF=24 FLOOR_LONG_LOOPED_DEF=16 FLOOR_DENY_WITNESS=8 FLOOR_LONG_PINNED_DEF=8 FLOOR_LONG_PINNED_FORCE=8 FLOOR_PIN_SITES_DEF=50   # pinned_sites measured 55 (r37 H5)
FLOOR_BREAKS_DEF=2197 FLOOR_SWAPS_DEF=86 FLOOR_LONG_SUBJ_DEF=561 FLOOR_LONG_PINNED_HEAD=8 FLOOR_LONG_SUBJ_HEAD=187
LOOP_FLOORS_0="parked:29 pair:30 mass:38 mline:13 part:36 report:36 random:43 repeated:72 mixed:24" PIN_FLOOR_0=271 BREAK_FLOOR_0=2480
LOOP_FLOORS_1="parked:28 pair:28 mass:37 mline:13 part:34 report:36 random:41 repeated:70 mixed:24" PIN_FLOOR_1=264 BREAK_FLOOR_1=2612
LOOP_FLOORS_2="parked:28 pair:28 mass:34 mline:13 part:32 report:36 random:41 repeated:67 mixed:24" PIN_FLOOR_2=259 BREAK_FLOOR_2=2801
LOOP_FLOORS_4="parked:25 pair:27 mass:27 mline:13 part:27 report:33 random:36 repeated:63 mixed:24" PIN_FLOOR_4=232 BREAK_FLOOR_4=3271
LOOP_FLOORS_8="parked:22 pair:24 mass:24 mline:13 part:24 report:27 random:27 repeated:56 mixed:22" PIN_FLOOR_8=201 BREAK_FLOOR_8=3149
LOOP_FLOORS_16="parked:20 pair:21 mass:21 mline:13 part:22 report:23 random:25 repeated:45 mixed:18" PIN_FLOOR_16=180 BREAK_FLOOR_16=2908
LOOP_FLOORS_24="parked:17 pair:18 mass:18 mline:13 part:18 report:18 random:17 repeated:36 mixed:16" PIN_FLOOR_24=147 BREAK_FLOOR_24=2689
LOOP_FLOORS_32="parked:12 pair:14 mass:13 mline:12 part:11 report:14 random:13 repeated:31 mixed:14" PIN_FLOOR_32=115 BREAK_FLOOR_32=2517
LOOP_FLOORS_64="parked:4 pair:5 mass:5 mline:5 part:6 report:7 random:5 repeated:12 mixed:8" PIN_FLOOR_64=49 BREAK_FLOOR_64=2301
# plan_frame.md 3.0b: the framed EMIT ask's (frame_row, stream) cells and the
# frame part's classes, each at the measured count less ~10% (seed 20261022,
# 1500 sites: E-func/none 233, E-func/restart 38, E-stmt/none 355,
# E-stmt/restart 257, E-find/restart 1219, E-find/shift 131, E-generic/restart
# 567; fn 54, pair 409, hors 131, libc 684, walk 126, method 1607; table 61,
# noffer 4642 (a stated hook with no offer: OWN), below 40 (the stop below a
# TABLE plan position), stop_own 1264, af_walk 24 (row AF's population: B-walk
# sites whose stop marker is read). The impossible cells (MASK anywhere, SHIFT
# off E-find, E-generic off RESTART, E-func/E-stmt off RESTART/NONE, NONE not
# exactly ARM) are the generator's own failures, never a floor. meet 2 (lane partd2,
# 2026-11-13: offers withheld where overlapping spans' meet is not the
# offering span's own set, so the position tests OWN; the merge of R-38 Part D
# with 3.0b first generated one, site 878) keeps its measure.
FRAME_CELL_FLOORS="E-func/none:210 E-func/restart:34 E-stmt/none:320 E-stmt/restart:231 E-find/restart:1097 E-find/shift:118 E-generic/restart:510"
# the TRACED pass's window defines per Table E row (G2W_TRACE=1; measured
# E-func 542, E-stmt 1227, E-find 2702, E-generic 1135), less ~10%: the
# agreement holds over each frame's sites, never over nothing
TRACED_FLOORS="E-func:487 E-stmt:1104 E-find:2431 E-generic:1021"
# R-62 (walk_table.md "Tests"; lane r62build, 2026-12-27): THE
# WALK-TABLE SITES (G2W_WT_SITES, 400, from their own stream after the wide REPORT
# ones, so every site before them is unchanged). The generator holds EVERY E-find walk
# site to B-walk-table's condition by G2's own count of the stop's written compares
# (a fail() per site: the table and its own cursor iff no offer, 6 or more, no deny;
# the table's bytes the stop's set). Measured (the Mac, seed 20261022, 1500 sites):
# fired 104, kept_below 170 (3 to 5 compares: B-walk's text), offered 35 (6 or more,
# the set offered: B-walk's C-table), denied 11, c5 kept 57, c6 fired 42, the stop
# below the candidate 104 sites by another route (neg_other 15, neg_frame 89); each
# floor the measure less ~10%. neg_walk is held at EXACTLY 0: T-FIND's R7w needs
# span 0 (finder.c set_facts: a set stop below the candidate has none), so no walk,
# and no B-walk-table text, has a stop below 0; a walk there is a new reach of the
# row's `K - d` text and goes red here until its cells are counted (r387 condition 1).
# WHICH SITES EACH COUNTER COUNTS (review r397 CHECKS-5): fired, kept_below, kept_above,
# offered, denied and the cK cells count E-find walk sites of EVERY stream (c1 0/62 is
# another stream's); neg_walk, neg_other and neg_frame count the walk-table stream's sites
# alone, and only where the reference's stop is below the candidate.
WT_FLOORS="fired:93 kept_below:153 offered:31 denied:9 neg_other:13 neg_frame:80"
WT_CELL_FLOORS="c5:1:51 c6:0:37"
FRAME_CLASS_FLOORS="fn:48 pair:368 hors:118 libc:615 walk:113 method:1446 table:55 noffer:4178 meet:2 below:36 stop_own:1138 af_walk:21"
# R-38 K38-2 PLAN (e) (EMIT-3 of code review 2026-11-10 r2 k382a; lane k382, 2026-11-11): 200
# IN-RUN sites appended from their own stream (G2W_K3_SITES; the 2700 before them unchanged),
# three in four on an art carrying the lever run-tie-left. Under the lever, the reference's own
# census of the in-run stop's branches: a candidate outside the run decision's own competing
# with R's stop at no greater mass (and winning), and a meet that moves R's stop (measured
# lever 159 set 60 set_won 15 meet 67), each floor the measure less ~10%.
INRUN_FLOORS="lever:143 set:54 set_won:13 meet:60"
# the --reach probe's floor on the in-run sites the filter decides (measured 43 of 200, less ~10%)
REACH_DECISIVE_FLOOR=38

# THE PLANTS: id, then FILE@@FROM@@TO (FILE under memfn/src; FROM replaced
# by TO, `\n` a newline, `\&` an ampersand). Each must make the run red.
# Ids from the kit's S1400-S1429 (R-29): S1400-S1407 were wsc1's WSC1-P1..P8; S1544
# (code review r2, lane s3pair; minted as S1540, renumbered by review r94 GF-2, lane
# plantfix2: S1540 is the mech registry's tests/mech/sabotages/S1540_cmp13_align_entry_skipped.sh),
# S1541-S1543 (the S3 final review, lane s3fix) and S1549 (the span_pick 1e review, lane
# sp1efix) are in the kit's RUNNER-PLANT RANGE S1541-S1559 (main's ledger records it and
# never allocates in it; S1540 is main's: lane plantfix2's ruling R-1, 2026-11-24).
plant_spec() {
    case "$1" in
    S1400) # the edge guard dropped: a non-core position below the candidate read inside [0, F)
        # (re-aimed at D172 S3: the guard moved into wf_pos_test, which the floor and E-find share)
        echo 'window_text.c@@        kb_printf(t, "(%s >= %s + %d \&\& ", rc->C, rc->FL, -d);\n        rc->used |= PARAM_FL;@@        kb_printf(t, "(");' ;;
    S1401) # C-run merging singletons: positions one-position spans cover grouped into one compare
        echo 'window_verify.c@@                join = !p->one_pos \&\& !q->one_pos \&\&@@                join =' ;;
    S1402) # the MARGIN's direction flipped
        echo 'window_margin.c@@    return l < r || (l == r \&\& kit_tie_reseeds(T_MARGIN));@@    return l > r || (l == r \&\& kit_tie_reseeds(T_MARGIN));' ;;
    S1403) # a tie flipped: A-mass at a set position to the HIGHER offset
        echo 'kit_pick.c@@    [T_MASS_SET]     = { "A-mass at a set position", TIE_LOWER,@@    [T_MASS_SET]     = { "A-mass at a set position", TIE_HIGHER,' ;;
    S1404) # a core position read as outside the core: the plan's LAST tested position
        # (the hoisted bound's upper end; a core position inside the bound is
        # tested by the bound, so a per-position plant there is equivalent)
        echo 'window_plan.c@@        w->core[i] = (uint8_t)rd_core(d, p);@@        w->core[i] = (uint8_t)(rd_core(d, p) \&\& i + 1 < n);' ;;
    S1405) # an empty meet inside a core not sent to the floor row
        # (re-anchored at span_pick 1d's cands, the one candidate builder: A-empty's fact is set there)
        echo 'window_cands.c@@        m->any_empty |= p->core \&\& !kit_pos_count(p->set);@@        m->any_empty |= 0;' ;;
    S1406) # C-pin splitting the stretch: the pinned positions not one compare
        echo 'window_verify.c@@                join = in_pinned(d, o) \&\& in_pinned(d, o - 1);@@                join = 0;' ;;
    S1407) # an untested offset claimed: the class proves one past each tested position
        # RE-ANCHORED 2026-11-16 (lane span4k, MF_CLASS_V 11): the class's rows are the caller's
        # storage `rows`, proof_n of them
        echo 'window_plan.c@@        for (unsigned x = 0; x < 32; x++) rows[d - MF_PROOF_LO][x] \&= w->set[i][x];@@        for (unsigned x = 0; x < 32; x++) rows[d - MF_PROOF_LO][x] \&= w->set[i][x];\n        if (d + 1 - MF_PROOF_LO < (int32_t)out->proof_n) for (unsigned x = 0; x < 32; x++) rows[d + 1 - MF_PROOF_LO][x] \&= w->set[i][x];' ;;
    S1409) # two spans of R's shape in one alternative not refused (the F-8 ruling: R is unique)
        echo 'window_check.c@@        if (nrun > 1)\n            return "an alternative states two verify-NO spans@@        if (0)\n            return "an alternative states two verify-NO spans' ;;
        # RE-ANCHORED 2026-11-13 (lane partd, R-38 Part D [r3pd FIX-9]): R is identified by ROLE
        # (verify NO, two or more positions), the refusal's words name it
    # R-38 Part D (lane partd; part_d.md rev 4 §5.1 D2, §5.1.1 [r3pd FIX-9], [r2pd P13d]):
    S3116) # p8: `run_shaped` restored for verify-NO spans: R must be all spelled
        # positions, so an R holding a wide position loses its member (DECIDE)
        echo 'window_cands.c@@        if (run_role(&alt->spans[i])) m->run = (int)i;@@        if (run_role(&alt->spans[i]) && ({ int ok_ = 1; for (unsigned j_ = 0; j_ < alt->spans[i].len; j_++) ok_ &= kit_pos_spelled(alt->spans[i].set[j_]); ok_; })) m->run = (int)i;   /* SABOTAGE S3116 */' ;;
    S3117) # p16: merge takes the verify-YES pinned span as the member before R
        # (R's role lost to the YES span): DECIDE reds where both are stated
        echo 'window_cands.c@@        if (run_role(&alt->spans[i])) m->run = (int)i;\n    for (unsigned i = 0; i < alt->nspan && m->run < 0; i++)\n        if (pinned_yes(&alt->spans[i])) m->run = (int)i;@@        if (pinned_yes(&alt->spans[i])) m->run = (int)i;   /* SABOTAGE S3117 */\n    for (unsigned i = 0; i < alt->nspan && m->run < 0; i++)\n        if (run_role(&alt->spans[i])) m->run = (int)i;' ;;
    S3118) # the verify-YES pinned span's uniqueness rule dropped: an alternative
        # stating two spelled verify-YES spans is decided (the two-runs control)
        echo 'window_check.c@@        if (nyes > 1)@@        if (0)   /* SABOTAGE S3118 */' ;;
    S1422) # D172 S3: E-find denied but rendering (`--memfn=no-window-search` ignored): the
        # control's REPORT site renders where it must be refused (window_site.md §5.2)
        # (re-anchored at code review r1 C17: E-find's id is spelled once, WF_FIND_ID)
        echo 'window_frame.c@@    [E_FIND]    = { e_find_holds,    \&wf_find_ct,  WF_FIND_ID },@@    [E_FIND]    = { e_find_holds,    \&wf_find_ct,  NULL },' ;;
    S1423) # D172 S3: D-hors's bound one short (job 581's own plant: `c + K > n` read
        # as `c + K - 1 > n`): the probe and the verify read s[n] (re-aimed at code review
        # r2 R2-7: the bound moved, verbatim but for its indent and `b`, into d_hors_head;
        # re-aimed at the S3 final review's HOUSE-7: d_hors_head writes the shared bound;
        # RE-AIMED 2026-11-24 (lane plantfix, FUW-12): d4b25d950 stored the probed index once,
        # `int ih = w->hix;`, kept in FROM because find_head holds the same bound line)
        echo 'window_find.c@@    int ih = w->hix;\n    kb_printf(b, "if (!(%s)) break; ", bound);@@    int ih = w->hix;\n    kb_printf(b, "if (%s + %d > %s) break; ", rc->C, w->chi, rc->N);' ;;
    # code review r1 C13 (S1424 was the S3 review's fix C plant, withdrawn with it: not reused)
    S1425) # code review r1 C13: D-hors's shift VALUE one too far (sh[b] + 1): a candidate
        # the window's last byte admits is skipped
        echo 'window_efind.c@@        sh[b] = (uint8_t)t;@@        sh[b] = (uint8_t)(t + 1);' ;;
    S1426) # code review r1 C13: C-run's mask word dropped: a cube stretch compared as its
        # lower bytes (an exact compare), so a candidate holding an upper member fails
        # (re-aimed at code review r2 R2-7: the term building moved into build_runs)
        echo 'window_efind.c@@        t->mask = exact ? NULL : mask;@@        t->mask = NULL;' ;;
    S1427) # code review r1 C13: the walk's set short one entry (B-walk tests the stop's set
        # less its highest member, a set of two or more), so a candidate whose stop byte is
        # that member is walked past
        echo 'window_find.c@@    if (wf_member(rc, b, (unsigned)rc->w->stop_ix)) return -1;@@    { uint8_t t[32]; memcpy(t, rc->w->set[rc->w->stop_ix], 32); for (unsigned x = 256; x-- > 0 \&\& kit_pos_count(t) > 1;) if (kit_pos_in(t, x)) { t[x >> 3] \&= (uint8_t)~(1u << (x \& 7)); break; } kb by; kb_init(\&by, rc->art->a); kb_printf(\&by, "%s[%s]", rc->S, p); kit_set_test(b, t, by.p); }' ;;
    S1428) # code review r1 C13: Table B's PAIR in the loop (B-pair) with one stream dropped:
        # both streams search the stop's first byte (re-aimed at code review r2 R2-6: B-pair's
        # members, handed to the shared renderer)
        echo 'window_find.c@@    kit_pos_two(w->set[w->stop_ix], m);@@    kit_pos_two(w->set[w->stop_ix], m); m[1] = m[0];' ;;
    S1429) # code review r1 C13: PAIR through the offset-skip function (B-fn; fn-pair's body,
        # the native sites' too) with its second stream searching the first member
        # (re-aimed at code review r2 R2-6: fn-pair's members, handed to the shared renderer)
        echo 'ofsskip.c@@    const int m[2] = { a, b };@@    const int m[2] = { a, a };' ;;
    S1544) # code review r2 R2-6: THE SHARED two-stream renderer (ofs_pair_text) searches its
        # first byte in both streams: B-pair and fn-pair (B-fn, native) both lose a byte
        # (re-aimed at the S3 final review's EMIT-1: the renderer's members, at its entry)
        echo 'ofsskip.c@@void ofs_pair_text(kb *o, const ofs_pair *t, const int m[2], int k)\n{@@void ofs_pair_text(kb *o, const ofs_pair *t, const int m2[2], int k)\n{\n    const int m[2] = { m2[0], m2[0] };' ;;
    S1541) # the S3 final review's EMIT-1: a stream's bounded look-ahead that comes up empty
        # sets its frontier one PAST its end, so a byte sitting exactly there is skipped
        # (the long subjects' clusters straddle the first two look-aheads' ends)
        echo 'ofsskip.c@@} else { %s = %s; %s += %s; }%s"@@} else { %s = %s + 1; %s += %s; }%s"' ;;
    S1542) # the S3 final review's CHECK-2: D-hors's `whi >= 0` scope dropped, so D-hors
        # renders a window wholly below the candidate (the below-window sites; the
        # generator's D-hors scope census goes red). Re-aimed at span_pick 1e (lane
        # sp1e): D-hors's predicate left window.c's Table D for finder.c's hors_facts
        echo 'finder.c@@    if (!st->hw || st->whi - st->wlo < 1 || st->whi < 0) return;@@    if (!st->hw || st->whi - st->wlo < 1) return;' ;;
    S1543) # the S3 final review's EMIT-3: E-find's RAISE dropped (no expression floor):
        # with the test's lower half hoisted into it, a core position below the
        # candidate is read below the subject (layout L's guard page)
        echo 'window_find.c@@    } else {\n        kb_printf(b, "if (%s < %d) %s = %d; ", rc->C, -w->clo, rc->C, -w->clo);\n    }@@    } else {\n    }' ;;
    S1410) # a full-set position tested: C-bound-yes keeps a verify-YES position whose meet is every byte
        # (the kit manager's wsc3 ruling 1: such a position is the bound alone)
        # (re-anchored at span_pick 1d, which made C-bound an applied step: bound_by; the
        # plant drops the verify-YES case, C-bound-floor still drops its own)
        echo 'window_verify.c@@        if (kit_pos_full(yes ? p->yset : rd_set(d, p))) plan_drop(d, d->poff[i]);@@        if (!yes \&\& kit_pos_full(rd_set(d, p))) plan_drop(d, d->poff[i]);' ;;
    S1549) # the sp1e review's F1: D-hors's `core` contract the opposite (CM(NOCORE)), the
        # contract fd_find's gate_in now reaches (it states the window family's facts): D-hors
        # refuses every E-find stop, whose core the alternative states, so no site resumes by
        # the shift table (the generator's hors census goes red)
        echo 'finder.c@@        MF_ANY, CM(CORED))@@        MF_ANY, CM(NOCORE))' ;;
    S3089) # plan_frame.md 3.0b (X): the reply writes MASK for one frame (E-generic): G2's
        # impossible-cell assertion (MASK 0 anywhere) is red, so the tally reads the field
        echo 'window_ask.c@@    out->stream = fp->stream;@@    out->stream = fp->erow == E_GENERIC ? MF_WSTREAM_MASK : fp->stream;' ;;
    S3090) # 3.0b (Y): E-find's method reported R7w for a PAIR pick: the ids resolve, the bytes
        # are SAME, and G2's class (method's row picks WALK, the text's two memchr frontiers) is red
        echo 'window_ask.c@@        if (r == E_FIND) fp->method = fx->brow;@@        if (r == E_FIND) fp->method = fx->pick == FF_PAIR ? "R7w" : fx->brow;' ;;
    S3091) # 3.0b (Z): fused left NO on B-fn: G2's class (the text calls _ofsskip) is red
        echo 'window_ask.c@@        fp->fused = MF_WFUSED_FN;\n        fp->search = wsearch_of(fx->fused->search);@@        fp->fused = MF_WFUSED_NO;\n        fp->search = wsearch_of(fx->fused->search);' ;;
    S3092) # 3.0b (AA): frame_row swapped E-find <-> E-generic on REPORT sites: G2's reply-id class
        # is red first (`FAIL: site N: reply id: method's emptiness ...`, run 2026-11-24, review r94
        # CA-7); form class may co-fire on the same site, but the runner prints only the first FAIL
        # RE-ANCHORED 2026-11-16 (lane span4k, MF_SITE_ABI 30): reply_frame writes the caller's rows
        # and returns a verdict, so the swap rides the answered branch
        # RE-AIMED 2026-11-24 (lane plantfix, FUW-12): 4d00fccfe (span4kfix SEAM-1) wrote the
        # answered branch as statements, reply_frame then rc = 0; the swap follows them
        echo 'window_ask.c@@            reply_frame(fp, out, rows);\n            rc = 0;@@            reply_frame(fp, out, rows);\n            rc = 0;\n            if (site->site_kind == MF_SK_REPORT \&\& (r == E_FIND || r == E_GENERIC)) snprintf(out->frame_row, sizeof out->frame_row, "%s", r == E_FIND ? "E-generic" : "E-find");' ;;
    S3093) # 3.0b (AB): plan_test always OWN: G2's table_name population (the hook's own marker
        # g2w_t<id>_<ref>[ matched by offset) is red
        echo 'window_ask.c@@            if (w->off[k] == d->poff[i]) fp->plan_test[i] = test_of(w, k);@@            if (w->off[k] == d->poff[i]) fp->plan_test[i] = MF_WTEST_OWN;' ;;
    S3096) # 3.0b (AF): stop_test always OWN while plan_test is right: red on G2's B-walk sites
        # whose stop alone is offered (the counted af_walk population). Re-aimed (lane d27fix):
        # the stop's kind is C-table's alone, written out, no longer test_of's
        echo 'window_ask.c@@        fp->stop_test = w->table[w->stop_ix] ? MF_WTEST_TABLE : MF_WTEST_OWN;@@        fp->stop_test = MF_WTEST_OWN;' ;;
    S3084) # 3.0b (J): a reply's method filled from search's spelling: the id-resolution check
        # (method names a FIND row whose pick is search) is red
        echo 'window_ask.c@@    snprintf(out->method, sizeof out->method, "%s", fp->method ? fp->method : "");@@    snprintf(out->method, sizeof out->method, "%s", fp->method \&\& *fp->method ? (const char *[]){ "", "LIBC", "LIBC_BACK", "WALK", "PAIR", "HORS" }[fp->search] : "");' ;;
    S2987) # plan_frame.md 3.0a (L): S-restart's text resumes C += 2, so E-find (every non-HORS,
        # non-B-fn site: B-fn is fused, its function's own loop) and the floor (it reads its
        # stream row) skip candidates; the plant is the shared text, so both S-restart rows carry it
        echo 'window_text.c@@    kb_printf(b, "%s++", rc->C);@@    kb_printf(b, "%s += 2", rc->C);' ;;
    S2989) # plan_frame.md 3.0a (N): E-generic's S-restart stream renderer row deleted (keys
        # none; E-find's row stays): the floor has no stream and every floor site is refused
        echo 'window_ren.c@@{ { E_GENERIC, WF_ST_RESTART, "S-restart", NULL }@@{ { E_GENERIC, 0, "S-restart", NULL }' ;;
    S2991) # plan_frame.md 3.0a (P): B-pair's loop-state slot emptied: the frontiers are
        # undeclared, so every B-pair site's text fails to compile (the pair census)
        echo 'window_find.c@@    ofs_pair_decl(b, \&t);@@    (void)t;' ;;
    S2986) # plan_frame.md 3.0a (K): the support table's SHIFT cell for HORS removed: Table S
        # answers ST-none for HORS on E-find, the renderable set drops it and T-FIND never
        # picks it (the hors census falls below its floor; no dense window gets a D-hors table)
        echo 'window_ren.c@@    { "HORS",      FF_HORS,      WF_ST_SHIFT,@@    { "HORS",      FF_HORS,      0,' ;;
    S3040) # R-38 K38-2 PLAN (e) (EMIT-3 of code review 2026-11-10 r2 k382a): the in-run stop
        # OVERRIDES a set candidate: where R has one, it is the stop, so a set position cheaper
        # than every position of R loses (the in-run sites' `set` witnesses)
        echo 'window_stop.c@@    m->has_stop = 1;\n    m->stop = best.key;\n}\n\nstatic int a_floor_holds@@    m->has_stop = 1;\n    m->stop = rs != INT32_MIN ? rs : best.key;\n}\n\nstatic int a_floor_holds' ;;
    S3041) # R-38 K38-2 PLAN (e): the in-run order reads R's OWN stated sets, not the meet C-meet
        # left at each offset, so a position a set span narrows is not R's stop (the in-run
        # sites' `meet` witnesses)
        echo 'window_stop.c@@        const wf_pos *p0 = \&m->p[r->start - WF_LO];\n        kit_run_reply rr = KIT_RUN_NONE;@@        const wf_pos *p00 = \&m->p[r->start - WF_LO];\n        static wf_pos pl[MF_WSPAN_POS];\n        for (unsigned j = 0; j < r->len; j++) { pl[j] = p00[j]; memcpy(pl[j].set, r->set[j], 32); }\n        const wf_pos *p0 = pl;\n        kit_run_reply rr = KIT_RUN_NONE;' ;;
    S3012) # R-38 K38-2a FAM-5 (lane k382afix; MOVED HERE from run_g2_pres.sh by lane s3012fix,
        # 2026-11-24, triage s3012tri_report.md): a_mass_choose's in-run filter deleted, so inside
        # a verify-YES run the stop reads T_MASS_STRETCH directly, not the run decision's. Since
        # [RUN-POS-SET] stage 3 (kit d5f9da41b) the presence family never calls a_mass_choose; the
        # window family's IN-RUN sites do: their DECIDE reds (plant_expect). The twin of
        # tests/mech/sabotages/S3012 (arm g2win), the same edit and the same detector.
        echo 'window_stop.c@@        if (r \&\& p->stretch \&\& o >= r->start \&\& o < r->start + r->len \&\& o != rs)\n            continue;                   /* inside R: the run decision'"'"'s one */@@        (void)o; (void)rs;' ;;
    *) return 1 ;;
    esac
}
# plant_expect ID: the FAIL-line patterns (each grep -E, each required, `;` between them)
# naming the check the plant is FOR; empty: any FAIL line of the run reds it. A plant red
# only by something else is RED BUT NOT BY ITS DETECTOR, which is not a pass.
plant_expect() {
    case "$1" in
    S3012) echo '^FAIL: site inrun#[0-9]+ DECIDE: ' ;;
    *) echo '' ;;
    esac
}
PLANTS="S1400 S1401 S1402 S1403 S1404 S1405 S1406 S1407 S1409 S1410 S1422 S1423 S1425 S1426 S1427 S1428 S1429 S1544 S1541 S1542 S1543 S1549 S2986 S2987 S2989 S2991 S3040 S3041 S3084 S3089 S3090 S3091 S3092 S3093 S3096 S3116 S3117 S3118 S3012"
# PLANT_TWINS: the PLANTS ids that are the same plant as a tests/mech/sabotages row of
# that id; any other shared id is a collision. An EXPLICIT literal id list, never an
# expansion: the plant pass refuses any other spelling, holds each twin's edit equal to its
# row's, and holds this runner among the arms its row's SAB_SUITES run (lane s3012fix).
PLANT_TWINS="S3012"
# plant_edits ID: EDITS=(the plant's FILE@@FROM@@TO edit, one), or 1 if no plant ID.
# THE ONE APPLIER (tests/lib/plants.py, dialect `win`) decodes and applies it for
# --plant/--plants, and checks it for --plant-check (lane plantfix: FUW-12's class).
plant_edits() { local s; s="$(plant_spec "$1")" || return 1; EDITS=("$s"); }
# --plant-check [check|dump]: every plant in PLANTS run through the applier's loop over an
# in-memory copy of today's memfn/src (check), or decoded (dump), never applied or built,
# no work directory (scripts/m6read_check_sab_anchors.py's plant pass runs both)
if [ "${1:-}" = "--plant-check" ]; then
    case "${2:-check}" in check|dump) ;; *) echo "--plant-check [check|dump]" >&2; exit 2 ;; esac
    args=()
    for id in $PLANTS; do
        if plant_edits "$id"; then args+=(--plant "$id" 1 "${EDITS[@]}"); else args+=(--plant "$id" 0); fi
    done
    exec python3 -I "$ROOT/tests/lib/plants.py" "${2:-check}" win "$ROOT/memfn/src" "$ROOT/memfn/tests/run_g2_win.sh" \
        --labels <(declare -f plant_spec) --twins "$PLANT_TWINS" -- "${args[@]}"
fi
. "$ROOT/tests/lib/keep_tmpdir.sh"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/g2win.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

fail_setup() { echo "FAIL: $1"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1; }

# kit_objs SRCDIR OUTDIR: every kit source compiled into OUTDIR.
kit_objs() {
    local src="$1" out="$2"
    mkdir -p "$out"
    local n=0
    for s in "$src"/*.c; do
        "$CC" -std=gnu11 -O1 ${G2W_TRACE:+-DMF_TRACE} -I"$ROOT/memfn/include" \
            -c -o "$out/$(basename "${s%.c}").o" "$s" || return 1
        n=$((n + 1))
    done
    pop_pin kit_src_c "$n" || return 1    # the kit's .c population, EXACT (a plant copy holds the same files)
}

# one_run TAG KIT...: generate against KIT (an archive or objects), build the
# driver plain (and ASan+UBSan unless G2W_NOASAN), run. Logs in $WORK/TAG.*.
one_run() {
    local tag="$1"; shift
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$ROOT/memfn/include" -I"$G2" \
        "$G2/g2_win_gen.c" "$G2/g2_win_ref.c" "$@" -o "$WORK/$tag.gen" 2> "$WORK/$tag.genbuild" \
        || { echo "FAIL: $tag: the generator does not build"; head -20 "$WORK/$tag.genbuild"; return 1; }
    mkdir -p "$WORK/$tag.out"
    "$TIMEOUT_BIN" 600 "$WORK/$tag.gen" "$SEED" "$NSITES" "$WORK/$tag.out" > "$WORK/$tag.gen.log" 2>&1
    local rc1=$?
    # the kit's text compiles warning-free (the artifacts' -Wall -Wextra -Werror)
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$G2" "$G2/g2_win_run.c" "$G2/g2_win_ref.c" \
        "$WORK/$tag.out/g2w_sites.c" -o "$WORK/$tag.run" 2> "$WORK/$tag.runbuild" \
        || { echo "FAIL: $tag: the generated family does not compile warning-free"; head -20 "$WORK/$tag.runbuild"; return 1; }
    "$TIMEOUT_BIN" 900 "$WORK/$tag.run" > "$WORK/$tag.run.log" 2>&1
    local rc2=$?
    local rc3=0
    if [ -z "${G2W_NOASAN:-}" ]; then
        # -g1 (line tables, no locals): the long rows' 1024-position functions
        # cost -g's variable tracking ~100 s of compile (lane formsfixb, measured)
        "$CC" -std=gnu11 -O1 -g1 -fsanitize=address,undefined -fno-sanitize-recover=all \
            -I"$G2" "$G2/g2_win_run.c" "$G2/g2_win_ref.c" "$WORK/$tag.out/g2w_sites.c" \
            -o "$WORK/$tag.asan" 2> "$WORK/$tag.asanbuild" \
            || { echo "FAIL: $tag: the ASan+UBSan driver does not build"; return 1; }
        ASAN_OPTIONS=detect_leaks=0:handle_segv=0 "$TIMEOUT_BIN" 1800 "$WORK/$tag.asan" \
            > "$WORK/$tag.asan.log" 2>&1
        rc3=$?
    fi
    return $(( rc1 || rc2 || rc3 ))
}

counts() {   # counts LOG: "P F" from its checks lines
    local p f
    p=$(grep -m1 '^checks passed:' "$1" | grep -oE '[0-9]+')
    f=$(grep -m1 '^checks failed:' "$1" | grep -oE '[0-9]+')
    echo "${p:-x} ${f:-x}"
}

if [ "${1:-}" = "--plant" ] || [ "${1:-}" = "--plants" ]; then
    ids="${2:-}"
    [ "$1" = "--plants" ] && ids="$PLANTS"
    [ -n "$ids" ] || fail_setup "--plant needs an id ($PLANTS)"
    export G2W_NOASAN=1
    bad=0
    for id in $ids; do
        plant_edits "$id" || fail_setup "no plant $id"
        rm -rf "$WORK/src"; cp -r "$ROOT/memfn/src" "$WORK/src"
        python3 -I "$ROOT/tests/lib/plants.py" apply win "$WORK/src" -- "${EDITS[@]}" \
            || fail_setup "$id: the plant does not apply"
        kit_objs "$WORK/src" "$WORK/pk_$id" || fail_setup "$id: the planted kit does not compile"
        # a planted kit whose text no longer compiles warning-free is red too
        # (one_run says so on its own output; D172 S3: E-find declares F only
        # where its text reads it, so S1400's dropped read is a compile error)
        built=$(one_run "plant_$id" "$WORK/pk_$id"/*.o | grep -m1 '^FAIL')
        c="$(counts "$WORK/plant_$id.run.log" 2>/dev/null)"
        red=$(grep -h '^FAIL' "$WORK/plant_$id.gen.log" "$WORK/plant_$id.run.log" 2>/dev/null | head -1)
        [ -n "$red" ] || red="$built"
        # by its own detector: every plant_expect pattern among the FAIL lines
        byown=1 shown=""
        IFS=';' read -ra pats <<< "$(plant_expect "$id")"
        for pat in "${pats[@]}"; do
            [ -n "$pat" ] || continue
            m=$(grep -h -E -m1 -- "$pat" "$WORK/plant_$id.gen.log" "$WORK/plant_$id.run.log" 2>/dev/null | head -1)
            if [ -n "$m" ]; then shown="$m"; else byown=0; fi
        done
        if [ -n "$red" ] && [ "$byown" = 1 ]; then
            echo "PLANT $id RED   (driver passed failed: $c): ${shown:-$red}"
        elif [ -n "$red" ]; then
            echo "PLANT $id RED BUT NOT BY ITS DETECTOR ($(plant_expect "$id"); driver passed failed: $c): $red"
            bad=$((bad + 1))
        else
            echo "PLANT $id GREEN (NOT DETECTED; $c)"; bad=$((bad + 1))
        fi
    done
    [ "$bad" -eq 0 ]
    exit $?
fi

# --reach: the mech row S3012's witness probe (the clean tree's kit): the generator's
# in-run sites, where a verify-YES run's stop is the run decision's, rendered by the
# default build. Prints one REACH token; the generator alone, no driver.
if [ "${1:-}" = "--reach" ]; then
    [ -f "$LIB" ] || fail_setup "$LIB not built (make all first)"
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$ROOT/memfn/include" -I"$G2" \
        "$G2/g2_win_gen.c" "$G2/g2_win_ref.c" "$LIB" -o "$WORK/reach.gen" 2> "$WORK/reach.genbuild" \
        || { echo "the generator does not build"; exit 1; }
    mkdir -p "$WORK/reach.out"
    "$TIMEOUT_BIN" 300 "$WORK/reach.gen" "$SEED" "$NSITES" "$WORK/reach.out" > "$WORK/reach.gen.log" 2>&1 \
        || { echo "the generator failed"; exit 1; }
    # MEASURED, not requested (reviews 2026-11-15 r1 posts2 PLANTS-1, r3 fixposts2 CHECKS-1): the in-run
    # sites the generator rendered, how many of them the in-run filter DECIDES (the reference's
    # scan without the filter picks another stop), and how many the library's stop agrees with
    # the reference on. The token prints only where the decisive population holds its floor and
    # every rendered site agrees, so a clean tree prints it and a build that loses the filter
    # (S3012: agree falls below rendered) does not.
    r=$(grep -oE 'in-run rendered [0-9]+' "$WORK/reach.gen.log" | head -1 | grep -oE '[0-9]+$')
    f=$(grep -oE 'filter-decisive [0-9]+' "$WORK/reach.gen.log" | head -1 | grep -oE '[0-9]+$')
    m=$(grep -oE 'stop agreeing with the reference [0-9]+' "$WORK/reach.gen.log" | head -1 | grep -oE '[0-9]+$')
    echo "reach: rendered=${r:-0} decisive=${f:-0} agree=${m:-0}" >&2
    [ "${r:-0}" -ge 100 ] && [ "${f:-0}" -ge "$REACH_DECISIVE_FLOOR" ] && [ "${m:-0}" -eq "${r:-0}" ] \
        && echo "REACH-G2W-INRUN rendered=$r decisive=$f agree=$m"
    # S4662 (R-55 LC-1a): the token rests on S4662's OWN witness, the `ctx_exact` case's refusal
    # by wf_old_fields (review r256 F5): the other cases' refusals and the FAIL text never print it
    grep -q '^G2WCTX refused ctx_exact: ' "$WORK/reach.gen.log" && echo "REACH-G2W-CTX-OLDFIELDS"
    # S4665 (review r256 F3): the `preds[]` cases' refusals by wf_old_fields' preds[] rule
    grep -q '^G2WCTX refused preds\[\]\.ctx_exact: ' "$WORK/reach.gen.log" && echo "REACH-G2W-CTX-PREDS"
    exit 0
fi

# --- SECTION V: G2-V, the vector span (block_span.md rev 4.2 §10.2; R-47 U4, lane
# bsu4g): memfn/tests/g2_vspan.py's UNIT (every V rendering of a generated set x k space
# at the host family's target, x86-64-v3 or armv8-a (NEON V N3), its selector driven on windows flush against a PROT_NONE page at each
# end, against python re over the class the test writes) and WHOLE (pcrec's artifacts,
# SIMD-off and that target, widths 32 and 4095, find-all over the cards' regimes and the
# near-miss staircases, subjects flush against a PROT_NONE page at each end, against
# python re; V sites counted by §10.1's k source). Its floors are literals in that file.
# The traced pass (G2W_TRACE) skips it: the plain pass runs it once.
v_section() {
    local vw="$WORK/vsec" p f
    mkdir -p "$vw"
    if [ ! -x "$ROOT/build/pcrec" ]; then note "section V: $ROOT/build/pcrec not built (make all first)"; return; fi
    CC="$CC" "$TIMEOUT_BIN" 1800 python3 -I "$ROOT/memfn/tests/g2_vspan.py" both --root "$ROOT" --lib "$LIB" \
        --work "$vw" > "$WORK/vsec.log" 2>&1
    grep -h '^FAIL\|^G2V\|^SKIPPED' "$WORK/vsec.log" | head -40
    read -r p f < <(counts "$WORK/vsec.log")
    if [ "$p" = x ] || [ "$f" = x ]; then note "section V printed no counts ($(tail -3 "$WORK/vsec.log" | tr '\n' ' '))"
    else tp=$((tp + p)); tf=$((tf + f)); fi
}
# --- SECTION WV: G2-WV, the walk form's level bodies at both layers (walk_vector.md rev
# 4.1 §5.2 U3, §6; R-64 U3, lane r64u3): memfn/tests/run_g2_wv.py, a generated stop-set x
# offset space through pcrec's artifacts at -fno-memfn-simd and at each of the host family's
# targets (arm64: armv8-a, q16; amd64: x86-64, w16, and x86-64-v3, w32 over w16), each
# artifact's own macro expanded in a wrapper, every (n, c) in three guard layouts, against
# the walk's contract over python re's reading of the class the test writes. Floors are
# literals in that file. G2WV_ROSETTA=1 on an arm64 Mac also runs the two x86 targets
# under Rosetta with clang -target (a reading; the amd64 cloud is the verdict for x86).
wv_section() {
    local ww="$WORK/wvsec" p f t fam
    mkdir -p "$ww"
    if [ ! -x "$ROOT/build/pcrec" ]; then note "section WV: $ROOT/build/pcrec not built (make all first)"; return; fi
    case "$(uname -m)" in arm64|aarch64) fam=arm64 ;; *) fam=amd64 ;; esac
    local runs=()
    if [ $fam = arm64 ]; then runs=("armv8-a|$CC|-O2|")
        [ -n "${G2WV_ROSETTA:-}" ] && runs+=("x86-64|clang|-target x86_64-apple-darwin -march=x86-64 -O2|arch -x86_64" \
                                              "x86-64-v3|clang|-target x86_64-apple-darwin -march=x86-64-v3 -O2|arch -x86_64")
    else runs=("x86-64|$CC|-O2 -march=x86-64|" "x86-64-v3|$CC|-O2 -march=x86-64-v3|"); fi
    for r in "${runs[@]}"; do
        IFS='|' read -r t cc cf pre <<< "$r"
        "$TIMEOUT_BIN" 2400 python3 -I "$ROOT/memfn/tests/run_g2_wv.py" --root "$ROOT" --work "$ww/$t" \
            --target "$t" --cc "$cc" --cflags="$cf" --run-prefix="$pre" > "$ww/$t.log" 2>&1
        grep -h '^FAIL\|^G2-WV\|^LISTED' "$ww/$t.log" | head -40
        read -r p f < <(counts "$ww/$t.log")
        if [ "$p" = x ] || [ "$f" = x ]; then note "section WV ($t) printed no counts ($(tail -3 "$ww/$t.log" | tr '\n' ' '))"
        else tp=$((tp + p)); tf=$((tf + f)); fi
    done
}
if [ "${1:-}" = "--wv" ]; then
    tp=0 tf=0
    note() { tf=$((tf + 1)); echo "FAIL: $1"; }
    wv_section
    echo "checks passed: $tp"
    echo "checks failed: $tf"
    [ "$tf" -eq 0 ]
    exit $?
fi
if [ "${1:-}" = "--v" ]; then
    [ -f "$LIB" ] || fail_setup "$LIB not built (make all first)"
    tp=0 tf=0
    note() { tf=$((tf + 1)); echo "FAIL: $1"; }
    v_section
    echo "checks passed: $tp"
    echo "checks failed: $tf"
    [ "$tf" -eq 0 ]
    exit $?
fi

[ -f "$LIB" ] || fail_setup "$LIB not built (make all first)"
T_START=$(date +%s)
tp=0 tf=0
note() { tf=$((tf + 1)); echo "FAIL: $1"; }
one_run plain "$LIB"
grep -h '^FAIL' "$WORK/plain.gen.log" | head -20
grep -h '^g2_win_gen' "$WORK/plain.gen.log"
read -r p f < <(counts "$WORK/plain.run.log")
if [ "$p" = x ] || [ "$f" = x ]; then note "the driver printed no counts"; else tp=$((tp + p)); tf=$((tf + f)); fi
grep -h '^FAIL\|^G2W' "$WORK/plain.run.log" | head -40
gf=$(grep -h '^g2_win_gen failures:' "$WORK/plain.gen.log" | grep -oE '[0-9]+$')
if [ "${gf:-x}" != 0 ]; then note "the generator failed ${gf:-?} sites"; else tp=$((tp + 1)); fi
if [ -z "${G2W_NOASAN:-}" ]; then
    read -r p f < <(counts "$WORK/plain.asan.log")
    if [ "$p" = x ] || [ "$f" = x ]; then
        note "the ASan+UBSan driver printed no counts ($(grep -m1 'ERROR\|runtime error' "$WORK/plain.asan.log"))"
    else
        echo "ASan+UBSan driver: passed $p failed $f"
        tp=$((tp + p)); tf=$((tf + f))
        grep -h '^FAIL' "$WORK/plain.asan.log" | head -10
    fi
fi

# --- W1: the reference's planted defects must turn the driver red ----------
for k in 2 3 4 5; do
    "$TIMEOUT_BIN" 900 "$WORK/plain.run" --ref-defect "$k" > "$WORK/w1_$k.log" 2>&1
    if grep -q '^FAIL' "$WORK/w1_$k.log"; then
        tp=$((tp + 1)); echo "W1 ref-defect $k: red (as it must be)"
    else
        note "W1 ref-defect $k went undetected"
    fi
done

# --- the floors (K35) --------------------------------------------------------
val() { grep -h "^G2W $1" "$WORK/plain.run.log" | grep -oE "$2=[0-9]+" | head -1 | cut -d= -f2; }
floor() {   # floor LABEL GOT WANT
    if [ "${2:-0}" -ge "$3" ]; then tp=$((tp + 1)); else note "floor $1: ${2:-0} < $3"; fi
}
sites=$(grep -h '^G2W sites' "$WORK/plain.run.log" | awk '{print $3}')
floor sites "${sites:-0}" "$FLOOR_SITES"
ctl=$(grep -h '^g2_win_gen:' "$WORK/plain.gen.log" | grep -oE 'controls refused [0-9]+' | grep -oE '[0-9]+$')
floor controls "${ctl:-0}" "$FLOOR_CONTROLS"
# r37 H6: the lever controls held by EQUALITY (a deterministic table of 8; the floor above is met without them)
lv=$(grep -h '^g2_win_gen: lever controls' "$WORK/plain.gen.log" | head -1)
case "$lv" in
    "g2_win_gen: lever controls ok="[0-9]*" of "[0-9]*)
        lv_ok=${lv#*ok=}; lv_ok=${lv_ok%% *}; lv_n=${lv##* of }
        if [ "$lv_n" = 8 ] && [ "$lv_ok" = 8 ]; then tp=$((tp + 1)); else note "lever controls ok=$lv_ok of $lv_n (want 8 of 8)"; fi ;;
    *) note "lever controls: no 'lever controls ok=N of M' line in the generator's output" ;;
esac
qry=$(grep -h '^g2_win_gen:' "$WORK/plain.gen.log" | grep -oE 'queries agreeing [0-9]+' | grep -oE '[0-9]+$')
floor queries "${qry:-0}" "$FLOOR_QUERIES"
two=$(grep -h '^g2_win_gen:' "$WORK/plain.gen.log" | grep -oE 'two runs refused [0-9]+' | grep -oE '[0-9]+$')
floor two_runs "${two:-0}" "$FLOOR_TWO_RUNS"
# R-55 LC-1a + review r256 F3 (+ R1): wf_old_fields' presence-fact refusals, held by EQUALITY (a
# fixed table of 10: `pred`'s three, `preds[]`'s four, the site-level `pspans`, `head_max`, `pres_proof`;
# a line prints only where the case is refused by its own rule)
wc3=$(grep -c '^G2WCTX refused ' "$WORK/plain.gen.log")
if [ "$wc3" = 10 ]; then tp=$((tp + 1)); else note "LC-1a window presence-fact refusals: $wc3 of 10 (G2WCTX)"; fi
# R-70 / review r444 CODE-1: wf_check's own hit-stream refusal (window_check.c's kit_stream_check call), held by
# EQUALITY: its control renders (1 line) and the range and frame cases are refused by their own rules (2 lines)
ws1=$(grep -c '^G2WSTREAM control: ' "$WORK/plain.gen.log"); ws2=$(grep -c '^G2WSTREAM refused ' "$WORK/plain.gen.log")
if [ "$ws1" = 1 ] && [ "$ws2" = 2 ]; then tp=$((tp + 1)); else note "R-70 window hit-stream: control $ws1 of 1, refusals $ws2 of 2 (G2WSTREAM)"; fi
floor calls "$(grep -h '^G2W sites' "$WORK/plain.run.log" | awk '{print $5}')" "$FLOOR_CALLS"
floor hits "$(grep -h '^G2W sites' "$WORK/plain.run.log" | awk '{print $7}')" "$FLOOR_HITS"
for pf in $PATH_FLOORS; do floor "path ${pf%%:*}" "$(val paths "${pf%%:*}")" "${pf#*:}"; done
floor pinned "$(val paths pinned)" "$FLOOR_PINNED"
floor r_yes "$(val partd r_yes)" "$FLOOR_R_YES"
floor r_wide "$(val partd r_wide)" "$FLOOR_R_WIDE"
floor reseed_bit "$(val paths reseed_bit)" "$FLOOR_RESEED_BIT"
for mf in $MARGIN_FLOORS; do floor "margin ${mf%%:*}" "$(val margin "${mf%%:*}")" "${mf#*:}"; done
for tf_ in $TIE_FLOORS; do floor "tie ${tf_%%:*}" "$(val ties "${tf_%%:*}")" "${tf_#*:}"; done
for cf in $CELL_FLOORS; do floor "cell ${cf%%:*}" "$(val cells "${cf%%:*}")" "${cf#*:}"; done
for ff in $FORM_FLOORS; do floor "form ${ff%%:*}" "$(val forms "${ff%%:*}")" "${ff#*:}"; done
efv() { grep -h '^g2_win_gen: e-find' "$WORK/plain.gen.log" | grep -oE "$1 [0-9]+" | head -1 | grep -oE '[0-9]+$'; }
for ef in $EFIND_FLOORS; do floor "e-find ${ef%%:*}" "$(efv "${ef%%:*}")" "${ef#*:}"; done
floor "long pair" "$(val long pair)" "$FLOOR_LONG_PAIR"
fcv() { grep -h "^g2_win_gen: $1" "$WORK/plain.gen.log" | grep -oE " $2 [0-9]+" | head -1 | grep -oE '[0-9]+$'; }
for cf in $FRAME_CELL_FLOORS; do floor "frame cell ${cf%%:*}" "$(fcv cells "${cf%%:*}")" "${cf#*:}"; done
for cf in $FRAME_CLASS_FLOORS; do floor "frame class ${cf%%:*}" "$(fcv classes "${cf%%:*}")" "${cf#*:}"; done
for wf in $WT_FLOORS; do floor "walk-table ${wf%%:*}" "$(fcv walk-table "${wf%%:*}")" "${wf#*:}"; done
# a cell `cK F/K`: field 0 the sites fired at K written compares, 1 those kept
wtc() { grep -h '^g2_win_gen: walk-table' "$WORK/plain.gen.log" | grep -oE " $1 [0-9]+/[0-9]+" | head -1 | awk '{print $2}' | cut -d/ -f$(($2 + 1)); }
for wc_ in $WT_CELL_FLOORS; do
    c_=${wc_%%:*}; r_=${wc_#*:}
    floor "walk-table $c_ ${r_%%:*}" "$(wtc "$c_" "${r_%%:*}")" "${r_#*:}"
done
nw_=$(fcv walk-table neg_walk)
if [ "${nw_:-x}" = 0 ]; then tp=$((tp + 1)); else note "walk-table neg_walk: ${nw_:-unread}, not 0 (a walk with its stop below the candidate: B-walk-table's K - d text is reached, r387 condition 1)"; fi
if [ -n "${G2W_TRACE:-}" ]; then
    for tr in $TRACED_FLOORS; do
        floor "traced defines ${tr%%:*}" "$(grep -cE "^MFTRACE END table=wfE art=[0-9]+ site=[0-9]+ phase=define( [a-z_]+=[^ ]+)* chosen=${tr%%:*} " "$WORK/plain.gen.log")" "${tr#*:}"
    done
fi
for inf in $INRUN_FLOORS; do floor "inrun ${inf%%:*}" "$(val inrun "${inf%%:*}")" "${inf#*:}"; done
floor "planted sites" "$(val planted sites)" "$FLOOR_PLANTED"

# --- R-45's SPAN FORMS (r45_reply rev 6 §3 "Answers, controlled by G2"; review
# r35 F12, F13, F16, F17, F20) --------------------------------------------------
# The default pass above renders the shipped head (window.c WF_SPAN_HEAD) over the
# whole space AND the forms' streams (repeated-class, straddle, wide REPORT) and the
# long rows in three states (the head, the deny, the force): it LOOPS (H(64)'s own
# regime: stretches past offset 64, long rows of 500 and 1024 positions) and its
# driver runs ASan+UBSan, so the loops run sanitized (F20). Then ONE PASS PER FINITE
# GRID HEAD (G2W_HEADS, the cards' grid: 0 1 2 4 8 16 24 32 64; F13), the lever
# span-head=N on every art, the forms' streams and the long rows alone
# (G2W_FORMS_ONLY), the driver plain but at head 0 (L, the most loops) also
# ASan+UBSan. Per pass the generator holds every loop to G2's own reading (at or
# past the head, one WIDE core set over tested entries) and, where the form's
# skipped entry is known, EXACTLY (each loop's start and end: F14), and the driver
# breaks each stated stretch deterministically at its edges, the stop's sides, the
# head and a mixed stretch's class boundary (F16, F17). Counted per family and per
# head (K35), every pair floored: a family whose stretches stopped looping at a head
# is red.
lp() { grep -h '^g2_win_gen: loops' "$1" | grep -oE " $2=[0-9]+" | head -1 | cut -d= -f2; }
sl() { grep -h '^g2_win_gen: span loops' "$1" | grep -oE "$2=[0-9]+" | head -1 | cut -d= -f2; }
rv() { grep -h "^G2W $2" "$1" | grep -oE "$3=[0-9]+" | head -1 | cut -d= -f2; }
fam_floors() {   # fam_floors LOG LABEL "fam:N .."
    for lf in $3; do floor "$2 loops ${lf%%:*}" "$(lp "$1" "${lf%%:*}")" "${lf#*:}"; done
}
# the runtime record states which tree it covered: the twins as derived from the kit's bounds
grep -h '^g2_win_gen: twins' "$WORK/plain.gen.log" | sed 's/^g2_win_gen: /G2W /'
fam_floors "$WORK/plain.gen.log" "default" "$LOOP_FLOORS_DEF"
floor "default long rendered" "$(sl "$WORK/plain.gen.log" rendered)" "$FLOOR_LONG_RENDERED_DEF"
floor "default long looped" "$(sl "$WORK/plain.gen.log" looped)" "$FLOOR_LONG_LOOPED_DEF"
floor "default deny witnesses (no loop under no-span-loop)" "$(sl "$WORK/plain.gen.log" deny_witness)" "$FLOOR_DENY_WITNESS"
# r37 H5 + r38 J6: the default state's pins and the force's each COUNTED directly (never one derived from
# the other by subtraction), each floored, and held equal to the total (the table is deterministic).
dpin=$(sl "$WORK/plain.gen.log" pinned_def)
floor "default long pinned (default state)" "$dpin" "$FLOOR_LONG_PINNED_DEF"
floor "default long pinned (the force)" "$(sl "$WORK/plain.gen.log" pinned_force)" "$FLOOR_LONG_PINNED_FORCE"
# r39 K7: the equality is a function run on EVERY gen log (each head pass too): a head pass has one state
# (the default's), so its pinned_def must equal pinned and its pinned_force be 0; a one-token mislabel of the
# state test (st == 0 -> st == 2) reads pinned_def=0 there.
pin_eq() {   # pin_eq LOG LABEL
    local pt pd pf
    pt=$(sl "$1" pinned); pd=$(sl "$1" pinned_def); pf=$(sl "$1" pinned_force)
    if [ -n "$pt" ] && [ -n "$pd" ] && [ -n "$pf" ] && [ "$pt" = "$((pd + pf))" ]; then tp=$((tp + 1))
    else note "$2 long pinned: total ${pt:-?} != default ${pd:-?} + force ${pf:-?} (a pinned state counted twice or elsewhere)"; fi
}
pin_eq "$WORK/plain.gen.log" default
floor "default pinned sites" "$(sl "$WORK/plain.gen.log" pinned_sites)" "$FLOOR_PIN_SITES_DEF"
floor "default breaks" "$(rv "$WORK/plain.run.log" breaks breaks)" "$FLOOR_BREAKS_DEF"
floor "default class swaps" "$(rv "$WORK/plain.run.log" breaks swaps)" "$FLOOR_SWAPS_DEF"
floor "default long-row subjects" "$(rv "$WORK/plain.run.log" longrows subjects)" "$FLOOR_LONG_SUBJ_DEF"
# THE GRID, asserted (review r36 G13): this script's head list and the generator's RC_HEADS
# (the finite heads less 0) must equal cards.py's GRID, read from cards.py; a head added
# to one and not the others is r35 F13's class. G2W_HEADS may SUBSET the passes (a quick
# run); the lists asserted are the literal GRID_HEADS and the generator's source.
cards_grid=$(python3 -I - "$ROOT/memfn/tests/span_forms/cards.py" <<'PYEOF'
import re, sys
m = re.search(r'^GRID\s*=\s*\[([0-9, ]+)\]', open(sys.argv[1]).read(), re.M)
print(' '.join(x.strip() for x in m.group(1).split(',')) if m else '')
PYEOF
)
rc_grid=$(python3 -I - "$G2/g2_win_gen.c" <<'PYEOF'
import re, sys
m = re.search(r'RC_HEADS\[\]\s*=\s*\{([0-9, ]+)\}', open(sys.argv[1]).read())
print(' '.join(x.strip() for x in m.group(1).split(',')) if m else '')
PYEOF
)
if [ -z "$cards_grid" ] || [ "$cards_grid" != "$GRID_HEADS" ]; then
    note "the head grid: this script's GRID_HEADS ($GRID_HEADS) != cards.py's GRID (${cards_grid:-unread})"
else tp=$((tp + 1)); fi
if [ "$rc_grid" != "${GRID_HEADS#0 }" ]; then
    note "the head grid: g2_win_gen.c's RC_HEADS (${rc_grid:-unread}) != cards.py's GRID less 0 (${GRID_HEADS#0 })"
else tp=$((tp + 1)); fi
wr() { grep -h '^g2_win_gen: wide-report' "$1" | grep -oE "$2=[0-9]+" | head -1 | cut -d= -f2; }
echo "G2W wide-report rendered=$(wr "$WORK/plain.gen.log" rendered) past64=$(wr "$WORK/plain.gen.log" past64)"
floor "wide-report rendered" "$(wr "$WORK/plain.gen.log" rendered)" "$FLOOR_WR_RENDERED"
floor "wide-report past64" "$(wr "$WORK/plain.gen.log" past64)" "$FLOOR_WR_PAST64"
for h in ${G2W_HEADS:-$GRID_HEADS}; do
    t0=$(date +%s)
    if [ "$h" = 0 ] && [ -z "${G2W_NOASAN:-}" ]; then
        G2W_SPAN_HEAD="$h" G2W_FORMS_ONLY=1 one_run "head$h" "$LIB"
        read -r p f < <(counts "$WORK/head$h.asan.log")
        if [ "$p" = x ] || [ "$f" = x ]; then
            note "head $h: the ASan+UBSan driver printed no counts ($(grep -m1 'ERROR\|runtime error' "$WORK/head$h.asan.log"))"
        else tp=$((tp + p)); tf=$((tf + f)); grep -h '^FAIL' "$WORK/head$h.asan.log" | head -10; fi
    else
        G2W_SPAN_HEAD="$h" G2W_FORMS_ONLY=1 G2W_NOASAN=1 one_run "head$h" "$LIB"
    fi
    read -r p f < <(counts "$WORK/head$h.run.log")
    if [ "$p" = x ] || [ "$f" = x ]; then note "head $h: the driver printed no counts"; else tp=$((tp + p)); tf=$((tf + f)); fi
    grep -h '^FAIL' "$WORK/head$h.gen.log" "$WORK/head$h.run.log" | head -10
    gf=$(grep -h '^g2_win_gen failures:' "$WORK/head$h.gen.log" | grep -oE '[0-9]+$')
    if [ "${gf:-x}" != 0 ]; then note "head $h: the generator failed ${gf:-?} sites"; else tp=$((tp + 1)); fi
    grep -h '^g2_win_gen: loops\|^g2_win_gen: span loops' "$WORK/head$h.gen.log"
    grep -h '^G2W breaks\|^G2W longrows' "$WORK/head$h.run.log"
    fam_floors "$WORK/head$h.gen.log" "head $h" "$(eval echo "\${LOOP_FLOORS_$h:-}")"
    [ -n "$(eval echo "\${LOOP_FLOORS_$h:-}")" ] || note "head $h: no loop floors (every finite grid head is floored, F13)"
    floor "head $h pinned sites" "$(sl "$WORK/head$h.gen.log" pinned_sites)" "$(eval echo "\${PIN_FLOOR_$h:-1}")"
    floor "head $h long pinned" "$(sl "$WORK/head$h.gen.log" pinned)" "$FLOOR_LONG_PINNED_HEAD"
    floor "head $h long pinned (default state)" "$(sl "$WORK/head$h.gen.log" pinned_def)" "$FLOOR_LONG_PINNED_HEAD"
    pin_eq "$WORK/head$h.gen.log" "head $h"
    pf=$(sl "$WORK/head$h.gen.log" pinned_force)
    if [ "${pf:-x}" = 0 ]; then tp=$((tp + 1)); else note "head $h: ${pf:-?} pins counted as the force in a one-state pass"; fi
    floor "head $h breaks" "$(rv "$WORK/head$h.run.log" breaks breaks)" "$(eval echo "\${BREAK_FLOOR_$h:-1}")"
    floor "head $h long-row subjects" "$(rv "$WORK/head$h.run.log" longrows subjects)" "$FLOOR_LONG_SUBJ_HEAD"
    echo "G2W head $h wall ${t0:+$(( $(date +%s) - t0 ))}s"
done
# THE DEFAULT PASS == THE SHIPPED HEAD'S PASS (r36 G1): the default pass renders the
# shipped head, so its per-family loop counts (and the head-literal's pass's) must EQUAL.
# Its generator pins its loops at the literal G2W_SHIPPED_HEAD; this equality catches a
# shipped constant moved off the literal even where the pin's own text still agrees.
if [ -f "$WORK/head$G2W_SHIPPED_HEAD.gen.log" ]; then
    for fam in parked pair mass mline part report random repeated mixed; do
        d=$(lp "$WORK/plain.gen.log" "$fam"); l=$(lp "$WORK/head$G2W_SHIPPED_HEAD.gen.log" "$fam")
        if [ -n "$d" ] && [ "$d" = "$l" ]; then tp=$((tp + 1)); else note "default pass loops $fam=${d:-?} != head $G2W_SHIPPED_HEAD pass's ${l:-?}"; fi
    done
    echo "G2W default==head$G2W_SHIPPED_HEAD loops: $(grep -h '^g2_win_gen: loops' "$WORK/plain.gen.log" | cut -d' ' -f3-)"
fi
if [ -z "${G2W_TRACE:-}" ]; then
    t0=$(date +%s)
    v_section
    echo "G2W section V wall $(( $(date +%s) - t0 ))s"
    t0=$(date +%s)
    wv_section
    echo "G2W section WV wall $(( $(date +%s) - t0 ))s"
fi
echo "G2W wall total $(( $(date +%s) - T_START ))s"

echo "checks passed: $tp"
echo "checks failed: $tf"
[ "$tf" -eq 0 ]
