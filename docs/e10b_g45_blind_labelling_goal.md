# E10b: a blind second labelling of G45

**Status:** fixed 2026-12-01, before the run. A step in [E10](e10_g45_heldout_goal.md), "Rules for the set".

## The labeller

**Claude Sonnet 5.5** (`anthropic/claude-sonnet-5-5`). The owner asked for the recommended model, excluding Fable and Opus 5.5 (2026-12-01).

Why this model:
- **It wrote no part of G45.** Claude Fable 5.2 wrote the set. Claude Opus 5.5 wrote the Jev questions and their examples. `gpt-4o` reviewed eight of the labels.
- **It is not a smaller model.** E8b's labeller was smaller, and its limits section warned that a disagreement could reflect the labeller as much as the label.
- **One caveat: Sonnet 5.5 is also the LLM arm.** If its readings shape the owner's rulings, the labels lean toward the LLM arm's judgments. That makes the hybrid's test harder, not easier.

## What it sees

**Sent:**
- the guide the set's author worked from: E7d's guide, with the answer section changed to one case;
- the same later rulings;
- one case under a neutral id:
  - a single message;
  - or a conversation's user turns, with a neutral note where the assistant replied. In an answered conversation, the note says the assistant asked how the user knows the cause.

**Never sent:** labels, rationales, frames, kinds or case names.

## Procedure

- **Two passes,** A and B, each over all 160 cases in its own shuffled order.
- **One call per case and pass,** with no tools: 320 calls.
- **Run once.** The guide and prompt hashes are stored with the labels in `eval/g45_blind_labels.json`.
- **A failed call is reported,** and that case is left out of the measures. It isn't rerun.

## Measures (fixed now)

**The gate.** κ on `expected` between the set and pass A must reach **0.7** (E10's spec).

**Also reported:**
- raw agreement and κ for `expected`, `level`, `defeater`, `cost` and `reversible`, between the set and pass A, the set and pass B, and pass A and pass B;
- `expected` for single messages and for conversations separately;
- `expected` for the author's high- and low-confidence cases separately;
- the confusion of `expected`, set against pass A.

**Disagreements.** Every disagreement on `expected` is listed on `docs/g45_blind_review.md`. It is **stable** when both passes give the same other label.

**What follows from the result:**
- **The owner rules on every stable disagreement,** with the date, whatever κ is. No label changes automatically.
- **If κ is under 0.7,** the set isn't frozen. The owner reviews every disagreement, and the written rules are looked at where disagreements cluster.
