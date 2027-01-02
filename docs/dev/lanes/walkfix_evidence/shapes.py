"""walkfix: shapes of lists of words in four alphabets, and what stands beside them, for the sweep of gcc's time and for the counts of states (R-4, R-5)."""
import random
ALPH = {'latin': 'abcdefghiklmnoprstuvwxyz', 'cyrillic': 'абвгдежзиклмнопрстуфхцчшщыэюя', 'greek': 'αβγδεζηθικλμνξοπρστυφχψω', 'cjk': ''.join(chr(0x4e00 + 37 * i) for i in range(300))}
REAL = {'latin': 'error warning fatal panic timeout refused denied failed abort crash leak stall', 'cyrillic': 'ошибка внимание сбой отказ таймаут авария паника тревога запрет предел утечка разрыв',
        'greek': 'σφάλμα προσοχή αποτυχία άρνηση κρίσιμο διακοπή πανικός όριο διαρροή ρήξη βλάβη κατάρρευση', 'cjk': '错误 警告 致命 恐慌 超时 拒绝 失败 崩溃 泄漏 中断 丢失 无效'}
def words(a, n, seed=None):
    if seed is None: return REAL[a].split()[:n]
    r = random.Random('%s %d' % (a, seed)); w = {}
    while len(w) < n: w.setdefault(''.join(r.choice(ALPH[a]) for _ in range(r.randint(2, 3) if a == 'cjk' else r.randint(3, 8))))
    return list(w)
def sweep(counts=range(2, 13), seed=None):
    """(alphabet, words, form, pattern): R-4's sweep"""
    for a in ALPH:
        for n in counts:
            for dots in ('.*', '.*?'):
                for end in (r'\z', '$'):
                    for more in ('', '|^(?:failed)'): yield a, n, dots + end + more, '^%s(?:%s)%s%s' % (dots, '|'.join(words(a, n, seed)), end, more)
