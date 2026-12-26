# Judge releases

The releases of balatro-headless's judge that C+++ v1.0 accepts, oldest first ([SPEC.md](SPEC.md), section 4). `verify` reads them from
[`judges.txt`](judges.txt) and replays a judged log with the release its header names. A log with no judge is replayed with the newest. Ranked
reruns use the newest.

A fix to a fault in the judge is a new release here, not a new rule. Each known fault is written beside the release that has it.

| Release | Commit | Known faults |
|---|---|---|
| `cplus3-judge-v1` | `ee940cc10aaa33648a25636091c34b6b4ee2d299` | Search copies could show a slot differently from the real game: a face-down joker's sell button and price (fixed in v1.1, balatro-headless #207), and a hand card's forced selection and highlight under Cerulean Bell (fixed in v1.1, #208). Each stopped an attempt when the agent sent a move the real game didn't offer. |
| `cplus3-judge-v1.1` | `81252ee8ecf0b6baaea19115812393bb9b137b25` | **1:** a judge stopped in the middle of a run couldn't go on (`KeyError: 'final'`). **2:** with `--fast`, the stripped sim could tick the other art box of a pair than the game (Charm Tag, Meteor Tag, the first Buffoon Pack), so its log could fail `verify` on the untouched game. Both fixed in v1.2 (balatro-headless #212). |
| `cplus3-judge-v1.2` | `8437844e1512d5e0f20d473d1c5032d590247b2d` | none known |

What changed in each release: balatro-headless
[`docs/cplus3-judge.md`](https://github.com/bapbapbapbap/balatro-headless/blob/main/docs/cplus3-judge.md), "Releases and judged attempts".
