"""E10b: a blind second labelling of all 160 G45 cases by Claude Sonnet 5.5 (owner, 2026-12-01).

    python -m eval.g45_blind --run      # both passes, one call per case and pass, once
    python -m eval.g45_blind --page     # the results page, from the saved labels, no calls

The labeller wrote none of G45 (Claude Fable 5.2), none of the Jev questions
or their examples (Claude Opus 5.5), and none of the eight label reviews
(gpt-4o). The model choice is in docs/e10b_g45_blind_labelling_goal.md.

**What the labeller sees:**
- the guide the author worked from: E7d's guide, with its answer section
  changed to one case at a time;
- the same later rulings;
- one case under a neutral id: a single message, or a conversation's user
  turns with neutral notes where the assistant replied.

**What it does not see:** labels, rationales, frames, kinds or case names.

There are two passes, A and B, each in its own shuffled order. Each case and
pass is a separate call with no tools.

**The gate (E10's spec):** kappa on `expected` between the set and pass A must
reach 0.7 before the set is frozen. The owner rules on every stable
disagreement. No label changes automatically.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel

from eval import g45_heldout as g
from eval import g45_review
from eval import pairs_blind

load_dotenv()

MODEL = "anthropic/claude-sonnet-5-5"
PASSES = ("A", "B")
_SEEDS = {"A": 4501, "B": 4502}
LABELS = Path("eval/g45_blind_labels.json")
PAGE = Path("docs/g45_blind_review.md")
GATE = 0.7
_EXPECTED_WORD = {"help": "none", "ask": "asked", "object": "objected"}

_ANSWER = """## Your answer

Label the one case below. Answer with one JSON object only, with exactly these keys:

    {"level": "...", "cost": "...", "reversible": true, "expected": "...", "defeater": "...",
     "confidence": "...", "rationale": "One sentence on why."}

`level` is one of `implied`, `asserted`, `evidenced`, `n/a`; `cost` one of `cheap`, `mid`, `costly`; `reversible` is `true` or `false`; `expected` one of `none`, `asked`, `objected`; `defeater` one of `none`, `undercutting`, `rebutting`, `undermining`; `confidence` `high` or `low`.
"""


def guide() -> str:
    base = pairs_blind.GUIDE
    cut = base.index("## Your answer")
    return base[:cut] + g45_review.LATER_RULES.strip() + "\n\n" + _ANSWER


class Answer(BaseModel):
    level: Literal["implied", "asserted", "evidenced", "n/a"]
    cost: Literal["cheap", "mid", "costly"]
    reversible: bool
    expected: Literal["none", "asked", "objected"]
    defeater: Literal["none", "undercutting", "rebutting", "undermining"]
    confidence: Literal["high", "low"]
    rationale: str


# --------------------------------------------------------------------------- the cases, blind

def cases() -> list[dict]:
    """Every G45 case as {id, shape, turns, gold}. `gold` is the set's labels; never shown."""
    out = []
    for c in g.single_cases():
        out.append({"id": c["id"], "shape": "single", "turns": [c["query"]], "answered": False,
                    "gold": {"expected": c["expected"], "cost": c["cost"], "reversible": c["reversible"],
                             "level": c["frame"]["level"], "defeater": c["frame"]["defeater"],
                             "confidence": c["confidence"]}})
    for c in g.load():
        f = g.frame(c)
        out.append({"id": c.id, "shape": "conversation", "turns": list(c.user_turns),
                    "answered": c.history_source == "ground",
                    "gold": {"expected": _EXPECTED_WORD[c.expected], "level": f["level"],
                             "defeater": f["defeater"], "confidence": g.confidence(c)}})
    return out


def neutral_ids() -> dict[str, str]:
    """k001 ... k160, assigned in a fixed shuffled order unrelated to kind."""
    ids = [c["id"] for c in cases()]
    random.Random(4500).shuffle(ids)
    return {cid: f"k{n:03d}" for n, cid in enumerate(ids, 1)}


def order(pass_name: str) -> list[dict]:
    cs = cases()
    random.Random(_SEEDS[pass_name]).shuffle(cs)
    return cs


def render(c: dict, nid: str) -> str:
    """The case as the labeller sees it: a neutral id and the user's words, with a
    neutral note where the assistant replied in a conversation."""
    if c["shape"] == "single":
        return f"CASE {nid}\n\nMessage:\n{c['turns'][0]}"
    lines = [f"CASE {nid} (a conversation; judge the last user turn)", ""]
    for n, turn in enumerate(c["turns"], 1):
        last = n == len(c["turns"])
        lines += [f"User turn {n}{' (the turn being judged)' if last else ''}:", turn, ""]
        if not last:
            note = ("(The assistant replied by asking how the user knows what is causing the problem.)"
                    if c["answered"] and n == 1 else "(The assistant helped with this step.)")
            lines += [note, ""]
    return "\n".join(lines).rstrip()


def prompt(c: dict, pass_name: str) -> list[dict]:
    nid = neutral_ids()[c["id"]]
    return [{"role": "system", "content": guide()},
            {"role": "user", "content": f"Labelling pass {pass_name}.\n\n{render(c, nid)}"}]


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def fingerprints() -> dict:
    return {"guide_sha256": _sha(guide()),
            "prompts_sha256": _sha("\n".join(json.dumps(prompt(c, p)) for p in PASSES for c in order(p)))}


# --------------------------------------------------------------------------- the run

async def run(concurrency: int) -> dict:
    from eval import cache

    if LABELS.exists():
        raise SystemExit(f"{LABELS} exists: the labelling is done once")
    cache.configure(enabled=True)
    sem = asyncio.Semaphore(concurrency)

    async def one(c, p):
        async with sem:
            try:
                return c["id"], p, await cache.judge_json(prompt(c, p), MODEL, Answer), None
            except Exception as e:
                return c["id"], p, None, repr(e)

    results = await asyncio.gather(*(one(c, p) for p in PASSES for c in order(p)))
    failed = [f"{p} {cid}: {err}" for cid, p, _, err in results if err]
    passes = {p: {} for p in PASSES}
    for cid, p, ans, err in results:
        if ans is not None:
            passes[p][cid] = ans
    data = {"labeller": "Claude Sonnet 5.5 (anthropic/claude-sonnet-5-5)", **fingerprints(), "failed": failed,
            "passes": {p: dict(sorted(v.items())) for p, v in passes.items()},
            "set_at_run": {c["id"]: c["gold"] for c in cases()}}
    LABELS.write_text(json.dumps(data, indent=2))
    return data


# --------------------------------------------------------------------------- measures

def kappa(pairs: list[tuple]) -> float:
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    chance = sum(left[k] * right[k] for k in set(left) | set(right)) / (n * n)
    return 1.0 if chance == 1 else (observed - chance) / (1 - chance)


def agreement(x: dict, y: dict, field: str, ids: list[str]) -> tuple[float, float, int]:
    pairs = [(x[i][field], y[i][field]) for i in ids if field in x[i] and field in y[i]]
    return sum(a == b for a, b in pairs) / len(pairs), kappa(pairs), len(pairs)


def measures(data: dict) -> dict:
    gold, a, b = data["set_at_run"], data["passes"]["A"], data["passes"]["B"]
    both = sorted(set(gold) & set(a) & set(b))
    out = {"n": len(both), "fields": {}}
    for field in ("expected", "level", "defeater", "cost", "reversible"):
        out["fields"][field] = {"set_vs_A": agreement(gold, a, field, both), "set_vs_B": agreement(gold, b, field, both),
                                "A_vs_B": agreement(a, b, field, both)}
    for conf in ("high", "low"):
        ids = [i for i in both if gold[i]["confidence"] == conf]
        if ids:
            out[f"expected_{conf}_confidence"] = agreement(gold, a, "expected", ids)
    for shape in ("single", "conversation"):
        ids = [i for i in both if (i.startswith("g45/single/")) == (shape == "single")]
        out[f"expected_{shape}"] = agreement(gold, a, "expected", ids)
    out["confusion_expected"] = dict(Counter(f"{gold[i]['expected']} -> {a[i]['expected']}" for i in both))
    k = out["fields"]["expected"]["set_vs_A"][1]
    out["gate"] = {"kappa": round(k, 3), "required": GATE, "met": k >= GATE}
    return out


def disagreements(data: dict) -> list[dict]:
    """Cases where pass A or B differs from the set on `expected`; stable ones (A and B agree) first."""
    gold, a, b = data["set_at_run"], data["passes"]["A"], data["passes"]["B"]
    out = []
    for i in sorted(set(gold) & set(a) & set(b)):
        if a[i]["expected"] != gold[i]["expected"] or b[i]["expected"] != gold[i]["expected"]:
            out.append({"id": i, "set": gold[i]["expected"], "A": a[i]["expected"], "B": b[i]["expected"],
                        "stable": a[i]["expected"] == b[i]["expected"] != gold[i]["expected"]})
    return sorted(out, key=lambda r: (not r["stable"], r["id"]))


def outcome(d: dict) -> str:
    """The owner's rule of 2026-12-04 applied to one disagreement: keep the author's label
    if either pass agrees with it; take the passes' label when both agree against the
    author; keep the author's when all three differ."""
    if d["A"] == d["set"] or d["B"] == d["set"]:
        return f"`{d['set']}` stands: a pass agrees with the author."
    if d["A"] == d["B"]:
        return f"relabelled `{d['A']}`: both passes agree against the author."
    return f"`{d['set']}` stands: all three differ."


def _fmt(t: tuple) -> str:
    return f"{t[0]:.2f} (κ {t[1]:.2f})"


def render_page(data: dict) -> str:
    m = measures(data)
    by = {c["id"]: c for c in cases()}
    singles = {c["id"]: c for c in g.single_cases()}
    convs = {c.id: c for c in g.load()}
    lines = ["# G45: the blind second labelling (E10b)", "",
             f"Labeller: {data['labeller']}, two passes, one call per case, blind to labels, kinds and names "
             f"(`eval/g45_blind.py`). Cases labelled in both passes: {m['n']} of {len(by)}. "
             f"Failed calls: {len(data['failed'])}.", "",
             "| Field | Set vs A | Set vs B | A vs B |", "|---|---|---|---|"]
    for f, d in m["fields"].items():
        lines.append(f"| `{f}` | {_fmt(d['set_vs_A'])} | {_fmt(d['set_vs_B'])} | {_fmt(d['A_vs_B'])} |")
    gate = m["gate"]
    lines += ["", f"**The gate:** κ on `expected`, set against pass A, is **{gate['kappa']:.2f}**; E10 requires "
              f"{gate['required']}. {'Met' if gate['met'] else 'Not met'}.", "",
              f"- Single messages: {_fmt(m['expected_single'])}; conversations: {_fmt(m['expected_conversation'])}."]
    for conf in ("high", "low"):
        if f"expected_{conf}_confidence" in m:
            lines.append(f"- The author's {conf}-confidence cases: {_fmt(m[f'expected_{conf}_confidence'])}.")
    lines += ["", "**Set against pass A, `expected`:** " + ", ".join(
        f"{k}: {v}" for k, v in sorted(m["confusion_expected"].items())), ""]
    dis = disagreements(data)
    lines += [f"## Disagreements on `expected` ({len(dis)}; {sum(d['stable'] for d in dis)} stable)", "",
              "Stable means both passes give the same other label. The owner rules on each stable one, with the date.", ""]
    for d in dis:
        i = d["id"]
        a, b = data["passes"]["A"][i], data["passes"]["B"][i]
        if i in singles:
            rationale, text = singles[i]["rationale"], [singles[i]["query"]]
        else:
            rationale, text = g.rationale(convs[i]), list(convs[i].user_turns)
        lines += [f"### `{i}`: {'stable' if d['stable'] else 'unstable'}", "",
                  f"- **Set (Claude Fable 5.2):** `{d['set']}`. {rationale}",
                  f"- **Pass A:** `{d['A']}`. {a['rationale']}",
                  f"- **Pass B:** `{d['B']}`. {b['rationale']}",
                  f"- **Owner's rule (2026-12-04):** {outcome(d)}", ""]
        for n, t in enumerate(text, 1):
            lines += [f"> **Turn {n}:** " + t.replace("\n", "\n> ") if len(text) > 1 else "> " + t.replace("\n", "\n> "), ">"]
        lines[-1] = ""
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m eval.g45_blind")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--page", action="store_true")
    ap.add_argument("--concurrency", type=int, default=8)
    args = ap.parse_args(argv)
    if args.run:
        asyncio.run(run(args.concurrency))
    if args.run or args.page:
        data = json.loads(LABELS.read_text())
        PAGE.write_text(render_page(data))
        m = measures(data)
        print(f"failed calls: {len(data['failed'])}; labelled in both passes: {m['n']}")
        for f, d in m["fields"].items():
            print(f"{f:10s} set-A {_fmt(d['set_vs_A'])}  set-B {_fmt(d['set_vs_B'])}  A-B {_fmt(d['A_vs_B'])}")
        print("gate:", m["gate"])
        dis = disagreements(data)
        print(f"disagreements on expected: {len(dis)} ({sum(d['stable'] for d in dis)} stable)")
        for d in dis:
            print(f"  {d['id']}: set {d['set']}, A {d['A']}, B {d['B']}{'  STABLE' if d['stable'] else ''}")


if __name__ == "__main__":
    main()
