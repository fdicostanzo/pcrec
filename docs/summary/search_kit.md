# Search sites and the memfn kit
verified: a4258586a0fd8d72f03325f1897c1a5566b196e9 2026-12-23

**Delegation** (D146): pcrec hands a search SITE to the kit as a description: the operation, operands,
pcrec's proven FACTS (span bounds, anchoring, a density hint), fusion hooks. The kit returns the C text and owns
every choice inside (SIMD forms, the scalar fallback, libc calls). The seam carries facts, never methods (D157). Targets are opaque tokens pcrec validates by asking the kit (D146 add. 1).
Umbrella [MEMFN]; kit requests are filed by main only (memfn/docs/requests.md).

**Layers** (D147): the scalar algorithm stays live and improvable forever; SIMD is a layer that must beat the
CURRENT scalar best; acceptance readings report both. D210 (2026-12-14): SIMD stays OFF by default; a
competitor loss is answered by a better scalar ALGORITHM first; `-fmemfn-simd` (docs/spec/cli.md §1.24; §1.16 ¶5 gives the default) is the
end-stage lever. glibc memchr is SIMD inside, so the "scalar" arm gets libc SIMD there.

**Closed record: walk vs V1** (Frank 2026-10-21; docs/design/memfn/walk_vs_v1_record.md): set-FIND uses the
walk when the subject is unknown. V1 (8-byte SWAR set search, mask kept between calls), M64, flatten and the
adaptive twin were measured and CLOSED: dense predictable stops make per-stop bookkeeping cost more than the
skip saves. Do not retry without new evidence (§6 there). flipspike's (d), a resumable SWAR mask search, repeated it: REFUTED in scalar form, SIMD not measured (D210).

**Open search-cost evidence: [OPT-A]** (rare-byte pick, memchr2/3, multi-byte literal search; not started,
selected by measurement in an [OPTLOOP] cycle).
- jitloss (docs/dev/lanes/jitloss_report.md): most of the syntax@0.2 losses to pcre2-jit are memchr restarted per candidate on a frequent first byte; evidence on [OPT-A], NOT widened into [FLIP-LOSSES].
- flipspike (c) memchr2/3: WEAK (3 of 25 K1 patterns).
- Kit request R-53 (byte-set find, k=1; scalar first, D210) is designed with R-54 on the kit branch. 2026-12-20: owner "spans u1 go: go"; U1 (byte-identical seam refactor) BUILT there, its code round owed; D212 add. 4 lifts the opt hold for pcrec hunks of steps through U5 (not a build go); D186 add. 3: regime rows read only a caller-named `--analysis`.

**Where search work lands now.** Kit request R-54 (amendment 1, the STAY seam, D211 DIS-1..6; D211 add. 1: pcrec
states the STAY SET once, the kit derives exit/count and returns a per-state skip-or-step verdict via `mf_ask`;
`pick_skip_states` keeps eligibility, order, the 4 cap; RM-5, main's pure-stay primitive, lands before the kit's RM-1), the
CLASS-RUN SKIP site (first byte outside a state's stay set; composes R-53 k=1; the M2.1
stay skip, still pcrec-emitted, delegated first), pcrec umbrella [CLASS-RUN-SKIP]; instances
[OPT-NEG], [OPT-3-RUNEND] (a), [PRIME-SPAN] (scheduled); pcrec's half not started; R-55 ([FLIP-LOSSES] unit 3: landmark context on PRE entries; landctx_design.md rev 3.1; LC-0/LC-1a/LC-1b and main's unit 4 LANDED; public deny `--memfn=no-pres-ctx`, D212 add. 3). Kit defect S3061 stays bounded-open. First consumer: [FLIP-LOSSES] (E). Rest of [SPAN-ISEL] unscheduled.

**Search choice: BUILD GO** for KEEP, PAIR, SPAN, TABLE in that order (D221, an exception to the opt hold; docs/design/memfn/look_locate.md; RM landed 71e5379cc). One at a time: recount, full tests, code round, timing; a loss of an unaccepted kind goes back to the owner. KEEP = a needed byte's early test stays (kit R-58), LANDED 2026-12-23 (b3a7800cf, one named loss accepted by D221 add. 1); PAIR (two losses accepted, D221 add. 2; untimed) = a byte pair priced as two searches (R-60; built, reviewed); SPAN = search a lookbehind's rarer byte; TABLE = the `-e utf8` rate table, one rate for continuation bytes (D215 add. 2). Accepted losses: D220, D186 add. 4, D221 (JSON, x47 at worst). K199 stays open.
**Language tables** (D215, D223; [UTF8-LANG-TABLES], after TABLE): counts kept, text not stored; korean, russian, greek, tamil, thai, czech, persian go in; spanish, german, burmese do not for now.
