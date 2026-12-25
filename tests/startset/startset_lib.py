#!/usr/bin/env python3
"""tests/startset/startset_lib.py -- shared pieces of the [START-SET] checks
(D148; docs/design/startset.md §6.2) and the stage-1 census
(docs/design/startset/s1/census_s1.py), so the two read ONE population.

  corpus_blocks(pcrec, tree)  every `pattern`/`pattern-esc` block of every
      `.rxt` under <tree>/tests, read through `pcrec --list-source` (the
      format's own parser, header-keyed columns), WITH ITS OWN OPTIONS the
      way tests/harness/run.sh builds a block's compile: `flags` i -> -i,
      u -> --ucp; `features` -> --features; `encoding`; `engine`; `tune`.
      Budgets are dropped (they bound a run, not a route or a fact). Blocks
      are deduplicated on (pattern bytes, options) -- review r4 sound-F4: the
      r3 census deduplicated on text alone and merged `[a-z]` with its `-i`
      twin. A pattern holding NUL cannot travel on argv and is counted out.
  facts(listing_text)  the `--emit-facts` listing's `facts` and `decisions`
      sections, header-keyed (docs/spec/facts_listing.md).
  machine_sets(c_text, pfx)  the forward DFA's start-context sets read off
      an EMITTED artifact: E (s0's escape set), the emitted can_begin_match
      table, the seed family, E* (the union of every seed state's escape
      set, D148 addendum 1), and Tdfa -- the bytes that begin a live thread
      from SOME seed state. Ported from docs/design/startset/rev2/estar.py
      (lane ssrev), which reads only the subset construction's tables and
      shares no code with the start-set walk; the port keeps its two
      instrument repairs (the initializer parse; the strided/signed table).
"""
import os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import emit_sweep  # noqa: E402  (corpus_rows, decode_escape)

FLAG_MAP = {"i": "-i", "u": "--ucp"}


def block_args(row):
    """A block's own compile options, as tests/harness/run.sh builds them."""
    a = []
    for ch in row.get("flags", ""):
        if ch in FLAG_MAP: a.append(FLAG_MAP[ch])
    if row.get("features"): a += ["--features", row["features"]]
    if row.get("encoding"): a.append("--encoding=" + row["encoding"])
    if row.get("engine"): a.append("--engine=" + row["engine"])
    if row.get("tune"): a.append("--tune=" + row["tune"])
    return a


def corpus_blocks(pcrec, tree):
    """(blocks, counts): blocks deduplicated on (pattern, options)."""
    seen, blocks, files = set(), [], set()
    n_rows = n_nul = n_dup = 0
    for rel, row in emit_sweep.corpus_rows(pcrec, tree, 120):
        files.add(rel)
        n_rows += 1
        pat = emit_sweep.decode_escape(row["pattern"])
        if b"\x00" in pat:
            n_nul += 1; continue
        args = block_args(row)
        key = (pat, tuple(args))
        if key in seen:
            n_dup += 1; continue
        seen.add(key)
        blocks.append({"id": "%s:%s" % (rel, row["line"]), "pattern": pat, "args": args})
    return blocks, {"files": len(files), "rows": n_rows, "nul": n_nul, "dup": n_dup}


def facts(text):
    """{fact: row-dict} and {stamp: value} from an --emit-facts listing."""
    fact, dec, sec, hdr = {}, {}, None, None
    for ln in text.split("\n"):
        if ln.startswith("#section "):
            sec = ln.split()[1]; hdr = None; continue
        if ln.startswith("#"):
            hdr = ln[1:].split("\t"); continue
        if not ln or hdr is None:
            continue
        row = dict(zip(hdr, ln.split("\t")))
        if sec == "facts": fact[row.get("fact")] = row
        elif sec == "decisions": dec[row.get("stamp")] = row.get("value", "")
    return fact, dec


def set_of(value):
    """A `start_set` value -> (nullable, set of bytes)."""
    if value == "nullable":
        return True, set(range(256))
    n, hx = value.split(":")
    b = bytes.fromhex(hx)
    s = {i for i in range(256) if b[i >> 3] >> (i & 7) & 1}
    assert len(s) == int(n), value
    return False, s


def _table(src, name):
    m = re.search(r"static const (?:unsigned |signed )?(?:char|short|int) %s\[(\d+)\] = \{(.*?)\};"
                  % re.escape(name), src, re.S)
    if not m:
        return None
    v = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
    return v if len(v) == int(m.group(1)) else None


PF_HEAD = re.compile(r"^ *if \(forward_state == \d+ && last_accept_position == \(size_t\)-1\) \{$", re.M)
RELOCATE = re.compile(r"^    search_from = (\w+);$", re.M)


def _written(v, text):
    """Whether `text` writes `v` in any form: `=`, `+=` and its kin, `++`, `--`."""
    v = re.escape(v)
    return re.search(r"\b%s\s*(?:[-+*/%%|&^]|<<|>>)?=(?!=)|\b%s\s*(?:\+\+|--)|(?:\+\+|--)\s*%s\b"
                     % (v, v, v), text) is not None


def proved_start_scan(text):
    """Does the ONE scan of `text` that carries the forward start skip begin at
    a start already PROVED (K261 R-4)? Read off the emitted text, never off a
    scan's name: the nearest `search_from = V;` above the skip, in the same
    function, where `V` was tested `if (V == (size_t)-1) return 0;` (no match,
    no re-scan) and not written since, and the scan starts at `search_from`.
    A skip in any other scan, or in two, answers False."""
    heads = list(PF_HEAD.finditer(text))
    if len(heads) != 1:
        return False
    rel = [m for m in RELOCATE.finditer(text) if m.end() < heads[0].start()]
    if not rel:
        return False
    v, between = rel[-1].group(1), text[rel[-1].end():heads[0].start()]
    if "\n}\n" in between or _written("search_from", between):
        return False
    if "size_t scan_position = search_from;" not in between:
        return False
    test = text.rfind("    if (%s == (size_t)-1) return 0;\n" % v, 0, rel[-1].start())
    since = text[test:rel[-1].start()]
    return test >= 0 and "\n}\n" not in since and not _written(v, since)


def machine_sets(src, pfx="rx"):
    """The forward machine's start-context sets, or {'status': why-unread}."""
    cls = _table(src, pfx + "_forward_byte_class")
    nxt = _table(src, pfx + "_forward_next_state")
    seed = _table(src, pfx + "_forward_seed_state")
    cbm = _table(src, pfx + "_can_begin_match")
    if cls is None or nxt is None:
        return {"status": "no-table"}
    im = re.search(r"%s_forward_state forward_state = (?:\w+ \? %s_forward_seed_state\[.*?\] : )?(\d+);"
                   % (re.escape(pfx), re.escape(pfx)), src)
    if not im:
        return {"status": "no-init"}
    s0 = int(im.group(1))
    if seed is None:
        seed = [s0]
    step = re.search(r"%s_forward_step\(.*?\)\s*\{\s*return transitions\[(.*?)\];" % re.escape(pfx), src, re.S)
    sm = re.fullmatch(r"s(?: \* (\d+))? \+ cl", step.group(1).strip()) if step else None
    if not sm:
        return {"status": "step-form"}
    stride = int(sm.group(1) or 1)
    dm = re.search(r"%s_forward_is_dead\(%s_forward_state s\) \{ return s (==|<) (\d+);"
                   % (re.escape(pfx), re.escape(pfx)), src)
    if not dm:
        return {"status": "dead-form"}
    isdead = (lambda s, v=int(dm.group(2)): s == v) if dm.group(1) == "==" else (lambda s: s < 0)
    d = lambda s, b: nxt[s * stride + cls[b]]
    seeds = set(seed) | {s0}
    E = {b for b in range(256) if d(s0, b) != s0}
    Ecbm = None if cbm is None else {b for b in range(256) if cbm[b]}
    Es = {b for s in seeds for b in range(256) if d(s, b) != s}
    Td = {b for s in seeds for b in range(256) if d(s, b) not in seeds and not isdead(d(s, b))}
    return {"status": "ok", "nseeds": len(seeds), "E": E, "Ecbm": Ecbm,
            "cbm_agrees": Ecbm is None or E == Ecbm, "Estar": Es, "Tdfa": Td}
