# E11: spec-driven tuning of the prompts, before G45

**Status:** drafted 2026-12-04, for the owner's approval. Part 2 was widened the same day at the owner's direction: every technique from the survey is on the table. Nothing has run.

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

## Part 2: the Jev setup, with every technique on the table

**The owner's direction (2026-12-04):** full experimentation on the Jev side, drawing on the classification techniques in [jev_projects_survey.md](jev_projects_survey.md). Part 2 doesn't only reword E7's questions. It tests each technique below as its own arm, then combines those that help.

**The goal is fewer cases sent to the LLM.** Per your 30% bar, the main measure is the share of decisions the hybrid must send to the LLM to match it on the tuning part. Lower is better. Jev-alone cells and utility are reported alongside.

### The techniques

| # | Technique | Where the survey saw it | What it would mean here |
|---|---|---|---|
| T1 | **Narrow questions with definitions and true/false criteria,** each scored against its own target | the benchmarking paper; the chat moderator (`jev-firehose`); E5c and E5d | up to three new wordings per question, adopted on AUC against its label target |
| T2 | **A choice with an explicit "none" or "not enough context" option,** instead of many yes/no questions | the benchmarking paper (choices close to calibrated, a yes/no fan-out over-predicts "yes"); the voice browser; `wechat-jev-assistant` | e.g. one choice for the kind of doubt, or the cause's level with "unclear". E9's B failed on implied against asserted; T2 retests with the spec's own definitions |
| T3 | **Code supplies the options, and Jev picks one** | Pokémon; Neo4j; the voice browser | split the user turns into candidate units; Jev picks the turn that states the plan, the cause or the requirement; the narrow questions then ask about that unit |
| T4 | **A focused input:** the turn under test in full, plus a trimmed history | `wechat-jev-assistant` (focus message, newest first, last few turns); ALFWorld in the benchmarking paper (history in the input is not used reliably) | compare: whole conversation (E7), focus plus earlier user turns, and focus plus earlier user turns plus shortened assistant replies. G43's user-turns-only result is retested under the new questions |
| T5 | **Facts laid out in the input** | Pokémon and the robot arm (facts computed per option); Neo4j (naming, not ids: 0.7 to 0.96) | a structured input with fields such as `earlier_user_turns`, `latest_request` and the unit picked by T3. G41's JSON input is the earlier attempt; T5 retests it with the new questions |
| T6 | **Score each turn, then combine in code** | the chat moderator (per-message scores); the survey's reading for conversations | ask turn-level questions such as "does this turn report a fact against the cause?" of each user turn, and combine them by rule (max, or the latest) |
| T7 | **Several wordings averaged** | the benchmarking paper (decisions flip with wording) | two or three wordings of a deciding question in the same request, with their scores averaged |
| T8 | **Abstain and fall back** on a measured signal | `wechat-jev-assistant` ("cannot judge" below 0.35); the browser benchmark's hybrid; the robot arm (less confident on rule-breaking answers) | compare E7h's margin band; the choice `confidence` field (now stored); and disagreement across repeats |
| T9 | **Thresholds tuned per question** | the benchmarking paper (one dataset's F1 from 0.50 to 0.75) | widen E7's grid to every question's threshold, chosen on the tuning part |
| T10 | **A learned combiner** in place of the hand table | `jevlike` (a trained scorer); the benchmarking paper's per-question thresholds | a small logistic or tree model over Jev's scores, fitted on the tuning part. It's the arm most at risk of overfitting, so the check part decides |

**Jev's limits apply.** It can't generate or list anything, so wherever a technique needs a list (T3, T6), code builds it. Every new question's examples are in new situations, checked by the overlap tests.

### The procedure

1. **Each technique alone, on the tuning part,** on top of E7's candidate, as an ablation. Same model, three repeats, and each response's version recorded.
2. **The techniques that lower the fallback rate at parity are combined,** in the order of their gains. A combination is kept only if it beats its best single part.
3. **The candidate is fixed** with its questions, input, table or combiner, thresholds and fallback band. Then it's confirmed once on the check part:
   - it must reach parity with the adopted LLM;
   - and it must send fewer decisions to the LLM than E7's candidate does on the same check part.

   If it doesn't, E7's candidate goes to G45 instead.
4. **E7's request check applies** to every battery: a question that loses more than 0.02 of AUC in a combined request goes to a request of its own.

### Budget

The techniques multiply calls, so they're capped. Over the whole of Part 2:
- at most 30,000 Jev requests, about eleven times E7's dev run (2,616). At E7's cost that's still a few dollars;
- the LLM's answers come from Part 1, at no extra cost.

### Latency

T3, T6 and T7 add requests, or make them sequential. Each arm reports its Jev requests per turn, and its round trips, next to its fallback rate. A gain that triples the round trips may not be worth it in the app.

## What changes in E10

**The arms on G45:**
- **The LLM:** the adopted `GROUND_SYSTEM`. This is the yardstick.
- **The current `GROUND_SYSTEM`:** reported only, so G45 also measures what the new prompt gains on fresh data.
- **Jev alone,** with the adopted Jev setup: questions, input, table or combiner, and thresholds.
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

**Jev:** at most 30,000 requests over Part 2, a few dollars at E7's cost.

## Decisions for the owner

1. **Run E11 before G45?** This changes what G45 tests: the yardstick becomes the tuned LLM, and the candidate becomes the tuned Jev setup.
2. **Should G43 and G44 join the dev data?** They are spent, but they hold the late-flaw conversations dev lacks: 14 objections and 18 questions in conversations. Proposed: yes, split with the rest.
3. **Which model writes the candidates?** Proposed: a fresh Claude Opus 5.5 session, with the read restrictions above. It wrote the current questions, so the same caution as before applies: G45 was written by Fable.
4. **Both parts, or only Part 1?** Part 1 alone fixes the yardstick and could improve the product, whatever Jev does.
