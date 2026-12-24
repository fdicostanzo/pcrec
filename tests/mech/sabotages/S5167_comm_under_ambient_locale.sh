# S5167 — [K35] a `comm` runs under the ambient locale over C-sorted files.
#
# tests/ci/cloud_san_check.sh compares two lists that `LC_ALL=C sort` wrote; a
# bare `comm` collates them another way and reports differences that are not
# there. The codegen suite's [K35] sweep must name the site: it is a `comm`, in
# a script that is not a run_*.sh, both outside the sweep's earlier reach.
SAB_ID="S5167-comm-under-ambient-locale"
SAB_FILE="tests/ci/cloud_san_check.sh"
SAB_SUITES="codegen"
SAB_DESC="cloud_san_check.sh's DROPPED comm loses its LC_ALL=C prefix, so it reads C-sorted lists under the ambient locale"
SAB_COUNT=1
SAB_BEFORE='    LC_ALL=C comm -23 "$T/manifest"'
SAB_AFTER='    comm -23 "$T/manifest"'
