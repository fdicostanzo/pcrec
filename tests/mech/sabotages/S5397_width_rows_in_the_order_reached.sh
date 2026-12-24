# S5397 (K164, r351 F1) -- a round of the width loop runs against the component's order.
SAB_ID='S5397-width_rows_in_the_order_reached'
SAB_FILE='src/opt/callgraph.c'
SAB_SUITES='resource'
SAB_DESC='the heap of waiting rows gives the last place first, callers before the groups they read: same widths, but a ladder of N groups takes N * N evaluations; tests/resource Section 1f counts them'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5397.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case cgwidth|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    for (; i && h[(i - 1) / 2] > v; i = (i - 1) / 2) h[i] = h[(i - 1) / 2];
    h[i] = v;
}

static int cg_take(int *h, int *n)
{
    const int first = h[0], v = h[--*n];
    int i = 0;
    for (int c; (c = 2 * i + 1) < *n; i = c) {
        if (c + 1 < *n && h[c + 1] < h[c]) c++;
        if (h[c] >= v) break;'
SAB_AFTER='    for (; i && h[(i - 1) / 2] < v; i = (i - 1) / 2) h[i] = h[(i - 1) / 2];
    h[i] = v;
}

static int cg_take(int *h, int *n)
{
    const int first = h[0], v = h[--*n];
    int i = 0;
    for (int c; (c = 2 * i + 1) < *n; i = c) {
        if (c + 1 < *n && h[c + 1] > h[c]) c++;
        if (h[c] <= v) break;   /* SABOTAGE S5397 */'
