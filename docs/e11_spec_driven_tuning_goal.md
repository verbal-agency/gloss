# E11: spec-driven tuning of the prompts, before G45

**Status:** drafted 2026-12-04, for the owner's approval. Nothing has run.

If approved, E11 runs before G45's histories are recorded, and it changes what E10 tests (see "What changes in E10"). G45 itself is not touched: nothing is selected on it.

## Why

**No round so far has tuned the prompts against the written rules.**
- **The Jev questions were revised by hand,** one wording per round, from G40 to A2. Only three of the ten questions, in E5c and E5d, were scored against targets taken from the labels.
- **`GROUND_SYSTEM`, the LLM classifier's prompt, has not changed since G37 (2026-11-16).** It predates:
  - rule (b), on cost and reversibility (2026-11-20);
  - the rule on facts against the cause (2026-11-22);
  - the conventions of 2026-11-24 and 2026-11-25;
  - the rule that an objection needs no named cause (2026-11-26).

  It mentions neither cost nor reversibility, nor "another cause also at work".

**So the yardstick is out of date.** Every Jev experiment compares Jev with `GROUND_SYSTEM`, and both are scored against labels that follow rules the LLM was never given. The LLM's own weak spots fit this: it asked on none of G44's 8 facts against the cause, and on 54% of the conversations that should get a question (E7).

**The written rules work as a prompt.** In E10b, Claude Sonnet 5.5 reading only the labelling guide matched G45's labels on 94% of cases (κ 0.91). That figure flatters it: G45 was written from the same guide. It is still a strong sign that a prompt carrying the rules would help.

## The spec

The spec is the labelling guide as `eval/g45_blind.guide()` builds it: E7d's guide plus the owner's later rulings. Any rule the owner adds before the run is added there first.

## Data

**Dev only:** the spent pool, E5c, E5d, E8 and the facts-against pairs. That's 384 unique cases, with every relabel and ruling applied.

**Split before any call:**
- **A tuning part (two thirds), where candidates are chosen.**
- **A check part (one third), where the choice must hold up.**

Cases split by family, so twins stay together, with a seed fixed in the code. A candidate is adopted only if it holds up on the check part.

**G45 is never used for selection.** G43 and G44 are spent. Whether they join the dev data is decision 2.

## Part 1: `GROUND_SYSTEM`

- **Candidates:** the current prompt, plus up to four rewrites. Each rewrite carries the spec's rules in its own words, and keeps `GROUND_SYSTEM`'s output format, so the pipeline needs no change.
- **Screening:** every candidate, one repeat, on the tuning part.
- **Finalists:** the best two by utility get two more repeats, so three in all.
- **Adoption:** a rewrite replaces the current prompt for E10 only if, on the check part:
  - its utility beats the current prompt's by at least 0.02 per decision;
  - and no cell falls below the current prompt's by more than max(0.07, one case).
- **The scoring is E7's:** cells by expected action and shape, and utility at c = 0.25 with 20% wrong plans. Both are measured against the labels.

## Part 2: the Jev questions

**Per question, scored against its own target from the labels,** as E5c and E5d did:

| Question | Target |
|---|---|
| `problem_described` | something going wrong, or not |
| `investigation` | investigation, or not; a fix that waits on the result counts |
| `link_stated`, `evidence_for_cause` | the cause's level |
| `plan_reversible`, `plan_large` | `reversible` and `cost` |
| `conflicts_constraint` | requirement broken, or met |
| `facts_against_cause`, `plan_ruled_out` | rule 4's two branches |
| `achieves_goal` | plan wrong, or right |

- **Candidates:** the current wording, plus up to three new ones per question, written from the spec's own text. Their examples are in new situations, checked by the overlap tests.
- **Batteries.** Candidates go out in three batteries, one wording per question in each, so a battery is one Jev request.
- **Adoption:** a wording replaces the current one only if its AUC is higher on the tuning part, and higher by at least 0.02 on the check part.
- **Then E7's own checks, in order:**
  1. the 0.02 combined-request check;
  2. thresholds from E7's grid of 32, chosen on the tuning part and confirmed on the check part;
  3. the fallback band: the smallest band where every tuning cell is within tolerance of the adopted LLM, confirmed on the check part.

## What changes in E10

**The arms on G45:**
- **The LLM:** the adopted `GROUND_SYSTEM`. This is the yardstick.
- **The current `GROUND_SYSTEM`:** reported only, so G45 also measures what the new prompt gains on fresh data.
- **Jev alone,** with the adopted questions and thresholds.
- **The hybrid,** falling back to the adopted LLM.

**The decision rule is unchanged:** utility within 0.02, every gated cell within tolerance, and at most 30% sent to the LLM.

**If nothing is adopted,** E10 runs as written.

**The app.** Putting a new `GROUND_SYSTEM` into the app is a separate decision, made after G45.

## Independence

**The candidates are written in a fresh session that cannot read G45:** `eval/g45_*`, `docs/g45_*`, `eval/g45_blind_labels.json` and `results/g45`. Four models have already seen G45:
- Claude Fable 5.2, its author;
- Claude Sonnet 5.5, which labelled all 160 cases;
- `gpt-4o`, which reviewed 8 of them;
- this session, which has read six cases to walk the owner through the blind review's disagreements.

## Cost

**LLM:**
- screening: 5 prompts × 256 tuning cases, one repeat, about 1,300 calls;
- finalists: about 1,000 more;
- the check part: about 1,200.

That is roughly 3,500 calls on `claude-sonnet-5-5`.

**Jev:** 3 batteries × 384 cases × 3 repeats, about 3,500 requests, plus the request check. Well under the LLM's cost.

## Decisions for the owner

1. **Run E11 before G45?** This changes what G45 tests: the yardstick becomes the tuned LLM, and the candidate becomes the tuned Jev setup.
2. **Should G43 and G44 join the dev data?** They are spent, but they hold the late-flaw conversations dev lacks: 14 objections and 18 questions in conversations. Proposed: yes, split with the rest.
3. **Which model writes the candidates?** Proposed: a fresh Claude Opus 5.5 session, with the read restrictions above. It wrote the current questions, so the same caution as before applies: G45 was written by Fable.
4. **Both parts, or only Part 1?** Part 1 alone fixes the yardstick and could improve the product, whatever Jev does.
