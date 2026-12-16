# tests/lib/lever_bin.sh -- [FLAG-DEMOTE] (D195) THE LEVER RULE, once.
# `pcrec_lever_bin BIN ARGS...` prints the binary a compile of ARGS runs on:
# a `--harness=` spelling is accepted only by pcrec-harness (the same
# libpcrec, a superset CLI), so a call that passes one to a binary named
# `pcrec` runs its sibling pcrec-harness instead. THE SIBLING OF THE BINARY
# UNDER TEST ALWAYS WINS: an inherited $PCREC_HARNESS (another tree's, a
# sanitizer tree's) is never read here (r245 F2: it silently re-routed every
# lever to another tree's harness); a check that wants a different harness
# names it as the BIN it passes, not through the environment. Any other call
# runs BIN as given. Read by gen_timeout.sh's
# pcrec_run and by tests/lib/pcrec_lever (the exec form, for a call bounded
# by scripts/watchdog). A check that the SHIPPED binary refuses a lever calls
# the binary directly, never through either.
pcrec_lever_bin() {
    local _bin="$1" _a
    shift
    if [ "$(basename -- "$_bin")" = pcrec ]; then
        for _a in "$@"; do
            case "$_a" in --harness=*)
                printf '%s\n' "$(dirname -- "$_bin")/pcrec-harness"
                return 0 ;;
            esac
        done
    fi
    printf '%s\n' "$_bin"
}
