# Tutorial: your first agent through the judge

From nothing to a verified attempt in about 15 minutes, with the two example agents in [examples/](examples/):

- [`random_agent.py`](examples/random_agent.py): plays a random legal move. 74 lines, Python standard library only.
- [`search_agent.py`](examples/search_agent.py): the same, plus a one-move look-ahead in the judge's search copies. 50 lines.

Every command below was run as written, and every output is real (trimmed where marked, local paths shortened to `~/cplus3`).

## 1. What you need

- **Balatro 1.0.1o-FULL**, Windows, from Steam.
- **Linux or WSL2** (Ubuntu 24.04 was used here), with Python 3.12 and `python3-venv`, git, a C compiler and curl.
  On Ubuntu: `sudo apt install python3-venv git build-essential curl`.
- **The game's source, from your own copy.** `Balatro.exe` is the LÖVE runtime with the game's zip appended.
  - Unzip everything but its top-level `resources/` into a folder (balatro-headless's `tools/bundle_balatro.ps1` does this on Windows and
    reads only).
  - The folder holds `main.lua`, `game.lua`, `functions/`, `engine/`, `localization/`, `version.jkr` and the rest.
  - Keep it on your machine. Never upload it or commit it.

Everything here lives in one folder. Set it once in each new shell:

    export C3=~/cplus3
    mkdir -p $C3

Put the game's source at `$C3/source`.

## 2. Get the judge

The judge is balatro-headless's `tools/cplus3_judge.py`, at the newest release in [judges.txt](judges.txt) (now `cplus3-judge-v1.2`). The output shown below was recorded on v1.1 (`81252ee`); on v1.2 only the commit differs.

    cd $C3
    git clone https://github.com/bapbapbapbap/balatro-headless
    cd balatro-headless
    git checkout cplus3-judge-v1.2
    python3 -m venv .venv
    . .venv/bin/activate
    pip install numpy==2.5.4 cython==3.3.1 setuptools==84.2.1
    bash harness/build_lupa_luajit.sh
    python3 tools/sandbox.py --check

- The pins and the build are the ones [`verify`](verify) uses. The build downloads LuaJIT 2.0.5 (Mike Pall, MIT) and lupa 2.8 (Stefan Behnel, MIT) from their own sources; neither is in these repositories.
- The build takes under a minute and ends with `LuaJIT 2.0.5`.
- The check must print `'userns': True`. The judge's sandbox needs unprivileged user namespaces:

      {'docker': False, 'bwrap': False, 'userns': True}

## 3. Run the random agent for 2 runs

Get Cplus3 (it holds the examples) and run the judge from balatro-headless, with its venv active:

    cd $C3
    git clone https://github.com/bapbapbapbap/Cplus3
    cd $C3/balatro-headless
    . .venv/bin/activate
    python3 tools/cplus3_judge.py --src $C3/source --agent "python3 random_agent.py" --agent-dir $C3/Cplus3/examples --runs 2 --attempt tutorial-random --dir $C3/try --trace $C3/try/tutorial-random.trace

- `--agent`: the agent's one start command. It runs in the sandbox, in `--agent-dir`, which it sees read-only.
- `--runs 2`: stop after 2 runs. Without it the attempt goes on until all 525 boxes are ticked or the agent stops.
- `--dir`: where the attempt's folder goes. Keep it outside the agent's folder and the game's: the judge refuses either.
- `--trace`: every message both ways, for reading. Optional.
- No `--fast`: the judge plays the untouched game.

It prints (two seconds):

    2026-12-25 17:08:57  judge 81252ee8ecf0b6baaea19115812393bb9b137b25, attempt tutorial-random, sandbox: user namespaces (tools/sandbox.py): no network, own PID namespace, new root with read-only system, venv and agent files
    2026-12-25 17:08:57  run 1: b_red stake 1: lost at ante 1 (0.2 s); ticked 5; 7 boxes
    2026-12-25 17:08:57  run 2: b_red stake 1: lost at ante 1 (0.1 s); ticked 1; 8 boxes
    2026-12-25 17:08:57  2 runs; 8/525 boxes; sim steps 21; wall 0.000 h; stopped: --runs 2; log ~/cplus3/try/tutorial-random/log.cplus3.jsonl

A fresh profile starts with 2 boxes (the Red Deck and the Joker in the collection). Run 1 skipped two blinds, so it saw tags and a pack.

**The attempt's folder**, `$C3/try/tutorial-random/`. The agent is given none of it.

- `log.cplus3.jsonl`: **the C+++ log**, what you submit. A header line, then one line per run, written only after the run ended
  (format: balatro-headless [`docs/cplus3-log.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-log.md)):

      {"cplus3_log": "1.0", "start": "fresh profile", "game_build": "7d4896cb...", "game_version": "1.0.1o-FULL", "harness": "balatro-headless 81252ee8...", "replay_set": "ordered", "agent": {"name": "cplus3-random-agent", "link": "https://github.com/bapbapbapbap/Cplus3/blob/main/examples/random_agent.py"}, "hardware": "Intel(R) Core(TM) Ultra 9 285H, 16 logical CPUs, 13.6 GB RAM (Linux 6.6.87.2-microsoft-standard-WSL2)", "workers": 1, "attempts_on_machine": 2, "sim_steps": 21, "wall_hours": 0.0, "judged": true, "judge": {"commit": "81252ee8...", "game": "untouched", ..., "agent_command": "python3 random_agent.py", "restarts": 0, "runs_limit": 2, "stopped": "--runs 2"}}
      {"run": 1, "seed": "1JX8JY24", "deck": "b_red", "stake": 1, "challenge": null, ..., "moves": ["skip blind", "skip blind", "pick 1 on 3,4", "pick 1 on 1", "select blind", "discard 1,2,7,8", "play 3,6,8", "discard 1,2,3,4,7", "play 3,5", "play 1,2,4,6", "discard 1,3,5", "play 1,3,5,6"], "ticked": ["collect:c_hanged_man", "collect:c_magician", "collect:p_arcana_mega_1", "collect:tag_charm", "collect:tag_skip"]}
      {"run": 2, "seed": "EFC28XNA", "deck": "b_red", "stake": 1, ..., "moves": ["skip blind", "select blind", "discard 1,4,5", ...], "ticked": ["collect:tag_boss"]}

  `attempts_on_machine` is 2 because another judge was running on this machine. The judge counts them; you don't fill it in.
- `journal.jsonl`: each run's start (with its seed) and its moves as they are made, as harness moves. A stopped judge goes on from it.

      {"start":{"run":1,"seed":"1JX8JY24","back":"b_red","stake":1,"challenge":null,...}}
      {"move":[1,"skip_blind"]}
      {"move":[1,"skip_blind"]}
      {"move":[16,"pick 1 3,4"]}

- `runs.jsonl`: the judge's run list (balatro-headless's own format: moves, outcome, the boxes each run ticked, the agent's notes).
  `runs.snapshot.json` is the profile after the last run, so a restart doesn't replay every run.
- `judge.json`: the counters.

      {"restarts": 0, "wall_seconds": 0.3699040412902832, "sim_steps": 21, "attempts_seen": 2, "started_utc": "2026-12-25T23:08:57Z", "stopped": "--runs 2"}

- `judge.log`: what the judge printed.
- `agent.log`: the agent's stderr.

      ready: 0 runs already played
      run 1: b_red at stake 1
      run 1 ended at ante 1, won: False
      run 2: b_red at stake 1
      run 2 ended at ante 1, won: False
      done: --runs 2

## 4. Verify it

    cd $C3/Cplus3
    ./verify $C3/source $C3/try/tutorial-random/log.cplus3.jsonl > $C3/try/tutorial-random/verify.json

The first time, `verify` installs balatro-headless at the judge release the log names into `.cache/` and builds its LuaJIT (about a minute).
Then it replays the log on the untouched game from a fresh profile. It prints the release on stderr:

    verify: judge release cplus3-judge-v1.1 (81252ee8ecf0b6baaea19115812393bb9b137b25)

`verify.json` (trimmed; it also repeats the log's header):

    {
     "valid": true,
     "first_mismatch": null,
     "game_build": "7d4896cbb715478c823bdaad99dbcfa8e4153f713c92d5407d05bb93a8c463ae",
     "verifier": {"harness_commit": "81252ee8ecf0b6baaea19115812393bb9b137b25", "replay_set": "ordered", "game": "untouched"},
     "runs": 2,
     "boxes_by_run": [
      {"run": 1, "ticked": ["collect:c_hanged_man", "collect:c_magician", "collect:p_arcana_mega_1", "collect:tag_charm", "collect:tag_skip"]},
      {"run": 2, "ticked": ["collect:tag_boss"]}
     ],
     "bar": {"collection": [8, 340], "deck_stakes": [0, 120], "joker_stickers": [0, 1200], "challenges": [0, 20], "percent": 0.59},
     "boxes": 8,
     "runs_to_525": null
    }

- `valid`: every run could be started on the profile as it stood, every move was offered when it was made, no run ended before its
  moves did, and every run's `ticked` matched what the game ticked.
- `first_mismatch`: `null`, or where the replay stopped: `{run, move, reason}`. Move 0 is before the run's first move; run 0 is the header.
- `boxes_by_run`: the boxes each run ticked, read from the game.
- `bar`: the game's own profile bar. Decks and jokers count by stake (a deck at Gold is 8 of 8 steps), so those parts read 120 and 1,200.
  The bar is full when all 525 boxes are ticked.
- `runs_to_525`: the score, the run that ticked the last box. `null` until then.

## 5. The protocol, by the transcript

One JSON object per line, on the agent's stdin (from the judge) and stdout (to it). Strictly one answer per request. Every message and every
read: balatro-headless [`docs/cplus3-judge.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-judge.md), "The
protocol". From `$C3/try/tutorial-random.trace` (`>` judge to agent, `<` agent to judge; trimmed where marked):

**Start.** The agent names itself. It sends no settings, so the judge uses its defaults.

    > {"type":"hello","protocol":1,"attempt":"tutorial-random","game_version":"1.0.1o-FULL","action_sets":["ordered","ordered-capped"]}
    < {"protocol": 1, "agent": {"name": "cplus3-random-agent", "link": "https://github.com/bapbapbapbap/Cplus3/blob/main/examples/random_agent.py"}}
    > {"type":"ready","vocab":[... 405 keys ...],"act_width":18,"settings":{"actions":"ordered","enc":4,"offer_values":false,"play_values":false,"growth":null,"sticker_input":false},"runs_played":0,"notes":[]}

`ready` takes no answer.

**The menu.** `decks` maps each open deck to the highest stake open on it. A fresh profile has only the Red Deck at White Stake.

    > {"type":"menu","run":1,"options":{"decks":{"b_red":1},"challenges":[]}}
    < {"start": {"deck": "b_red", "stake": 1}}

**A decision.** The view, the legal moves as plain moves, and the run's progress. The agent answers with one of the moves (trimmed: the
view's 37 screen fields, 3 shown; 436 moves, 6 shown):

    > {"type":"decision","run":1,"step":6,
       "view":{"observe":{"hand":[{"id":14,"rank":"Ace","chips":11,"enhancement":"m_lucky","suit":"Diamonds"},{"id":13,"rank":"King","chips":10,"suit":"Diamonds"},...],
                          "blind":{"target":600,"disabled":false,"boss":true,"dollars":5,"name":"The Hook","key":"bl_hook"},
                          "money":9, ...},
               "remaining":[... 38 cards ...],"hidden":"0 0","memory":{"legendary":false,"jokers":[],"odd":0}},
       "moves":["play 1","discard 1","play 1,2","discard 1,2", ...,"play 8","discard 8"],
       "progress":{"blinds_beaten":0,"bosses_beaten":0,"won":false,"ante":1,"phi":0.0,"hardest":0,"final_boss":false,"near_win":false,"blinds_passed":2}}
    < {"move": "play 3,6,8"}

**The run's end.** The agent may send notes back. The judge keeps them and returns them in `ready` after a restart.

    > {"type":"run_end","run":1,"view":{...},"progress":{"blinds_beaten":0,...,"ante":1,...},"abandoned":null}
    < {"notes": null}

The next run starts with the next `menu`. After the last run:

    > {"type":"done","why":"--runs 2"}

A run that is won sends `win` first; the random agent answers `{"endless": false}`. An `error` from the judge means it refused a message
and stopped the attempt.

**Search copies.** `search_agent.py` looks one move ahead. A copy is a world the judge deals from the view: what the view lacks is dealt
fresh, so a copy shows nothing a player can't see. Run it the same way:

    cd $C3/balatro-headless
    python3 tools/cplus3_judge.py --src $C3/source --agent "python3 search_agent.py" --agent-dir $C3/Cplus3/examples --runs 1 --attempt tutorial-search --dir $C3/try --trace $C3/try/tutorial-search.trace

    2026-12-25 17:09:31  run 1: b_red stake 1: lost at ante 1 (1.7 s); ticked 1; 3 boxes
    2026-12-25 17:09:31  1 runs; 3/525 boxes; sim steps 78; wall 0.000 h; stopped: --runs 1; log ~/cplus3/try/tutorial-search/log.cplus3.jsonl

It may also print a `DeprecationWarning` about `fork()`: the judge serves copies from forked processes. The warning is harmless.

At each decision, for each move it looks at: `copy` of 0 (the real game at this decision), `step` the move in the copy, `read` the copy's
progress, `drop` the copy. From the trace:

    < {"copy": {"of": 0, "name": "look 2"}}
    > {"type":"copy","id":5}
    < {"step": {"id": 5, "move": "play 1,2,3,5,7"}}
    > {"type":"stepped","prev":{...,"phi":0.0,...},"progress":{"blinds_beaten":0,"bosses_beaten":0,"won":false,"ante":1,"phi":0.035555555555555556,...},"done":false}
    < {"read": {"id": 5, "fn": "progress", "args": []}}
    > {"type":"read","value":{"blinds_beaten":0,"bosses_beaten":0,"won":false,"ante":1,"phi":0.035555555555555556,...}}
    < {"drop": 5}
    > {"type":"dropped","dropped":[5]}

Then it plays the move whose copy came out best. **Every step in a copy is counted.** The log has 10 moves and `"sim_steps": 78`: the 10
moves plus 68 steps in copies. Its `verify` printed `"valid": true` as well.

## 6. Writing your own agent

Start from `random_agent.py` and replace `choose`. Any language works: the protocol is JSON lines on stdin and stdout.

- **What the view holds:** the screen (`observe`), the deck screen's remaining cards as one set (`remaining`), how many cards and jokers lie
  face down (`hidden`), and the run's memory of what was shown face up (`memory`).
- **What it doesn't hold:**
  - the seed, anywhere, including the pause menu;
  - the identity of a face-down card or joker;
  - the draw pile's order.

  An agent that needs randomness seeds its own, as the examples do with `os.urandom`.
- **Search in copies, budgeted in sim steps.** `search_agent.py` looks at no more than 8 moves per decision (`LOOK`). Count your budget in
  steps, never in seconds: the score is in runs, and an agent that searches by the clock plays worse on a slower machine. Copies of copies
  work too (`"of": <a copy's id>`); `drop` takes a copy and every copy dealt from it.
- **Reads.** Copies and the menu answer the reads listed in `docs/cplus3-judge.md`. Anything else is refused, and a refusal ends the attempt.
- **stdout is the protocol only.** Flush after every line. Print everything else to stderr: it goes to `agent.log`.
- **The sandbox:** no network, and a read-only view of your agent's folder, the files its command names (its weights) and the judge's Python
  environment. So your agent's Python packages must be installed in the judge's venv. Writable: `/tmp` only.
- **A stop between runs resumes with the same line.** Start the judge again with the same command and it goes on from its files. The header
  counts the restarts, and `ready` gives back `runs_played` and your notes.
- **A stop in the middle of a run resumes too** (since `cplus3-judge-v1.2`; in v1.1 the restart ended with `KeyError: 'final'`). The run cut
  short replays and ends where its moves leave it, and still counts. So don't let your agent die mid-run: catch your own errors and answer
  `{"abandon": why}`.
- **`{"abandon": why}` counts as a run.** It quits to the main menu, as a player can, and the run's log line just stops.
- **An illegal move ends the attempt, unfinished.** So does any message the protocol doesn't allow. The attempt is scored on the boxes it
  reached. Send only moves from `moves` (with a card face down in hand, a play may name any lead-card variant: see "A run" in the
  protocol).
- **Stop when you like** with `{"stop": why}` at the menu.

## 7. Entering

Pick a tier ([SUBMIT.md](SUBMIT.md)):

- **Rerun (ranked).** Make the agent public with one start command, like `python3 random_agent.py` above, and state its run limit. Someone
  other than you runs one attempt through the newest judge release and submits it. They need nothing but your repository and that command.
- **Self-judged (listed).** You run the judge, as in step 3, without `--runs` (or with your limit), and submit the log with how many attempts
  you played in all. Run it on the untouched game, as here: a log played with `--fast` can fail `verify` on the untouched game when a
  pack's art variant differs (the game picks it with `math.random`).
- **Logged (listed).** You play any way you like and write the log yourself.

Then open a pull request with `entries/<NNN>-<name>/`: `entry.md`, the gzipped log and `verify.json` (SUBMIT.md, "The pull request").

---

Written by Claude, reviewed by chud. The examples are MIT licensed, copyright Jacob Hadjiyanis.
