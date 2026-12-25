# Submitting an entry

There are three ways in ([SPEC.md](SPEC.md), section 5). Only the first is ranked.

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

       python3 tools/cplus3_judge.py --src <game source> --fast --attempt <name> --agent "<start command>" [--runs <the entrant's limit>]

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

## The pull request (every tier)

Add a folder `entries/<NNN>-<name>/` with these files:

- `entry.md`: the agent, a link to it, how it plays, the tier, who ran the attempt, the header fields and, for self-judged, the attempts played.
  Copy the layout of [entry 001](entries/001-balatro-headless-fresh-003/entry.md).
- The log, gzipped: `log.cplus3.jsonl.gz`.
- `verify.json`.

Add the entry's row to its table in [LEADERBOARD.md](LEADERBOARD.md).

No contact and no ports are needed for a self-judged or logged entry. A reviewer can run the same `verify` on the same log.
