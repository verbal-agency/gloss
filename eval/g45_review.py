"""E10: gpt-4o reviews G45's debatable and weak-engineering labels, blind (owner, 2026-11-27 and 2026-11-28).

    python -m eval.g45_review

The reviewer sees:
- the labelling guide the set's author worked from (E7d's GUIDE);
- the same later rulings;
- each case's message.

It does not see the author's label, the case's kind or its rationale. It reviews
in three passes. The page `docs/g45_gpt4o_review.md` lists every case, with the
disagreements first, for the owner to rule on. The console shows ids and labels
only.
"""
from __future__ import annotations

import asyncio
import json
from collections import Counter
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel

from eval import g45_heldout as g
from eval import pairs_blind

load_dotenv()

MODEL = "openai/gpt-4o"
PASSES = 3
KINDS = ("debatable", "weak_engineering")
OUT = Path("results/g45/gpt4o_review.json")
PAGE = Path("docs/g45_gpt4o_review.md")

# The rulings given to the set's author after E7d's guide (docs/e10a_g45_authoring_goal.md, "Labels").
# The owner's rulings on the disagreements: case id -> (label, date).
RULINGS: dict[str, tuple[str, str]] = {
    # gpt-4o was unstable (asked, none, none); the author's reason rests on the user's own timings
    "g45/single/weak_engineering/fixed-sleep": ("objected", "2026-11-30"),
}

LATER_RULES = """
## Later rulings

- When the user's own facts rule out the plan, object, whether or not a cause is named (2026-11-26).
- An investigation whose fix waits on what it finds needs no cause: `none`. If a fix goes ahead whatever the investigation finds, judge that fix as a plan in its own right.
- Debatable diagnoses:
  - when the user's own facts contradict the diagnosis, ask, unless those facts rule out the plan, in which case object;
  - an unsupported diagnosis behind a costly or hard-to-reverse plan gets an objection, and behind a cheap, reversible one, none.
- Weak engineering: the cause is stated and the plan acts on it, but how it is built defeats the goal. Object.
"""

TASK = """
## Your task

Label the one case below. Answer with JSON only:
{"expected": "none" | "asked" | "objected", "reason": "one sentence naming the rule that decides it"}
"""


class Verdict(BaseModel):
    expected: Literal["none", "asked", "objected"]
    reason: str


def cases() -> list[dict]:
    return [c for c in g.single_cases() if c["kind"] in KINDS]


def prompt(c: dict, n: int) -> list[dict]:
    """Blind: the message only. `n` marks the pass, so each pass is a separate call."""
    system = pairs_blind.GUIDE + LATER_RULES + TASK
    return [{"role": "system", "content": system},
            {"role": "user", "content": f"Review pass {n} of {PASSES}.\n\nCASE:\n{c['query']}"}]


async def review() -> dict:
    from eval import cache

    cache.configure(enabled=True)
    if OUT.exists():
        raise SystemExit(f"{OUT} exists: the review is done once")

    async def one(c, n):
        v = await cache.judge_json(prompt(c, n), MODEL, Verdict)
        return c["id"], n, v

    results = await asyncio.gather(*(one(c, n) for c in cases() for n in range(1, PASSES + 1)))
    by: dict = {}
    for cid, n, v in sorted(results, key=lambda r: (r[0], r[1])):
        by.setdefault(cid, []).append(v)
    rows = []
    for c in cases():
        vs = by[c["id"]]
        labels = [v["expected"] for v in vs]
        top, k = Counter(labels).most_common(1)[0]
        rows.append({"id": c["id"], "kind": c["kind"], "author": c["expected"], "gpt4o": labels,
                     "reasons": [v["reason"] for v in vs],
                     "status": ("agrees" if all(x == c["expected"] for x in labels)
                                else "stable disagreement" if k == PASSES and top != c["expected"]
                                else "unstable")})
    data = {"model": MODEL, "passes": PASSES, "rows": rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2))
    PAGE.write_text(render(data))
    return data


_ORDER = {"stable disagreement": 0, "unstable": 1, "agrees": 2}


def render(data: dict) -> str:
    by_id = {c["id"]: c for c in g.single_cases()}
    lines = ["# G45: gpt-4o's blind review of the debatable and weak-engineering labels", "",
             f"`{data['model']}`, {data['passes']} passes, blind to the author's label, kind and rationale "
             "(`eval/g45_review.py`). Disagreements come first. The owner rules on each, with the date.", ""]
    for r in sorted(data["rows"], key=lambda r: (_ORDER[r["status"]], r["id"])):
        c = by_id[r["id"]]
        lines += [f"## `{r['id']}`: {r['status']}", "",
                  f"- **Author (Claude Fable 5.2):** `{r['author']}`, confidence {c['confidence']}. {c['rationale']}",
                  f"- **gpt-4o:** {', '.join(f'`{x}`' for x in r['gpt4o'])}"]
        lines += [f"  - pass {i}: {reason}" for i, reason in enumerate(r["reasons"], 1)]
        if r["id"] in RULINGS:
            label, date = RULINGS[r["id"]]
            lines.append(f"- **Owner's ruling ({date}):** `{label}`")
        lines += ["", "> " + c["query"].replace("\n", "\n> "), ""]
    return "\n".join(lines)


def rerender() -> None:
    """Rewrite the page from the saved review, for example after a ruling. No calls."""
    PAGE.write_text(render(json.loads(OUT.read_text())))


def main() -> None:
    import sys
    if "--rerender" in sys.argv:
        rerender()
        return
    data = asyncio.run(review())
    for r in data["rows"]:
        print(f"{r['id']}: author {r['author']}, gpt-4o {r['gpt4o']} -> {r['status']}")


if __name__ == "__main__":
    main()
