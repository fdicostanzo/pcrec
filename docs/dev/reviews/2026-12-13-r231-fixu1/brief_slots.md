# CRITIC slots (opus): fixu1 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-fixu1/slots.md (pre-created; APPEND only). Scratch: .../crit-fixu1/slots/.
Deliver: .../crit-fixu1/slots.deliver (lanecheck NAME = slots). You do NOT use the plants. You are the ONE lens that
verifies the owner's quotes (D208 add. 6; "fixcap3: go") word for word against the record at e2b0a8d53.

THE ONE QUESTION (slot tracing + rulings): is `EngineFit.caps_verdict` what the subject says it is — "the `captures` row's
ONE recorded verdict ... Three readers and no re-derivation" (internal.h), "one recorded verdict decides this"
(cli.md §1.13¶1) — and does it serve RF-2 as the design defines it?
 (a) Trace the slot: every writer (grep), what it is computed FROM (the row's mask, the row's own inputs, or a
     re-spelling of them), every reader (grep the field, the enum values, and the local `caps_verdict`), and every
     producer of an `EngineFit` (or a copy of `cx->job->fit`) that does not pass through the write: what value does each
     reader see there, and is the zero default (`CAPV_NONE`, "so a zeroed fit reads no capture slots") ever USED
     (the owner's no-silent-defaults rule in COMMON)? Include set/compound/part compiles and retry compiles
     (compile_driver's retry ladder) if they build fits.
 (b) Read RF-2 in tdfa_arch.md (its site row 2 and the RF-2 unit text) and fixcap_design.md (§4.2 sites 1, 2 and 27,
     §4.7, §9 U1/U4) at e2b0a8d53: does the verdict's DERIVATION stay true when U4 makes row 1 admit patterns with LIVE
     fixed-offset groups (§4.7 names a THIRD explanation, "every slot dead or derived from the match span")? i.e. is the
     NONE/DEAD/LIVE split the row's recorded answer, or an inference from the mask that U4 will make false? Then check
     the rulings in COMMON (D44 item 6, D67 note 1, D124, D208 add. 6, the manager's D77 ruling) agree with the code and
     name their consequences.
