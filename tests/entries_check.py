#!/usr/bin/env python3
"""Checks tools/entries.py (SPEC.md section 8): it passes the repository, refuses each broken entry for the right reason, and builds the board.

    python3 tests/entries_check.py        ALL PASS, or the failed checks

Each case runs on a temporary copy of the repository. Standard library only.
"""
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E3 = "entries/003-balatro-headless-judged-005"
V1 = "c" * 40
FAILS = []


def copy():
    d = tempfile.mkdtemp(prefix="cplus3-")
    shutil.copytree(ROOT, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", ".cache"))
    return d


def run(d, *args):
    p = subprocess.run([sys.executable, os.path.join(d, "tools", "entries.py"), *args], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def edit(d, path, old, new):
    p = os.path.join(d, path)
    s = open(p).read()
    assert old in s, (path, old)
    open(p, "w").write(s.replace(old, new, 1))


def case(name, ok):
    print(("PASS  " if ok else "FAIL  ") + name)
    if not ok:
        FAILS.append(name)


def refused(name, mutate, needle):
    d = copy()
    mutate(d)
    code, out = run(d, "check")
    case(f"refuses: {name}", code == 1 and needle in out)
    shutil.rmtree(d)


# ---- a reference version and a Networks-board entry, made up in a copy ----

CONFIG = '''format = "cplus3-agent-1"

[settings]
temp = 0.0
priced = true

[[network]]
slot = "main"
kind = "balatro-headless"
path = "~/balatro-work/runs/v7xs-add7/best.pt"
sha256 = "{main}"

[[network]]
slot = "challenge:c_jokerless_1"
kind = "balatro-headless"
path = "~/balatro-work/runs/v7xs-jokerless/best.pt"
sha256 = "{jl}"
'''
ADD7, JL, OTHER = "a" * 64, "b" * 64, "d" * 64


def with_version(d):
    base = CONFIG.format(main=ADD7, jl=JL)
    os.makedirs(os.path.join(d, "references"), exist_ok=True)
    open(os.path.join(d, "references", "cplus3-ref-v1.toml"), "w").write(base)
    h = hashlib.sha256(base.encode()).hexdigest()
    p = os.path.join(d, "references.toml")
    s = open(p).read()
    s = re.sub(r'commit = "pending"( +#[^\n]*)?\njudge_release', f'commit = "{V1}"\njudge_release', s, count=1)
    s = re.sub(r'config_sha256 = "pending"[^\n]*', f'config_sha256 = "{h}"', s)
    s = re.sub(r'command = "pending"[^\n]*', 'command = "python3 train/agent_main.py --weights w --priced"', s)
    s = re.sub(r'evidence = "pending"[^\n]*', 'evidence = "made up for the test"', s)
    open(p, "w").write(s)


def networks_entry(d, runs_to_525=3000, valid=True, main=OTHER, name_hash=None, license="MIT", ran_by_authors=False, number=9,
                   config_extra="", slot_in_entry="main"):
    folder = f"entries/{number:03d}-test-network"
    fd = os.path.join(d, folder)
    os.makedirs(fd)
    cfg = CONFIG.format(main=main, jl=JL).replace("priced = true", "priced = true" + config_extra)
    open(os.path.join(fd, "agent.toml"), "w").write(cfg)
    ch = hashlib.sha256(cfg.encode()).hexdigest()
    header = {"cplus3_log": "1.0", "start": "fresh profile", "game_build": "7" * 64, "game_version": "1.0.1o-FULL",
              "harness": "balatro-headless x", "replay_set": "ordered",
              "agent": {"name": f"balatro-headless agent (agent.toml) sha256:{name_hash or ch}",
                        "link": f"https://github.com/bapbapbapbap/balatro-headless/tree/{V1}"},
              "hardware": "test", "workers": 1, "attempts_on_machine": 1, "sim_steps": 10, "wall_hours": 1.0, "judged": True,
              "judge": {"commit": "8437844e1512d5e0f20d473d1c5032d590247b2d", "game": "untouched", "sandbox": "x",
                        "agent_command": "python3 train/agent_main.py --agent agent.toml", "settings": {}, "restarts": 0,
                        "started_utc": "x", "runs_limit": None, "stopped": "C+++: all 525 boxes"}}
    raw = (json.dumps(header) + "\n" + json.dumps({"run": 1, "moves": []}) + "\n").encode()
    with gzip.open(os.path.join(fd, "log.cplus3.jsonl.gz"), "wb") as f:
        f.write(raw)
    json.dump({"valid": valid, "first_mismatch": None, "game_build": "7" * 64,
               "verifier": {"harness_commit": "8437844e1512d5e0f20d473d1c5032d590247b2d"}, "runs": 1, "boxes": 525,
               "runs_to_525": 1, "header": header}, open(os.path.join(fd, "verify.json"), "w"))
    open(os.path.join(fd, "entry.md"), "w").write("# test\n")
    entry = f'''schema = "cplus3-entry-1"
number = {number}
title = "test network"
table = "self-judged"
status = "{'verified' if valid else 'unverified'}"
status_note = "test"

[attempt]
name = "t"
ran_by = "someone"
submitted_by_network_authors = false
ran_by_network_authors = {'true' if ran_by_authors else 'false'}
attempts_played = 1
judge_release = "cplus3-judge-v1.2"
judge_commit = "8437844e1512d5e0f20d473d1c5032d590247b2d"
game_build = "{'7' * 64}"
runs_limit = "none"
restarts = 0

[result]
runs = 1
runs_to_525 = 1
boxes = 525
sim_steps = 10
wall_hours = 1.0
hardware = "test"
workers = 1
attempts_on_machine = 1

[agent]
name = "balatro-headless agent (agent.toml) sha256:{name_hash or ch}"
link = "https://github.com/bapbapbapbap/balatro-headless/tree/{V1}"
commit = "{V1}"
command = "python3 train/agent_main.py --agent agent.toml"
file = "agent.toml"
file_sha256 = "{ch}"
reference = "cplus3-ref-v1"

[[networks]]
slot = "{slot_in_entry}"
name = "test net"
sha256 = "{main}"
source = "https://example.org/net.pt"
license = "{license}"
authors = "someone else"

[[networks]]
slot = "challenge:c_jokerless_1"
name = "v7xs-jokerless"
sha256 = "{JL}"
source = "https://example.org/jl.pt"
license = "MIT"
authors = "chud"

[files]
log = "log.cplus3.jsonl.gz"
log_sha256 = "{hashlib.sha256(raw).hexdigest()}"
verify = "verify.json"
'''
    open(os.path.join(fd, "entry.toml"), "w").write(entry)
    # runs_to_525 is set after the log so a one-run made-up log can stand for any score
    edit(d, f"{folder}/entry.toml", "runs_to_525 = 1", f"runs_to_525 = {runs_to_525}")
    vp = os.path.join(fd, "verify.json")
    v = json.load(open(vp))
    v["runs_to_525"] = runs_to_525
    json.dump(v, open(vp, "w"))
    return folder


def board_row(d):
    code, out = run(d, "build")
    text = open(os.path.join(d, "LEADERBOARD.md")).read()
    rows = [ln for ln in text.splitlines() if "test network" in ln and ln.startswith("| ")]
    return code, rows[-1] if rows else ""


def main():
    # the repository as committed
    d = copy()
    code, out = run(d, "check")
    case("check passes the repository", code == 0 and "ALL PASS" in out)
    before = open(os.path.join(d, "LEADERBOARD.md")).read()
    code, _ = run(d, "build", "--check")
    case("LEADERBOARD.md is as build writes it", code == 0)
    run(d, "build")
    case("build writes the same file", open(os.path.join(d, "LEADERBOARD.md")).read() == before)
    edit(d, "LEADERBOARD.md", "Leaderboard", "Leaderb0ard")
    code, _ = run(d, "build", "--check")
    case("build --check fails on a hand edit", code == 1)
    shutil.rmtree(d)

    # broken entries, each for its reason
    refused("sim_steps changed", lambda d: edit(d, f"{E3}/entry.toml", "sim_steps = 665164", "sim_steps = 665165"), "result.sim_steps")
    refused("a judge commit judges.txt doesn't list", lambda d: edit(d, f"{E3}/entry.toml",
            'judge_commit = "8437844e1512d5e0f20d473d1c5032d590247b2d"', 'judge_commit = "' + "e" * 40 + '"'), "not a line of judges.txt")

    def invalid(d):
        p = os.path.join(d, E3, "verify.json")
        v = json.load(open(p))
        v["valid"] = False
        json.dump(v, open(p, "w"))
    refused("verified with verify.json not valid", invalid, "valid isn't true")

    def byte(d):
        p = os.path.join(d, E3, "log.cplus3.jsonl.gz")
        raw = bytearray(gzip.open(p).read())
        raw[-2] ^= 1
        with gzip.open(p, "wb") as f:
            f.write(bytes(raw))
    refused("one byte of the log changed", byte, "log_sha256")

    def other_header(d):
        p = os.path.join(d, E3, "verify.json")
        v = json.load(open(p))
        v["header"]["wall_hours"] = 1.0
        json.dump(v, open(p, "w"))
    refused("verify.json of another log", other_header, "verified another log")
    refused("an unknown field", lambda d: edit(d, f"{E3}/entry.toml", "restarts = 0", "restarts = 0\nluck = 1"), "not a field")

    # the Networks board
    d = copy()
    with_version(d)
    networks_entry(d)
    code, out = run(d, "check")
    case("a made-up Networks-board entry passes", code == 0)
    shutil.rmtree(d)

    def nb(**kw):
        def m(d):
            with_version(d)
            networks_entry(d, **kw)
        return m
    refused("the log names another config hash", nb(name_hash="f" * 64), "doesn't end in sha256")
    refused("agent.toml changes a setting", nb(config_extra="\ntemp2 = 1"), "outside its [[network]] tables")
    refused("a network with no license", nb(license="none"), "isn't an open license")
    refused("a network set the config doesn't name", nb(slot_in_entry="finish"), "aren't exactly the slots")

    def wrong_commit(d):
        with_version(d)
        f = networks_entry(d)
        edit(d, f"{f}/entry.toml", f'commit = "{V1}"', 'commit = "' + "9" * 40 + '"')
    refused("an agent commit that isn't the version's", wrong_commit, "neither")

    def pend(d):
        networks_entry(d)
    refused("a pending version", pend, "still pending")

    d = copy()
    with_version(d)
    networks_entry(d, runs_to_525=3000)
    run(d, "build")
    text = open(os.path.join(d, "LEADERBOARD.md")).read()
    case("board: the spread holds rank 2 behind a row below it", "| 2 | the reference network's own attempts" in text)
    shutil.rmtree(d)
    for runs, want, label in [(5000, "| inside the spread |", "inside the spread at 5,000"),
                              (3000, "| 1 |", "rank 1 at 3,000"),
                              (20000, "| 2 |", "rank 2 at 20,000, after the spread's own rank 1")]:
        d = copy()
        with_version(d)
        networks_entry(d, runs_to_525=runs)
        code, row = board_row(d)
        case(f"board: {label}", code == 0 and row.startswith(want))
        shutil.rmtree(d)
    d = copy()
    with_version(d)
    networks_entry(d, runs_to_525=3000, valid=False)
    code, row = board_row(d)
    case("board: no rank when unverified", code == 0 and row.startswith("|  |"))
    shutil.rmtree(d)
    d = copy()
    with_version(d)
    networks_entry(d, runs_to_525=3000, ran_by_authors=True)
    code, row = board_row(d)
    case("board: not ordered when the networks' authors ran it", code == 0 and row.startswith("| run by the networks' authors |"))
    shutil.rmtree(d)
    d = copy()
    with_version(d)
    networks_entry(d, runs_to_525=3000)
    networks_entry(d, runs_to_525=2000, number=10)
    code, _ = run(d, "build")
    text = open(os.path.join(d, "LEADERBOARD.md")).read()
    case("board: a second attempt of the same networks is listed under the row, not ranked", code == 0 and "Also filed: [010" in text
         and "| 1 | networks" not in text and text.count("\n| 1 |") == 1 and "| 2 | the reference network" in text)
    shutil.rmtree(d)

    print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
