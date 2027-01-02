# Submitting an entry

There are three ways in ([SPEC.md](SPEC.md), section 5). Only the first is ranked. A network, rather than a whole agent, enters through the
Networks board (SPEC section 7; below).

| | Who plays the attempt | You submit |
|---|---|---|
| **Rerun** (ranked) | Someone other than the agent's author, through the newest listed judge release | the agent: code, weights, one start command, its run limit. The rerunner submits the attempt. |
| **Self-judged** (listed) | You, through a listed judge release | the judge's log, and how many attempts you played in all |
| **Logged** (listed) | You, any way you like | your own log |

## Rerun (ranked)

1. **Make the agent public:** its code, its weights and one start command that speaks the judge's protocol (balatro-headless
   [`docs/cplus3-judge.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-judge.md)). It runs sandboxed: no network,
   stdin and stdout only. State its run limit, or "none" (SPEC section 4, "When an attempt ends"); the rerunner uses yours.
   - New to the protocol? [TUTORIAL.md](TUTORIAL.md) runs a minimal agent ([examples/](examples/)) through the judge, step by step.
   - Budget any search in sim steps, not seconds: the score is in runs, and an agent that searches by the clock plays worse on a slower machine.
     If it needs particular hardware, say so.
2. **Ask for a rerun:** open an issue with the agent's link, start command and run limit. The maintainer, or anyone else, runs one attempt from a fresh
   profile:

       python3 tools/cplus3_judge.py --src <game source> --attempt <name> --agent "<start command>" [--runs <the entrant's limit>]

   This runs in balatro-headless at the newest release in [JUDGES.md](JUDGES.md). If the judge or the agent crashes, start the same line again:
   the attempt goes on.
3. **The rerunner submits the entry** as below, tier "rerun", with their own name as the one who ran it. The attempt they ran is the score. They
   don't pick it from several.

## Self-judged and logged

1. **Play one attempt from a fresh profile on Balatro 1.0.1o-FULL.**
   - Self-judged: through a listed judge release, as above, on your own machine. The judge writes the log. State how many attempts you played in
     all, this one included ("not recorded" if you don't know). You may reset; a reset is another attempt.
   - Logged: any way you like (a language model on the real game, your own simulator). Write the log in the format of balatro-headless
     [`docs/cplus3-log.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-log.md):
     - one header line, then one line per run started, in order, including the runs that were lost, abandoned or cut short;
     - each move named as a player names it: `play 3,1,5`, `buy 2`, `next round`;
     - every header field filled in. For a field you didn't record, write `"not recorded"`. Never estimate one.
2. **Get the game's source from your own copy and verify.**
   - Unzip `Balatro.exe` (the zip appended to the LÖVE runtime) into a folder, everything but its top-level `resources/`.
   - Run `./verify <that folder> <the log> > verify.json`.
   - It must print `"valid": true`. If it doesn't, `first_mismatch` names the run and the move where the replay stopped.

   **The build hash** (balatro-headless `train/cplus3log.py`, `build_hash`):
   1. Take every file in the folder except those under its top-level `resources/` folder.
   2. For each one, write the line `<sha256 of the file, lowercase hex>  <path>\n`: two spaces, the path relative to the folder with `/`
      between folders, and a newline at the end of every line.
   3. Sort the lines by path, as Python sorts strings (by code point).
   4. The build hash is the SHA-256 of those lines joined, as UTF-8.

   For 1.0.1o-FULL it is `7d4896cbb715478c823bdaad99dbcfa8e4153f713c92d5407d05bb93a8c463ae`. If yours differs, your files aren't the pinned
   build.

## Networks board (SPEC section 7)

A network is played by the reference agent, not by its own code. You need no agent of your own.

1. **The network must be public and openly licensed** (SPEC section 7): a file anyone can download, its license an OSI-approved or Open Definition
   conformant SPDX identifier. Say which slot it takes: `main`, `challenge:<id>` or `finish`.
2. **Ask for a row:** open an issue with the file's link, its SHA-256, its license and its slot. The maintainer, or anyone, runs it.
3. **The runner plays one attempt** at the newest reference version in [REFERENCE.md](REFERENCE.md):
   - `agent.toml`: the version's config, [`references/<version>.toml`](references/), with only its slots' networks changed (each file's path, SHA-256 and kind);
   - balatro-headless checked out at the version's commit, unchanged, and the judge at the version's judge release;
   - the command REFERENCE.md gives, run limit none:

         python3 train/agent_main.py --agent <agent.toml> --commit <the version's commit> --network <file> [--network <file>]...

     Each network file is named on the command line because the judge shows the sandboxed agent only the files its command names; the agent refuses to start unless
     those are exactly the files `agent.toml` names, with its SHA-256s.
4. **The runner files the entry** as below, with `agent.toml` in the folder, the `[agent]` table's `reference` set to the version, every network
   in `[[networks]]`, and their own name in `ran_by`. Every attempt started is filed, a stopped one too (SPEC section 7).

An entry on the Networks board also appears in its table of SPEC section 5: self-judged when the agent's author ran it, ranked when someone else did.

## The pull request (every tier)

Add a folder `entries/<NNN>-<name>/` with these files:

- `entry.toml`: the machine-readable fields (below).
- `entry.md`: the agent, a link to it, how it plays, the tier, who ran the attempt, the header fields and, for self-judged, the attempts played.
  Copy the layout of [entry 003](entries/003-balatro-headless-judged-005/entry.md).
- The log, gzipped: `log.cplus3.jsonl.gz`.
- `verify.json`.
- On the Networks board: `agent.toml`, the config the agent played (SPEC section 7); optional, `statement.md`, the network's authors' statement.

Then run, in this repository:

    python3 tools/entries.py check     # every entry against the schema, its log header, verify.json and, on the Networks board, agent.toml
    python3 tools/entries.py build     # rewrites LEADERBOARD.md from entries/

Commit LEADERBOARD.md as `build` wrote it; never edit it by hand. The pull request's check runs `check` and `build --check`. Both read only this
repository (Python 3.11 or newer, nothing to install).

No contact and no ports are needed for a self-judged or logged entry. A reviewer can run the same `verify` on the same log.

## entry.toml

TOML, schema `cplus3-entry-1`, read with Python's own `tomllib`. A field that wasn't recorded is the string `"not recorded"`, never an estimate. A
field that doesn't apply is `"none"`. **Where the log header or `verify.json` states a field, the entry must say the same** (the column on the
right); `check` compares them.

| Field | Type | What | Must equal |
|---|---|---|---|
| `schema` | string | `"cplus3-entry-1"` | |
| `number` | integer | the folder's `NNN` | the folder name |
| `title` | string | the row's name, e.g. `"balatro-headless, add7 (judged-005)"` | |
| `table` | `"rerun"`, `"self-judged"` or `"logged"` | SPEC section 5 | `"logged"` exactly when the header's `judged` isn't `true` |
| `status` | `"verified"`, `"unverified"`, `"stopped"`, `"pre-audit"`, `"playing"` or `"void"` | `"verified"` needs `verify.json` with `valid: true` | |
| `status_note` | string | shown beside the status on the board | |
| **`[attempt]`** | | | |
| `name` | string | the attempt's name | |
| `ran_by` | string | who ran the judge (or played, for a logged attempt) | |
| `submitted_by_network_authors` | boolean | did the networks' authors submit this attempt (the board prints it) | |
| `ran_by_network_authors` | boolean | did the networks' authors run it; on the Networks board such a row isn't ordered (SPEC section 7) | |
| `attempts_played` | integer or `"not recorded"` | for self-judged: attempts the entrant played in all, this one included | |
| `attempts_note` | string | optional, shown with it | |
| `judge_release` | tag or `"none"` | a line of [judges.txt](judges.txt) | header `judge.commit` is that line's commit |
| `judge_commit` | 40-hex or `"none"` | | header `judge.commit`; `verify.json` `verifier.harness_commit` |
| `game_build` | 64-hex | the build hash | header `game_build`; `verify.json` `game_build` |
| `runs_limit` | integer or `"none"` | | header `judge.runs_limit` (`null` is `"none"`) |
| `restarts` | integer or `"not recorded"` | | header `judge.restarts` |
| **`[result]`** | | | |
| `runs` | integer | runs in the log | the log's run lines; `verify.json` `runs` |
| `runs_to_525` | integer or `"not reached"` | the score | `verify.json` `runs_to_525` |
| `boxes` | integer | boxes ticked at the end | `verify.json` `boxes` |
| `sim_steps` | integer or `"not recorded"` | | header `sim_steps` |
| `wall_hours` | number or `"not recorded"` | | header `wall_hours` |
| `hardware` | string | | header `hardware` |
| `workers` | integer or `"not recorded"` | | header `workers` |
| `attempts_on_machine` | integer or `"not recorded"` | | header `attempts_on_machine` |
| **`[agent]`** | | | |
| `name`, `link` | strings | | header `agent.name`, `agent.link` |
| `commit` | 40-hex or `"not recorded"` | the agent's code | on the Networks board: the commit in header `agent.link` |
| `command` | string | the start command | header `judge.agent_command` |
| `file` | `"agent.toml"` or `"none"` | its config file, in the entry folder | on the Networks board: `"agent.toml"` |
| `file_sha256` | 64-hex or `"none"` | | the file; on the Networks board, also the hash at the end of header `agent.name` |
| `reference` | version or `"none"` | a `[[version]]` of [references.toml](references.toml); puts the entry on the Networks board | `commit` is the version's or one of its `same_moves`; `judge_release` is the version's; `agent.toml` is the version's config but for the networks |
| **`[[networks]]`** | one table per slot | | on the Networks board: the slots and SHA-256s `agent.toml` names |
| `slot` | `"main"`, `"challenge:<id>"` or `"finish"` | | |
| `name` | string | | |
| `sha256` | 64-hex | the file played | |
| `public_sha256` | 64-hex | optional: the public file, when the file played was a private copy of it | |
| `public_evidence` | string | with `public_sha256`: what shows the two hold the same network | |
| `source` | URL | where anyone gets the public file | |
| `license` | SPDX identifier | on the Networks board: OSI-approved or Open Definition conformant | |
| `authors` | string | | |
| **`[files]`** | | | |
| `log` | file name or `"none"` | the gzipped log in the folder | |
| `log_sha256` | 64-hex or `"none"` | SHA-256 of the unzipped log, also when the log is kept elsewhere | the file, when it is in the folder |
| `verify` | file name or `"none"` | | its `header` is the log's header |

Entry 003's [`entry.toml`](entries/003-balatro-headless-judged-005/entry.toml) is a complete example.

## agent.toml (the Networks board)

The reference agent's config, format `cplus3-agent-1` (SPEC section 7). An attempt's `agent.toml` is its version's file
([`references/`](references/)) with only the `[[network]]` tables changed:

    format = "cplus3-agent-1"

    [settings]                 # every setting the agent takes, as the version fixed it
    temp = 0.0
    priced = true

    [[network]]
    slot = "main"              # main, challenge:<id> or finish
    kind = "antezero-run95"    # how the agent loads the file
    path = "~/balatro-work/antezero/run95/last.pt"
    sha256 = "06e896f762abe94dcbf8bad85b7185d5c6fdf93925c8b97548a7b44f7dd269a8"

The `[settings]` keys are balatro-headless's (`train/agent_main.py`); Cplus3 compares them, it doesn't read them.
