"""U1 evidence (F8, F4): rev 1's pick (sort the eligible non-empty states by (stay count desc, index asc), ask the
kit once per state IN THAT ORDER, stop when CAP are accepted; the trace's DIS-3 count asks until CAP+1) against
TODAY's pick_skip_states (CAP passes of `bestcnt = 191; stay > bestcnt`, lowest index on a tie, declined states
skipped), for an ARBITRARY kit verdict function (not only S192: the equivalence must not rest on the row being
monotone in the count, since U2's S-seed is not). Exhaustive over every machine of n <= 6 states with counts from
a borrow-free edge alphabet {0, 1, 190, 191, 192, 193, 255} and every decline mask, under (a) S192 (verdict =
count >= 192, which must equal today's output exactly) and (b) every verdict mask (any subset accepted: the
equivalence 'greedy over accepted == first CAP accepted in sorted order'). usage: order_sim.py"""
import itertools

CAP = 4
COUNTS = (0, 1, 190, 191, 192, 193, 255)

def today(counts, declined):
    out = []
    for _ in range(CAP):
        best, bestcnt = -1, 191
        for i, c in enumerate(counts):
            if declined[i] or i in out:
                continue
            if c > bestcnt:
                bestcnt, best = c, i
        if best < 0:
            break
        out.append(best)
    return out

def greedy_over(counts, declined, accepted):
    out = []
    for _ in range(CAP):
        best, bestcnt = -1, 0
        for i, c in enumerate(counts):
            if declined[i] or i in out or not accepted[i] or c == 0:
                continue
            if c > bestcnt:
                bestcnt, best = c, i
        if best < 0:
            break
        out.append(best)
    return out

def rev1(counts, declined, verdict):
    order = sorted((i for i, c in enumerate(counts) if not declined[i] and c > 0), key=lambda i: (-counts[i], i))
    out, asks = [], 0
    for i in order:
        asks += 1
        if verdict(i):
            out.append(i)
            if len(out) == CAP:
                break
    return out, asks

def main():
    cases = fails = 0
    maxasks = 0
    for n in range(0, 7):
        for counts in itertools.product(COUNTS, repeat=n):
            for dmask in range(1 << n):
                declined = [(dmask >> i) & 1 for i in range(n)]
                # (a) S192: rev 1 == today, byte for byte (same states, same order)
                got, asks = rev1(counts, declined, lambda i: counts[i] >= 192)
                cases += 1
                if got != today(counts, declined):
                    fails += 1
                maxasks = max(maxasks, asks)
            if n <= 5:
                for vmask in range(1 << n):
                    acc = [(vmask >> i) & 1 for i in range(n)]
                    got, _ = rev1(counts, [0] * n, lambda i: acc[i])
                    cases += 1
                    if got != greedy_over(counts, [0] * n, acc):
                        fails += 1
    print(f'cases={cases} failures={fails} max_asks_n<=6={maxasks}')
    print('VERDICT:', 'rev 1 order == today (S192) and == greedy-over-accepted (any verdict)' if not fails else 'MISMATCH')

main()
