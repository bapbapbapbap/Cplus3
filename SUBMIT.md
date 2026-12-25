# Submitting an entry

1. **Play one attempt from a fresh profile on Balatro 1.0.1o-FULL.**
   - The game draws every seed.
   - The agent sees only what a player sees ([SPEC.md](SPEC.md), section 3).
   - You may reset first. Submit only the attempt you count.
2. **Write the attempt's log** in the format of balatro-headless
   [`docs/cplus3-log.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-log.md).
   - It has one header line, then one line per run started, in order. Include the runs that were lost, abandoned or cut short.
   - Name each move as a player names it: `play 3,1,5`, `buy 2`, `next round`.
   - Fill in every header field. For a field you didn't record, write `"not recorded"`. Never estimate one.
3. **Get the game's source from your own copy** and verify:
   - Unzip `Balatro.exe` (the zip appended to the LÖVE runtime) into a folder, everything but `resources/`.
   - Run `./verify <that folder> <your log> > verify.json`.
   - It must print `"valid": true`. If it doesn't, `first_mismatch` names the run and the move where the replay stopped.

   **The build hash.** Each file's SHA-256 and its path relative to the folder (with `/`), as `<sha256>  <path>` lines sorted by path. The build
   hash is the SHA-256 of those lines joined. For 1.0.1o-FULL it is
   `7d4896cbb715478c823bdaad99dbcfa8e4153f713c92d5407d05bb93a8c463ae`. If yours differs, your files aren't the pinned build.
4. **Open a pull request** that adds `entries/<NNN>-<name>/` with these files:
   - `entry.md`: the agent, a link to it, how it plays, the tier (replayed or rerun), and the header fields. Copy the layout of
     [entry 001](entries/001-balatro-headless-fresh-003.md).
   - The log, gzipped (`log.cplus3.jsonl.gz`).
   - `verify.json`.

   Add the entry's row to [LEADERBOARD.md](LEADERBOARD.md).

No contact and no ports are needed, and nothing goes through the maintainer or through balatro-headless. A reviewer can run the same `verify` on
the same log.

**Rerun tier:** open the code and weights and say how to run them. The interface for reruns on fresh seeds is still being specified. Until it
exists, rerun entries are listed as replayed.
