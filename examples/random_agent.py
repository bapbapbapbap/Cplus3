#!/usr/bin/env python3
"""A random C+++ agent: the smallest program that speaks the judge's protocol.

The judge (balatro-headless tools/cplus3_judge.py) sends one JSON object per line on stdin; the agent answers on stdout, one line per
request. Every message and every read: balatro-headless docs/cplus3-judge.md. Python 3.12, standard library only.

    python3 tools/cplus3_judge.py --src <game source> --agent "python3 random_agent.py" --agent-dir <Cplus3>/examples \
        --runs 2 --attempt tutorial-random --dir <scratch folder>

MIT License. Copyright (c) 2026 Jacob Hadjiyanis (bapbapbapbap). Written by Claude, reviewed by chud.
"""
import json
import os
import random
import sys

NAME = {"name": "cplus3-random-agent", "link": "https://github.com/bapbapbapbap/Cplus3/blob/main/examples/random_agent.py"}

# The agent never sees the game's seed, so it seeds its own randomness from the machine's entropy.
rng = random.Random(os.urandom(16))


def send(msg):
    """One answer: one JSON line on stdout, flushed at once (the judge waits for it). stdout carries nothing else."""
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def log(*args):
    """Anything for people goes to stderr: the judge copies it into agent.log."""
    print(*args, file=sys.stderr, flush=True)


def choose(msg):
    """Which move to play at a decision. search_agent.py replaces this with a look-ahead."""
    return rng.choice(msg["moves"])


def main(choose=choose):
    for line in sys.stdin:
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "hello":
            # protocol 1, our name and link; no settings, so the judge uses its defaults ("ordered" moves, enc 4).
            send({"protocol": 1, "agent": NAME})
        elif kind == "ready":
            log(f"ready: {msg['runs_played']} runs already played")   # nothing to answer: the menu follows
        elif kind == "menu":
            # options["decks"] maps each open deck to the highest stake open on it (1 White .. 8 Gold).
            decks = msg["options"]["decks"]
            deck = rng.choice(sorted(decks))
            stake = rng.randint(1, decks[deck])
            log(f"run {msg['run']}: {deck} at stake {stake}")
            send({"start": {"deck": deck, "stake": stake}})
        elif kind == "decision":
            send({"move": choose(msg)})
        elif kind == "win":
            send({"endless": False})     # take the win; don't play on in Endless Mode
        elif kind == "run_end":
            log(f"run {msg['run']} ended at ante {msg['progress'].get('ante')}, won: {bool(msg['progress'].get('won'))}")
            send({"notes": None})        # notes come back in "ready" after a restart; this agent keeps none
        elif kind == "done":
            log("done:", msg.get("why"))
            return
        elif kind == "error":
            log("the judge refused a message:", msg.get("error"))
            return
        else:
            log("unexpected message:", line.strip())
            return


if __name__ == "__main__":
    main()
