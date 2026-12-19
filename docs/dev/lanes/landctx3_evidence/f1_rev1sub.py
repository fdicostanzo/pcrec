#!/usr/bin/env python3
"""PLANT rev1sub (r252 F1): substitute rev 1's kit_pres_landmark rule for the
HEAD loop in memfn/src/compose.c pres_layout_check, in a SCRATCH copy only.
usage: python3 -I f1_rev1sub.py <scratch-copy>/memfn/src/compose.c"""
import sys
f = sys.argv[1]; t = open(f).read()
old = """    for (unsigned i = 0; i < s->npspan; i++)
        if ((int)i != run && c->pres[i].verify) {
            member = 1;
            if (c->pres[i].order == 0) head = (int)i;
        }
"""
new = """    /* PLANT rev1sub: rev 1's kit_pres_landmark substituted for the head loop */
    int lmk_head = -1;
    for (unsigned i = 0; i < s->npspan; i++)
        if ((int)i != run && c->pres[i].verify) {
            member = 1;
            if (c->pres[i].order == 0) lmk_head = (int)i;
        }
    if (s->ret_pred == MF_NO_PRED || s->ret_pred >= s->npred) head = -1;
    else if (s->preds[s->ret_pred].fn_ref) head = run;
    else if (s->ret_pred == 0 && s->preds[0].nterm == 1) head = lmk_head;
    else head = -1;
"""
assert t.count(old) == 1, "anchor moved"
open(f, 'w').write(t.replace(old, new)); print("planted")
