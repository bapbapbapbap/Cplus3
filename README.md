# Cplus3: the C+++ benchmark for Balatro

**How few runs does a solver need to take a fresh Balatro save to 100%?** Here 100% means C+++: all 525 boxes of the game's own profile bar (the
collection, every deck at Gold Stake, a Gold sticker on every joker, every challenge). The proof is a log that replays on the game's own code.

- The rules: [SPEC.md](SPEC.md) (v1.0-draft).
- The 525 boxes: [boxes.txt](boxes.txt), generated from the game's source.
- How to submit: [SUBMIT.md](SUBMIT.md).
- The leaderboard: [LEADERBOARD.md](LEADERBOARD.md).
- The entries: [entries/](entries/).

Balatro was created by LocalThunk and is published by Playstack. This repository contains none of the game. You verify against your own copy.

## How it works

1. **Play.** A solver plays a fresh profile, one run after another, until the bar is full or it stops. The game draws every seed.
2. **Log.** The solver writes the attempt's log: every run's seed and every game move as a player names it. The format is balatro-headless
   [`docs/cplus3-log.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-log.md).
3. **Verify.** [`verify`](verify) replays the log on your own untouched copy of the game, from a fresh profile, and reads the game's own bar. It
   prints JSON with these fields:
   - whether the log is valid;
   - the first mismatch, if any;
   - the boxes each run ticked;
   - the final bar;
   - the game build hash;
   - the runs taken to reach 525.

The score is the number of runs to 525. It is verified in two tiers. A *replayed* entry is checked by its own `verify`. A *rerun* entry has open
code and weights, and anyone can rerun it on fresh seeds. Replay can't show that a log holds every run played, so only the rerun tier verifies the
run count (SPEC section 5).

## Verify a log

You need your own Balatro 1.0.1o-FULL (Windows, Steam) and Linux or WSL2 with Python 3.12, git, a C compiler and curl.

1. **Get the game's source from your copy.** `Balatro.exe` is the LÖVE runtime with the game's zip appended. Unzip everything but `resources/`
   into a folder. balatro-headless's `tools/bundle_balatro.ps1` does this on Windows and reads only. The folder holds `main.lua`, `game.lua`,
   `functions/`, `engine/`, `localization/`, `version.jkr` and the rest. Keep it on your machine. Never upload it or commit it.
2. **Run** `./verify <that folder> <attempt log>`. The first time, it installs balatro-headless at the pinned tag into `.cache/` and builds its
   LuaJIT 2.0.5. It then checks your folder's build hash against the log's header and replays the log.

On one core, the untouched game replays about 8 runs a minute. A whole C+++ attempt of about 7,000 runs takes about 6 to 7 hours.

## Prior work

- **BalatroBench** ([coder/balatrobench](https://github.com/coder/balatrobench)): language models playing Balatro, scored by how far they get
  (the average round reached) on fixed seeds. It runs on BalatroBot, an HTTP API into the real game.
- **AnteZero** ([namecallfilter/antezero](https://github.com/namecallfilter/antezero)): a PPO policy on a Rust reimplementation of the game. It
  reports about 12% wins at Gold Stake over all 15 decks.
- **Barlo**: a Balatro bot. *[Link to fill in from claude/prior_art.md.]*
- **Periasami et al.**: a paper on reinforcement learning for Balatro. *[Citation to fill in from claude/prior_art.md.]*
- **Attol8's bot** ([Attol8/balatro-ai](https://github.com/Attol8/balatro-ai)): a language model with exact scoring tools. It won Black Deck at
  Gold Stake in the real game.
- **TASVideos** ([tasvideos.org](https://tasvideos.org)): the model for proof by input replay. A tool-assisted run is a list of inputs that
  replays from power-on, and the score is one attempt.
- **The NetHack Challenge** (NeurIPS 2021) and **MineRL**: the model for the rerun tier. The organizers ran the entrants' agents themselves.
- **balatro-headless** ([bapbapbapbap/balatro-headless](https://github.com/bapbapbapbap/balatro-headless)): the reference agent (entry #1) and the
  judge inside `verify`.

## Layout

Start with [`llms.txt`](llms.txt). The repository is laid out for a language model to navigate.

## Credits

Made by chud ([bapbapbapbap](https://github.com/bapbapbapbap)) with Claude (Anthropic), which wrote the text and the code. MIT license.
