#!/usr/bin/env bash
# S1157 ([DD-11.5] P2b, lane ctxbuild; C6) -- pcrec_nfa_has_start_anchor
# (pcrec_nfa_has_bot until RM-1) STOPS READING THE
# ROW. A `(?m)^` no longer routes to ENG_ATTEMPT, so ENG_UNANCH builds a reverse
# machine that meets the MLINE_BOL row: the closure's routing assertion refuses
# the compile ("a reverse DFA met a context row that reads an absent previous
# character"), and every DFA `(?m)^` corpus cell fails.
SAB_ID="S1157-has-bot-ignores-mline-bol"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="harness assertions"
SAB_HARNESS_TARGET="tests/assertions"
SAB_DESC='the BOT-family routing predicate ignores context rows that read an absent previous character, so (?m)^ leaves ENG_ATTEMPT'
SAB_DOC_FIGURE='MEASURED 2026-10-20 (lane ctxbuild validation, solo mech row on the Linux dev box): corpus:1117fail/70128pass,asrt:2fail/55pass -- DETECTED'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='        if (pcrec_bot_node(nfa->st[i].k == N_GSTART, nfa->st[i].k == N_CTX,'
SAB_AFTER='        if (pcrec_bot_node(nfa->st[i].k == N_GSTART, 0 && nfa->st[i].k == N_CTX,   /* SABOTAGE S1157 */'
