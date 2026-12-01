    /* PROTOTYPE (scratch, lane minfast): Valmari 2012 refinement replaces
     * Moore's loop. part[]/nparts hold the keyed initial partition. */
    if (getenv("MINFAST_MOORE") == NULL) {
        int ncol = d->ncls + 1 + (has_end ? 1 : 0);
        long m = 0;
        for (int i = 0; i < n; i++)
            for (int cl = 0; cl < d->ncls; cl++) if (d->st[i].tr[cl] >= 0) m++;
        m += (long)n * (ncol - d->ncls);
        int *T = pcrec_scope_malloc(&sc, (size_t)(m ? m : 1) * sizeof(int));
        int *H = pcrec_scope_malloc(&sc, (size_t)(m ? m : 1) * sizeof(int));
        int *lab_start = pcrec_scope_malloc(&sc, (size_t)(ncol + 1) * sizeof(int));
        long t = 0;
        for (int a = 0; a < ncol; a++) {        /* label-major: cords pre-sorted */
            lab_start[a] = (int)t;
            for (int i = 0; i < n; i++) {
                int h;
                if (a < d->ncls) { h = d->st[i].tr[a]; if (h < 0) continue; }
                else {
                    int v = (d->st[i].eolvar < 0) ? i : d->st[i].eolvar;
                    h = (a == d->ncls) ? v : ((d->st[i].endvar < 0) ? v : d->st[i].endvar);
                }
                T[t] = i; H[t] = h; t++;
            }
        }
        lab_start[ncol] = (int)t;
        int mx = (n > m ? n : (int)m) + 1;
        int *M = pcrec_scope_malloc(&sc, (size_t)mx * sizeof(int));
        int *Wl = pcrec_scope_malloc(&sc, (size_t)mx * sizeof(int));
        int w = 0;
        /* refinable partition, B over states, C over transitions */
        typedef struct { int z, *E, *L, *S, *F, *P; } RP;
        RP B, C;
        #define RP_ALLOC(R, N) do { size_t nn_ = (size_t)((N) ? (N) : 1); \
            (R).E = pcrec_scope_malloc(&sc, nn_ * sizeof(int)); (R).L = pcrec_scope_malloc(&sc, nn_ * sizeof(int)); \
            (R).S = pcrec_scope_malloc(&sc, nn_ * sizeof(int)); (R).F = pcrec_scope_malloc(&sc, (nn_ + 1) * sizeof(int)); \
            (R).P = pcrec_scope_malloc(&sc, (nn_ + 1) * sizeof(int)); } while (0)
        RP_ALLOC(B, n); RP_ALLOC(C, m);
        memset(M, 0, (size_t)mx * sizeof(int));
        /* B: blocks by key (counting sort on part[]) */
        {
            int *cnt = pcrec_scope_calloc(&sc, (size_t)nparts + 1, sizeof(int));
            for (int i = 0; i < n; i++) cnt[part[i] + 1]++;
            for (int k = 0; k < nparts; k++) cnt[k + 1] += cnt[k];
            for (int k = 0; k < nparts; k++) { B.F[k] = cnt[k]; B.P[k] = cnt[k + 1]; }
            for (int i = 0; i < n; i++) { int p = cnt[part[i]]++; B.E[p] = i; B.L[i] = p; B.S[i] = part[i]; }
            B.z = nparts;
        }
        /* C: cords by label (already label-major) */
        C.z = 0;
        for (int a = 0; a < ncol; a++) {
            if (lab_start[a] == lab_start[a + 1]) continue;
            C.F[C.z] = lab_start[a]; C.P[C.z] = lab_start[a + 1];
            for (int i = lab_start[a]; i < lab_start[a + 1]; i++) { C.E[i] = i; C.L[i] = i; C.S[i] = C.z; }
            C.z++;
        }
        /* incoming adjacency by head */
        int *A0 = pcrec_scope_calloc(&sc, (size_t)n + 1, sizeof(int));
        int *Aj = pcrec_scope_malloc(&sc, (size_t)(m ? m : 1) * sizeof(int));
        for (long i = 0; i < m; i++) A0[H[i] + 1]++;
        for (int q = 0; q < n; q++) A0[q + 1] += A0[q];
        { int *fill = pcrec_scope_malloc(&sc, (size_t)n * sizeof(int));
          memcpy(fill, A0, (size_t)n * sizeof(int));
          for (long i = 0; i < m; i++) Aj[fill[H[i]]++] = (int)i; }
        #define RP_MARK(R, e) do { int e_ = (e), s_ = (R).S[e_], i_ = (R).L[e_], j_ = (R).F[s_] + M[s_]; \
            (R).E[i_] = (R).E[j_]; (R).L[(R).E[i_]] = i_; (R).E[j_] = e_; (R).L[e_] = j_; \
            if (!M[s_]++) Wl[w++] = s_; } while (0)
        #define RP_SPLIT(R) do { while (w) { int s_ = Wl[--w], j_ = (R).F[s_] + M[s_]; \
            if (j_ == (R).P[s_]) { M[s_] = 0; continue; } \
            if (M[s_] <= (R).P[s_] - j_) { (R).F[(R).z] = (R).F[s_]; (R).P[(R).z] = (R).F[s_] = j_; } \
            else { (R).P[(R).z] = (R).P[s_]; (R).F[(R).z] = (R).P[s_] = j_; } \
            for (int i_ = (R).F[(R).z]; i_ < (R).P[(R).z]; ++i_) (R).S[(R).E[i_]] = (R).z; \
            M[s_] = M[(R).z++] = 0; } } while (0)
        int b = 1, c = 0;
        while (c < C.z) {
            for (int i = C.F[c]; i < C.P[c]; ++i) RP_MARK(B, T[C.E[i]]);
            RP_SPLIT(B); ++c;
            while (b < B.z) {
                for (int i = B.F[b]; i < B.P[b]; ++i)
                    for (int j = A0[B.E[i]]; j < A0[B.E[i] + 1]; ++j) RP_MARK(C, Aj[j]);
                RP_SPLIT(C); ++b;
            }
        }
        for (int i = 0; i < n; i++) part[i] = B.S[i];
        nparts = B.z;
        goto refined;
    }
