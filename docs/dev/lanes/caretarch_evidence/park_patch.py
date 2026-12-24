"""park_patch.py TREE -- on top of row_patch.py, in a scratch copy only: the candidate-start skip opens at the state the scan is PARKED in
(the interior start a search returns to) instead of at `s0`, which a machine with a start-of-subject row never re-enters."""
import sys
p=sys.argv[1]+"/src/gen/emit_dfa.c"; s=open(p).read()
def sub(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub("static int dfa_s0_cell(const DfaForm *f)\n{","""static int dfa_park(const Dfa *d);
static int dfa_park_cell(const DfaForm *f)
{ int q = dfa_park(f->d); return q < 0 ? f->repr->dead_cell : f->repr->cell_of(q, f->d); }
static int dfa_s0_cell(const DfaForm *f)
{""")
sub("f->dir->bind, f->dir->statev, dfa_s0_cell(f),\n              f->dir->recv","f->dir->bind, f->dir->statev, dfa_park_cell(f),\n              f->dir->recv")
sub("dir->prefilter_owns_start ? d->s0 : -1","dir->prefilter_owns_start ? dfa_park(d) : -1")
sub("static void unanch_start(Ctx *cx, UnanchStart *o)\n{","""static bool park_in(const Dfa *d, int q)
{
    for (int s = 0; s < d->n; s++) {
        for (int c = 0; c < d->ncls; c++) if (d->st[s].tr[c] == q) return true;
        if (d->st[s].eolvar == q || d->st[s].endvar == q || d->st[s].twin - 1 == q) return true;
    }
    return false;
}
static int dfa_park(const Dfa *d)
{
    if (d->s0 < 0 || !pcrec_dfa_needs_seed(d) || pcrec_dfa_seed_rows(d) > 1 || park_in(d, d->s0)) return d->s0;
    int best = d->s0, bn = -1;
    for (int u = 0; u < d->natoms; u++) {
        int q = d->s1u[u], n = 0;
        if (q < 0 || q == d->s0) continue;
        for (int b = 0; b < 256; b++) n += dfa_edge_stays(d, q, d->clsmap[b]);
        if (n > bn) { bn = n; best = q; }
    }
    return best;
}
static void unanch_start(Ctx *cx, UnanchStart *o)
{""")
sub("    int fs = fd->s0;   /* no asserts -> s0 == s1 */","    int fs = dfa_park(fd);")
sub("static bool dfa_s0_reentered(const Dfa *d)\n{","static bool dfa_s0_reentered(const Dfa *d)\n{\n    if (dfa_park(d) != d->s0) return true;")
open(p,"w").write(s)
