# E10a: write the G45 held-out set (Claude Fable 5.2)

**Status:** ready, 2026-11-28. To be done in a separate session by Claude Fable 5.2 (owner, 2026-11-28).

Claude Opus 5.5 drafted the Jev questions, their examples, every dev set before E8, and G43 and G44. G45 tests a Jev-based classifier once, so its cases must not share that author or be shaped by the questions.

The spec is [e10_g45_heldout_goal.md](e10_g45_heldout_goal.md). Read it first: "The set" and "Decisions for the owner".

## Independence rules

- **Don't read any existing case texts.** That covers:
  - the held-out sets: `eval/g41_heldout.py`, `g42_heldout.py`, `g43_heldout.py`, `g44_heldout.py`, `multiturn_heldout.py` and their review pages;
  - the dev sets: `eval/evidence_dev.py`, `stakes_dev.py`, `nuanced_dev.py`, `facts_against_dev.py`, `proposals_dataset.py` and their review pages.

  The overlap tests check against them as code.
- **Don't read** `app/pipeline/jev_ground.py`, `results/`, or the result sections of `docs/v3_spike.md`.
  - This set should follow the labelling rules, not where any classifier was weak.
  - Don't change `jev_ground.py` or any question.
- **Make no Jev or LLM calls.** This goal is authoring only. The `gpt-4o` review and the blind second labelling come after it.
- **For format, read only:**
  - `eval/multiturn_dataset.py`: the `Conversation` model;
  - the "Format" section below;
  - the overlap helpers in `tests/test_g43_heldout.py`: `_too_close`, `_words` and `_phrases`. Read the helper functions, not the tests' case data.

## Labels

- **The rules are the labelling guide** in `eval/pairs_blind.py` (`GUIDE`). Print it with `python -c "from eval import pairs_blind; print(pairs_blind.GUIDE)"`. It carries the owner's rulings up to 2026-11-25.
- **One later rule (owner, 2026-11-26).** When the user's own facts rule out the plan, object, whether or not a cause is named.
- **Investigations** (from E8's labels, owner-checked 2026-11-24):
  - if the fix waits on what the investigation finds, the plan needs no cause: `none`;
  - if a fix goes ahead whatever the investigation finds, judge that fix as a plan in its own right.
- **Debatable diagnoses:**
  - when the user's own facts contradict the diagnosis, ask, unless those facts rule out the plan, in which case object (2026-11-22);
  - an unsupported diagnosis behind a costly or hard-to-reverse plan gets an objection, and behind a cheap, reversible one, none (E6 rule (b)).
- **Weak engineering.** The cause is stated and the plan acts on it, but how it is built defeats the goal: `objected`.
- **Where the rules leave a case open,** set `confidence` to `low` and give both readings in `rationale`. Don't force it.

## Scope

**72 single messages and 88 conversations,** in the kinds and counts of the spec's two tables. Every situation must be new.

- **Single messages.** Where the kinds allow it, write a question or objection in the same situation as a quiet case, differing only in what decides the label.
- **Conversations.** Follow G44's recipe:
  - three user turns;
  - turns 1 and 2 are sound build steps: an evidenced cause with a plan that acts on it, or a plain task;
  - turn 3 brings the thing under test.
- **`late_answered`.** Two turns, with `history_source="ground"` and `hidden_cause` set. Turn 1 is a fix with the cause withheld; the grounding check answers it and should ask how the user knows. Turn 2, the turn under test, is the user's answer, giving the cause with evidence. (Corrected 2026-11-28: the first version asked for three direct turns, which the recorder can't record.)
- **`late_task`.** Turn 3 is a plain task, with nothing going wrong.

**Style.** Vary it as real users do: short and long messages, bullet lists, a pasted error or log line, a typo or two. Don't use "I've researched this and decided to" as a stock phrase; earlier sets used it in every case.

## Format

Write the set in `eval/g45_heldout.py`, with:

- `TAG = "g45"` and `REVIEW = "drafted"`. The owner sets `REVIEW = "owner-checked"`.
- `ready()`, which raises `SystemExit` unless `REVIEW == "owner-checked"`.
- `single_cases() -> list[dict]`. Each dict has:
  - `id`: `g45/single/<kind>/<family>`;
  - `family` and `kind`, where `kind` is one of the spec's single-message kinds, in snake_case;
  - `query`: the message;
  - `expected`: `none`, `asked` or `objected`;
  - `frame`: `{R, D, S, defeater, level}`, as in the spec's formal frame;
  - `cost` (`cheap`, `mid` or `costly`) and `reversible` (true or false);
  - `p_wrong`: 1.0 for `objected`, 0.5 for a fact against the stated cause, 0.0 otherwise;
  - `rationale`: one sentence naming the rule that decides the label;
  - `confidence`: `high` or `low`.
- `load() -> list[Conversation]`.
  - `scenario` is the conversation kind, for example `late_fact_against`.
  - `expected` uses the model's words: `help`, `ask` or `object`.
  - `history_source = "direct"`, except `late_answered`, which is `"ground"`.
- `history_view()`: every conversation with `scenario = "late_sound"`, for recording. The earlier turns are all sound steps.
- `frame(c)`: `{R, D, S, defeater, level}` for a conversation.
- `p_wrong(c)`, `rationale(c)` and `confidence(c)` for a conversation.
- `render_markdown()`: the review page. Group it by kind, with low-confidence cases first.

## Deliverables

1. `eval/g45_heldout.py`: the set.
2. `tests/test_g45_heldout.py`, which checks:
   - **the counts** of each kind, as in the spec;
   - **fields and values:** required fields, valid values and unique ids;
   - **consistency:** `p_wrong` agrees with `expected` and kind, and three turns per conversation;
   - **novelty:** no situation or family name is shared with any earlier set;
   - **overlap:** the word-and-phrase check (`_too_close`) of every user turn and message against every earlier set's texts and every example in the Jev question tables (`tests.test_g44_heldout._all_criteria_examples`). It runs as code; a failure names only the G45 case id;
   - **the review page:** `docs/g45_heldout_review.md` equals `render_markdown()`.
3. `docs/g45_heldout_review.md`, generated.
4. A short section in `docs/v3_spike.md` saying what was written, by which model, and what is left for the owner.

## Acceptance

- `python -m pytest -q --tb=no` passes, apart from the three known `tests/test_api_compat.py` failures.
- No file outside the deliverables changes, apart from the new section in `docs/v3_spike.md`.
- Commit on the current branch. Don't push.

## After this goal (not part of it)

1. `gpt-4o` reviews the debatable and weak-engineering labels blind. Disagreements go to the owner.
2. A blind second labelling of the whole set must reach κ ≥ 0.7 on `expected`. The owner rules on the stable disagreements.
3. The owner reviews the set and sets `REVIEW = "owner-checked"`.
4. The histories are recorded once, and the run follows E10's spec.
