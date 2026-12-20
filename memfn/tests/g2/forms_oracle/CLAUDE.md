# memfn/tests/g2/forms_oracle/ — the FIND-forms reference and predicate space

fmg2's independent reference for the kit's one-set scalar FIND forms (the spans design, "THE BOUND" and "THE FORM question"): the plain forward and reverse loops, a case-stream generator, a self-test with plants. D27-authored from the contract text only; edits only by a blinded author or with the manager's ruling.

## Files

- `g2_forms_oracle.h` / `g2_forms_oracle.c` — `forms_ref_fwd(s, n, end_back, c, X)`, `forms_ref_rev(s, floor, c, X)` (X is `uint8_t[32]`), `forms_set_has`. Pure C99, no kit dependency.
- `g2_forms_gen.h` / `g2_forms_gen.c` — the predicate-space generator (sets x subjects x cursors x directions) behind a callback.
- `forms_gen_main.c` — prints the generator's case stream (`--quick`, default, `--deep` tiers).
- `selftest.c` — oracle vs a second reference (sorted member list, traced reads), hand cases, 7 plants with detectors; `--stream` mode re-checks a printed stream from stdin.
- `run_selftest.sh` — builds (gcc-16, ASan+UBSan) and runs both; prints `SELFTEST OK` and the `stream:` line.
- `REPORT.md` — the author's report.

## Stream format (`forms_gen`), one record per line

    # forms_oracle stream v1
    S <id> <name> <F|A> <64 hex>        set X as 32 bytes (byte 0 first, bit b&7 of byte b>>3); A = ADVANCE flavour (X is an EXIT set)
    U <m> <hex|->                       the subject s[0..m); applies to every C line until the next U
    C <F|R> <set> <floor> <n> <eb> <c> <ok_lo> <ok_hi> <exp> <axis>
    # end cases=<N>

`ok_lo..ok_hi` is the EXACT readable window, in subject indices: forward `[c, n-eb)`, reverse `[floor, n)`, and empty (`0 0`) when the entry is already past the bound (a guard-page driver maps only that window; the form must not read at all then). `exp` is the cursor the skip must end at. Bytes of `U` outside the window are real data and are TRAPS (members of X where the axis says so). Forward `eb` is 0 or 1; reverse `eb` is always 0. Axes: `exh` (exhaustive short subjects), `hit1` (one hit at every offset), `past` (hits only past the bound), `none` (no hit).
