#!/usr/bin/env python3
"""Cplus3's entries: check every entries/*/entry.toml against the schema, its own log and verify.json, and build LEADERBOARD.md from them.

SPEC.md section 8; the fields are SUBMIT.md's "entry.toml", the Networks board SPEC section 7, the reference versions references.toml.

    python3 tools/entries.py check            exit 1 and one line per problem if any entry fails
    python3 tools/entries.py build [--check]  write LEADERBOARD.md (--check: write nothing, exit 1 if it differs)

Standard library only (Python 3.11+). Reads only this repository.
"""
import argparse
import gzip
import hashlib
import json
import os
import re
import sys
import tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = "cplus3-entry-1"
AGENT_FORMAT = "cplus3-agent-1"
NR, NONE = "not recorded", "none"
HEX40, HEX64 = re.compile(r"^[0-9a-f]{40}$"), re.compile(r"^[0-9a-f]{64}$")
SLOT = re.compile(r"^(main|finish|challenge:c_[a-z0-9_]+)$")
TABLES = ("rerun", "self-judged", "logged")
STATUSES = ("verified", "unverified", "stopped", "pre-audit", "playing", "void")
# A network on the Networks board must carry an open license (SPEC section 7): an SPDX identifier approved by the OSI
# (opensource.org/licenses) or listed as conformant by the Open Definition (opendefinition.org/licenses). Add one by pull request, citing either.
OPEN_LICENSES = {
    "MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "Zlib", "MPL-2.0", "EPL-2.0",
    "LGPL-2.1-only", "LGPL-2.1-or-later", "LGPL-3.0-only", "LGPL-3.0-or-later",
    "GPL-2.0-only", "GPL-2.0-or-later", "GPL-3.0-only", "GPL-3.0-or-later", "AGPL-3.0-only", "AGPL-3.0-or-later",
    "CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0", "ODC-By-1.0", "ODbL-1.0", "PDDL-1.0", "Unlicense",
}
TREE = re.compile(r"^https://github\.com/bapbapbapbap/balatro-headless/tree/([0-9a-f]{40})$")
NAMEHASH = re.compile(r"sha256:([0-9a-f]{64})$")


# ---------------- reading ----------------

def judges():
    """{tag: commit} from judges.txt."""
    out = {}
    for ln in open(os.path.join(ROOT, "judges.txt")):
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            tag, commit = ln.split()[:2]
            out[tag] = commit
    return out


def references():
    """{version name: version table} from references.toml."""
    with open(os.path.join(ROOT, "references.toml"), "rb") as f:
        return {v["name"]: v for v in tomllib.load(f).get("version", [])}


def pending(v):
    """A version with a "pending" field anywhere isn't listed yet."""
    def walk(x):
        if isinstance(x, dict):
            return any(walk(y) for y in x.values())
        if isinstance(x, list):
            return any(walk(y) for y in x)
        return x == "pending"
    return walk(v)


def entries():
    """[(folder name, parsed entry.toml or the error)] for every entries/NNN-*/ folder, in folder order."""
    base = os.path.join(ROOT, "entries")
    out = []
    for d in sorted(os.listdir(base)):
        p = os.path.join(base, d, "entry.toml")
        if not os.path.isdir(os.path.join(base, d)):
            continue
        try:
            with open(p, "rb") as f:
                out.append((d, tomllib.load(f)))
        except FileNotFoundError:
            out.append((d, "no entry.toml"))
        except tomllib.TOMLDecodeError as e:
            out.append((d, f"entry.toml doesn't parse: {e}"))
    return out


def agent_config(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------- the schema ----------------

def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def kind(*ok):
    """A field test: each of ok is a type name, a regex, a tuple of allowed values or a literal string."""
    def test(x):
        for k in ok:
            if k == "int" and is_int(x) and x >= 0:
                return True
            if k == "num" and (is_int(x) or isinstance(x, float)) and x >= 0:
                return True
            if k == "bool" and isinstance(x, bool):
                return True
            if k == "str" and isinstance(x, str) and x.strip():
                return True
            if isinstance(k, re.Pattern) and isinstance(x, str) and k.match(x):
                return True
            if isinstance(k, tuple) and x in k:
                return True
            if isinstance(k, str) and k not in ("int", "num", "bool", "str") and x == k:
                return True
        return False
    test.ok = ok
    return test


TOP = {"schema": kind(SCHEMA), "number": kind("int"), "title": kind("str"), "table": kind(TABLES), "status": kind(STATUSES),
       "status_note": kind("str")}
SECTIONS = {
    "attempt": {"name": kind("str"), "ran_by": kind("str"), "submitted_by_network_authors": kind("bool"), "ran_by_network_authors": kind("bool"),
                "attempts_played": kind("int", NR), "attempts_note": kind("str"), "judge_release": kind("str"),
                "judge_commit": kind(HEX40, NONE), "game_build": kind(HEX64), "runs_limit": kind("int", NONE), "restarts": kind("int", NR)},
    "result": {"runs": kind("int"), "runs_to_525": kind("int", "not reached"), "boxes": kind("int"), "sim_steps": kind("int", NR),
               "wall_hours": kind("num", NR), "hardware": kind("str"), "workers": kind("int", NR), "attempts_on_machine": kind("int", NR)},
    "agent": {"name": kind("str"), "link": kind("str"), "commit": kind(HEX40, NR), "command": kind("str"), "file": kind("agent.toml", NONE),
              "file_sha256": kind(HEX64, NONE), "reference": kind("str")},
    "files": {"log": kind("log.cplus3.jsonl.gz", NONE), "log_sha256": kind(HEX64, NONE), "verify": kind("verify.json", NONE)},
}
OPTIONAL = {("attempt", "attempts_note")}
NETWORK = {"slot": kind(SLOT), "name": kind("str"), "sha256": kind(HEX64), "source": kind(re.compile(r"^https?://\S+$")),
           "license": kind("str"), "authors": kind("str")}
NETWORK_OPTIONAL = {"public_sha256": kind(HEX64), "public_evidence": kind("str")}


def schema_problems(e):
    out = []

    def fields(where, got, want, optional=()):
        if not isinstance(got, dict):
            return [f"{where}: missing"]
        p = []
        for k, test in want.items():
            if k not in got:
                if (where, k) not in OPTIONAL and k not in optional:
                    p.append(f"{where}.{k}: missing")
            elif not test(got[k]):
                p.append(f"{where}.{k}: {got[k]!r} is not one of {test.ok}")
        for k in got:
            if k not in want:
                p.append(f"{where}.{k}: not a field of {SCHEMA}")
        return p

    top = {k: v for k, v in e.items() if not isinstance(v, (dict, list))}
    out += fields("(top)", top, TOP)
    for s, want in SECTIONS.items():
        out += fields(s, e.get(s), want)
    for k, v in e.items():
        if isinstance(v, (dict, list)) and k not in SECTIONS and k != "networks":
            out.append(f"[{k}]: not a table of {SCHEMA}")
    nets = e.get("networks", [])
    if not isinstance(nets, list):
        out.append("networks: must be [[networks]] tables")
        nets = []
    for i, n in enumerate(nets):
        out += fields(f"networks[{i}]", n, {**NETWORK, **NETWORK_OPTIONAL}, optional=NETWORK_OPTIONAL)
        if isinstance(n, dict) and ("public_sha256" in n) != ("public_evidence" in n):
            out.append(f"networks[{i}]: public_sha256 and public_evidence come together")
    slots = [n.get("slot") for n in nets if isinstance(n, dict)]
    if len(slots) != len(set(slots)):
        out.append("networks: a slot appears twice")
    return out


# ---------------- the checks ----------------

def read_log(path):
    raw = gzip.open(path).read()
    lines = raw.decode().splitlines()
    return hashlib.sha256(raw).hexdigest(), json.loads(lines[0]), len(lines) - 1


def same_but_networks(a, b):
    """The two agent configs are equal once each one's [[network]] tables are removed (SPEC section 7)."""
    strip = lambda c: {k: v for k, v in c.items() if k != "network"}
    return strip(a) == strip(b)


def config_networks(c):
    return {(n.get("slot"), n.get("sha256")) for n in c.get("network", [])}


def check_entry(folder, e, J, R):
    """Every problem with one entry, as strings."""
    if isinstance(e, str):
        return [e]
    out = schema_problems(e)
    if out:
        return out                      # the rest reads the fields the schema guarantees
    d = os.path.join(ROOT, "entries", folder)
    a, r, g, f = e["attempt"], e["result"], e["agent"], e["files"]
    m = re.match(r"^(\d{3})-[a-z0-9][a-z0-9-]*$", folder)
    if not m or int(m.group(1)) != e["number"]:
        out.append(f"number {e['number']} doesn't match the folder name (NNN-name, lower case)")
    if not os.path.isfile(os.path.join(d, "entry.md")):
        out.append("entry.md: missing")
    # the judge release
    if a["judge_release"] == NONE:
        if a["judge_commit"] != NONE or e["table"] != "logged":
            out.append("judge_release none: judge_commit must be none and table logged")
    elif J.get(a["judge_release"]) != a["judge_commit"]:
        out.append(f"judge_release {a['judge_release']} with commit {a['judge_commit']}: not a line of judges.txt")
    # the log
    header = None
    if f["log"] != NONE:
        p = os.path.join(d, f["log"])
        if not os.path.isfile(p):
            out.append(f"files.log: {f['log']} isn't in the folder")
        else:
            digest, header, runs = read_log(p)
            if digest != f["log_sha256"]:
                out.append(f"files.log_sha256: {f['log_sha256']} != the unzipped log's {digest}")
            judge = header.get("judge") if isinstance(header.get("judge"), dict) else {}
            pairs = [("table logged", e["table"] == "logged", header.get("judged") is not True),
                     ("attempt.game_build", a["game_build"], header.get("game_build")),
                     ("result.runs", r["runs"], runs),
                     ("result.sim_steps", r["sim_steps"], header.get("sim_steps")),
                     ("result.wall_hours", r["wall_hours"], header.get("wall_hours")),
                     ("result.hardware", r["hardware"], header.get("hardware")),
                     ("result.workers", r["workers"], header.get("workers")),
                     ("result.attempts_on_machine", r["attempts_on_machine"], header.get("attempts_on_machine")),
                     ("agent.name", g["name"], (header.get("agent") or {}).get("name")),
                     ("agent.link", g["link"], (header.get("agent") or {}).get("link"))]
            if header.get("judged") is True:
                lim = judge.get("runs_limit")
                pairs += [("attempt.judge_commit", a["judge_commit"], judge.get("commit")),
                          ("attempt.runs_limit", a["runs_limit"], NONE if lim in (None, 0) else lim),
                          ("attempt.restarts", a["restarts"], judge.get("restarts")),
                          ("agent.command", g["command"], judge.get("agent_command"))]
            for name, mine, theirs in pairs:
                if mine != theirs:
                    out.append(f"{name}: entry {mine!r} != log header {theirs!r}")
    elif e["status"] == "verified":
        out.append("status verified needs the log in the folder")
    # verify.json
    if f["verify"] != NONE:
        p = os.path.join(d, f["verify"])
        if not os.path.isfile(p):
            out.append(f"files.verify: {f['verify']} isn't in the folder")
        else:
            v = json.load(open(p))
            if header is not None and v.get("header") != header:
                out.append("verify.json: its header isn't this log's header (it verified another log)")
            want_harness = a["judge_commit"] if a["judge_commit"] != NONE else (list(J.values())[-1] if J else None)
            for name, mine, theirs in [("attempt.game_build", a["game_build"], v.get("game_build")),
                                       ("result.runs", r["runs"], v.get("runs")),
                                       ("result.runs_to_525", r["runs_to_525"], v.get("runs_to_525") if v.get("runs_to_525") is not None else "not reached"),
                                       ("result.boxes", r["boxes"], v.get("boxes")),
                                       ("verify.json verifier.harness_commit", want_harness, (v.get("verifier") or {}).get("harness_commit"))]:
                if mine != theirs:
                    out.append(f"{name}: entry {mine!r} != verify.json {theirs!r}")
            if e["status"] == "verified" and v.get("valid") is not True:
                out.append("status verified but verify.json's valid isn't true")
    elif e["status"] == "verified":
        out.append("status verified needs verify.json in the folder")
    # the agent's config file
    if (g["file"] == NONE) != (g["file_sha256"] == NONE):
        out.append("agent.file and agent.file_sha256: both none or both given")
    cfg = None
    if g["file"] != NONE:
        p = os.path.join(d, g["file"])
        if not os.path.isfile(p):
            out.append("agent.file: agent.toml isn't in the folder")
        else:
            if sha256_file(p) != g["file_sha256"]:
                out.append(f"agent.file_sha256: {g['file_sha256']} != agent.toml's {sha256_file(p)}")
            try:
                cfg = agent_config(p)
            except tomllib.TOMLDecodeError as x:
                out.append(f"agent.toml doesn't parse: {x}")
            if cfg is not None and cfg.get("format") != AGENT_FORMAT:
                out.append(f"agent.toml: format {cfg.get('format')!r}, not {AGENT_FORMAT}")
    # the Networks board
    if g["reference"] != NONE:
        out += check_networks_board(e, R, cfg, header)
    return out


def check_networks_board(e, R, cfg, header):
    out = []
    a, g, nets = e["attempt"], e["agent"], e["networks"]
    v = R.get(g["reference"])
    if v is None:
        return [f"agent.reference {g['reference']}: not a version of references.toml"]
    if pending(v):
        return [f"agent.reference {g['reference']}: that version is still pending in references.toml"]
    if e["table"] == "logged":
        out.append("the Networks board takes judged attempts only (table rerun or self-judged)")
    if a["judge_release"] != v["judge_release"]:
        out.append(f"attempt.judge_release {a['judge_release']} isn't the version's {v['judge_release']}")
    same = {s["commit"]: s for s in v.get("same_moves", [])}
    if g["commit"] == v["commit"]:
        # the log must name the commit and the config (SPEC section 7)
        link = (header or {}).get("agent", {}).get("link", "")
        name = (header or {}).get("agent", {}).get("name", "")
        mt, mn = TREE.match(link), NAMEHASH.search(name)
        if header is None:
            out.append("the Networks board needs the log in the folder")
        elif not mt or mt.group(1) != g["commit"]:
            out.append(f"log header agent.link {link!r} doesn't name commit {g['commit']} as .../balatro-headless/tree/<commit>")
        elif not mn or mn.group(1) != g["file_sha256"]:
            out.append(f"log header agent.name {name!r} doesn't end in sha256:{g['file_sha256']}")
    elif g["commit"] in same:
        if g["command"] != same[g["commit"]]["command"]:
            out.append(f"agent.command isn't the command references.toml lists for same-moves commit {g['commit']}")
    else:
        out.append(f"agent.commit {g['commit']} is neither {g['reference']}'s commit nor one it lists as playing the same moves")
    if cfg is None:
        out.append("the Networks board needs agent.toml in the folder")
    else:
        base = agent_config(os.path.join(ROOT, v["config"]))
        if not same_but_networks(cfg, base):
            out.append(f"agent.toml differs from {v['config']} outside its [[network]] tables")
        if {(n["slot"], n["sha256"]) for n in nets} != config_networks(cfg):
            out.append("[[networks]] aren't exactly the slots and SHA-256s agent.toml names")
    for n in nets:
        if n["license"] not in OPEN_LICENSES:
            out.append(f"networks {n['slot']}: license {n['license']!r} isn't an open license (SPEC section 7; OPEN_LICENSES in this file)")
    if not nets:
        out.append("the Networks board needs at least one [[networks]] table")
    return out


def check_references(R):
    out = []
    for name, v in R.items():
        if pending(v):
            continue
        for k in ("commit", "judge_release", "config", "config_sha256", "command", "reference_network", "what"):
            if k not in v:
                out.append(f"references.toml {name}: {k} missing")
        if not HEX40.match(str(v.get("commit", ""))):
            out.append(f"references.toml {name}: commit isn't 40 hex")
        p = os.path.join(ROOT, str(v.get("config", "")))
        if not os.path.isfile(p):
            out.append(f"references.toml {name}: config {v.get('config')} isn't in the repository")
        else:
            if sha256_file(p) != v.get("config_sha256"):
                out.append(f"references.toml {name}: config_sha256 isn't {v.get('config')}'s")
            if agent_config(p).get("format") != AGENT_FORMAT:
                out.append(f"references.toml {name}: {v.get('config')} isn't format {AGENT_FORMAT}")
        if v.get("judge_release") not in judges():
            out.append(f"references.toml {name}: judge release {v.get('judge_release')} isn't in judges.txt")
        for s in v.get("same_moves", []):
            if not HEX40.match(str(s.get("commit", ""))) or not s.get("command") or not s.get("evidence"):
                out.append(f"references.toml {name}: a same_moves entry needs commit, command and evidence")
        if not spread_runs(v):
            out.append(f"references.toml {name}: no spread")
    return out


def check_all():
    J, R = judges(), references()
    problems = [f"references.toml: {p}" if not p.startswith("references.toml") else p for p in check_references(R)]
    for folder, e in entries():
        problems += [f"entries/{folder}: {p}" for p in check_entry(folder, e, J, R)]
    return problems


# ---------------- the leaderboard ----------------

def spread_runs(v):
    out = []
    for s in v.get("spread", []):
        out += s["runs"] if isinstance(s["runs"], list) else [s["runs"]]
    return out


def n(x):
    return f"{x:,}" if is_int(x) else str(x)


def finished(e):
    return is_int(e["result"]["runs_to_525"])


def spec_key(e):
    """SPEC section 2: finished by runs to 525; unfinished after them, by most boxes, then fewer runs; then the entry number."""
    r = e["result"]
    return (0, r["runs_to_525"], 0, e["number"]) if finished(e) else (1, -r["boxes"], r["runs"], e["number"])


def link(folder, e):
    return f"[{e['number']:03d}: {e['title']}](entries/{folder}/entry.md)"


def machine(e):
    k = e["result"]["attempts_on_machine"]
    return f"{e['result']['hardware']}; {k} attempt{'s' if k != 1 else ''}" if is_int(k) else f"{e['result']['hardware']}; attempts not recorded"


def status(e):
    return f"**{e['status']}**: {e['status_note']}"


def ranks(rows, key):
    """Ties share a rank (SPEC section 2)."""
    out, last, rank = [], None, 0
    for i, row in enumerate(rows, 1):
        k = key(row)
        if k != last:
            rank, last = i, k
        out.append(rank)
    return out


def networks_cell(folder, e):
    cells = []
    for x in e["networks"]:
        cells.append(f"{x['slot']}: {x['name']} ({x.get('public_sha256', x['sha256'])[:8]})")
    cell = "<br>".join(cells)
    if os.path.isfile(os.path.join(ROOT, "entries", folder, "statement.md")):
        cell += f" ([statement](entries/{folder}/statement.md))"
    return cell


def build():
    E = [(folder, e) for folder, e in entries() if isinstance(e, dict)]
    L = ["# Leaderboard: C+++ on Balatro 1.0.1o-FULL", "",
         "<!-- Written by tools/entries.py build from entries/*/entry.toml and references.toml (SPEC.md, section 8). Don't edit by hand. -->", "",
         "**Ranking:** fewest runs to all 525 boxes in one attempt from a fresh profile ([SPEC.md](SPEC.md)). Unfinished attempts rank below every",
         "finished one, by most boxes, then by fewer runs. Three tables (SPEC section 5). Only the first is ranked. Then the Networks board (SPEC section 7).",
         "", "## Ranked: rerun attempts", "",
         "An attempt of a public agent, run through the newest listed judge release by someone other than its author.", "",
         "| # | Entry | Ran it | Runs to 525 | Boxes | Sim steps | Wall hours | Hardware, attempts on the machine |",
         "|---|---|---|---|---|---|---|---|"]
    rer = sorted([x for x in E if x[1]["table"] == "rerun"], key=lambda x: spec_key(x[1]))
    rk = ranks([e for _, e in rer], lambda e: spec_key(e)[:3])
    for k, (folder, e) in zip(rk, rer):
        r = e["result"]
        L.append(f"| {k} | {link(folder, e)} | {e['attempt']['ran_by']} | {n(r['runs_to_525'])} | {n(r['boxes'])} | {n(r['sim_steps'])} | "
                 f"{n(r['wall_hours'])} | {machine(e)} |")
    if not rer:
        L += ["", "**None yet.** No agent has been rerun by someone other than its author."]
    L += ["", "## Self-judged attempts (listed, not ranked)", "",
          "The entrant ran a listed judge release. The judge saw the seeds and the view, but the entrant could have played many attempts and submitted one.", "",
          "| Entry | Runs to 525 | Boxes | Attempts played | Sim steps | Wall hours | Hardware, attempts on the machine | Status |",
          "|---|---|---|---|---|---|---|---|"]
    for folder, e in sorted([x for x in E if x[1]["table"] == "self-judged"], key=lambda x: spec_key(x[1])):
        r, a = e["result"], e["attempt"]
        L.append(f"| {link(folder, e)} | {n(r['runs_to_525'])} | {n(r['boxes'])} | {a.get('attempts_note', n(a['attempts_played']))} | "
                 f"{n(r['sim_steps'])} | {n(r['wall_hours'])} | {machine(e)} | {status(e)} |")
    L += ["", "## Logged attempts (listed, not ranked)", "",
          "The entrant's own log. `verify` proves the moves were legal and the bar is full, not the run count, the seeds or the view.", "",
          "| Entry | Runs to 525 | Boxes | Sim steps | Wall hours | Hardware, attempts on the machine | Status |",
          "|---|---|---|---|---|---|---|"]
    for folder, e in sorted([x for x in E if x[1]["table"] == "logged"], key=lambda x: spec_key(x[1])):
        r = e["result"]
        L.append(f"| {link(folder, e)} | {n(r['runs_to_525'])} | {n(r['boxes'])} | {n(r['sim_steps'])} | {n(r['wall_hours'])} | {machine(e)} | {status(e)} |")
    L += ["", "## Networks board", "",
          "Every network played by one pinned reference agent, everything else fixed ([SPEC.md](SPEC.md), section 7; versions in [REFERENCE.md](REFERENCE.md)).",
          "An entry here is also listed in its table above.", "", "**A score measures a network in this agent, not at its best.**"]
    for name, v in references().items():
        L += ["", f"### {name}", ""]
        if pending(v):
            L.append("Not yet listed: its balatro-headless commit is pending ([REFERENCE.md](REFERENCE.md)).")
            continue
        runs = spread_runs(v)
        lo, hi = min(runs), max(runs)
        parts = []
        for s in v["spread"]:
            rr = s["runs"]
            parts.append(f"{s['attempt']}: {n(rr) if is_int(rr) else n(min(rr)) + ' to ' + n(max(rr))}, {s['code']}")
        L += [f"balatro-headless `{v['commit'][:7]}` (tag {name}), judge {v['judge_release']}. Reference network: {v['reference_network']}.", "",
              f"**The reference network's own attempts:** {n(lo)} to {n(hi)} runs over {len(runs)} finished attempts ({'; '.join(parts)}). "
              "Rows inside this spread are not ordered against each other.", "",
              "A row is ranked only when someone other than its networks' authors ran it, its attempt is verified, and its runs to 525 fall outside",
              "the spread; the spread holds a rank of its own between the rows below it and the rows above it.", "",
              "| Rank | Networks | License | Runs to 525 | Boxes | Entry | Ran it | Submitted by the networks' authors | Status |",
              "|---|---|---|---|---|---|---|---|---|"]
        mine = sorted([x for x in E if x[1]["agent"]["reference"] == name and x[1]["status"] != "void"],
                      key=lambda x: (x[1]["number"]))
        rows, later = {}, []
        for folder, e in mine:                          # a row is a network set's earliest filed attempt (SPEC section 7)
            key = frozenset((x["slot"], x["sha256"]) for x in e["networks"])
            if key in rows:
                later.append((folder, e))
            else:
                rows[key] = (folder, e)
        rows = sorted(rows.values(), key=lambda x: spec_key(x[1]))
        orderable = lambda e: (e["status"] == "verified" and not e["attempt"]["ran_by_network_authors"] and finished(e)
                               and not lo <= e["result"]["runs_to_525"] <= hi)
        # Rows below the spread are ranked first; the reference network's spread holds the next rank as a row of its own; rows above it
        # are ranked after it (SPEC section 7, "What the board orders"). Ties share a rank.
        below = sorted([e for _, e in rows if orderable(e) and e["result"]["runs_to_525"] < lo], key=lambda e: e["result"]["runs_to_525"])
        above = sorted([e for _, e in rows if orderable(e) and e["result"]["runs_to_525"] > hi], key=lambda e: e["result"]["runs_to_525"])
        rank_of = dict(zip([e["number"] for e in below], ranks(below, lambda e: e["result"]["runs_to_525"])))
        band = len(below) + 1
        rank_of.update(zip([e["number"] for e in above], [band + k for k in ranks(above, lambda e: e["result"]["runs_to_525"])]))
        band_row = (f"| {band} | the reference network's own attempts ({v['reference_network']}) | | {n(lo)} to {n(hi)} | 525 | "
                    "references.toml | | | the spread |")
        placed = False
        for folder, e in rows:
            r = e["result"]
            if not placed and finished(e) and r["runs_to_525"] >= lo:
                L.append(band_row)
                placed = True
            if e["number"] in rank_of:
                rank = str(rank_of[e["number"]])
            elif e["status"] != "verified" or not finished(e):
                rank = ""
            elif e["attempt"]["ran_by_network_authors"]:
                rank = "run by the networks' authors"
            else:
                rank = "inside the spread"
            lic = ", ".join(sorted({x["license"] for x in e["networks"]}))
            L.append(f"| {rank} | {networks_cell(folder, e)} | {lic} | {n(r['runs_to_525'])} | {n(r['boxes'])} | {link(folder, e)} | "
                     f"{e['attempt']['ran_by']} | {'yes' if e['attempt']['submitted_by_network_authors'] else 'no'} | {status(e)} |")
        if not placed:
            L.append(band_row)
        if later:
            L += ["", "Also filed: " + ", ".join(link(f, e) for f, e in later) + "."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    b = sub.add_parser("build")
    b.add_argument("--check", action="store_true", help="write nothing; exit 1 if LEADERBOARD.md differs")
    a = ap.parse_args()
    if a.cmd == "check":
        problems = check_all()
        for p in problems:
            print(p)
        print(f"{len(entries())} entries: " + ("ALL PASS" if not problems else f"{len(problems)} problems"))
        sys.exit(1 if problems else 0)
    problems = check_all()
    if problems:
        print("build refused: tools/entries.py check fails", file=sys.stderr)
        sys.exit(1)
    text, path = build(), os.path.join(ROOT, "LEADERBOARD.md")
    if a.check:
        same = os.path.isfile(path) and open(path).read() == text
        print("LEADERBOARD.md " + ("is as build writes it" if same else "differs from what build writes: run tools/entries.py build"))
        sys.exit(0 if same else 1)
    with open(path, "w") as f:
        f.write(text)
    print("wrote LEADERBOARD.md")


if __name__ == "__main__":
    main()
