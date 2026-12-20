## checks REQUEST 1 (r256, 2026-12-19): two TWIN-CONTROL plants (is the LC-1a twin a real reader control?)
Tree: SUBJECT 9ace1f22d (as the V-plants). Family: G2-P (bash memfn/tests/run_g2_pres.sh). Expect: DETECTED via
"LC-1a twin" FAIL lines (twins floor too). Why: brief's THE TWIN question; no V-plant breaks a READER (V14 breaks
kit_presence_check, a CHECK; S4661 the run view's len, not its set pointer).
- W1 (a member reader reads the CONTEXT as its own term): memfn/src/presence.c, count 1
  BEFORE: `    return &p->term[p->nterm ? p->nterm - 1 : 0];`
  AFTER:  `    return &p->term[0];   /* PLANT W1 */`
- W2 (the run view's set pointer not advanced over the context; len right): memfn/src/presence.c, count 1
  BEFORE: `    v.set += c.w;`
  AFTER:  `    v.set += 0 * c.w;   /* PLANT W2 */`
(I probe both generator-only on my side too; the full G2 verdict is what I ask for.)
