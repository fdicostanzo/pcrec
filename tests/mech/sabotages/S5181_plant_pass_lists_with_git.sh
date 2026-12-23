# S5181 — [K225] the plant pass lists the tree with its own `git ls-files`.
#
# A mech plant tree (and a release tarball) is a `git archive` with no .git, so
# git lists nothing there and the pass reads no runner. From 2026-11-24 to
# 2026-12-23 that made the codegen arm red on EVERY plant tree. The plant tree
# this row runs in is itself such a tree: the suite's [SABANCHOR] must go red.
SAB_ID="S5181-plant-pass-lists-with-git"
SAB_FILE="scripts/m6read_check_sab_anchors.py"
SAB_SUITES="codegen"
SAB_DESC="the runner plant pass lists the tree with git ls-files instead of tests/lib/list_files.py, so a tree with no .git lists nothing"
SAB_COUNT=1
SAB_BEFORE='    return list_files.list_files(root, 100, ere)'
SAB_AFTER='    r = subprocess.run(["git", "-C", root, "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True)
    return [f for f in r.stdout.splitlines() if re.search(ere, f)]'
