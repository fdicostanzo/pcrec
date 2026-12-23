#!/usr/bin/env bash
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (G2's presence family,
#   lane k382a, R-38 K38-2a; moved to the seam event's form at R-38 K38-2,
#   lane k382).
#
# memfn/tests/run_g2_pres.sh — G2'S PRESENCE FAMILY (docs/design/memfn/
# span_runs_sheet.md rev 1.3 §5's K38-2a and K38-2 rows; §2.1-§2.4 C2, §3.3,
# §3.5 W-L1, W-K1..W-K4b).
# run_g2.sh's section 4p; runnable alone (~1-2 min, one process at a time).
#
#   1. g2/g2_pres_gen.c against the kit (LIB, default build/libpcrec.a):
#      GENERATED pre-check sites in the seam event's statement form
#      (MF_SITE_ABI 27: the run one presence span in SET form, its omin of
#      either sign, K signed; ONE run part the kit derives) on the
#      P0/P2/P3/P9 routes, laid out as a host lays them out, the run's
#      scan and verified extent read off the REPLY (mf_class.run, FAM-2),
#      defined, their entry and re-entry uses rendered; W-K3 (the twin's
#      admission bit at K < 0 equals K 0's) on every site; ONE PASS
#      PER TARGET of the U2 list (x86-64-v3, x86-64, generic: every admitted
#      level, both layers) and per lever state (default; run-tie-left);
#   2. the text compiles -Wall -Wextra -Werror;
#   3. g2/g2_pres_run.c over it, built twice: the RECORDING build (the kit's
#      text -fsanitize=kernel-address with every access an outlined call, so
#      the driver sees each read) runs the §3.5 witnesses (W-L1 a/b, W-K1,
#      W-K2), the classifier (C2), the lever witnesses, layouts U and L
#      (W-K4a), and writes the ORACLE RECORDS (docs/dev/lanes/
#      k382a_oracle_iface.md; run frame and the site's reply, ORC-3); the
#      ASan+UBSan build runs the witnesses, the classifier, layouts U and L
#      and layout A (W-K4b);
#   4. THE ORACLE STEP: the records piped to tests/memfn/occurrence_oracle.py;
#      the oracle file absent is a FAIL (`ORACLE OWED`, the records written,
#      NOT checked: review 2026-11-10 r2 k382a ORC-2; the oracle landed with
#      41ebc052b, and it is the family's only check of "least");
#   5. the lever's reach: every witness's text scan MOVED between the
#      default and the run-tie-left pass of the same target;
#   5g. THE GENERIC PASS (review 2026-11-11 r1 k382 F1): the same sites with
#      `on_miss_leaves` 0 (target generic, default lever), so no pre-check
#      row admits them and the GENERIC row renders every one (its run part
#      inline: no function for the classifier); its checks are the uses'
#      PRESENCE rule (every pass runs it; g2_pres_run.c pres_check) and the
#      §3.5 witnesses, both read off the stated rule, not the row;
#   6. the floors (K35): literals below, sharing no source with the family;
#   7. (R-38 K38-3) THE PER-LEVEL CELLS: per (level, layout U/L/A), the use
#      calls that ENTER the level's arm, keyed by the level's STAMP (N2,
#      [r212 N0E-8]), floored where the pass's target admits the level AND
#      vrun serves it (vrun.c's declared `vrun_levels`, [r214 ENUM-2]) and
#      exactly 0 otherwise (the kit's level list and admission, read through
#      tests/memfn/simd_levels.c and target_text.py), and the level-list
#      coverage (every SERVED kit level of this host's family run by a pass
#      target on this host; another family's level SKIPPED and counted).
#
#   --plant ID / --plants   the same passes over a COPY of memfn/src with one
#                           planted defect (the table below); no ASan, except
#                           a plant plant_asan names (its asan.log is read).
#                           THE PASS FORM (lane s3012fix): a DETECTED plant prints
#                           `PLANT <id> RED   (<detector>; <oracle state>): <its
#                           expected FAIL line>`; the run exits 0 only when every
#                           plant named is detected. `PLANT <id> GREEN (NOT
#                           DETECTED; ...)` means NOT DETECTED, as do `RED BUT NOT
#                           BY ITS DETECTOR`, `OWED` and `MOVED A PASS IT MUST LEAVE
#                           UNCHANGED`: each makes the run exit 1. GREEN is the
#                           FAILING answer here, never a pass. A setup failure
#                           prints `FAIL: ...` and exits 1.
#   --reach                 the mech rows' witness probe: renders the default
#                           and lever generic passes and prints one REACH
#                           token per plant site the text reaches.
#
# Env: CC (tests/lib/cc_resolve.sh's), LIB, TMPDIR, G2P_SITES, G2P_SEED,
# G2P_REC_WALL (the recording driver's wall in seconds, default 600; a kill prints
# `RECORDER-WALL: <tag>: ...` into that pass's run log), G2P_NOASAN (skip the ASan build), G2P_SKIP_ARMS (targets to skip, by name),
# G2P_KEEP (keep the work directory; its path is printed).
set -u
export LC_ALL=C
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
. "$ROOT/tests/lib/list_files.sh"    # pop_pin: EXACT population pins (D209 item 4; tests/lib/populations.tsv)
. "$ROOT/tests/lib/cc_resolve.sh"
. "$ROOT/tests/lib/timeout_bin.sh"
LIB="${LIB:-$ROOT/build/libpcrec.a}"
G2="$ROOT/memfn/tests/g2"
NSITES="${G2P_SITES:-400}"
NWIDE="${G2P_WIDE:-300}"   # R-38 Part D: the WIDE stream's sites, after today's (their own rng)
SEED="${G2P_SEED:-20261110}"
TARGETS="x86-64-v3 x86-64 generic"
# (N2, docs/design/memfn/neon_v.md §8.3/§8.4, [r212 N1-9]) the arm64 pass
# target, added on its OWN line so the line above (mech row S3104's anchor
# and its tests/memfn/c4_allowlist.tsv row) never moves. Every host lists it:
# a target of another family than the host's is SKIPPED and counted, never a
# failure (host_has, by family)
TARGETS="$TARGETS armv8-a"
ORACLE="$ROOT/tests/memfn/occurrence_oracle.py"
REC_WALL="${G2P_REC_WALL:-600}"   # the recording driver's wall, seconds (the mech matrix's g2pres arm sets it short: a planted spin is bounded)
RECFLAGS="-fsanitize=kernel-address --param asan-instrumentation-with-call-threshold=0 --param asan-stack=0 --param asan-globals=0"

# --- the floors (K35): hand-written literals, sharing no source with the
# family. PER PASS (each target, each lever state). Raise them when the space
# grows; never lower one to make a run pass.
# RE-MEASURED 2026-11-11 by lane k382 (R-38 K38-2) on the Linux dev box, seed
# 20261110, 400 sites + 24 lever witnesses + 4 §3.5 witness sites per pass;
# the least over the six passes in parentheses, less ~10%. The space changed
# FORM at K38-2 (one derived run part per site instead of the window and the
# whole run, half the runs a negative omin), so every literal below is this
# space's own measure, EXCEPT: (1) NEARMISS fell below K38-2a's floor with
# the retired second part (K38-2a 28540 over 31712 probes; now 28450 probes),
# so it and COVER/EXTENT are set to the MEASURED count with NO margin (kit
# manager's ruling, 2026-11-11); (2) no floor is below K38-2a's where K38-2a's
# still holds (P2 sites, P2_REFUSED, NM_SOUND keep K38-2a's literals).
# RE-PIN PROCEDURE (review 2026-11-11 r1 k382 F17): the seed is fixed, so a
# legitimate change to the space can shrink a count by one probe and red a
# no-margin floor. Lowering a floor is then a RE-PIN, never a fix: (a) name
# the change that moved the space and show the new count is that change's
# (the passes' own count lines, before and after); (b) get the kit
# manager's ruling; (c) record it here as a dated RE-MEASURED/RE-PINNED line
# naming the ruling, the old and new literal and the count. A floor lowered
# without (a)-(c) is a check made to pass. The 2026-11-11 F16 witness
# W-K1b (5 §3.5 witness sites per pass since) moved no floor; F14's
# controls (CTL_NOPART/CTL_TWO) are set like GENERIC (the least, less ~10%).
FLOOR_ROUTE_SITES="P0:86 P2:70 P3:159 P9:72"   # the generator's routes (96 75 177 80; P2 K38-2a's 70)
FLOOR_P2_REFUSED=70         # P2's control: the derived part on an untested link refused (75; K38-2a's 70)
FLOOR_REACH="P0:2190 P3:4010 P9:1820"          # run-part calls per route, entry + re-entry (2441 4460 2028)
FLOOR_REACH_RE="P0:850 P3:1520 P9:730"       # of them re-entry calls (947 1697 816)
FLOOR_SCAN_SITES="P0:86 P3:159 P9:72"        # sites whose text scan was read (96 177 80)
FLOOR_COVER=13992              # COVER probes, measured, no margin (13992)
FLOOR_EXTENT=6944            # EXTENT probes, measured, no margin (6944)
FLOOR_RECORDS=8030          # oracle records (8932)
FLOOR_NEARMISS=28450        # EXTENT's per-bit near-miss probes, FAM-3, measured, no margin (28450)
FLOOR_NM_SOUND=3440         # near-miss occurrences in SOUND's subjects (3611; K38-2a's 3440)
FLOOR_NM_USES=4250           # near-miss occurrences in the uses' subjects (4729)
FLOOR_LAYOUT_A=14610            # layout A placements, ASan build (16238 = 353 sites x 46)
FLOOR_WITNESSES=24              # lever witnesses, every one rendered (24)
# K38-2's populations (span_runs_sheet.md §3, §5 K38-2 PLAN (d)):
FLOOR_NEG_OMIN=153         # rendered sites whose run omin < 0 (171)
FLOOR_WK4_OMIN=117         # of them omin in -8..-32, W-K4a's range (130)
FLOOR_WK4_LOW=1550           # layout L calls on those with the origin below -omin (1727)
FLOOR_K_SIGNED=106         # ASSIGN sites stating K with omin < 0 (118)
FLOOR_K_NONPOS=64          # of them K <= 0 (72)
FLOOR_PARTIAL=65           # sites whose reply's extent is partial (73)
FLOOR_PARTIAL_HITS=539       # ORC-3: records hitting with a PARTIAL extent; 0 was right at K38-2a (599)
FLOOR_NEG_RECORDS=4090       # records with a negative omin (4547)
FLOOR_BELOW_HITS=1330        # hits below the attempt start, only a negative omin yields one (1480)
FLOOR_ROOM=24                # sites the C2 decision plant reaches: the extent ends before the run (27)
FLOOR_WK3_CASES=10160           # W-K3 checks: a K in -32..-1 on a site whose bit at K 0 is 1 (11296)
# THE USES' PRESENCE RULE and THE GENERIC PASS (lane k382fix, review 2026-11-11
# r1 k382 F1; measured 2026-11-11, seed 20261110, 400 sites; the least over the
# passes in parentheses, less ~10%):
FLOOR_PRES_CHECKS=5380    # uses checked by the presence rule, per pass (5977)
FLOOR_PRES_BELOW=2130     # of them the occurrence below the origin (2367)
FLOOR_GENERIC=318         # the generic pass: sites the generic row rendered (353)
FLOOR_CTL_NOPART=318      # F14 (ii): tested sites laid out with no run part, refused by its rule (353)
FLOOR_CTL_TWO=318         # F14 (iii): tested sites laid out with two derived parts, refused (353)
# THE LAYERS (D147; U2's admitted levels): per target, the sites whose run
# part has a w16 / w32 arm (the generator's census of the kit's own text), and
# the vector loads of the subject the recording build saw (the arms RAN).
# x86-64-v3 admits both levels, x86-64 w16 alone, generic (the OFF layer)
# none: a level the target does not admit must render NOTHING (exactly 0).
SIMD_FLOORS="x86-64-v3:19:19:1600 x86-64:19:0:1340 generic:0:0:0 armv8-a:0:0:0"   # (22 22 1786; 22 0 1495; 0 0; armv8-a 0 0: no __w16/__w32 text)
# THE PER-LEVEL CELLS (R-38 K38-3; span_runs_sheet.md §5 K38-3 (1), [r1s1
# S1-10, S1-14, S1-15], [r2s1 RK383-1, RK383-5]): per (level, layout), the
# use calls that ENTER the level's arm (execute a load of its width W; the
# recording build's hooks, counted inside entry and re-entry calls only),
# layout U every use call, L W-K4a's population (omin -8..-32, the origin
# below -omin), A the count-only placements at W. The LEVEL LIST and which
# target admits which level are the KIT's (mf_levels/mf_targets through
# tests/memfn/simd_levels.c, admitted by tests/memfn/target_text.py's
# admitted()), never a copy here. The family rule: on a pass whose target
# admits the level, the least over those passes less ~10%, a cell at 0 a
# named failure; on a pass whose target does not admit it (and every cell of
# a generic pass, the OFF cell) EXACTLY 0. Every kit level needs a target
# the pass list runs on this host. MEASURED 2026-11-12 by lane k383 on the
# Linux dev box (main a9fc6dbd8, seed 20261110, 400 sites; the least over the
# admitting passes in parentheses).
# N2 (docs/design/memfn/neon_v.md §8.4, [r212 N0E-8], [r214 ENUM-2]): cells
# keyed by STAMP, floors PER FAMILY (family/stamp:U:L:A; the amd64 values
# k383's, unchanged); the population is "admitted AND served by vrun" (its
# declared `vrun_levels`), so a level vrun does not serve reads EXACTLY 0 at
# every pass, admitted or not, and needs no floor. No arm64 level is served
# today (vrun_levels: w16, w32): the armv8-a pass's q16 cells are the
# exactly-0 witness. A served level of a family with no literal here is a
# CELLFAIL ("has no CELL_FLOORS literal"), never a silent pass.
CELL_FLOORS="amd64/w16:163:75:158 amd64/w32:100:72:455"   # family/level:U:L:A  (w16 181 84 176; w32 111 80 506)
# R-38 PART D (docs/design/memfn/part_d.md rev 4 §5.1.1, §5.2; lane partd):
# THE SITE FILE'S HASH ([r3pd FIX-3]): today's stream (NWIDE 0) renders the
# SAME site file as the base did, byte for byte, per pass. sha-256 of
# g2p_sites.c written by the BASE's generator against the BASE's kit (lane
# partd's base a6054c124, built fresh from `git archive`, seed 20261110, 400
# sites), one literal per pass tag; the plant "the rate rule on cubes too"
# moves the main rng's draws and reds it. A change that legitimately moves
# today's site file re-pins these with its own named run, as a floor re-pin.
# RE-PINNED 2026-12-22 (lane keepbyte2, R-58): the PRES row PL tests the set's
# pick unless something proves its byte. 69 of the 354 sites moved, the same 69
# in every pass: 26 test a byte of the REST list first instead, 43 test one
# more byte, never one the run's verified extent holds. Site 286 loses its vrun
# rungs with it, and so does one wide-stream site: vrun serves a site with one
# predicate only. Cause shown by a build of this kit with PL's fact never
# set: it writes the seven files pinned before, byte for byte.
# RE-PINNED 2026-12-23 (lane pairprice, R-60): a searched position is priced by
# its member count (tuning.md §2.60), so sites with a pair beside a single byte
# scan another position: 2 of the 354 sites moved, one its scan (a byte for a
# pair), one its lead; under `oml0` only the first. Cause shown the same way: a build of this kit
# whose kit_find_price always answers 1 writes the seven files pinned before.
SITE_HASHES="x86-64-v3.0.1:3582de8283067e39bd434b5cf5c3ad24f08b58a80c2b45199c77c2665f87382f
x86-64-v3.1.1:64828716b2a8007dcf6c2f38c8b75e1760eafb66630d47e48e84f1b882f9d0f5
x86-64.0.1:cdd19be1a18b424e590da9078ed9421c48e9eac3d9df3a8f4631a253fde43133
x86-64.1.1:a5f6dc95ab1d4236a7dc6fb262d1c8552a7c3a002354b34cf24cde5d18f04df4
generic.0.1:80c898a35d19a4c51d9ec69aa2b4a78dcbf3471d748af82c5f3a2a6773fafbd9
generic.1.1:ec530a1f99af7d0ce2a8a811389a5e0979c20a55c08d4329aa5a8caaca244739
generic.0.0:cf31fa5cb5c1c9d19beddb8a9899bf0608fc8fc2418b17db5daf4fd4cf908d9d"
# THE WIDE STREAM's populations, per pass (the generator's G2PWIDE census
# and the driver's `G2P partd` line). MEASURED 2026-11-13 by lane partd on the
# Linux dev box (seed 20261110, 400 + 300 wide sites): each floor is the
# least over the six target passes less ~10% (a count under 10 keeps its
# measure). Measured: 300 197 61 13 32 27 194 45 18 29 18 45 18 27 9 7;
# R-41's stated unbounded K, declined on every ASSIGN site: 729 729;
# driver 18 9 151 10 399844; deny pass 576 81 (wide_ver 9 under the deny).
FLOOR_WIDE="wide_sites:270 wide_ver:177 nofind:54 nobg:11 f24:28 f24_3:24 scan_findable:174 declines:40 dec_member:16 dec_assign:26 dec_twin:16 dec_refused:40 dec_rendered:16 dec_noprecheck:24 scanless_req:9 dom_noscan:7 r41:656 r41_flip:656"
FLOOR_WIDE_RUN="declined:16 scanless:9 scanless_match:135 nobg:9 exact_wide:359859"
# THE DENY PASS (the run-verify-wide deny, [r1pd F6, F7]): generic target, every
# site under no-run-verify-wide; every verified extent findable-only (the
# generator's check), one-position stretches and deny-pass sites floored
FLOOR_DENY="deny_sites:518 deny_one:72"
# R-38 PART D D3 (part_d.md §5.1 D3, [r3pd RDY-4]): per target's default pass,
# the trace kit's run_part_terms records joined to G2's own counts by G2SITE
# (memfn/tests/g2/run_part_census.py): the population (sites whose define
# chose an ofsskip FUNC row), the census's unspelled SET terms and every-pos
# parts (each EQUAL to G2's own, per site). Literals recorded at D3's first
# green run (lane partd2 2026-11-13, seed 20261110, 400 + 300 wide), the least
# over the three targets less about 10% (a count under 10 keeps its measure):
# measured pop 558, unspelled 833 (G2's own 833), everypos 9 (G2's 9) on each
# of x86-64-v3, x86-64 and generic; the generic pass's 558 records over 576
# sites are counted apart (reported, outside the equalities)
FLOOR_D3="pop:502 unspelled:750 everypos:9"
# R-55 LC-1a (landctx_design.md rev 3.1 "The statement"; MF_SITE_ABI 31): the
# generator's G2PCTX census, per pass. cases/admitted/refused are a FIXED
# table held by EQUALITY: `admitted` and `refused` count PASSES (an admission
# admitted; a refusal refused by its own rule, on every entry it drives), so a
# case that fails moves one of them (review r256 F4); 25 refusals, 2 of them
# the derived run part's through mf_pres_ports/mf_define/mf_ask/mf_emit (r256
# F1), and 8 admissions; the
# twins (a widened statement defined in a fresh art, byte-equal to the plain
# site's) and their shapes are floors, measured by lane lc1a on the Mac
# (twins 291 wmem 105 wrun 239 wmax 58 full 500), the least less about 10 %.
CTX_TABLE="cases:33 admitted:8 refused:25"
# R-55 LC-1b: `twindeny`, the twins whose widened LANDMARK the `pc` table would check (PC1) and which
# therefore state `--memfn=no-pres-ctx` (the PC2 identity gate's deny cause), measured by lane lc1b on the
# Mac (149 on every pass, seed 20261110), the least less about 10 %; the other twins keep no deny.
FLOOR_CTX="twins:260 wmem:94 wrun:215 wmax:52 full:450 twindeny:134"

# THE PLANTS: id, then one line FILE@@FROM@@TO per edit (FILE under
# memfn/src; FROM replaced by TO, `\n` a newline, `\\n` the C escape, `\&`
# an ampersand), then the detector. Ids from the top of the mech free range
# (S3005/S3006 the highest at K38-1): S3007-S3009, then S3010-S3011 (review
# 2026-11-10 r2 k382a's fixes, lane k382afix). The mech rows
# tests/mech/sabotages/S3007-S3011 plant the same text. S3012 (FAM-5, the in-run
# stop's filter) MOVED to memfn/tests/run_g2_win.sh (lane s3012fix, 2026-11-24): since
# [RUN-POS-SET] stage 3 this family never calls a_mass_choose, so it could not red it.
plant_spec() {
    case "$1" in
    S3007) # A: the run part drops one compare of its extent (the words form never
        # compares position 0): the classifier's EXTENT reds
        echo 'runcmp.c@@            int skip = proven \&\& (at + i < done || rc_proven(proven, np, at + i));@@            int skip = at + i == 0 || (proven \&\& (at + i < done || rc_proven(proven, np, at + i)));' ;;
    S3008) # B: the memchr form passes over an occurrence at its origin (a verified
        # candidate equal to the call's `lo` is skipped): the next occurrence above the
        # least is yielded (§3.3 item 2, "least"). The ORACLE's plant: the text's reads
        # are unchanged until a candidate verifies, and the classifier's probes put the
        # occurrence above `lo` (the occurrence contract is the oracle's, not a copy)
        echo 'ofsskip.c@@    int maxk = x->maxk, k = x->k, a = x->a;\n    if (note_memchr(art)) return -1;\n    kit_out(o, "    while (pos + %d < n) {\\n", maxk);@@    int maxk = x->maxk, k = x->k, a = x->a;\n    if (note_memchr(art)) return -1;\n    o->puts(o->u, "    size_t lo0 = pos;\\n");\n    kit_out(o, "    while (pos + %d < n) {\\n", maxk);'
        echo 'ofsskip.c@@    o->puts(o->u,   ") return cand;\\n");@@    o->puts(o->u,   ") { if (cand == lo0) { pos = cand + 1; continue; } return cand; }\\n");' ;;
    S3009) # C: the lever leaves the run decision's ties rightmost (kit_run_opts_of
        # ignores run-tie-left): the witnesses' text scan does not move
        echo 'presence.c@@    return (kit_run_opts){ st, left ? T_RUN_LEFT : T_MASS_STRETCH, clip, kit_find_price(s) };@@    (void)left;\n    return (kit_run_opts){ st, T_MASS_STRETCH, clip, kit_find_price(s) };' ;;
    S3010) # ORC-1: every use passes its run part the attempt start + 1 (the
        # position at the attempt start is never asked): the part's own call
        # is honest in its own frame, so only a record taken at the CALLER
        # boundary (the host's attempt start) sees the occurrence it skips
        echo 'ofsskip.c@@    kit_out(o, "%s(%s, %s, %s", fn, h->s, h->n, h->lo);@@    kit_out(o, "%s(%s, %s, %s + 1", fn, h->s, h->n, h->lo);' ;;
    S3011) # FAM-3: the words form's masked compare one bit looser (a mask byte of
        # more than one bit loses its lowest): a near-miss on that bit is
        # yielded as an occurrence; EXTENT's per-bit near-misses red
        echo 'runcmp.c@@            t[i] = skip ? 0x00 : r->t[at + i];@@            t[i] = skip ? 0x00 : r->t[at + i];\n            if (k[i] != 0xFF \&\& (k[i] \& (k[i] - 1))) { k[i] \&= (uint8_t)(k[i] - 1); t[i] \&= k[i]; }' ;;
    # R-38 K38-2 (lane k382; ids from the lane's range S3040-S3069): the
    # §3.5 witnesses' plants, and C2's decision plant (§2.4)
    S3060) # W-L1: the CANDIDATE floor is the origin `lo`, not max(0, lo + omin)
        echo 'presence.c@@    if (omin >= 0) return lo;@@    return lo;' ;;
    S3061) # W-K1: the floor spelled `lo + omin` in size_t, no clamp (wraps where lo < -omin)
        echo 'presence.c@@    kb_printf(\&f, "(%s >= %llu ? %s - %llu : 0)", lo, back, lo, back);@@    kb_printf(\&f, "(%s - %llu)", lo, back);' ;;
    S3062) # W-K2: the RE-ENTRY floor read from its `lo`: a use whose `lo` is not
        # the activation's origin (the define's `start` hook: a RE-ENTRY) floors
        # at lo; the entry keeps max(0, lo + omin)
        echo 'precheck.c@@    int part = 0;\n    for (uint32_t i = 0; i < s->npred; i++) {@@    { extern const char *s3062_origin; s3062_origin = h ? h->start : NULL; }\n    int part = 0;\n    for (uint32_t i = 0; i < s->npred; i++) {'
        echo 'presence.c@@const char *kit_run_floor(mf_art *art, const char *lo, const mf_site *s, const char *who)\n{\n    int run = kit_pres_run(s);\n    int32_t omin = run >= 0 ? s->pspans[run].omin : 0;\n    if (omin >= 0) return lo;@@const char *s3062_origin;\nconst char *kit_run_floor(mf_art *art, const char *lo, const mf_site *s, const char *who)\n{\n    int run = kit_pres_run(s);\n    int32_t omin = run >= 0 ? s->pspans[run].omin : 0;\n    if (omin >= 0 || (s3062_origin \&\& lo \&\& strcmp(lo, s3062_origin))) return lo;' ;;
    S3063) # W-K3: the twin admission reads K unsigned (a negative K a huge step back)
        echo 'presence.c@@        unsigned long long k = s->head_max > 0 ? (unsigned long long)s->head_max : 0;@@        unsigned long long k = (unsigned long long)s->head_max;' ;;
    # lane k382fix (review 2026-11-11 r1 k382; ids S3043-S3059 of k382's range)
    S3043) # F1: the GENERIC row's run part starts at the attempt start `lo`, not
        # the run's floor max(0, lo + omin): the generic pass's PRESENCE rule and
        # its §3.5 witnesses red
        echo 'generic.c@@            const char *from = s->preds[i].fn_ref ? kit_run_floor(rc->art, rc->LO, s, "generic")\n                                                  : rc->LO;@@            const char *from = rc->LO;' ;;
    S3044) # F13: the run span's link keeps its row template's `member` (P3's 1):
        # the generator's link check reds on every P3 site
        echo 'finder.c@@        if (!member) k.member = 0;@@        (void)0;' ;;
    S3045) # F12: P3 drops out of the stretch-mode table (a renamed row): every
        # P3 site's ask is REFUSED, never handed a catch-all's stretch
        echo 'finder.c@@    { "P3", KIT_RUN_WINDOW, FD_NOSCAN_REFUSE },@@    { "P3-renamed", KIT_RUN_WINDOW, FD_NOSCAN_REFUSE },' ;;
    S3046) # F14 (ii): the statement rule's "a tested link lays out its run part"
        # refusal deleted (compose.c pres_layout_check skips the run part's slot):
        # the generator's control (ii) is no longer refused by that rule
        echo 'compose.c@@        if (k >= s->npred || !s->preds[k].fn_ref)\n            return "its run part@@        if (0 \&\& (k >= s->npred || !s->preds[k].fn_ref))\n            return "its run part' ;;
    S3047) # F14 (iii): the "one run, one part" refusal deleted (window.c
        # wf_parts_check counts derived parts but never refuses a second)
        echo 'window_parts.c@@            if (++nderived > 1) return "a second derived run part (one run, one part)";@@            ++nderived;' ;;
    S3064) # C2's DECISION plant: the reply (mf_ask's and mf_defined's mf_class.run)
        # says ver_len + 1 while the renderer (fd_pres_run's quiet ask) renders the
        # old extent; reaches where the extent ends before the run does (edit 1 RE-AIMED
        # 2026-11-24, lane plantfix, FUW-12: site 1 of its mech twin
        # tests/mech/sabotages/S3064_reply_claims_one_more_position.sh, which ad5a89b26
        # re-anchored onto 4d00fccfe's statement form of the ALL_PRESENT branch)
        echo 'compose.c@@            memset(out, 0, sizeof *out);    /* On -1 *out is zeroed (memfn.h) */\n            return -1;\n        }\n        return 0;@@            memset(out, 0, sizeof *out);    /* On -1 *out is zeroed (memfn.h) */\n            return -1;\n        }   /* SABOTAGE S3064 */\n        { int r_ = kit_pres_run(s); if (r_ >= 0 \&\& out->pres[r_].verify \&\& out->run.ver_len \&\& out->run.ver_lo + out->run.ver_len < kit_pres_run_span(s, r_).len) out->run.ver_len++; }\n        return 0;'
        echo 'compose.c@@            return kit_fail(art, "mf_define: the presence decision refuses this site: %s", pw);@@            return kit_fail(art, "mf_define: the presence decision refuses this site: %s", pw);\n        { int r_ = kit_pres_run(s); if (r_ >= 0 \&\& r->cls.pres[r_].verify \&\& r->cls.run.ver_len \&\& r->cls.run.ver_lo + r->cls.run.ver_len < kit_pres_run_span(s, r_).len) r->cls.run.ver_len++; }' ;;
    # R-38 K38-3 (lane k383; ids S3098-S3105, from the top of the free range
    # above S3077, 3.0b's S3078-S3097 aside). THE W-K4 PLANTS, per admitted
    # level: the arm's first load starts below the run's floor. W-K4a's
    # UNALIGNED at floor - 1 (the KA load at subject + pos - 1): a fault in
    # layout L on that level's target passes, the generic passes unchanged.
    S3098) echo 'vrun.c@@    o->puts(o->u, "    size_t i = pos;\\n"\n                  "    for (;;) {\\n"@@    if (d->level == LV_X86_W16) kit_out(o, "    size_t i = pos - %d;\\n", ka + 1);\n    else o->puts(o->u, "    size_t i = pos;\\n");\n    o->puts(o->u, "    for (;;) {\\n"' ;;
    S3099) echo 'vrun.c@@    o->puts(o->u, "    size_t i = pos;\\n"\n                  "    for (;;) {\\n"@@    if (d->level == LV_X86_W32) kit_out(o, "    size_t i = pos - %d;\\n", ka + 1);\n    else o->puts(o->u, "    size_t i = pos;\\n");\n    o->puts(o->u, "    for (;;) {\\n"' ;;
    # W-K4b's ALIGNED DOWN ([r1s1 S1-11]): the ADDRESS s + floor + KA aligned
    # down to W, so the load never leaves its page (layout L cannot see it):
    # an ASan report in layout A, where off >= 8 poisons a granule below s
    S3100) echo 'vrun.c@@    o->puts(o->u, "    size_t i = pos;\\n"\n                  "    for (;;) {\\n"@@    if (d->level == LV_X86_W16) kit_out(o, "    size_t i = pos - (size_t)((uintptr_t)(subject + pos + %d) \& %u);\\n", ka, vw - 1);\n    else o->puts(o->u, "    size_t i = pos;\\n");\n    o->puts(o->u, "    for (;;) {\\n"' ;;
    S3101) echo 'vrun.c@@    o->puts(o->u, "    size_t i = pos;\\n"\n                  "    for (;;) {\\n"@@    if (d->level == LV_X86_W32) kit_out(o, "    size_t i = pos - (size_t)((uintptr_t)(subject + pos + %d) \& %u);\\n", ka, vw - 1);\n    else o->puts(o->u, "    size_t i = pos;\\n");\n    o->puts(o->u, "    for (;;) {\\n"' ;;
    # THE CELLS' CONTROL ([r1s1 S1-10]): the w32 arm entered only when n >=
    # run_len + 2W + 24, past the generator's longest subject; the text census
    # still reads __w32( (green), the w32 entry cells read 0
    S3102) echo 'vrun.c@@    kit_out(o, "    if (pos >= n || n - pos < %u) return %s(subject, n, pos);\\n", r, fall);@@    kit_out(o, "    if (pos >= n || n - pos < %u) return %s(subject, n, pos);\\n", d->level == LV_X86_W32 ? r + vw + 25 : r, fall);' ;;
    # THE EXACT-0 RULE's control ([r2s1 RK383-5]): the kit admits w32 on
    # x86-64 (its admission rule widened, the target's region given avx2 so the
    # text compiles) while the listing's facts do not: the x86-64 w32 cells
    # read nonzero
    S3103) echo 'levels.c@@        if (admits(t, \&level_table[lv])) m |= 1u << lv;@@        if (admits(t, \&level_table[lv]) || (lv == LV_X86_W32 \&\& !strcmp(t->name, "x86-64"))) m |= 1u << lv;'
        echo 'targets.def@@MF_NEEDS("sse2"), "fxsr,mmx,sse,sse2",@@MF_NEEDS("sse2,avx2"), "fxsr,mmx,sse,sse2",' ;;
    # R-38 Part D (lane partd; part_d.md rev 4 §5.1's plant column, §5.1.1):
    S3106) # p1: the `findable` column ignored (kit_run_member's FINDABLE candidates
        # read as every position): the scan lands on a WIDE position where one is
        # lighter than every findable one (F24's sites)
        echo 'kit_pos.c@@        if (cand == KIT_CAND_EXACT ? kit_pos_count(set) != 1 : !kit_pos_spelled(set)) continue;@@        if (cand == KIT_CAND_EXACT && kit_pos_count(set) != 1) continue;   /* SABOTAGE S3106 */' ;;
    S3107) # p2: the decline row PD deleted: a no-findable run on an OPTIONAL route
        # reaches P3, which names no scan-less reply
        echo 'finder.c@@    { "PD", FD_PRES, KN_P, SF_RUN_NOSCAN, 0,@@#if 0   /* SABOTAGE S3107 */\n    { "PD", FD_PRES, KN_P, SF_RUN_NOSCAN, 0,'
        echo 'finder.c@@"none: derived from the reply contract (no find tests the run)", &ct_pd },@@"none: derived from the reply contract (no find tests the run)", &ct_pd },\n#endif' ;;
    S3108) # p3: "decline when the scan is a cube" (F21): a run whose scan is a
        # two-member cube is handed back as having no scan
        echo 'presence.c@@        else if (run_noscan) *run_noscan = 1;@@        else if (run_noscan) *run_noscan = 1;\n        if (rr.has_scan && run_noscan && kit_pos_class_of(rs->set[rr.scan]) == KIT_POS_CUBE) *run_noscan = 1;   /* SABOTAGE S3108 */' ;;
    S3109) # p4: the head rule back to `run >= 0`: a declined (untested) run's layout
        # reads the run span's need for the HEAD member instead of REQUIRED
        echo 'compose.c@@        mf_need need = trun ? (mf_need)s->pspans[head].need : MF_REQUIRED;@@        mf_need need = run >= 0 ? (mf_need)s->pspans[head].need : MF_REQUIRED;   /* SABOTAGE S3109 */' ;;
    S3110) # p5: a wide verified position rendered by its cube HULL (the least
        # cube holding its members): non-members pass the verify
        echo 'window_parts.c@@            memcpy(t->set, run->set[j], 32);@@            memcpy(t->set, run->set[j], 32);\n            { int a0 = 255, o0 = 0; for (int z = 0; z < 256; z++) if (run->set[j][z >> 3] >> (z & 7) & 1) { a0 &= z; o0 |= z; } int k0 = ~(a0 ^ o0) & 255; for (int z = 0; z < 256; z++) if ((z & k0) == (a0 & k0)) t->set[z >> 3] |= (uint8_t)(1u << (z & 7)); }   /* SABOTAGE S3110 */' ;;
    S3111) # p6': one member dropped from the verify chain's set test (the lowest):
        # an occurrence holding it is missed (the occurrence oracle's plant)
        echo 'ofsskip.c@@    kit_set_test(&test, set, idx.p);@@    { uint8_t s2[32]; memcpy(s2, set, 32); for (int z = 0; z < 256; z++) if (s2[z >> 3] >> (z & 7) & 1) { s2[z >> 3] &= (uint8_t)~(1u << (z & 7)); break; } kit_set_test(&test, s2, idx.p); }   /* SABOTAGE S3111 */' ;;
    S3112) # p7: the direct translation's stretch widened past a wide position:
        # the RUN term reaches a position with no (T, K) spelling
        echo 'window_parts.c@@        while (b < hi && kit_pos_spelled(run->set[b])) b++;@@        while (b < hi) b++;   /* SABOTAGE S3112 */' ;;
    S3113) # p10: the no-scan fact read as a scan of byte 0 (fn-every-pos no longer
        # holds) and pair_holds left as `b >= 0`: fn-pair takes every scan-less
        # part and searches for byte 0 (the design's row swap is implied: pair
        # holds where every-pos stopped holding)
        echo 'ofsskip.c@@        *k = *a = *b = -1;@@        *k = *a = *b = 0;   /* SABOTAGE S3113 */'
        echo 'ofsskip.c@@    return x->a >= 0 && x->b >= 0;@@    return x->b >= 0;' ;;
    S3119) # R-41: a stated unbounded K (MF_HEAD_MAX_UNBOUNDED) no longer declines the
        # landmark: the bit is read as at K 0
        echo 'presence.c@@        if (s->head_max == MF_HEAD_MAX_UNBOUNDED) out->landmark = 0;@@        if (0) out->landmark = 0;   /* SABOTAGE S3119 */' ;;
    S3125) # D3 p12: run_part_terms not printed for a scan-less part: the census's
        # every-pos count falls below G2's own scan-less count
        echo 'window_parts.c@@    if (!quiet) {\n        fprintf(stderr, "MFTRACE run_part_terms@@    if (!quiet \&\& q->plan_hint != MF_NO_PRED) {   /* SABOTAGE S3125 */\n        fprintf(stderr, "MFTRACE run_part_terms' ;;
    S3126) # D3 p15: the record printed on the quiet path too (the trace build's
        # define re-asks its own site quietly, ask_sel): every site's records double
        echo 'window_parts.c@@    if (!quiet) {\n        fprintf(stderr, "MFTRACE run_part_terms@@    if (1) {   /* SABOTAGE S3126 */\n        fprintf(stderr, "MFTRACE run_part_terms' ;;
    S3127) # D3 p11: the census's parser skips the record's SET terms: its
        # unspelled count falls to 0 against G2's (a census0.py plant: @c0/)
        echo '@c0/census0.py@@        off, kind, val = t.split(":", 2)\n@@        off, kind, val = t.split(":", 2)\n        if kind == "SET":   # SABOTAGE S3127\n            continue\n' ;;
    S3114) # p13: P2 keeps `rs && !proof->run` on a no-scan run: a dominated site
        # whose run has no findable position is no longer dominated
        echo 'presence.c@@        else if (rsc && !proof->run) dom = 0;@@        else if (rs && !proof->run) dom = 0;   /* SABOTAGE S3114 */' ;;
    *) return 1 ;;
    esac
}
# plant_asan ID: 0 iff the plant's detector is ASan (layout A, the ASan+UBSan
# build): its passes run WITH that build (K38-3, [r1s1 S1-11] the per-plant
# opt-in) and the plant path reads each pass's asan.log ([r2s1 RK383-2])
plant_asan() { case "$1" in S3100|S3101) return 0 ;; *) return 1 ;; esac; }
# plant_absent ID: FAIL lines that must NOT occur (grep -E): a plant on one
# level leaves the passes of targets that do not admit it exactly unchanged
plant_absent() {
    case "$1" in
    S3098|S3100) echo '(^FAIL |CELL: )generic\.' ;;
    S3099|S3101) echo '(^FAIL |CELL: )(generic|x86-64)\.' ;;
    *) echo '' ;;
    esac
}
plant_detector() { case "$1" in S3008|S3010|S3111) echo oracle ;; *) echo family ;; esac; }
# plant_expect ID: the FAIL-line patterns (each grep -E, each required, `|`
# between them NOT an alternation: split below) naming the detector the plant
# is FOR; a plant red only by something else is not detected by its witness
# (an oracle plant: the oracle step's own verdict)
plant_expect() {
    case "$1" in
    S3007|S3011|S3064) echo ': EXTENT: ' ;;
    S3009) echo ': LEVER: ' ;;
    S3060) echo ': W-L1: ;: W-L1b: ' ;;
    S3061) # F16: W-K1b (scan k 0 < N - origin) moves its ANSWER: on the generic
        # pass in layout U, on the precheck pass in layout L (in U the wrapped
        # floor reads 2 bytes below the subject and the whole-run verify
        # rejects them: the answer holds, the read is the defect)
        echo ': W-K1b: U \(guard at s \+ n\): the entry from 1 on "foobar" yields -1;default site [0-9]+ \(precheck\): W-K1b: L [^:]*: the entry from 1 on "foobar" yields -1' ;;
    S3062) echo ': W-K2: ' ;;
    S3063) echo 'W-K3: the admission bit' ;;
    S3046) echo 'F14 \(ii\): no run part on a tested link' ;;
    S3047) echo 'F14 \(iii\): a second derived run part' ;;
    S3044) echo "the run's link \\(mf_ask\\): .member. is not 0 on the run span" ;;
    S3045) echo 'mf_ask \(the presence links\): refused' ;;
    S3043) echo 'default\.oml0 .*: PRESENCE: ;default\.oml0 .*: W-L1: ' ;;
    S3098|S3099) echo ': LAYOUT: L \(subject at a page start, guard below\): the (entry|re-entry) faulted' ;;
    S3100|S3101) echo 'ERROR: AddressSanitizer' ;;
    S3102) echo 'CELL: x86-64-v3\.[01]: w32 U: 0 arm entries;CELL: x86-64-v3\.[01]: w32 L: 0 arm entries;CELL: x86-64-v3\.[01]: w32 A: 0 arm entries' ;;
    S3103) echo 'CELL: x86-64\.[01]: w32 U: [0-9]+ arm entries where the target admits none' ;;
    S3106) echo "the run.s reply: its scan is a WIDE position" ;;
    S3107) echo 'mf_ask \(the presence links\): refused|: the decline: ' ;;
    S3108) echo ': the decline: PD declined' ;;
    S3109) echo 'its first part is not the HEAD' ;;
    S3110) echo ': EXTENT: ' ;;
    S3112) echo 'no \(T, K\) spelling' ;;
    S3113) # COVER, the family's positive check (a whole occurrence IS yielded):
        # a scan-less part searching byte 0 misses every occurrence without it.
        # Measured (lane partdfix, seed 20261110): COVER reds 60 sites on each of
        # the six passes and nothing else of the family does; the scanless_match
        # FLOOR counts generator facts the plant leaves alone, SOUND/EXTENT check
        # that nothing FALSE is yielded, and PRESENCE stayed green (the oracle
        # reds too: the backstop, not this row's catch)
        echo ': COVER: part at [0-9]+ len [0-9]+: member ' ;;
    S3114) echo 'FLOOR: .*dom_noscan' ;;
    S3119) echo ': R-41: ' ;;
    S3125) echo 'D3 EVERY-POS: ' ;;
    S3126) echo 'D3 RECORDS: ' ;;
    S3127) echo 'D3 UNSPELLED: ' ;;
    *) echo '' ;;
    esac
}
PLANTS="S3007 S3008 S3009 S3010 S3011 S3043 S3044 S3045 S3046 S3047 S3060 S3061 S3062 S3063 S3064 S3098 S3099 S3100 S3101 S3102 S3103 S3106 S3107 S3108 S3109 S3110 S3111 S3112 S3113 S3114 S3119 S3125 S3126 S3127"
# plant_edits ID: EDITS=(the plant's edits, one per plant_spec output line, in order),
# or 1 if no plant ID. THE ONE APPLIER (tests/lib/plants.py, dialect `pres`: `\\n` the
# C escape, `@c0/X` the census copy) applies them for --plant/--plants and counts them
# for --plant-check (lane plantfix: FUW-12's class).
plant_edits() {
    local s l; s="$(plant_spec "$1")" || return 1
    EDITS=(); while IFS= read -r l; do EDITS+=("$l"); done <<< "$s"
}
# THE C0 COPY: the span_pick files a plant's `@c0/X` may name, ONE list read by both modes
# (--plant copies exactly these into $WORK/c0; --plant-check admits exactly these: r94 CA-1)
C0_SRC="$ROOT/docs/design/memfn/span_pick"
C0_FILES="census0.py"
# PLANT_TWINS: the PLANTS ids that are the same plant as the tests/mech/sabotages row of
# that id; any other shared id is a collision. The plant pass holds both (review r94 GF-1).
# An EXPLICIT literal id list, never an expansion (lane s3012fix: `"$PLANTS"` declared every
# new plant a twin unasked, and kept S3012 a "twin" after its row's detector left this
# runner); the pass also holds this runner among the arms each twin's SAB_SUITES run.
PLANT_TWINS="S3007 S3008 S3009 S3010 S3011 S3043 S3044 S3045 S3046 S3047 S3060 S3061 S3062 S3063 S3064 S3098 S3099 S3100 S3101 S3102 S3103 S3106 S3107 S3108 S3109 S3110 S3111 S3112 S3113 S3114 S3119 S3125 S3126 S3127"
# --plant-check [check|dump]: every plant in PLANTS run through the applier's loop over an
# in-memory copy of today's memfn/src and the C0 copy (check), or decoded (dump), never
# applied or built, no work directory (scripts/m6read_check_sab_anchors.py's plant pass)
if [ "${1:-}" = "--plant-check" ]; then
    case "${2:-check}" in check|dump) ;; *) echo "--plant-check [check|dump]" >&2; exit 2 ;; esac
    args=()
    for id in $PLANTS; do
        if plant_edits "$id"; then args+=(--plant "$id" "${#EDITS[@]}" "${EDITS[@]}"); else args+=(--plant "$id" 0); fi
    done
    # shellcheck disable=SC2086
    exec python3 -I "$ROOT/tests/lib/plants.py" "${2:-check}" pres "$ROOT/memfn/src" "$C0_SRC" \
        "$ROOT/memfn/tests/run_g2_pres.sh" --labels <(declare -f plant_spec) \
        --files c0 <(printf '%s\n' $C0_FILES) --twins "$PLANT_TWINS" -- "${args[@]}"
fi
WORK="$(mktemp -d "${TMPDIR:-/var/tmp}/g2pres.XXXXXX")"
if [ -n "${G2P_KEEP:-}" ]; then echo "work directory: $WORK"; else trap 'rm -rf "$WORK"' EXIT; fi

fail_setup() { echo "FAIL: $1"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1; }

kit_objs() {   # kit_objs SRCDIR OUTDIR [CFLAGS..]: every kit source compiled into OUTDIR
    local src="$1" out="$2"
    shift 2
    mkdir -p "$out"
    local n=0
    for s in "$src"/*.c; do
        "$CC" -std=gnu11 -O1 "$@" -I"$ROOT/memfn/include" -c -o "$out/$(basename "${s%.c}").o" "$s" \
            || return 1
        n=$((n + 1))
    done
    pop_pin kit_src_c "$n" || return 1    # the kit's .c population, EXACT (a plant copy holds the same files)
}

# THE HOST FAMILY (N2, neon_v.md §8.4, PREM-8): the kit family whose text
# this host executes. Set by level_table from the ONE host-family probe
# (r224 SLOT-4, N3): the dumper's `host` row through target_text.host_family,
# which holds it to the machine; level_table holds it to a family some kit
# target names. Every reader below runs after level_table.
HOST_FAMILY=

target_family() {   # target_family TARGET: its kit family ("-" the portable target), from levels.txt
    awk -v t="$1" '$1 == "target" && $2 == t { print $3 }' "$WORK/levels.txt"
}
host_other_family() {   # host_other_family TARGET: 0 iff TARGET is of a family this host does not run
    local f; f="$(target_family "$1")"
    [ -n "$f" ] && [ "$f" != - ] && [ "$f" != "$HOST_FAMILY" ]
}
host_has() {   # host_has TARGET: 0 iff this host runs TARGET's text (by family, then the ISA)
    host_other_family "$1" && return 1
    case "$1" in
    x86-64-v3) grep -qw avx2 /proc/cpuinfo 2>/dev/null && grep -qw bmi2 /proc/cpuinfo 2>/dev/null ;;
    *) return 0 ;;
    esac
}

# build_gen TAG KIT...: the generator against KIT (an archive or objects)
build_gen() {
    local tag="$1"; shift
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$ROOT/memfn/include" -I"$G2" \
        "$G2/g2_pres_gen.c" "$@" -o "$WORK/$tag.gen" 2> "$WORK/$tag.genbuild" \
        || { echo "FAIL: $tag: the generator does not build"; head -20 "$WORK/$tag.genbuild"; return 1; }
}

# one_pass TAG TARGET LEVER [ON_MISS_LEAVES [DENY]]: render, compile, run (recording; ASan unless
# G2P_NOASAN). Logs in $WORK/TAG.*; records in $WORK/TAG.rec.tsv.
one_pass() {
    local tag="$1" tgt="$2" lev="$3" o="$WORK/$1.out"
    mkdir -p "$o"
    # shellcheck disable=SC2086
    "$TIMEOUT_BIN" 300 "$WORK/$tag.gen" "$SEED" "$NSITES" "$o" "$tgt" "$lev" "${4:-1}" "$NWIDE" "${5:-0}" \
        > "$WORK/$tag.gen.log" 2>&1
    local rc=$?
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$G2" -c "$o/g2p_sites.c" -o "$WORK/$tag.plain.o" \
        2> "$WORK/$tag.plainbuild" \
        || { echo "FAIL: $tag: the kit's text does not compile warning-free"; head -20 "$WORK/$tag.plainbuild"; return 1; }
    # shellcheck disable=SC2086
    "$CC" -std=gnu11 -O2 $RECFLAGS -DG2P_REC -I"$G2" -c "$o/g2p_sites.c" -o "$WORK/$tag.rec.o" \
        2> "$WORK/$tag.recbuild" \
        && "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -DG2P_REC -I"$G2" "$G2/g2_pres_run.c" \
            "$WORK/$tag.rec.o" -o "$WORK/$tag.rec" 2>> "$WORK/$tag.recbuild" \
        || { echo "FAIL: $tag: the recording build fails"; head -20 "$WORK/$tag.recbuild"; return 1; }
    # shellcheck disable=SC2086
    "$TIMEOUT_BIN" "$REC_WALL" "$WORK/$tag.rec" --records "$WORK/$tag.rec.tsv" --seed "$SEED" $LVARGS \
        > "$WORK/$tag.run.log" 2>&1
    local rrc=$?
    rc=$((rc || rrc))
    # a recorder killed at its wall is NAMED, never left to read as "printed no counts" (lane s3061fix):
    # a spin is a defect of the run, not an answer, and the mech matrix's g2pres arm refuses to
    # score it as a detection (it reads the FAIL lines the driver flushed before the wall)
    if [ "$rrc" = 124 ]; then
        echo "RECORDER-WALL: $tag: the recording driver was killed at its ${REC_WALL} s wall (G2P_REC_WALL)" | tee -a "$WORK/$tag.run.log"
    fi
    if [ -z "${G2P_NOASAN:-}" ]; then
        "$CC" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -DG2P_ASAN \
            -I"$G2" "$G2/g2_pres_run.c" "$o/g2p_sites.c" -o "$WORK/$tag.asan" 2> "$WORK/$tag.asanbuild" \
            || { echo "FAIL: $tag: the ASan+UBSan build fails"; head -20 "$WORK/$tag.asanbuild"; return 1; }
        ASAN_OPTIONS=detect_leaks=0:handle_segv=0 "$TIMEOUT_BIN" 900 "$WORK/$tag.asan" --seed "$SEED" \
            > "$WORK/$tag.asan.log" 2>&1
        rc=$((rc || $?))
    fi
    return "$rc"
}

# d3_pass TAG TARGET ON_MISS_LEAVES CENSUS0: R-38 Part D D3's CHECK on pass
# TAG (already run by one_pass, lever default): the TRACE generator
# ($WORK/trace.gen, the kit built -DMF_TRACE) over the same arguments with
# G2P_G2SITE, its site file held byte-equal to the pass's (the trace kit
# renders the same text), its records joined to the pass's G2PRP lines by
# run_part_census.py through the census's ONE parser (CENSUS0, census0.py).
# Prints the checker's FAIL lines and its RPCENSUS line. LEVER and DENY
# (default 0) are the pass's own (kit ruling FIXIND-2, R-55 LC-1b: the
# census rides the lever and deny passes too, not the default pass alone).
d3_pass() {
    local tag="$1" o="$WORK/$1.tr.out"
    mkdir -p "$o"
    G2P_G2SITE=1 "$TIMEOUT_BIN" 600 "$WORK/trace.gen" "$SEED" "$NSITES" "$o" "$2" "${5:-0}" "$3" "$NWIDE" "${6:-0}" \
        > "$WORK/$tag.tr.log" 2> "$WORK/$tag.tr.err"
    cmp -s "$o/g2p_sites.c" "$WORK/$tag.out/g2p_sites.c" \
        || echo "FAIL: $tag: D3 the trace kit's site file differs from the plain kit's"
    python3 -I "$G2/run_part_census.py" --census0 "$4" --tag "$tag" "$WORK/$tag.tr.err" "$WORK/$tag.run.log"
}

# level_table: the kit's levels, each pass target's family and admitted
# levels, and the levels vrun SERVES, into $WORK/levels.txt ("level STAMP VW
# FAMILY", "target NAME FAMILY", "admits TARGET STAMP...", "served
# STAMP..."): the kit's own listing (tests/memfn/simd_levels.c against $LIB,
# the tree's committed kit even under --plant) through target_text.admitted();
# the served set from the ONE line vrun DECLARES ([r214 ENUM-2]: memfn/src/
# vrun.c's `static const unsigned vrun_levels = (1u << LV_..) | ..;`, its LV_
# tokens mapped to stamps through the dumper's `token` column), never from a
# level's name: no such line, or a term outside that grammar, is a setup FAIL.
# Then LVARGS, the (family, vw) -> stamp map the recording driver books
# through (every kit level, and this host's family)
level_table() {
    "$CC" -std=gnu11 -O2 -I"$ROOT/memfn/include" -o "$WORK/simd_levels" "$ROOT/tests/memfn/simd_levels.c" \
        "$LIB" 2> "$WORK/simd_levels.build" || { head -5 "$WORK/simd_levels.build"; return 1; }
    python3 -I - "$ROOT/tests/memfn" "$WORK/simd_levels" "$ROOT/memfn/src/vrun.c" host $TARGETS \
        > "$WORK/levels.txt" <<'EOF' || return 1
import re, sys
sys.path.insert(0, sys.argv[1])
import target_text
levels, targets = target_text.read_table(sys.argv[2])
if not levels:
    sys.exit("the kit lists no level")
for l in levels:
    print("level", l["stamp"], l["vw"], l["family"])
by = {t["name"]: t for t in targets}
host = target_text.host_family(sys.argv[2])
if host not in {t["family"] for t in targets}:
    sys.exit("this host's family %s is no kit target's family" % host)
print("host", host)
for name in sys.argv[5:]:
    if name not in by:
        sys.exit("pass target %s is no kit target" % name)
    print("target", name, by[name]["family"])
    print("admits", name, *[l["stamp"] for l in target_text.admitted(by[name], levels)])
decl = re.findall(r"^static const unsigned vrun_levels = ([^;\n]*);$", open(sys.argv[3]).read(), re.M)
if len(decl) != 1:
    sys.exit("%s: %d lines `static const unsigned vrun_levels = ...;` (want exactly 1)" % (sys.argv[3], len(decl)))
tok = {l["token"]: l["stamp"] for l in levels}
served = []
if decl[0].strip() not in ("0", "0u"):
    for term in decl[0].split("|"):
        m = re.fullmatch(r"\s*\(1u << (LV_[A-Z0-9_]+)\)\s*", term)
        if not m:
            sys.exit("vrun_levels: the term %r is not `(1u << LV_..)`" % term)
        if m.group(1) not in tok:
            sys.exit("vrun_levels: %s is no level token of the kit's listing" % m.group(1))
        served.append(tok[m.group(1)])
print("served", *served)
EOF
    HOST_FAMILY="$(awk '$1 == "host" { print $2 }' "$WORK/levels.txt")"
    [ -n "$HOST_FAMILY" ] || { echo "level_table: no host row"; return 1; }
    LVARGS="--family $HOST_FAMILY$(awk '$1 == "level" { printf " --level %s:%s:%s", $4, $3, $2 }' "$WORK/levels.txt")"
}

# cell_checks TAG TARGET: the per-level cells of one pass's recording log, by
# the family rule; one line per check, "CELLOK ...", "CELLSKIP ..." (a level
# of another family than this host's: counted, never read) or "CELLFAIL: ...".
# A cell is read by its level's STAMP (` <stamp>=U,L,A`, [r212 N0E-8]); its
# population is "admitted by the pass target AND served by vrun" ([r214
# ENUM-2]): floored there, EXACTLY 0 everywhere else
cell_checks() {
    local tag="$1" tgt="$2" line adm srv stamp vw fam lay i c f v fl why
    line=$(grep -h '^G2P cells ' "$WORK/$tag.run.log")
    [ -n "$line" ] || { echo "CELLFAIL: $tag: the recording driver printed no cells line"; return; }
    adm=" $(awk -v t="$tgt" '$1 == "admits" && $2 == t { $1 = ""; $2 = ""; print }' "$WORK/levels.txt") "
    srv=" $(awk '$1 == "served" { $1 = ""; print }' "$WORK/levels.txt") "
    while read -r _ stamp vw fam; do
        if [ "$fam" != "$HOST_FAMILY" ]; then
            echo "CELLSKIP $tag $stamp: family $fam, this host's $HOST_FAMILY (SKIPPED, counted)"; continue
        fi
        v=$(echo "$line" | grep -oE " $stamp=[0-9]+,[0-9]+,[0-9]+" | cut -d= -f2)
        [ -n "$v" ] || { echo "CELLFAIL: $tag: level $stamp (W $vw): the driver counts no $stamp cell"; continue; }
        why=""
        case "$adm" in *" $stamp "*) ;; *) why="where the target admits none" ;; esac
        [ -n "$why" ] || case "$srv" in *" $stamp "*) ;; *) why="where vrun serves none (admitted, not served)" ;; esac
        fl=$(echo " $CELL_FLOORS " | grep -oE " $fam/$stamp:[0-9]+:[0-9]+:[0-9]+ " | tr -d ' ')
        [ -n "$why" ] || [ -n "$fl" ] || { echo "CELLFAIL: level $fam/$stamp has no CELL_FLOORS literal"; continue; }
        i=0
        for lay in U L A; do
            i=$((i + 1))
            c=$(echo "$v" | cut -d, -f$i)
            if [ -z "$why" ]; then
                f=$(echo "$fl" | cut -d: -f$((i + 1)))
                if [ "$c" = 0 ]; then echo "CELLFAIL: $tag: $stamp $lay: 0 arm entries (a cell that measures 0)"
                elif [ "$c" -lt "$f" ]; then echo "CELLFAIL: $tag: $stamp $lay: $c arm entries < floor $f"
                else echo "CELLOK $tag $stamp $lay $c"; fi
            elif [ "$c" = 0 ]; then echo "CELLOK $tag $stamp $lay 0"
            else echo "CELLFAIL: $tag: $stamp $lay: $c arm entries $why"; fi
        done
    done < <(grep '^level ' "$WORK/levels.txt")
}

counts() {   # counts LOG: "P F" from its checks lines
    local p f
    p=$(grep -m1 '^checks passed:' "$1" 2>/dev/null | grep -oE '[0-9]+')
    f=$(grep -m1 '^checks failed:' "$1" 2>/dev/null | grep -oE '[0-9]+')
    echo "${p:-x} ${f:-x}"
}

# moved TARGET: "M W", the witnesses whose text scan moved between the
# default and the lever pass, and the witnesses read in both
moved() {
    join <(grep -h '^G2PW ' "$WORK/$1.0.run.log" | awk '{print $3, $4}' | sort) \
         <(grep -h '^G2PW ' "$WORK/$1.1.run.log" | awk '{print $3, $4}' | sort) \
        | awk '{ w++; if ($2 != $3) m++ } END { print m + 0, w + 0 }'
}

# the oracle step over every pass's records: "rows violations" or OWED
oracle_step() {
    local all="$WORK/records.tsv"
    head -1 "$(ls "$WORK"/*.rec.tsv | head -1)" > "$all"
    for f in "$WORK"/*.rec.tsv; do tail -n +2 "$f" >> "$all"; done
    if [ ! -f "$ORACLE" ]; then echo OWED; return 0; fi
    "$TIMEOUT_BIN" 900 python3 -I "$ORACLE" < "$all" > "$WORK/oracle.log" 2>&1
    local rc=$?
    local tr; tr=$(grep -m1 '^oracle: rows=' "$WORK/oracle.log")
    echo "$rc ${tr:-none}"
}

# --- --reach: the mech rows' witness probe (the clean tree's kit) ------------
if [ "${1:-}" = "--reach" ]; then
    [ -f "$LIB" ] || { echo "no $LIB"; exit 1; }
    build_gen reach "$LIB" || exit 1
    for lev in 0 1; do
        mkdir -p "$WORK/reach.$lev"
        "$TIMEOUT_BIN" 120 "$WORK/reach.gen" "$SEED" "$NSITES" "$WORK/reach.$lev" generic "$lev" \
            > "$WORK/reach.$lev.log" 2>&1 || { echo "the generator failed (lever $lev)"; exit 1; }
    done
    f="$WORK/reach.0/g2p_sites.c"
    # A: a run part whose words compare masks a word (the plant drops position 0's byte)
    m=$(grep -c '(g2p[0-9]*_w[248](subject + cand) & g2p' "$f")
    [ "${m:-0}" -ge 50 ] && echo "REACH-G2P-WORDS-COMPARE n=$m"
    # B: the memchr form's loop (the plant starts it one above lo)
    m=$(grep -c 'const void \*q = memchr(subject + pos' "$f")
    [ "${m:-0}" -ge 50 ] && echo "REACH-G2P-MEMCHR-FORM n=$m"
    # S3010: the uses' run-part calls at the attempt start (the plant adds 1)
    m=$(grep -c '(subject, subject_length, \(search_from\|posvar\))' "$f")
    [ "${m:-0}" -ge 50 ] && echo "REACH-G2P-USE-CALL n=$m"
    # S3060-S3062: the run part's floor below the origin (a negative omin's
    # `lo >= N ? lo - N : 0`), entry and re-entry
    m=$(grep -cE 'subject_length, \((search_from|posvar) >= [0-9]+ \?' "$f")
    [ "${m:-0}" -ge 50 ] && echo "REACH-G2P-NEG-FLOOR n=$m"
    # S3063: the twin's admission at a negative K on sites whose bit at K 0 is 1
    m=$(grep -oE ' wk3_cases=[0-9]+' "$WORK/reach.0.log" | grep -oE '[0-9]+$')
    [ "${m:-0}" -ge 1000 ] && echo "REACH-G2P-TWIN-NEG-K n=$m"
    # S3064: sites whose reply's extent ends before the run does (the plant's +1 shows)
    m=$(grep -oE ' room=[0-9]+' "$WORK/reach.0.log" | grep -oE '[0-9]+$')
    [ "${m:-0}" -ge 20 ] && echo "REACH-G2P-REPLY-ROOM n=$m"
    # S4660-S4663 (R-55 LC-1a): the ctx table's cases (refusals by their own
    # rule, admissions) and the widened twins compared byte for byte
    m=$(grep -oE '^G2PCTX \S+ cases=[0-9]+ admitted=[0-9]+' "$WORK/reach.0.log" | grep -oE 'cases=[0-9]+' | grep -oE '[0-9]+$')
    [ "${m:-0}" -ge 33 ] && echo "REACH-G2P-CTX-TABLE n=$m"
    # S4664 (review r256 F1): the derived run part's rows refused by their own rule on all four
    # entries (mf_pres_ports, mf_define, mf_ask, mf_emit: the line prints only then)
    m=$(grep -c '^G2PCTXREF derived run part: ' "$WORK/reach.0.log")
    [ "${m:-0}" -ge 2 ] && echo "REACH-G2P-CTX-DERIVED n=$m"
    m=$(grep -oE ' twins=[0-9]+' "$WORK/reach.0.log" | grep -oE '[0-9]+$')
    [ "${m:-0}" -ge 150 ] && echo "REACH-G2P-CTX-TWIN n=$m"
    # S3043: the GENERIC row's inline run-part loop starting at the run's floor
    # below the origin (the generic pass, on_miss_leaves 0)
    mkdir -p "$WORK/reach.g"
    "$TIMEOUT_BIN" 120 "$WORK/reach.gen" "$SEED" "$NSITES" "$WORK/reach.g" generic 0 0 \
        > "$WORK/reach.g.log" 2>&1 || { echo "the generator failed (generic pass)"; exit 1; }
    m=$(grep -cE '_c[0-9]+ = \(g2p[0-9]+_mf[0-9]+_lo >= [0-9]+ \?' "$WORK/reach.g/g2p_sites.c")
    [ "${m:-0}" -ge 50 ] && echo "REACH-G2P-GENERIC-FLOOR n=$m"
    # C: the lever witnesses rendered in the run-tie-left pass
    m=$(grep -oE 'G2PGEN generic.lever sites=[0-9]+ rendered=[0-9]+' "$WORK/reach.1.log" | grep -oE '[0-9]+$')
    [ "${m:-0}" -ge 300 ] && grep -q '^g2_pres_gen failures: 0' "$WORK/reach.1.log" \
        && echo "REACH-G2P-LEVER-PASS rendered=$m"
    # K38-3 (S3098-S3103): the vrun arms the W-K4 plants and the cells'
    # controls edit, on the x86-64-v3 pass (w16 and w32 run parts)
    mkdir -p "$WORK/reach.v3"
    "$TIMEOUT_BIN" 120 "$WORK/reach.gen" "$SEED" "$NSITES" "$WORK/reach.v3" x86-64-v3 0 \
        > "$WORK/reach.v3.log" 2>&1 || { echo "the generator failed (x86-64-v3 pass)"; exit 1; }
    m=$(grep -c '__w16(const unsigned char \*subject' "$WORK/reach.v3/g2p_sites.c")
    [ "${m:-0}" -ge 10 ] && echo "REACH-G2P-W16-ARM n=$m"
    m=$(grep -c '__w32(const unsigned char \*subject' "$WORK/reach.v3/g2p_sites.c")
    [ "${m:-0}" -ge 10 ] && echo "REACH-G2P-W32-ARM n=$m"
    # S3104: the level list the coverage check walks (every level run by a pass target)
    level_table || { echo "the kit's level listing could not be read"; exit 1; }
    m=$(grep -c '^level ' "$WORK/levels.txt")
    a=$(grep '^level ' "$WORK/levels.txt" | while read -r _ st _; do
        grep -qE "^admits [^ ]+( .*)? $st( |$)" "$WORK/levels.txt" && echo "$st"; done | wc -l | tr -d " ")   # tr: BSD wc pads
    [ "${m:-0}" -ge 2 ] && [ "$a" = "$m" ] && echo "REACH-G2P-LEVELS n=$m"
    exit 0
fi

tp=0 tf=0
note() { tf=$((tf + 1)); echo "FAIL: $1"; }
floor() { if [ "${2:-0}" -ge "$3" ]; then tp=$((tp + 1)); else note "floor $1: ${2:-0} < $3"; fi; }

# site_hashes GEN: THE SITE FILE'S HASH (R-38 Part D, [r3pd FIX-3]): today's
# stream, per pass, written by generator GEN (main, or a plant's p<ID>)
site_hashes() {
    local hp htgt hlev homl hd got
    while read -r hp; do
        [ -n "$hp" ] || continue
        IFS=. read -r htgt hlev homl <<< "${hp%%:*}"
        hd="$WORK/hash.$1.${hp%%:*}"; mkdir -p "$hd"
        "$TIMEOUT_BIN" 300 "$WORK/$1.gen" "$SEED" "$NSITES" "$hd" "$htgt" "$hlev" "$homl" 0 0 > "$hd.log" 2>&1
        got=$(sha256sum < "$hd/g2p_sites.c" | cut -c1-64)
        if [ "$got" = "${hp#*:}" ]; then tp=$((tp + 1))
        else note "the site file of today's stream moved (${hp%%:*}: $got, the base's ${hp#*:})"; fi
    done <<< "$SITE_HASHES"
}

# wide_floors TAG: R-38 Part D's populations of one pass, and the P2 pair's
# equality ([r3pd FIX-7]: every P2 untested link's laid-out run part refused)
wide_floors() {
    local tag="$1" x
    wv() { grep -h "^G2PWIDE" "$WORK/$tag.gen.log" | grep -oE " $1=[0-9]+" | cut -d= -f2; }
    pv() { grep -h "^G2P partd" "$WORK/$tag.run.log" | grep -oE " $1=[0-9]+" | cut -d= -f2; }
    grep -h '^G2PWIDE\|^G2P partd' "$WORK/$tag.gen.log" "$WORK/$tag.run.log"
    # the runtime record states which tree it covered (G2P_MAXRUN as derived from MF_WSPAN_POS)
    grep -h '^g2_pres_gen: twins' "$WORK/$tag.gen.log" | sed 's/^g2_pres_gen: /G2P /'
    for x in $FLOOR_WIDE; do floor "$tag ${x%%:*}" "$(wv "${x%%:*}")" "${x#*:}"; done
    for x in $FLOOR_WIDE_RUN; do floor "$tag driver ${x%%:*}" "$(pv "${x%%:*}")" "${x#*:}"; done
    local u r
    u=$(grep -h "^G2PGEN" "$WORK/$tag.gen.log" | grep -oE " p2_untested=[0-9]+" | cut -d= -f2)
    r=$(grep -h "^G2PGEN" "$WORK/$tag.gen.log" | grep -oE " p2_refused=[0-9]+" | cut -d= -f2)
    if [ -n "$u" ] && [ "$u" = "$r" ]; then tp=$((tp + 1))
    else note "$tag: p2_untested ${u:-?} != p2_refused ${r:-?} (a refusal counted on another route)"; fi
    u=$(wv dec_untested); r=$(wv dec_refused)
    if [ -n "$u" ] && [ "$u" = "$r" ]; then tp=$((tp + 1))
    else note "$tag: dec_untested ${u:-?} != dec_refused ${r:-?}"; fi
    u=$(wv declines); r=$(wv PD)
    if [ -n "$u" ] && [ "$u" = "$r" ]; then tp=$((tp + 1))
    else note "$tag: declines ${u:-?} != PD route sites ${r:-?}"; fi
}

# --- --plant / --plants -------------------------------------------------------
if [ "${1:-}" = "--plant" ] || [ "${1:-}" = "--plants" ]; then
    ids="${2:-}"
    [ "$1" = "--plants" ] && ids="$PLANTS"
    [ -n "$ids" ] || fail_setup "--plant needs an id ($PLANTS)"
    level_table || fail_setup "the kit's level listing could not be read"
    bad=0
    for id in $ids; do
        plant_edits "$id" || fail_setup "no plant $id"
        if plant_asan "$id"; then unset G2P_NOASAN; else export G2P_NOASAN=1; fi
        rm -rf "$WORK/src"; cp -rL "$ROOT/memfn/src" "$WORK/src"   # -L: a symlinked src is copied, never planted in place
        rm -rf "$WORK/c0"; mkdir -p "$WORK/c0"; for f in $C0_FILES; do cp "$C0_SRC/$f" "$WORK/c0/"; done
        python3 -I "$ROOT/tests/lib/plants.py" apply pres "$WORK/src" "$WORK/c0" -- "${EDITS[@]}" \
            || fail_setup "$id: the plant does not apply"
        kit_objs "$WORK/src" "$WORK/pk_$id" || fail_setup "$id: the planted kit does not compile"
        build_gen "p$id" "$WORK/pk_$id"/*.o || fail_setup "$id: the generator does not build"
        kit_objs "$WORK/src" "$WORK/tk_$id" -DMF_TRACE || fail_setup "$id: the planted trace kit does not compile"
        build_gen trace "$WORK/tk_$id"/*.o || fail_setup "$id: the trace generator does not build"
        red=""
        rm -f "$WORK"/*.rec.tsv "$WORK/fails.$id"
        # the site file's hash and the wide floors are checks of the family
        # (R-38 Part D): a plant may red them alone (S3114's floor, S3115's hash)
        site_hashes "p$id" | sed -n 's/^FAIL: /FAIL: HASH: /p' >> "$WORK/fails.$id"
        red=$(grep -m1 '^FAIL: HASH: ' "$WORK/fails.$id")
        for tgt in $TARGETS; do
            host_has "$tgt" || continue
            for lev in 0 1; do
                cp "$WORK/p$id.gen" "$WORK/$tgt.$lev.gen"
                built=$(one_pass "$tgt.$lev" "$tgt" "$lev" | grep -m1 '^FAIL')
                grep -h '^FAIL' "$WORK/$tgt.$lev.gen.log" "$WORK/$tgt.$lev.run.log" 2>/dev/null \
                    >> "$WORK/fails.$id"
                # the per-level cells (K38-3) and, on an ASan plant, the ASan
                # report: each a FAIL line of the pass
                cell_checks "$tgt.$lev" "$tgt" | sed -n 's/^CELLFAIL: /FAIL: CELL: /p' >> "$WORK/fails.$id"
                wide_floors "$tgt.$lev" | sed -n "s/^FAIL: /FAIL: FLOOR: $tgt.$lev: /p" >> "$WORK/fails.$id"
                plant_asan "$id" && grep -h -m1 'ERROR: AddressSanitizer' "$WORK/$tgt.$lev.asan.log" 2>/dev/null \
                    | sed "s/^/FAIL: $tgt.$lev ASan: /" >> "$WORK/fails.$id"
                r=$(grep -h '^FAIL' "$WORK/$tgt.$lev.gen.log" "$WORK/$tgt.$lev.run.log" 2>/dev/null | head -1)
                [ -n "$r" ] || r=$(grep -m1 -E "^FAIL: (CELL: |FLOOR: )?$tgt\.$lev[: ]" "$WORK/fails.$id")
                [ -n "$r" ] || r="$built"
                [ -n "$red" ] || red="$r"
                # D3 (R-38 Part D): the record census on the default pass
                if [ "$lev" = 0 ]; then
                    d3_pass "$tgt.$lev" "$tgt" 1 "$WORK/c0/census0.py" | grep '^FAIL' >> "$WORK/fails.$id"
                    [ -n "$red" ] || red=$(grep -m1 "^FAIL: $tgt\.$lev: D3 " "$WORK/fails.$id")
                fi
            done
            read -r mv nw < <(moved "$tgt")
            [ -n "$red" ] || [ "$mv" = "$nw" ] || red="LEVER: $mv of $nw witnesses moved on $tgt"
        done
        cp "$WORK/p$id.gen" "$WORK/generic.oml0.gen"
        built=$(one_pass generic.oml0 generic 0 0 | grep -m1 '^FAIL')
        grep -h '^FAIL' "$WORK/generic.oml0.gen.log" "$WORK/generic.oml0.run.log" 2>/dev/null >> "$WORK/fails.$id"
        r=$(grep -h '^FAIL' "$WORK/generic.oml0.gen.log" "$WORK/generic.oml0.run.log" 2>/dev/null | head -1)
        [ -n "$r" ] || r="$built"
        [ -n "$red" ] || red="$r"
        o=$(oracle_step)
        case "$o" in
        OWED) ostate="oracle OWED" ;;
        0\ *) ostate="oracle green ($o)" ;;
        *)    ostate="oracle RED ($o)"; [ -n "$red" ] || red="the oracle: $o" ;;
        esac
        # by its own detector: every expected pattern among the FAIL lines
        # (an oracle plant: the oracle RED)
        byown=1 shown=""
        if [ "$(plant_detector "$id")" = oracle ]; then
            case "$ostate" in "oracle RED"*) ;; *) byown=0 ;; esac
        else
            IFS=';' read -ra pats <<< "$(plant_expect "$id")"
            for pat in "${pats[@]}"; do
                [ -n "$pat" ] || continue
                m=$(grep -E -m1 -- "$pat" "$WORK/fails.$id" 2>/dev/null)
                if [ -n "$m" ]; then shown="$m"; else byown=0; fi
            done
        fi
        ab="$(plant_absent "$id")"
        if [ -n "$ab" ] && grep -qE -- "$ab" "$WORK/fails.$id"; then
            echo "PLANT $id MOVED A PASS IT MUST LEAVE UNCHANGED: $(grep -E -m1 -- "$ab" "$WORK/fails.$id")"
            bad=$((bad + 1))
        fi
        if [ -n "$red" ] && [ "$byown" = 1 ]; then
            echo "PLANT $id RED   ($(plant_detector "$id"); $ostate): ${shown:-$red}"
        elif [ -n "$red" ]; then
            echo "PLANT $id RED BUT NOT BY ITS DETECTOR ($(plant_detector "$id") $(plant_expect "$id"); $ostate): $red"
            bad=$((bad + 1))
        elif [ "$(plant_detector "$id")" = oracle ] && [ "$o" = OWED ]; then
            echo "PLANT $id OWED  (its detector is the oracle step, and the oracle is OWED: NOT DETECTED)"
            bad=$((bad + 1))
        else
            echo "PLANT $id GREEN (NOT DETECTED; $ostate)"; bad=$((bad + 1))
        fi
    done
    [ "$bad" -eq 0 ]
    exit $?
fi

# --- the run ----------------------------------------------------------------------
[ -f "$LIB" ] || fail_setup "$LIB not built (make all first)"
tp=0 tf=0 skipped=0 cellskip=0

# R-55 LC-1b: the landmark-context ORACLE's self-test first (D27, lane lcg2; kit ruling R1): every pctx
# EXACT check below reads it. Its own script names gcc-16; on a box without one the same build runs with $CC
if command -v gcc-16 > /dev/null 2>&1; then
    TMPDIR="$WORK" sh "$ROOT/memfn/tests/g2/pctx_oracle/run_selftest.sh" > "$WORK/pctx_oracle.log" 2>&1
else
    "$CC" -std=c11 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all \
        -I"$ROOT/memfn/tests/g2/pctx_oracle" "$ROOT/memfn/tests/g2/pctx_oracle/selftest.c" \
        "$ROOT/memfn/tests/g2/pctx_oracle/g2_pctx_oracle.c" -o "$WORK/pctx_selftest" > "$WORK/pctx_oracle.log" 2>&1 \
        && "$WORK/pctx_selftest" >> "$WORK/pctx_oracle.log" 2>&1
fi
if [ $? = 0 ]; then tp=$((tp + 1)); echo "pctx oracle self-test: PASS ($(tail -1 "$WORK/pctx_oracle.log" | cut -c1-160))"
else tf=$((tf + 1)); echo "FAIL: the pctx oracle's self-test: $(tail -3 "$WORK/pctx_oracle.log")"; fi
build_gen main "$LIB" || fail_setup "the generator does not build"
kit_objs "$ROOT/memfn/src" "$WORK/trk" -DMF_TRACE || fail_setup "the trace kit (-DMF_TRACE) does not compile"
build_gen trace "$WORK/trk"/*.o || fail_setup "the trace generator does not build"
site_hashes main
level_table || fail_setup "the kit's level listing (tests/memfn/simd_levels.c, target_text.py) could not be read"
# THE LEVEL-LIST COVERAGE (K38-3, [r1s1 S1-15]; N2 [r214 ENUM-2], PREM-8):
# every level the kit lists of THIS HOST's family that vrun SERVES is admitted
# by a target this run's pass list runs on this host, else its cells are never
# measured: a named failure, not a skip. Another family's level is SKIPPED and
# counted; a level vrun does not serve has no floored cell to measure
# (reported and counted, its cells held at exactly 0 by cell_checks)
skipped_lv=0 unserved_lv=0 skipped_fam=0
srv=" $(awk '$1 == "served" { $1 = ""; print }' "$WORK/levels.txt") "
while read -r _ stamp _ fam; do
    if [ "$fam" != "$HOST_FAMILY" ]; then
        echo "level $stamp: SKIPPED (family $fam, this host's $HOST_FAMILY)"; skipped_lv=$((skipped_lv + 1)); continue
    fi
    case "$srv" in *" $stamp "*) ;; *)
        echo "level $stamp: not served by vrun: no cells (vrun_levels; its cells held at exactly 0)"
        unserved_lv=$((unserved_lv + 1)); continue ;;
    esac
    run_by=""
    for tgt in $TARGETS; do
        case " ${G2P_SKIP_ARMS:-} " in *" $tgt "*) continue ;; esac
        host_has "$tgt" || continue
        grep -qE "^admits $tgt( .*)? $stamp( |$)" "$WORK/levels.txt" && run_by="$run_by $tgt"
    done
    if [ -n "$run_by" ]; then tp=$((tp + 1)); echo "level $stamp: run by$run_by"
    else note "level $stamp has no runnable target (pass list: $TARGETS)"; fi
done < <(grep '^level ' "$WORK/levels.txt")
passes_run=0
for tgt in $TARGETS; do
    if host_other_family "$tgt"; then
        echo "SKIPPED ARM $tgt: family $(target_family "$tgt"), this host's $HOST_FAMILY (another family: counted, not a failure)"
        skipped_fam=$((skipped_fam + 1))
        continue
    fi
    case " ${G2P_SKIP_ARMS:-} " in *" $tgt "*) skip_why="G2P_SKIP_ARMS" ;; *) skip_why="" ;; esac
    [ -n "$skip_why" ] || host_has "$tgt" || skip_why="this host lacks the target's ISA"
    if [ -n "$skip_why" ]; then
        echo "SKIPPED ARM $tgt: $skip_why; its passes NOT run"
        skipped=$((skipped + 1))
        continue
    fi
    passes_run=$((passes_run + 1))
    for lev in 0 1; do
        tag="$tgt.$lev"
        cp "$WORK/main.gen" "$WORK/$tag.gen"
        one_pass "$tag" "$tgt" "$lev"
        grep -h '^FAIL' "$WORK/$tag.gen.log" "$WORK/$tag.run.log" | head -20
        grep -h '^G2PGEN' "$WORK/$tag.gen.log"
        gf=$(grep -h '^g2_pres_gen failures:' "$WORK/$tag.gen.log" | grep -oE '[0-9]+$')
        if [ "${gf:-x}" != 0 ]; then note "$tag: the generator failed ${gf:-?} sites"; else tp=$((tp + 1)); fi
        read -r p f < <(counts "$WORK/$tag.run.log")
        if [ "$p" = x ] || [ "$f" = x ]; then note "$tag: the recording driver printed no counts"
        else tp=$((tp + p)); tf=$((tf + f)); echo "$tag recording driver: passed $p failed $f"; fi
        grep -h '^G2P ' "$WORK/$tag.run.log"
        if [ -z "${G2P_NOASAN:-}" ]; then
            read -r p f < <(counts "$WORK/$tag.asan.log")
            if [ "$p" = x ] || [ "$f" = x ]; then
                note "$tag: the ASan+UBSan driver printed no counts ($(grep -m1 'ERROR\|runtime error' "$WORK/$tag.asan.log"))"
            else
                tp=$((tp + p)); tf=$((tf + f)); echo "$tag ASan+UBSan driver: passed $p failed $f"
                grep -h '^FAIL' "$WORK/$tag.asan.log" | head -10
                floor "$tag layout_A" "$(grep -h '^G2P layout_A=' "$WORK/$tag.asan.log" | cut -d= -f2)" "$FLOOR_LAYOUT_A"
            fi
        fi
        gv() { grep -h "^G2PGEN" "$WORK/$tag.gen.log" | grep -oE " $1=[0-9]+" | cut -d= -f2; }
        rv() { grep -h "^G2P $1" "$WORK/$tag.run.log" | grep -oE " $2=[0-9]+" | head -1 | cut -d= -f2; }
        for x in $FLOOR_ROUTE_SITES; do floor "$tag sites ${x%%:*}" "$(gv "${x%%:*}")" "${x#*:}"; done
        floor "$tag p2_refused" "$(gv p2_refused)" "$FLOOR_P2_REFUSED"
        floor "$tag ctl_nopart" "$(gv ctl_nopart)" "$FLOOR_CTL_NOPART"
        floor "$tag ctl_two" "$(gv ctl_two)" "$FLOOR_CTL_TWO"
        cv() { grep -h "^G2PCTX " "$WORK/$tag.gen.log" | grep -oE " $1=[0-9]+" | cut -d= -f2; }
        for x in $CTX_TABLE; do
            if [ "$(cv "${x%%:*}")" = "${x#*:}" ]; then tp=$((tp + 1))
            else note "$tag: LC-1a ctx table ${x%%:*}=$(cv "${x%%:*}") (want ${x#*:})"; fi
        done
        for x in $FLOOR_CTX; do floor "$tag ctx ${x%%:*}" "$(cv "${x%%:*}")" "${x#*:}"; done
        for x in $FLOOR_REACH; do floor "$tag reach ${x%%:*}" "$(rv reach "${x%%:*}")" "${x#*:}"; done
        re=$(grep -h '^G2P reach' "$WORK/$tag.run.log" | sed 's/.*reentry//')
        for x in $FLOOR_REACH_RE; do
            floor "$tag reentry ${x%%:*}" "$(echo "$re" | grep -oE "${x%%:*}=[0-9]+" | cut -d= -f2)" "${x#*:}"
        done
        sc=$(grep -h '^G2P checks' "$WORK/$tag.run.log" | sed 's/.*scan_sites//')
        for x in $FLOOR_SCAN_SITES; do
            floor "$tag scan sites ${x%%:*}" "$(echo "$sc" | grep -oE "${x%%:*}=[0-9]+" | cut -d= -f2)" "${x#*:}"
        done
        floor "$tag cover" "$(rv checks cover)" "$FLOOR_COVER"
        floor "$tag extent" "$(rv checks extent)" "$FLOOR_EXTENT"
        floor "$tag records" "$(rv checks records)" "$FLOOR_RECORDS"
        floor "$tag nearmiss" "$(rv checks nearmiss)" "$FLOOR_NEARMISS"
        floor "$tag nm_sound" "$(rv checks nm_sound)" "$FLOOR_NM_SOUND"
        floor "$tag nm_uses" "$(rv checks nm_uses)" "$FLOOR_NM_USES"
        floor "$tag witnesses" "$(rv sites witnesses)" "$FLOOR_WITNESSES"
        # K38-2's populations, the generator's census and the driver's
        floor "$tag neg_omin" "$(gv neg_omin)" "$FLOOR_NEG_OMIN"
        floor "$tag wk4_omin" "$(gv wk4_omin)" "$FLOOR_WK4_OMIN"
        floor "$tag k_signed" "$(gv k_signed)" "$FLOOR_K_SIGNED"
        floor "$tag k_nonpos" "$(gv k_nonpos)" "$FLOOR_K_NONPOS"
        floor "$tag partial" "$(gv partial)" "$FLOOR_PARTIAL"
        floor "$tag room" "$(gv room)" "$FLOOR_ROOM"
        floor "$tag wk3_cases" "$(gv wk3_cases)" "$FLOOR_WK3_CASES"
        floor "$tag partial_hits" "$(rv k382 partial_hits)" "$FLOOR_PARTIAL_HITS"
        floor "$tag neg_records" "$(rv k382 neg_records)" "$FLOOR_NEG_RECORDS"
        floor "$tag below_hits" "$(rv k382 below_hits)" "$FLOOR_BELOW_HITS"
        floor "$tag wk4_low" "$(rv k382 wk4_low)" "$FLOOR_WK4_LOW"
        floor "$tag presence checks" "$(rv presence checks)" "$FLOOR_PRES_CHECKS"
        floor "$tag presence below" "$(rv presence below)" "$FLOOR_PRES_BELOW"
        [ "$(rv presence generic)" = 0 ] && tp=$((tp + 1)) || note "$tag: $(rv presence generic) sites rendered by the generic row on an on_miss_leaves 1 pass"
        wide_floors "$tag"
        # the §3.5 witnesses: each green AND reached, in the recording driver
        # and the ASan+UBSan one; W-K3's own witness reached in the generator
        wk=$(grep -h '^G2P wk ' "$WORK/$tag.run.log")
        if [ "$wk" = "G2P wk L1=1/1 L1b=1/1 K1=1/1 K2=1/1 K1b=1/1 (green/reached)" ]; then tp=$((tp + 1))
        else note "$tag: the §3.5 witnesses are not all green and reached (${wk:-no line})"; fi
        if [ -z "${G2P_NOASAN:-}" ]; then
            wk=$(grep -h '^G2P wk ' "$WORK/$tag.asan.log")
            if [ "$wk" = "G2P wk L1=1/1 L1b=1/1 K1=1/1 K2=1/1 K1b=1/1 (green/reached)" ]; then tp=$((tp + 1))
            else note "$tag: the §3.5 witnesses (ASan+UBSan) are not all green and reached (${wk:-no line})"; fi
        fi
        if grep -qE "^G2PWK3 $tgt\.(default|lever) site [0-9]+ reached" "$WORK/$tag.gen.log"; then tp=$((tp + 1))
        else note "$tag: W-K3's witness (stated rates m > h) did not reach"; fi
        # R-38 Part D D3: the record census, joined to G2's own counts (every
        # pass since FIXIND-2; the floors are the default pass's)
        d3=$(d3_pass "$tag" "$tgt" 1 "$ROOT/docs/design/memfn/span_pick/census0.py" "$lev")
        echo "$d3" | grep '^RPCENSUS\|^FAIL' | head -12
        nd3=$(echo "$d3" | grep -c '^FAIL')
        if [ "$nd3" = 0 ]; then tp=$((tp + 1)); else note "$tag: D3's record census: $nd3 failure line(s)"; fi
        if [ "$lev" = 0 ]; then
            dl=$(echo "$d3" | grep '^RPCENSUS')
            [ -n "$dl" ] || note "$tag: D3's census printed no RPCENSUS line"
            for x in $FLOOR_D3; do
                floor "$tag D3 ${x%%:*}" "$(echo "$dl" | grep -oE " ${x%%:*}=[0-9]+" | cut -d= -f2)" "${x#*:}"
            done
        fi
        for x in $SIMD_FLOORS; do
            [ "${x%%:*}" = "$tgt" ] || continue
            IFS=: read -r _ f16 f32 fvec <<< "$x"
            s16=$(gv simd16); s32=$(gv simd32)
            vec=$(grep -h '^G2P vec_reads=' "$WORK/$tag.run.log" | cut -d= -f2)
            if [ "$f16" = 0 ]; then
                [ "${s16:-x}" = 0 ] && tp=$((tp + 1)) || note "$tag: ${s16:-?} w16 arms on a target that admits none"
            else floor "$tag simd16" "$s16" "$f16"; fi
            if [ "$f32" = 0 ]; then
                [ "${s32:-x}" = 0 ] && tp=$((tp + 1)) || note "$tag: ${s32:-?} w32 arms on a target that admits none"
            else floor "$tag simd32" "$s32" "$f32"; fi
            [ "$fvec" = 0 ] || floor "$tag vector loads" "$vec" "$fvec"
        done
        # the per-level cells (K38-3): arm ENTRIES per (level, layout)
        grep -h '^G2P cells ' "$WORK/$tag.run.log"
        while read -r cl; do
            case "$cl" in CELLOK*) tp=$((tp + 1)) ;; CELLSKIP*) cellskip=$((cellskip + 1)) ;; *) note "${cl#CELLFAIL: }" ;; esac
        done < <(cell_checks "$tag" "$tgt")
    done
    # the lever's reach (plant C's witness): every witness's scan moved
    read -r mv nw < <(moved "$tgt")
    echo "lever $tgt: $mv of $nw witnesses' text scan moved (default vs run-tie-left)"
    floor "$tgt lever witnesses read" "$nw" "$FLOOR_WITNESSES"
    if [ "$mv" = "$nw" ]; then tp=$((tp + 1)); else note "$tgt: only $mv of $nw witnesses' scan moved under run-tie-left"; fi
done

# THE PASSES-RUN FLOOR (r224 CHECK-5, K35): a target dropped from the pass list reads green on
# its own "exactly 0" row (SIMD_FLOORS is read only inside the loop), so the count of passes RUN
# per host family is a literal: amd64 runs x86-64-v3, x86-64 and generic; arm64 runs generic and
# armv8-a. An operator's G2P_SKIP_ARMS is a declared skip and exempt (its SKIPPED line is printed)
case "$HOST_FAMILY" in amd64) want_passes=3 ;; arm64) want_passes=2 ;; *) want_passes=0 ;; esac
if [ -n "${G2P_SKIP_ARMS:-}" ] || [ "$passes_run" -ge "$want_passes" ]; then tp=$((tp + 1))
else note "passes RUN floor: $passes_run target passes ran on a $HOST_FAMILY host, want $want_passes (a target fell out of the pass list: TARGETS=$TARGETS)"; fi

# 5g. THE GENERIC PASS: on_miss_leaves 0, every site the generic row's
tag=generic.oml0
cp "$WORK/main.gen" "$WORK/$tag.gen"
one_pass "$tag" generic 0 0
grep -h '^FAIL' "$WORK/$tag.gen.log" "$WORK/$tag.run.log" | head -20
grep -h '^G2PGEN' "$WORK/$tag.gen.log"
gf=$(grep -h '^g2_pres_gen failures:' "$WORK/$tag.gen.log" | grep -oE '[0-9]+$')
if [ "${gf:-x}" != 0 ]; then note "$tag: the generator failed ${gf:-?} sites"; else tp=$((tp + 1)); fi
read -r p f < <(counts "$WORK/$tag.run.log")
if [ "$p" = x ] || [ "$f" = x ]; then note "$tag: the recording driver printed no counts"
else tp=$((tp + p)); tf=$((tf + f)); echo "$tag recording driver: passed $p failed $f"; fi
grep -h '^G2P ' "$WORK/$tag.run.log"
if [ -z "${G2P_NOASAN:-}" ]; then
    read -r p f < <(counts "$WORK/$tag.asan.log")
    if [ "$p" = x ] || [ "$f" = x ]; then
        note "$tag: the ASan+UBSan driver printed no counts ($(grep -m1 'ERROR\|runtime error' "$WORK/$tag.asan.log"))"
    else
        tp=$((tp + p)); tf=$((tf + f)); echo "$tag ASan+UBSan driver: passed $p failed $f"
        grep -h '^FAIL' "$WORK/$tag.asan.log" | head -10
    fi
fi
gv() { grep -h "^G2PGEN" "$WORK/$tag.gen.log" | grep -oE " $1=[0-9]+" | cut -d= -f2; }
rv() { grep -h "^G2P $1" "$WORK/$tag.run.log" | grep -oE " $2=[0-9]+" | head -1 | cut -d= -f2; }
floor "$tag generic sites (generator)" "$(gv generic)" "$FLOOR_GENERIC"
# D3: the generic pass's records, counted APART (outside the equalities: the
# generic row's run part is inline, C2's classifier skips it); a G2 run part
# line there, or any other failure line, is still a failure
d3=$(d3_pass "$tag" generic 0 "$ROOT/docs/design/memfn/span_pick/census0.py")
echo "$d3" | grep '^RPCENSUS\|^FAIL' | head -12
nd3=$(echo "$d3" | grep -c '^FAIL')
if [ "$nd3" = 0 ]; then tp=$((tp + 1)); else note "$tag: D3's record census: $nd3 failure line(s)"; fi
floor "$tag generic sites (driver)" "$(rv presence generic)" "$FLOOR_GENERIC"
floor "$tag presence checks" "$(rv presence checks)" "$FLOOR_PRES_CHECKS"
floor "$tag presence below" "$(rv presence below)" "$FLOOR_PRES_BELOW"
floor "$tag neg_omin" "$(gv neg_omin)" "$FLOOR_NEG_OMIN"
wk=$(grep -h '^G2P wk ' "$WORK/$tag.run.log")
if [ "$wk" = "G2P wk L1=1/1 L1b=1/1 K1=1/1 K2=1/1 K1b=1/1 (green/reached)" ]; then tp=$((tp + 1))
else note "$tag: the §3.5 witnesses are not all green and reached (${wk:-no line})"; fi

# THE DENY PASS (R-38 Part D, [r1pd F6, F7]): every site under the
# run-verify-wide deny; the generator holds every verified extent to the
# findable stretch; a refusal is a generator failure (floor 0)
tag=generic.deny
cp "$WORK/main.gen" "$WORK/$tag.gen"
one_pass "$tag" generic 0 1 1
grep -h '^FAIL' "$WORK/$tag.gen.log" "$WORK/$tag.run.log" | head -20
gf=$(grep -h '^g2_pres_gen failures:' "$WORK/$tag.gen.log" | grep -oE '[0-9]+$')
if [ "${gf:-x}" != 0 ]; then note "$tag: the generator failed ${gf:-?} sites"; else tp=$((tp + 1)); fi
read -r p f < <(counts "$WORK/$tag.run.log")
if [ "$p" = x ] || [ "$f" = x ]; then note "$tag: the recording driver printed no counts"
else tp=$((tp + p)); tf=$((tf + f)); echo "$tag recording driver: passed $p failed $f"; fi
if [ -z "${G2P_NOASAN:-}" ]; then
    read -r p f < <(counts "$WORK/$tag.asan.log")
    if [ "$p" = x ] || [ "$f" = x ]; then note "$tag: the ASan+UBSan driver printed no counts"
    else tp=$((tp + p)); tf=$((tf + f)); echo "$tag ASan+UBSan driver: passed $p failed $f"; fi
fi
# D3 on the deny pass (FIXIND-2): the census's equalities hold under the deny too
d3=$(d3_pass "$tag" generic 1 "$ROOT/docs/design/memfn/span_pick/census0.py" 0 1)
echo "$d3" | grep '^RPCENSUS\|^FAIL' | head -12
nd3=$(echo "$d3" | grep -c '^FAIL')
if [ "$nd3" = 0 ]; then tp=$((tp + 1)); else note "$tag: D3's record census: $nd3 failure line(s)"; fi
for x in $FLOOR_DENY; do
    floor "$tag ${x%%:*}" "$(grep -h '^G2PWIDE' "$WORK/$tag.gen.log" | grep -oE " ${x%%:*}=[0-9]+" | cut -d= -f2)" "${x#*:}"
done

# the records: the seam's format, held by the family before the oracle reads them
ls "$WORK"/*.rec.tsv > /dev/null 2>&1 || fail_setup "no pass wrote records"
bad=$(cat "$WORK"/*.rec.tsv | awk -F'\t' '
    /^#/ { next }
    NF != 10 || $2 !~ /^(entry|reentry)$/ || $3 !~ /^([0-9a-f][0-9a-f])*$/ || $4 !~ /^[0-9]+$/ ||
    $5 !~ /^-?[0-9]+$/ || $6 !~ /^[0-9a-f]{64}(,[0-9a-f]{64})*$/ || $7 !~ /^[0-9]+$/ ||
    $8 !~ /^[0-9]+$/ || $9 !~ /^([0-9]+|MISS)$/ || $10 !~ /^(-?[0-9]+(,-?[0-9]+)*)?$/ { b++ }
    END { print b + 0 }')
if [ "$bad" = 0 ]; then tp=$((tp + 1)); else note "$bad oracle records break the seam's format"; fi
o=$(oracle_step)
nrec=$(($(wc -l < "$WORK/records.tsv") - 1))
case "$o" in
OWED) note "ORACLE OWED: $ORACLE is absent; $nrec records written, NOT checked" ;;
0\ *) if echo "$o" | grep -q "rows=$nrec violations=0"; then tp=$((tp + 1)); echo "oracle: green over $nrec records ($o)"
      else note "the oracle's trailer does not count every record ($o; $nrec records)"; fi ;;
*)    note "the oracle: $o (see its VIOLATION lines)"; grep -m 20 '^VIOLATION' "$WORK/oracle.log" ;;
esac
# R-55 LC-1b: G2's LANDMARK-CONTEXT family (run_g2_pctx.sh, its own stream, seed and floors), its counts added
G2PC_NOASAN="${G2P_NOASAN:-}" TMPDIR="$WORK" LIB="$LIB" CC="$CC" "$TIMEOUT_BIN" 1800 bash "$ROOT/memfn/tests/run_g2_pctx.sh" > "$WORK/pctx.log" 2>&1
grep -E '^(FAIL|UNREACHED|PASS |floors:|text-only)' "$WORK/pctx.log" | head -40
read -r p f < <(counts "$WORK/pctx.log")
if [ "$p" = x ] || [ "$f" = x ]; then note "the landmark-context family (run_g2_pctx.sh) printed no counts: $(tail -2 "$WORK/pctx.log")"
else tp=$((tp + p)); tf=$((tf + f)); echo "landmark-context family: passed $p failed $f"; fi
echo "skipped arms: $skipped"
echo "other-family (host $HOST_FAMILY): $skipped_fam arm(s) and $skipped_lv level(s) SKIPPED, $cellskip cell line(s) SKIPPED (counted, not failures); levels not served by vrun: $unserved_lv"
[ "$skipped" -eq 0 ] || note "$skipped target arm(s) skipped: the family's floors are per pass, a skip is not a pass"
echo "checks passed: $tp"
echo "checks failed: $tf"
[ "$tf" -eq 0 ]
