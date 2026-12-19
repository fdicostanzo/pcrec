# CRITIC fix-induced (opus): memfn-landctx4-design (r254, sized one-critic re-check)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx4-design/COMMON.md first. Your dir: <round>/fixind/.

ONE QUESTION: for each of rev 3's fixes PFX-1, CHECKS-2 and CHECKS-3, does what the fix ADDS (a split, a call order,
a record, a join, a second render, a sink, a plant, a floor) hold when traced in today's code, and can each check it
adds fail?
 (a) PFX-1, the shape (i) split of `fn_define` into DECIDE (`ofs_fn_decide`) and RENDER (`ofs_fn_render`) halves at
     LC-0 (rev 3: "THE FUNC DEFINE'S TWO HALVES", "THE BYTE-IDENTITY STATEMENT", THE EVALUATION ORDER step 4, "THE
     READERS OF THE RECORD", PREMISE TEST 4, the Units row LC-0, plants `pctx-split-order` and
     `pctx-comment-before-decide`). List the EMISSION ORDER of every writer on each sink the split touches (the define
     sink, the use sink, the PREFIX fit test's counting sink, the MFTRACE/CANDTRACE stream), at T and under the split,
     and for every state the decide half writes (site record fields, art fields, arena names, kb buffers, the plan) every
     reader and when it runs. Check the byte-identity statement against EVERY caller of `fn_define` (find them by grep,
     do not take rev 3's list) and every failure path. Check `fn_plan` as specified (where it is declared, which types it
     needs visible there, lifetimes of what it points to across the `run_comment` call, frame size). Check the plants:
     can `pctx-split-order` and `pctx-comment-before-decide` each fail, on which witness, and are they distinct from each
     other? The coordinator's prototype (kit/proto/) is one reading of the text; where the text admits another reading
     that changes bytes, that is a finding.
 (b) CHECKS-2 and CHECKS-3: THE REACH COUNTERS' SOURCE (the `G2SITE` trace join) and THE COMMENTS-OPEN RENDER. Do the
     trace records rev 3 names exist with the fields it reads (run the trace generator path or the trace compiler on
     witnesses; read trace_format.md and memfn/tests/run_g2_pres.sh `d3_pass`, run_part_census.py)? Can the join reach a
     NEW stream and every target pass the text claims? For the second define through a comments-open sink: what does a
     second define of the same site (or of its w = 0 twin) do to the art, its names and its once-per-art helpers, and so
     to the compared bytes? Can each of `pctx-comment-pc2`, `pctx-comment-before-decide`, `pctx-cmt-closed` and the
     reach floors fail, and which `run_comment` branches can the family draw?

Status lines owed (r253 ids): PFX-1, CHECKS-2, CHECKS-3.
Do NOT spend effort on: other r253 ids (the coordinator checks them), owner questions Q-1..Q-10 on their merits, owner
quotes, the spec-hunk ruling.
Compile cap: 300 (state matrix products first). Long family sweeps under scripts/watchdog.
Output: <round>/fixind/findings.md (pre-created; APPEND only). Deliver: <round>/fixind/deliver.txt.
Append each finding the moment you have it, one append per finding.
