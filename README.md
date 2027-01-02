# Cplus3: the C+++ benchmark for Balatro

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25642114.svg)](https://doi.org/10.5281/zenodo.25642114)

**How few runs does a solver need to take a fresh Balatro save to 100%?** Here 100% means C+++: all 525 boxes of the game's own profile bar (the
collection, every deck at Gold Stake, a Gold sticker on every joker, every challenge). A judge plays the attempt: it owns the game and deals the
seeds, and the solver sees only what a player sees. The judge's log replays on the game's own code.

**No entry is ranked yet.** Ranked means someone other than the solver's author ran it through the judge, and nobody has (checked 2027-01-01). The
other entries are listed below the ranked table.

**Start here: [TUTORIAL.md](TUTORIAL.md).** Run an example agent through the judge and verify its log, step by step.

**To check a result yourself: [REPRODUCE.md](REPRODUCE.md).** From owning Balatro on Steam to `verify`'s verdict on entry 003, and a new
attempt of the released bot through the judge, on a fresh Linux; every step a command with its expected output.

- The rules: [SPEC.md](SPEC.md) (v1.0, frozen 2026-12-25).
- The judge releases accepted: [JUDGES.md](JUDGES.md).
- The 525 boxes: [boxes.txt](boxes.txt), generated from the game's source.
- How to submit: [SUBMIT.md](SUBMIT.md).
- The leaderboard: [LEADERBOARD.md](LEADERBOARD.md), in three tables.
- The entries: [entries/](entries/), one folder each.

Balatro was created by LocalThunk and is published by Playstack. This repository contains none of the game. You verify against your own copy.

## How it works

1. **Play.** The judge (balatro-headless
   [`tools/cplus3_judge.py`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-judge.md)) runs the game on a fresh profile
   and the solver in a sandbox:
   - the solver gets the player view and the legal moves, and sends moves back;
   - it can search in copies the judge deals from the view;
   - it never sees the seed;
   - it plays one run after another until the bar is full or it stops.
2. **Log.** The judge writes the attempt's log: every run's seed and every game move as a player names it, plus the run count, the sim steps and
   the wall hours. The format is balatro-headless
   [`docs/cplus3-log.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-log.md).
3. **Verify.** [`verify`](verify) replays the log on your own untouched copy of the game, from a fresh profile, and reads the game's own bar. It
   prints JSON with these fields:
   - whether the log is valid;
   - the first mismatch, if any;
   - the boxes each run ticked;
   - the final bar;
   - the game build hash;
   - the runs taken to reach 525.

The score is the number of runs to 525. There are three tables (SPEC section 5):

| Table | Who runs the attempt | Ranked |
|---|---|---|
| **Ranked** | Someone other than the solver's author runs the public solver through the newest listed judge release. | yes |
| **Self-judged** | The entrant runs the judge. | no: an entrant can play many attempts and submit the luckiest |
| **Logged** | The entrant plays any way they like and submits the log, for example a language model on the real game. | no: `verify` proves the moves were legal and the bar is full, not the run count, the seeds or what the solver saw |

## Verify a log

You need your own Balatro 1.0.1o-FULL (Windows, Steam) and Linux or WSL2 with Python 3.12 (and its headers and venv), git, a C compiler and curl.
Every step, from getting 1.0.1o from Steam to the verdict, is in [REPRODUCE.md](REPRODUCE.md).

1. **Get the game's source from your copy.** `Balatro.exe` is the LÖVE runtime with the game's zip appended. Unzip everything but `resources/`
   into a folder. balatro-headless's `tools/bundle_balatro.ps1` does this on Windows and reads only. The folder holds `main.lua`, `game.lua`,
   `functions/`, `engine/`, `localization/`, `version.jkr` and the rest. Keep it on your machine. Never upload it or commit it.
2. **Run** `./verify <that folder> <attempt log>`. It reads the judge release from the log's header ([JUDGES.md](JUDGES.md); the newest for a
   log with no judge), installs balatro-headless at that commit into `.cache/` the first time, and builds its LuaJIT 2.0.5. It then checks your
   folder's build hash against the log's header and replays the log.

On one core, the untouched game replays about **50 moves a second**. That was measured on 2026-12-25: 20 runs, 4,580 moves, 91 s, by
balatro-headless's `tests/cplus3_judge_check.py` J4. Runs vary in length, so moves are the unit. Entry 001's 7,365 runs (796,243 moves) take about
4.4 hours.

## Prior work

- **BalatroBench** ([coder/balatrobench](https://github.com/coder/balatrobench)): language models playing Balatro, scored by how far they get
  (the average round reached) on fixed seeds. It runs on BalatroBot, an HTTP API into the real game.
- **AnteZero** ([namecallfilter/antezero](https://github.com/namecallfilter/antezero)): a PPO policy on a Rust reimplementation of the game. It
  reports about 12% wins at Gold Stake over all 15 decks.
- **Barlo** ([nickzltk/barlo](https://huggingface.co/nickzltk/barlo)): a fine-tune of an AnteZero checkpoint, played in AnteZero's simulator.
  Its model card reports 27% wins at Gold Stake over the 15 decks, on 30 seeds a deck.
- **Periasami et al.** ([doi:10.48550/arXiv.2610.39049](https://doi.org/10.48550/arXiv.2610.39049)): a paper on reinforcement learning for
  Balatro.
- **Attol8's bot** ([Attol8/balatro-ai](https://github.com/Attol8/balatro-ai)): a language model with exact scoring tools. It won Black Deck at
  Gold Stake in the real game.
- **balatro-headless** ([bapbapbapbap/balatro-headless](https://github.com/bapbapbapbap/balatro-headless)): the reference agent, the judge and
  the replayer inside `verify`.

### Fairness: where the judge's design comes from

Searched 2026-12-24. The redesign is Claude's, from that search, which chud asked for.

- **The NetHack Challenge** (NeurIPS 2021; Hambro et al. 2022, [arXiv:2203.11889](https://arxiv.org/abs/2203.11889), App. A). Each submission ran in
  its own container, and a separate container ran the game and kept the score. The two exchanged only observations and actions. This is the
  judge and its sandboxed agent.
- **ACPC**, the Annual Computer Poker Competition. A dealer server deals and agents connect over sockets. Its 2016 amendment shows the dealer's
  seed handling is itself a failure point (64-bit seeds where 32-bit were expected gave every tiebreak match the same cards). That is why the
  judge's seeds are checked (balatro-headless J5).
- **MineRL** ([arXiv:2005.06041](https://arxiv.org/abs/2005.06041)). The organizers enforced the sample limit by retraining finalists on their own
  machines. This is the ranked table: someone other than the entrant runs the attempt.
- **The Hearthstone AI competition** ([tutorial](https://hearthstoneai.github.io/tutorial.html)). Agents search with the visible state plus a
  forward model. This is the judge's search copies, dealt from the view.
- **Machado et al.** (JAIR 2018, [arXiv:1709.06009](https://arxiv.org/abs/1709.06009), sec. 5). In a deterministic game an agent can memorize an
  action sequence and score while ignoring what it sees. So a log that replays doesn't show the agent saw only the view.
- **TASVideos** ([tasvideos.org](https://tasvideos.org)). A tool-assisted run is a list of inputs that replays from power-on, scored as one
  attempt, with full knowledge allowed. This is the model for proof by replay, and for the logged table.
- **speedrun.com's seed categories.** Speedrunning keeps Random Seed apart from Set Seed (Balatro's board does) for the same reason the tables are
  kept apart.
- **Balatro's Ankh mod, Official Mode** ([MathIsFun0/Ankh](https://github.com/MathIsFun0/Ankh)). speedrun.com's Balatro runs must use it, with a
  timer and a replay. Balatro's own speedrunners already ask for proof beyond a final screen.

## Layout

Start with [`llms.txt`](llms.txt). The repository is laid out for a language model to navigate.

## Credits

Made by Jacob Hadjiyanis ([bapbapbapbap](https://github.com/bapbapbapbap), ORCID [0009-0003-3482-9888](https://orcid.org/0009-0003-3482-9888)) with Claude (Anthropic), which wrote the text and the code. MIT license.
`verify` and the judge run the game's own code through [balatro-headless](https://github.com/bapbapbapbap/balatro-headless)'s harness,
which is built on [lupa](https://github.com/scoder/lupa) (Stefan Behnel, MIT) and [LuaJIT](https://luajit.org) 2.0.5 (Mike Pall, MIT; it includes
Lua 5.1 code, Lua.org/PUC-Rio, MIT). Balatro is LocalThunk's and Playstack's; it is read from your own copy and none of it is here.
Cite all versions: [doi:10.5281/zenodo.25642114](https://doi.org/10.5281/zenodo.25642114). The rules as frozen at v1.0: [doi:10.5281/zenodo.25642115](https://doi.org/10.5281/zenodo.25642115) (release v1.0.1).
