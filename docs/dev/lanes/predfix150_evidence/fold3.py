#!/usr/bin/env python3
r"""fold3.py -- lane predfix150's edits for R-2 (the manager's reading: a `|` operand confines a point too; the
skip-fail idiom not expressible with a confined `::`, a candidate for the reserved colon run), run once after
details_fold2.py. Run from the worktree root: python3 -I -B <this file>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from details_fold import DP, D, add, rep  # noqa: E402
R2 = '- %s (lane predfix150, R-2 of its rulings file, the manager\'s reading): ' % D
def main():
    p = os.path.join(DP, 'parked.md'); t = open(p, encoding='utf-8').read()
    old = """  so Y still matches inside X at later starts. The name (`outside(X, Y)` a placeholder), its module and whether it
  is native are open.
"""
    new = """  so Y still matches inside X at later starts: with `::` it is not expressible, and needs a stronger, unconfined
  verb, a candidate for the reserved colon run (parked/ideas/atomic; the manager's reading). The name (`outside(X,
  Y)` a placeholder), its module and whether it is native are open.
"""
    assert t.count(old) == 1; open(p, 'w', encoding='utf-8').write(t.replace(old, new))
    p = os.path.join(DP, 'parked_details.md'); t = open(p, encoding='utf-8').read()
    t = rep(t, "(the lane's reading of the `|` operand)", "(the manager's reading of the `|` operand, R-2)", 'parked/ideas/skip-fail')
    t = add(t, 'parked/ideas/skip-fail', 'history', R2 + 'the bullet says the idiom is not expressible with a confined `::` and needs a stronger, unconfined verb, a candidate for the reserved colon run; trigger unchanged.')
    open(p, 'w', encoding='utf-8').write(t)
    p = os.path.join(DP, 'core_details.md'); t = open(p, encoding='utf-8').read()
    t = rep(t, "(the lane's reading of R-1, by `&`'s answer and the array lift; asked of the manager)", "(the manager's reading, R-2 of this lane's rulings file, as the lane proposed by `&`'s answer and the array lift)", 'core/patterns/no-go-back')
    t = rep(t, "(confined; the `|` operand by the manager's reading)", "(confined; the `|` operand by the manager's reading, R-2)", 'core/patterns/no-go-back')
    t = add(t, 'core/patterns/no-go-back', 'history', R2 + 'a `|` operand confines a point (the lane\'s proposal, applied with R-1, confirmed); no text moved.')
    open(p, 'w', encoding='utf-8').write(t)
    print('fold3.py: done')
if __name__ == '__main__': main()
