# Reproduce: from owning Balatro on Steam to a verified C+++ result

One page, every step a command with what it should print. It needs only public things: your own copy of Balatro from Steam, GitHub, and the
release downloads. Nothing of the author's machine.

There are three levels:

| Level | What you get | Time |
|---|---|---|
| **L1** | Entry 003's log ([judged-005](entries/003-balatro-headless-judged-005/entry.md), 4,935 runs to 525) replayed on your copy of the game, with `verify`'s verdict equal to the entry's | 3 h 23 min on one core |
| **L2** | A new attempt of the released bot through the judge (fresh seeds, its own run count), and `verify`'s verdict on its log | 6.8 h for judged-005 (4,935 runs); yours not timed |
| **L3** | The bot trained from scratch | not walked here: a pointer (section 7) |

Where something can't be done from public files yet, section 8 says so, row by row.

**What this is.** Following this page on a fresh Linux is a *clean-room reproduction from public artifacts*. When the author does it, it is not
an independent replication (same person, same machine). An L2 attempt you run is self-judged (SPEC section 5) unless you are not the bot's author;
then it is a rerun.

Times below were measured on the author's laptop (Intel Core Ultra 9 285H, WSL2, Ubuntu 24.04) on 2026-12-29, unless marked "not timed".

## Let an agent walk it for you

You do sections 2 and 3 (Steam, and a Linux to work in). Then install a coding agent **inside that Linux**, for example Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Start it (`claude`; open a new shell first if the command isn't found) and give it this one line:

```
Download https://raw.githubusercontent.com/bapbapbapbap/Cplus3/main/REPRODUCE.md into ~/repro with curl and walk that local file for me, from the check at the end of section 3, following its section "For an agent". Never read the page through a web-fetch tool.
```

The agent must read this page from a local copy fetched with `curl`, never through a web-fetch tool: some agents' web fetch passes a page
through a summarizing model, which can drop or change a command or a number.

Run the agent in the fresh Linux, not on a machine that already holds your setup: an agent that knows your machine can fill a gap this page
leaves, and then the gap isn't found.

### For an agent

You are walking this page for a person. The point is to find out whether the page alone gets them to the result.

1. **Read this page only from a local copy fetched with `curl`** (`curl -fsSL -o ~/repro/REPRODUCE.md <the page's raw URL>`), never through a
   web-fetch tool, which may summarize it. **Run only the commands on this page, exactly as written, in order,** in a bash shell on this
   Linux. Don't read the repositories or the web to fill in anything the page doesn't say.
2. **After each command, compare its output with what the page says it prints.** The same: go on. Different, or an error: **stop**. Don't
   work around it, retry it another way or fix it. Tell the person the section, the command, its output and what the page expected: that is a
   bug in this page.
3. **Ask the person** for what only they can do: anything in Steam or Windows (section 2), the sudo password, and whether to start L2 after L1.
   If the check at the end of section 3 fails, stop: it is the person's part (section 3), not a bug in section 4 or 5.
4. **Keep a log.** Append every command and its full output to `~/repro/walk.log`, or the file the person names.
5. **Long steps** (anything this page says takes over 5 minutes: L1's full replay, L2's attempt and its `verify`): run them in the background
   with their output to a file, tell the person what is running and the time the page gives, and check on them when the person asks.
   L1 and L2 can run side by side (one core each).
6. **Never upload, share or commit `game/` or `Balatro.exe`.** They are the person's copy of the game.
7. **At the end, report:** each section, passed or where it stopped; the `L1 PASS` or `L1 FAIL` line; L2's last `judge.log` line and its
   `verify` line; the times measured; and every difference from this page, even ones that didn't stop you.

## 1. What you need

| | |
|---|---|
| The game | **Balatro, owned on Steam** (app 2379780). The Windows build's files are used, on any OS: version **1.0.1o-FULL** (section 2). |
| A computer | Linux x86_64, or Windows 10/11 with WSL2. Ubuntu 24.04 is what this page was walked on. |
| Cores | one per level running (`verify` and the judge each use one core) |
| Memory | L1: under 1 GB. L2: about 1 GB (the judge, the game and one agent; not measured separately). |
| Disk | L1: about 0.25 GB (the game's source 4 MB, Cplus3 with `verify`'s cache 145 MB, the game's exe while you extract 54 MB). L2: about 6 GB more, mostly PyTorch with its CUDA libraries (the author's environment: 5.4 GB). |
| Network | only for the downloads: git clones, PyPI, the LuaJIT and lupa sources, the release files |

## 2. Get Balatro 1.0.1o

Everything here is pinned to 1.0.1o-FULL: `Balatro.exe` has SHA-256
`0D75FE164ACCF3312734D4B37AC98788DD15F0B8E4F9BB8B7F90C4E59DE93F47`. Another version's logs don't replay.

**If you already have Balatro installed with Steam on Windows,** check it (PowerShell):

```powershell
Get-FileHash "C:\Program Files (x86)\Steam\steamapps\common\Balatro\Balatro.exe"
```

It should print `0D75FE164ACCF3312734D4B37AC98788DD15F0B8E4F9BB8B7F90C4E59DE93F47`. If it does, go to section 3.

**Otherwise, download 1.0.1o from Steam itself** (Steam keeps old builds as depot manifests):

1. Open Steam's console: press Win+R, type `steam://open/console`, Enter. (On Linux: run `steam steam://open/console`.)
2. In the console, type:
   ```
   download_depot 2379780 2379781 3512319404653808464
   ```
   2379781 is Balatro's Windows depot; 3512319404653808464 is the manifest the author's 1.0.1o install came from. The console prints where it
   wrote the files, for example `Depot download complete : "C:\Program Files (x86)\Steam\steamapps\content\app_2379780\depot_2379781"`.
   Not timed; about 66 MB.
3. Check the exe there:
   ```powershell
   Get-FileHash "C:\Program Files (x86)\Steam\steamapps\content\app_2379780\depot_2379781\Balatro.exe"
   ```
   It should print the same hash as above.

This needs a Steam account that owns Balatro. If the console refuses the manifest, or the hash differs, the pinned build isn't reachable this
way; say so in an issue.

Not walked yet: the author's installed copy passed the first check, so this branch has never been run. If it fails, say so in an issue.

## 3. A Linux

**On Windows: a new WSL distro** (PowerShell; WSL 2.6 or later):

```powershell
wsl --install -d Ubuntu-24.04 --name balatro-clean
```

It downloads Ubuntu and asks for a new Linux user name and password. Then you are in its shell; later, enter it with `wsl -d balatro-clean`.
If `--name` is refused (older WSL), use the official image instead:

```powershell
curl.exe -L -o ubuntu-24.04.5-wsl-amd64.wsl https://releases.ubuntu.com/noble/ubuntu-24.04.5-wsl-amd64.wsl
wsl --install --from-file ubuntu-24.04.5-wsl-amd64.wsl --name balatro-clean
```

When you are done with everything here: `wsl --unregister balatro-clean` deletes the distro and all its files.

**On Linux:** any Ubuntu 24.04 (or another distro with Python 3.12).

**Then, in the Linux shell, the system packages:**

```bash
sudo apt update && sudo apt install -y build-essential git curl python3-dev python3-venv
```

`build-essential` and `python3-dev` build LuaJIT 2.0.5 and lupa against it (`verify` and the judge both need them); `python3-venv` makes their
Python environments. Not timed.

LuaJIT 2.0.5 (Mike Pall, MIT; it includes Lua 5.1 code, Lua.org/PUC-Rio, MIT) and lupa 2.8 (Stefan Behnel, MIT) are in neither repository:
the build downloads them from their own sources (LuaJIT's git at `0bf80b07`, lupa from PyPI) and compiles them on your machine.

Every command from here on runs in one folder:

```bash
mkdir -p ~/repro && cd ~/repro
```

**Check:**

```bash
python3 --version
dpkg-query -W -f='${Status}\n' build-essential git curl python3-dev python3-venv | grep -c "install ok installed"
```

prints `Python 3.12.` and a patch number, then `5`.

## 4. The game's source, and its build hash

`Balatro.exe` is the LÖVE runtime with the game's code appended as a zip. `verify` and the judge need that code: everything in the zip except its
top-level `resources/` (images, sounds, fonts).

**Copy the exe in.** Under WSL, from the folder section 2 checked (the installed game, or the depot download):

```bash
cp "/mnt/c/Program Files (x86)/Steam/steamapps/common/Balatro/Balatro.exe" .
```

or `cp "/mnt/c/Program Files (x86)/Steam/steamapps/content/app_2379780/depot_2379781/Balatro.exe" .` for the depot download. On Linux, copy
it from where Steam's console said it wrote the depot.

```bash
sha256sum Balatro.exe
```

prints `0d75fe164accf3312734d4b37ac98788dd15f0b8e4f9bb8b7f90c4e59de93f47  Balatro.exe`.

**Unzip it into `game/`, without `resources/`** (Python's `zipfile` reads a zip with data before it):

```bash
python3 -c 'import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); z.extractall(sys.argv[2], [n for n in z.namelist() if not n.startswith("resources/")])' Balatro.exe game
ls game
```

prints `back.lua blind.lua card.lua card_character.lua cardarea.lua challenges.lua conf.lua engine functions game.lua globals.lua localization
main.lua tag.lua version.jkr`. Under a second.

**The build hash** ([SUBMIT.md](SUBMIT.md), "The build hash"): the SHA-256 of the sorted lines `<sha256 of the file>  <path>` of every file but
`resources/`.

```bash
python3 - game <<'EOF'
import hashlib, os, sys
root = sys.argv[1]
lines = []
for d, _, fs in os.walk(root):
    for f in fs:
        p = os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
        if p.split("/")[0] != "resources":
            lines.append((p, hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()))
print(hashlib.sha256("".join(f"{h}  {p}\n" for p, h in sorted(lines)).encode()).hexdigest())
EOF
```

prints `7d4896cbb715478c823bdaad99dbcfa8e4153f713c92d5407d05bb93a8c463ae`. `verify` checks the same hash against each log's header before it
replays.

**`game/` and `Balatro.exe` are the game's code from your copy. Keep them on your machine; never upload, share or commit them.** You can delete
`Balatro.exe` now: `rm Balatro.exe`.

## 5. L1: verify entry 003

```bash
git clone https://github.com/bapbapbapbap/Cplus3
cd Cplus3
```

(3 s with the next clone.) **First, 20 runs**, to see it work. The first call fetches balatro-headless at the log's judge release
(`cplus3-judge-v1.2`) into `.cache/`, makes its Python environment and builds LuaJIT 2.0.5 and lupa:

```bash
./verify ../game entries/003-balatro-headless-judged-005/log.cplus3.jsonl.gz --runs 20 > ../l1-20.json
python3 -c 'import json; d = json.load(open("../l1-20.json")); print(d["valid"], d["runs"], d["bar"]["percent"], d["first_mismatch"])'
```

stderr shows `verify: judge release cplus3-judge-v1.2 (8437844e1512d5e0f20d473d1c5032d590247b2d)`, the build's output and `LuaJIT 2.0.5`. The
second command prints `True 20 19.24 None`. 120 s the first time, 94 s once `.cache/` is built (4,597 moves).

**Then the whole log** (keep the window open; on a laptop, keep it awake and plugged in):

```bash
./verify ../game entries/003-balatro-headless-judged-005/log.cplus3.jsonl.gz > ../l1-verify.json
```

3 h 23 min on one core for this log (balatro-headless `docs/cplus3-judge.md`, Result 2026-12-26). It prints nothing to the terminal until the end
but the release line.

**Compare with the entry's `verify.json`:**

```bash
python3 -c 'import json, sys; a, b = (json.load(open(f)) for f in sys.argv[1:]); bad = [k for k in ("valid", "runs", "runs_to_525", "bar", "first_mismatch") if a.get(k) != b.get(k)]; print("L1 PASS" if a.get("valid") is True and not bad else "L1 FAIL: " + ", ".join(bad))' ../l1-verify.json entries/003-balatro-headless-judged-005/verify.json
```

prints `L1 PASS`: valid, 4,935 runs, runs to 525 4,935, bar 100.0 (collection 340/340, deck stakes 120/120, joker stickers 1,200/1,200,
challenges 20/20), no mismatch.

To verify any other log, the same: `./verify ../game <log> > verify.json`.

## 6. L2: rerun the released bot through the judge

A new attempt from a fresh profile: the judge draws its own seeds, so the run count is this attempt's, not judged-005's. Use the newest judge
release in [JUDGES.md](JUDGES.md) (now `cplus3-judge-v1.2`) and the weights released with it.

**About the run count.** The bot at `cplus3-judge-v1.2` ends some steps of its order (Gold, the challenges, Jokerless, the collection, the
stickers) after a number of wall seconds (entry 003, system card section 4). On a slower or busier machine those steps get fewer runs, so the
count depends on the machine and its load. Report the hardware and what else ran beside it.

**The judge, at the release** (from `~/repro`):

```bash
cd ~/repro
git clone --depth 1 --branch cplus3-judge-v1.2 https://github.com/bapbapbapbap/balatro-headless judge
git -C judge rev-parse HEAD
```

prints `8437844e1512d5e0f20d473d1c5032d590247b2d`.

**Its Python environment** (the pinned packages; PyPI's Linux torch wheel brings its CUDA libraries, about 5 GB; a GPU isn't needed or used by
the agent):

```bash
python3 -m venv venv
. venv/bin/activate
pip install setuptools==84.2.1 -r judge/requirements.txt
python3 -c "import torch, numpy; print(torch.__version__, numpy.__version__)"
```

prints `2.15.0+cu132 2.5.4`. Not timed.

**LuaJIT 2.0.5 and lupa**, built into `judge/harness/vendor/` (the same build `verify` ran in section 5):

```bash
bash judge/harness/build_lupa_luajit.sh
```

ends with `LuaJIT 2.0.5`. Not timed alone (it is part of `verify`'s first 120 s).

**The sandbox check.** The agent runs in a sandbox built from unprivileged user namespaces:

```bash
python3 judge/tools/sandbox.py --check
```

prints `{'docker': False, 'bwrap': False, 'userns': True}` (docker and bwrap may be True; the judge doesn't use them). **`userns` must be True.**
WSL2 has it. Native Ubuntu 24.04 is believed to restrict unprivileged user namespaces by default through AppArmor (look for
`kernel.apparmor_restrict_unprivileged_userns = 1` in `sysctl kernel.apparmor_restrict_unprivileged_userns`); there `userns` is expected to be
False (not tried by the author), and the judge stops with `no sandbox: this machine has no unprivileged user namespaces`. A WSL walk doesn't test
this. Allowing them, for example
`sudo sysctl kernel.apparmor_restrict_unprivileged_userns=0` until the next boot, is your machine's security setting to decide; a VM or WSL is
the alternative.

**The release weights** (`add7-judged-005`, MIT):

```bash
mkdir -p release && cd release
for f in balatro-bot-add7.pt balatro-bot-v7xs-jokerless.pt SHA256SUMS; do curl -sSLO https://github.com/bapbapbapbap/balatro-headless/releases/download/add7-judged-005/$f; done
sha256sum -c SHA256SUMS
cd ..
```

prints `balatro-bot-add7.pt: OK` and `balatro-bot-v7xs-jokerless.pt: OK`. 2 s. These play as judged-005's checkpoints did (entry 003, system card
section 6).

**The attempt.** Entry 003's `agent_command` names the author's own files with the home folder written as `~`; use the release files, by full
path (the shell expands `$HOME` inside the double quotes, and the judge makes the files it finds visible to the sandbox):

```bash
cd ~/repro/judge
python3 tools/cplus3_judge.py --src ~/repro/game --dir ~/repro/judged --attempt l2 --agent "python3 train/agent_main.py --weights $HOME/repro/release/balatro-bot-add7.pt --temp 0 --priced --challenge-weights c_jokerless_1=$HOME/repro/release/balatro-bot-v7xs-jokerless.pt"
```

It prints one line a run (`run 1: b_red stake 1: ...; N boxes`) and plays until all 525 boxes are ticked or the agent stops. Its files are in
`~/repro/judged/l2/` (`log.cplus3.jsonl`, `judge.log`, `agent.log`, ...). judged-005 took 6.809 wall hours for 4,935 runs; yours not timed.
**If it stops** (a crash, a reboot), enter `~/repro/judge` with the venv active (`. ~/repro/venv/bin/activate`) and run the same line again: the
attempt goes on, and its header counts the restart.

**Verify its log** with Cplus3's `verify`, as in section 5:

```bash
cd ~/repro/Cplus3
./verify ../game ../judged/l2/log.cplus3.jsonl > ../l2-verify.json
python3 -c 'import json; d = json.load(open("../l2-verify.json")); print(d["valid"], d["runs"], d["runs_to_525"], d["bar"]["percent"], d["first_mismatch"])'
```

L2 passes if the attempt ended and this prints `True`. The time is about the attempt's moves divided by 50 a second (judged-005: 665,164 moves,
3 h 23 min). To enter it, see [SUBMIT.md](SUBMIT.md): self-judged if you are the bot's author, a rerun if you aren't.

## 7. L3: train the bot from scratch

Not walked for this page. The training guide is balatro-headless
[`docs/REPRODUCE.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/REPRODUCE.md), section 3, and the add7 lineage's runs
(`docs/runs/v7xs-add7.md`). It needs the game source from section 4 here (training uses `~/balatro/local/source` by convention), the teacher's games,
regenerated by `reproduce/antezero/`, and many hours: add7's imitation took 5.70 h plus 8.32 h on 12 workers (entry 003, system card section 2).

## 8. What is public

What each of balatro-headless's checkable results (its `docs/REPRODUCE.md`, section 5) needs, and whether a stranger can get it. Sizes are of the
author's files on 2026-12-29.

| Result | Needs, besides the game | Public? |
|---|---|---|
| judged-005's log verifies (L1) | Cplus3 `entries/003-.../log.cplus3.jsonl.gz` | **yes** |
| The released bot through the judge (L2) | release `add7-judged-005` | **yes** |
| Every published win replays (`wins/routes.jsonl`) | balatro-headless `wins/` | **yes** |
| The fast sim equals the untouched game; environment checks and fuzzing | balatro-headless `tests/` | **yes** |
| Balatro Lab and AnteZero reproduced | their public code, pinned in balatro-headless `reproduce/` | **yes** |
| The record's calls (`tools/ledger_check.py`) | balatro-headless | **yes** |
| add7's Gold rate, 1,016/15,000 | release `add7-judged-005` (the eval command replays it; the eval files behind the table are not public) | **yes**, to rerun |
| judged-005's deal sweep (271,020 worlds) | judged-005's judge folder (`judged/judged-005/`: `journal.jsonl`, `runs.jsonl`, ...) | no: 51 MB |
| v6g Gold on all 15 decks (114 routes) | release `v6g-r660`, and the Gold eval files (`gold/`, 93 MB; `runs/v6g/`, 1.5 GB as a whole folder) | no |
| Completionist+ from `cplus2` (626 runs) | the save `saves/cplus2.jsonl` | no: 2.0 MB (`cplus1` 2.6 MB, `cplus2u` 3.7 MB, the 36 `base-*` saves 89 MB) |
| C+++ from `fresh-003` (7,365 runs) | `saves/fresh/fresh-003.jsonl` and its snapshot | no: 25 MB + 36 KB |
| The first C+++ (cpp3-006, copies c07 and c08) | `cpp3-006.jsonl` 7.1 MB, `c07.jsonl` 30 MB, `c08.jsonl` 29 MB, `replay_full.py` (folder 46 KB) | no |
| The experiments' scored predictions | `experiments/<name>/` | no: 106 MB in all |
| The overnight saves of 2026-12-24/25 (15 of 18 reached C+++) | `saves/night/` 523 MB; the replay outputs `overnight/` 28 KB | no |

The "no" rows run only on the author's machine until those files are published; whether to publish them is the author's call. L1 and L2 need
none of them.

## If a step fails

Every step above should print what it says. If one doesn't, that is a bug in this page or in the code. Open an issue with the step, the command
and its output, and your OS.
