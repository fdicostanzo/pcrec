# CRITIC soundness (opus): r216 memfn-classjump
Read RD/COMMON.md first (RD = /var/tmp/pcrec-claude/scratch/crit-memfn-classjump). Your dir: RD/sound/.

ONE question, two sub-parts:
(a) Is every answer the design's TEXT would produce correct? Hand-execute LITERALLY, with every kept caller guard in
    force, the B-jump text shape and proof of §2.3 (LOOP STATE `G`, HEAD, the back walk and its failure exit, TEST =
    wf_test_to less the proved RANGE (R0), NEXT = S-restart `C + 1` "sound with G kept"), each verify spelling row
    (`J-loop`, `J-rev`, `J-front`, the WF_SPAN_HEAD fallback), and arm 4's §2.4 algorithm with `F-v` and `F-lane` and
    §2.6's 4a/4c, at REAL cover sites: windows with wlo < 0 or wlo > 0, rest positions on both sides of the window, a
    window that is not the whole site, find-all resumption after a match, the hoisted bound `C + chi < N`, wf_raise's
    placement, F > 0. The study's oracle tests standalone scan functions whose window IS the whole site; it does not
    cover these. Build witnesses: take W's real emitted artifact for crafted patterns (e.g. a uniform class run with a
    literal or another class before/after it, a lookbehind-free prefix), splice the text the design specifies into its
    scan statement (classscan/splice.py and class_jump/splice.py show the method), and compare answers against
    python3 `re` (or against the unmodified artifact). Also check the §2.3 lemma's exclusion claims and the §2.4/§2.6
    read-bound proofs for those site shapes.
(b) COMPLEXITY (the owner's standing item). For each spelling (J-loop with G, J-rev and J-front without, arm 4's
    4a/4c, F-v vs F-lane), state the bound on bytes read in the subject length N and the window K, from the text, and
    measure it with COUNTS (instrument your own copy; never clocks) at N, 2N, 4N and K, 2K on the worst subject you
    can construct (e.g. where the REST test fails, or where back walks re-read remembered/unremembered bytes). Compare
    with today's A and D-hors at the same subject. A superlinear bound with no cap that binds first is a finding.

Output: RD/sound/findings.md (pre-created; APPEND only). DELIVER: RD/sound/DELIVER. Lens id prefix: SOUND-n.
