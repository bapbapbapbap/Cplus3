# Reference agent versions (the Networks board)

The Networks board plays every network through one pinned agent ([SPEC.md](SPEC.md), section 7), as SWE-bench's Bash Only board plays every model
through mini-SWE-agent. A version is a balatro-headless tag, its commit and one judge release. The machine-readable list, read by
`tools/entries.py`, is [`references.toml`](references.toml); each version's config is in [`references/`](references/).

| Version | balatro-headless commit | Judge release | Config | What it is |
|---|---|---|---|---|
| `cplus3-ref-v1` | pending: tagged after the networks-board task merges | `cplus3-judge-v1.2` | [`references/cplus3-ref-v1.toml`](references/cplus3-ref-v1.toml) (balatro-headless `agents/judged-006.toml`) | judged-006's agent (0fb9266, turns counted in games), with a loader for other networks' checkpoints, one config file, and the agent's name in the log header; nothing that chooses a move changed |

**Commits that play the same moves as a version** (SPEC section 7):

| Version | Commit | What | Shown by |
|---|---|---|---|
| `cplus3-ref-v1` | `0fb92667a668ee1164ea4b297255ef7b91f6afae` | judged-006's agent, started with flags | pending: judged-006's first 50 runs play the same moves from `agents/judged-006.toml` at the tag |

**Start a Networks-board attempt** (SUBMIT.md, "Networks board"): balatro-headless at the version's commit, the judge at its judge release, and

    python3 train/agent_main.py --agent <agent.toml> --commit <the version's commit> --network <file> [--network <file>]...

with one `--network` per network file (the judge shows the sandboxed agent only the files its command names), where `agent.toml` is the version's config with only its slots' networks changed (each file's path, SHA-256 and kind).
