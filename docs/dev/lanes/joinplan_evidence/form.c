/* joinplan: does an empty cell stop the build? One option per line, one cell per datum; each cell says yes, no, or who can say.
   gcc -Wall -c form.c                compiles
   gcc -Wall -c form.c -DPLANT=1      a new option with a cell left out     -> must not compile
   gcc -Wall -c form.c -DPLANT=2      a new datum, old options not answered -> must not compile
   gcc -Wall -c form.c -DPLANT=3      a cell written as an empty argument   -> must not compile */
typedef struct Ctx Ctx;
typedef enum { ANS_UNSTATED = 0, ANS_NO, ANS_YES, ANS_NOT_YET } Ans;          /* one answer, for one pattern */
typedef struct { Ans fixed; Ans (*ask)(Ctx *); unsigned after; } Cell;        /* after: the machine that settles it */
#define YES       { ANS_YES, 0, 0 }
#define NO        { ANS_NO, 0, 0 }
#define ASK(f)    { ANS_NOT_YET, f, 0 }
#define ONCE(m,f) { ANS_NOT_YET, f, m }
enum { M_SEARCH = 1, M_HERE = 2 };
Ans dfa_groups(Ctx *), vm_groups(Ctx *), scan_needs_word(Ctx *);
#if PLANT == 2
#define NDATA 4
#define ROW(n, groups, gives_up, proves_word, start) [OPT_##n] = { groups, gives_up, proves_word, start },
#else
#define NDATA 3
#define ROW(n, groups, gives_up, proves_word) [OPT_##n] = { groups, gives_up, proves_word },
#endif
#if PLANT == 1
#define NEW(X) X(finish_moving, YES, NO)
#elif PLANT == 3
#define NEW(X) X(finish_moving, YES, , NO)
#else
#define NEW(X)
#endif
#define OPTIONS(X) \
    X(finish_dfa, ASK(dfa_groups), NO,  ONCE(M_SEARCH, scan_needs_word)) \
    X(finish_vm,  ASK(vm_groups),  YES, NO) \
    NEW(X)
#define NAME(n, ...) OPT_##n,
enum { OPTIONS(NAME) OPT_COUNT };
extern const Cell cells[OPT_COUNT][NDATA];
const Cell cells[OPT_COUNT][NDATA] = { OPTIONS(ROW) };
