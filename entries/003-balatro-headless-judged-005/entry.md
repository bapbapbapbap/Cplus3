# Entry 003: balatro-headless, add7 (attempt judged-005)

**Table: self-judged (listed, not ranked). 4,935 runs to 525 boxes. `verify`: valid.**

judged-005 is one attempt of chud's bot through the judge (balatro-headless `tools/cplus3_judge.py`), from a fresh profile, run alone on chud's
machine. The judge deals every seed, the bot sees only the player view from inside the sandbox, and the judge writes the log. chud runs the judge
and is also the entrant, so the attempt is self-judged.

**It becomes ranked only when someone other than chud reruns the bot** through the newest listed judge release. That needs the weights to be public,
which is chud's call.

| Field | Value |
|---|---|
| Agent | balatro-headless's add7 policy at temperature 0, `--priced`, lock programs with no give-up at the deal. v7xs-jokerless plays the Jokerless challenge. As a judge's agent: `train/agent_main.py`. |
| Agent command | `python3 train/agent_main.py --weights ~/balatro-work/runs/v7xs-add7/best.pt --temp 0 --priced --challenge-weights c_jokerless_1=~/balatro-work/runs/v7xs-jokerless/best.pt` (the header's `agent_command`) |
| Link | [bapbapbapbap/balatro-headless](https://github.com/bapbapbapbap/balatro-headless), commit 8437844 |
| Judge | `cplus3-judge-v1.2` (8437844e1512d5e0f20d473d1c5032d590247b2d; [JUDGES.md](../../JUDGES.md)), the untouched game |
| Table | self-judged: chud ran the judge |
| Ran it | chud |
| Attempts played | 5, this one included ([every attempt through the judge](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-judge.md#releases-and-judged-attempts)) |
| Game build | `7d4896cbb715478c823bdaad99dbcfa8e4153f713c92d5407d05bb93a8c463ae` (1.0.1o-FULL) |
| Runs to 525 | 4,935 |
| Boxes | 525 (the game's bar: collection 340/340, deck stakes 120/120, joker stickers 1,200/1,200, challenges 20/20) |
| Sim steps | 665,164 |
| Wall hours | 6.809 (2026-12-25 18:47:24 to 2026-12-26 01:36:20 CST) |
| Restarts | 0 |
| Hardware | Intel(R) Core(TM) Ultra 9 285H, 16 logical CPUs, 13.6 GB RAM (Linux 6.6.87.2-microsoft-standard-WSL2) |
| Workers | 1 |
| Attempts on the machine | 1 |
| Seeds | drawn by the judge, never sent to the agent |
| Weights | not public yet. chud's call. |

**Log:** [`log.cplus3.jsonl.gz`](log.cplus3.jsonl.gz), the judge's log gzipped (859,283 bytes; 10,867,806 unzipped).
SHA-256 of the unzipped log `9c316ac134a92ec405028fd9405ecb2029112e63a45c0cd16b6c9242e87a7a60`.

**[`verify.json`](verify.json):** balatro-headless `tools/cplus3_verify.py` at `cplus3-judge-v1.2` on the untouched game, the replay `verify` runs.
Valid, first mismatch none, 4,935 runs, runs to 525 4,935, bar 100.0.

**Also checked** (balatro-headless [`docs/cplus3-judge.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-judge.md),
"Result 2026-12-26"): at its 13,551 decisions with something hidden, every one of 271,020 worlds the agent dealt from the player view offered the
real game's move list (0 mismatches).
