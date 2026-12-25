# S5451 (K260) -- two DIFFERENT sets are given one byte tree: the lookup keeps
# neither half of its rule (the hash of the set, and the comparison of the set
# itself). Two hunks, because either half alone gives the right tree on every
# pattern anyone will write: the hash separates the sets, or the comparison does.
SAB_ID='S5451-wide_class_wrong_share'
SAB_FILE='src/opt/lower_enc.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/utf8/wide_share.rxt'
SAB_DESC='a wide class gets the byte tree of an earlier class with as many ranges and another set, so \x{e9}\x{df} matches its first character twice'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5451.'
SAB_REACH='"$PCREC" -e utf8 -p rx -o "$REACH_TMP/o.c" --pattern "\\x{e9}\\x{df}" && grep -o "^#define RX_REQ_RUN \"c3a9c39f@3\"" "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='#define RX_REQ_RUN "c3a9c39f@3"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        h = mix(h, (uint64_t)a->u.cls.iv[i].lo << 32 | a->u.cls.iv[i].hi);
    return h;
}

/* The byte tree already made'
SAB_AFTER='        h = mix(h, i);   /* SABOTAGE S5451 */
    return h;
}

/* The byte tree already made'
SAB_COUNT2=1
SAB_FILE2='src/opt/lower_enc.c'
SAB_BEFORE2='memcmp(m->cls->u.cls.iv, a->u.cls.iv, len) != 0))'
SAB_AFTER2='memcmp(m->cls->u.cls.iv, m->cls->u.cls.iv, len) != 0))'
