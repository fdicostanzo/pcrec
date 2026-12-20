# Search sites and the memfn kit
verified: 1852c5f75fb75bca411785f7762c06407cad9e80 2026-12-19

**Delegation** (D146): pcrec hands a search SITE to the kit as a description: the operation, operands,
pcrec's proven FACTS (span bounds, anchoring, a density hint), fusion hooks. The kit returns the C text and owns
every choice inside (SIMD forms, the scalar fallback, libc calls). pcrec does no cost comparison; the seam
carries facts, never methods (D157). Targets are opaque tokens pcrec validates by asking the kit (D146 add. 1).
Umbrella [MEMFN]; kit requests are filed by main only (memfn/docs/requests.md).

**Layers** (D147): the scalar algorithm stays live and improvable forever; SIMD is a layer that must beat the
CURRENT scalar best; acceptance readings report both. D210 (2026-12-14): SIMD stays OFF by default; a
competitor loss is answered by a better scalar ALGORITHM first; `-fmemfn-simd` (docs/spec/cli.md §1.24; §1.16 ¶5 gives the default) is the
end-stage lever. Note (journal 2026-12-15): glibc memchr is SIMD inside, so the "scalar" arm already gets libc
SIMD at memchr sites.

**Closed record: walk vs V1** (Frank 2026-10-21; docs/design/memfn/walk_vs_v1_record.md): set-FIND uses the
walk when the subject is unknown. V1 (8-byte SWAR set search, mask kept between calls), M64, flatten and the
adaptive twin were measured and CLOSED: dense predictable stops make per-stop bookkeeping cost more than the
skip saves. Do not retry without new evidence (docs/design/memfn/walk_vs_v1_record.md §6). flipspike's (d), a resumable SWAR mask search kept across candidates (not memchr, which
it was slower than), repeated it: REFUTED in scalar form, its SIMD form not measured (D210).

**Open search-cost evidence: [OPT-A]** (rare-byte pick, memchr2/3, multi-byte literal search; not started,
selected by measurement in an [OPTLOOP] cycle).
- jitloss (docs/dev/lanes/jitloss_report.md): of the 34 syntax@0.2 cells lost to pcre2-jit (SCATTERED) the report classes 33: 13 are
  memchr restarted per candidate on a frequent first byte (54-76% of cycles in glibc memchr; the source also says
  11 of the 13 did not reproduce), 2 DFA table loop with no skip, 5 VM route, 13 marginal. Owner: filed as optimization evidence on [OPT-A], NOT widened into
  [FLIP-LOSSES].
- flipspike (c) memchr2/3: WEAK (3 of 25 K1 patterns), moved to [OPT-A].
- Kit request R-53 (multi-position byte-set find, k=1 first), built scalar FIRST (D210); the negative-class arm is a suggestion (owner to kit, 12-15). Kit designs R-53 k=1 + R-54 together: an arch note on the kit branch, then its review round.

**Where search work lands now.** Owner 2026-12-15 "negspan-design: let's start kit on spans": kit request R-54 (amendment 1, the STAY seam, D211 DIS-1..6; D211 add. 1: owner confirmed pcrec
states the STAY SET once, the kit derives exit/count and returns a per-state skip-or-step verdict via `mf_ask`;
`pick_skip_states` keeps eligibility, order, the 4 cap; RM-5, main's pure-stay primitive, lands before the kit's RM-1), the
CLASS-RUN SKIP site (first byte outside a state's stay set; composes R-53 k=1; a skip-or-step choice row; the M2.1
stay skip `pick_skip_states`, still pcrec-emitted, delegated first), pcrec umbrella [CLASS-RUN-SKIP]; instances
[OPT-NEG], [OPT-3-RUNEND] (a), [PRIME-SPAN] (scheduled with the spans work, owner prime-span-in-unit; the kit's R-54 design names the priming
walk); pcrec's half not started; R-55 ([FLIP-LOSSES] unit 3: landmark context on PRE entries; landctx_design.md rev 3.1; LC-0 + LC-1a + LC-1b LANDED (MF_SITE_ABI 31, `ctx_exact`, negative-start run span; LC-1b: the `pc` table, `--memfn=no-pres-ctx` public deny row, G2 pctx family; main landing lane lc1bland, Linux legs there); owner D212 add. 3: public `--memfn=no-pres-ctx` at LC-1b; LC-2 is main's unit 4); R-56 landed (b7ecccc9b); R-57 answered (the memgate peak move is main's U3, intended, no action). Kit open defects: K187 and S3061 delivered (PR #6; S3061 stays bounded-open); [FLIP-LOSSES] (E) is [CLASS-RUN-SKIP]'s first consumer. Rest of [SPAN-ISEL] stays
unscheduled. A kit kernel change follows memfn/CLAUDE.md and its pins land in the same commit. Landmark walk family: [LANDWALK].
