u2cause evidence (lane u2cause, 2026-12-29). All read on the Mac; no x86 timing. The bundle the listings come from is lane
u2time's Mac bundle (u2time_bundle.py over u2time_pop.tsv at 2ec23723d's src, the same src as 6ca3c31b9).

asm/                 the readings. NAME.ARM.TOOL.s: ARM o = OLD (--memfn=no-walk-vector), n = NEW (default), g = NG (the guard text,
                     tests/memfn/timing/u2cause_variant.py); TOOL g2 / gcc16-arm-O2 = gcc-16 -O2 -S for arm64; g2ch = the same with
                     -fno-tree-ch; cx2 = Apple clang 21 -target x86_64-linux-gnu -O2 -S (with asm/xinc_string.h as string.h,
                     prototypes only). The scan is _rx__search (gcc) / rx_search (clang x86).
                     n0530 ([[:upper:]]{2})\b, c0082 \d{16}, c0069 [a-z]*\b[0-9].
asm.sh, flagtry.sh, popch.sh   the commands (scratch paths as run): -S of one row; a gcc flag's effect on OLD and NEW; that over
                     the 99 gcc-16 -O2 movers.
loops_O2.txt         `;; N loops found` of rx__search in gcc-16 -O2's ch2 dump, OLD then NEW, over the 99 gcc-16 -O2 movers of the
                     Mac census (u2time_evidence/mac_census.tsv): 98 go 2 -> 3 (one loop + the root -> two), 1 goes 2 -> 4.
popch_O2.txt         -fno-tree-ch over the same 99: OLD's rx__search code unchanged on 86; NEW+F never equals OLD (whole-function text).
mac_census.tsv       u2cause_build.py's census on the Mac (gcc-16, clang 21): guard built for every row; NG's code is NEW's on none;
                     the aligned arms differ only by nops on 27 of 42 rows (arm64).
mac_plumbing_verdict.txt   the job's run and ana on the Mac, ROUNDS=2, MIN_NS=0.2 ms, REPS=3, load 2.4: VOID on its own null
                     (by design: a plumbing run; not a result; the rule names it).
