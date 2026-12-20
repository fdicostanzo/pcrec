# CRITIC checks (opus): memfn-lc0 — read <round>/COMMON.md FIRST.

ONE QUESTION: Does every check the subject adds, re-aims or leaves standing in the code it moves still FAIL on the
defect it names (a witness that reaches the site, a net that runs), and is every declaration in its row true?

Two sub-parts:
(a) THE ROWS THE SUBJECT WRITES: S4650 (DETECTED), S4651 (declared UNDETECTED; "no standing suite pins the comment's
    position"), the 7 re-aimed rows S691, S692, S695, S1097, S458, S1107, S3111 and the S3111 twin in
    memfn/tests/run_g2_pres.sh (`plant_spec`). Per row: does the SUBJECT plant break the SAME class as BASE's old plant
    (compare `TREE=plant:<ROW>` with `TREE=base-plant:<ROW>`, each against its own unplanted tree, on the row's own
    SAB_REACH/witness and a few of your own), classified SAME / SILENT-MOVE (rc 0, bytes differ) / LOUD (rc != 0)?
    Does its REACH print on the plant AND on the unplanted compiler (then it proves nothing, r144 GATE-1)? For S4651:
    search tests/ and memfn/tests/ for any standing net that compiles with `-fcomments` and compares bytes or comment
    order (goldens, codegen pins, G2's comment passes); is the UNDETECTED declaration true, and is a cheap standing
    detector available NOW rather than "owed at LC-1b"? Does LC-0's own gate (the coordinator's plant4651 sweep in
    kit/STATUS.md) red on it?
(b) THE ROWS THE SUBJECT DID NOT TOUCH but whose code it moved: every row in kit/anchor_map_subject.tsv (42 rows; their
    plants are prebuilt, kit/PLANTS.md gives build status). Per row: does the plant still BUILD (a plant that no longer
    compiles is a BUILD-FAILED ANOMALY in mech: read tests/mech/run_sabotage_matrix.sh's header), and does its SAB_AFTER
    still mean what its SAB_DESC says now that the line sits in another function or reads a moved local / an accessor?
    kit/anchor_map_base_vs_subject.diff lists the rows whose enclosing function changed. Spot-check a plant per moved
    function on its row's witness (SAME/SILENT/LOUD). Also: is there a standing check that would have caught a
    non-compiling plant before mech (m6read_check_sab_anchors, test-mech-*): name it or its absence.
Mech itself and G2 --plant runs are suites: request them via REQUEST.md if you need one (name the row and why).

Your lens dir: <round>/checks/ (findings.md pre-created; deliver.txt). Budget 500 compiles.
Append each finding the moment you have it. End with CRITIC COMPLETE + lanecheck (COMMON).
