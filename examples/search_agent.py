#!/usr/bin/env python3
"""random_agent.py plus a one-move look-ahead in the judge's search copies (balatro-headless docs/cplus3-judge.md, "Search copies").

At each decision, for each legal move: copy the real game as the view shows it, step the move in the copy, read the copy's progress, drop it.
Then play the move whose copy came out best. It is here to show the copy calls; it doesn't play well. Every step in a copy is a sim step, and
the judge counts it in the log's sim_steps.

    python3 tools/cplus3_judge.py ... --agent "python3 search_agent.py" --agent-dir <Cplus3>/examples ...

MIT License. Copyright (c) 2026 Jacob Hadjiyanis (bapbapbapbap). Written by Claude, reviewed by chud.
"""
import json
import sys

import random_agent
from random_agent import rng, send

random_agent.NAME = {"name": "cplus3-search-agent", "link": "https://github.com/bapbapbapbap/Cplus3/blob/main/examples/search_agent.py"}
LOOK = 8        # moves looked at per decision, at most: the search budget, in sim steps, never in seconds


def ask(msg):
    """A copy request and the judge's answer to it."""
    send(msg)
    reply = json.loads(sys.stdin.readline())
    if reply.get("type") == "error":
        raise SystemExit(f"the judge refused {msg}: {reply.get('error')}")
    return reply


def score(p):
    """How good a copy's progress looks: a win, then blinds beaten, then the share of the blind's chips scored."""
    return (bool(p.get("won")), p.get("blinds_beaten", 0), p.get("phi", 0.0), rng.random())


def choose(msg):
    moves = msg["moves"]
    best, best_score = None, None
    for move in rng.sample(moves, min(LOOK, len(moves))):
        cid = ask({"copy": {"of": 0, "name": f"look {msg['step']}"}})["id"]   # 0 = the real game at this decision
        ask({"step": {"id": cid, "move": move}})                                 # a sim step, counted by the judge
        progress = ask({"read": {"id": cid, "fn": "progress", "args": []}})["value"]
        ask({"drop": cid})
        if best_score is None or score(progress) > best_score:
            best, best_score = move, score(progress)
    return best


if __name__ == "__main__":
    random_agent.main(choose)
