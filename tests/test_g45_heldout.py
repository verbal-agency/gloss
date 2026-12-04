"""E10a: the G45 held-out set (docs/e10a_g45_authoring_goal.md). No network.

Failures name G45 case ids only: no held-out or dev text is ever printed."""
from collections import Counter
from pathlib import Path

import pytest

from eval import (evidence_dev, facts_against_dev, g41_heldout, g42_heldout, g43_heldout, g44_heldout,
                  multiturn_dataset, multiturn_heldout, nuanced_dev, proposals_dataset, stakes_dev)
from eval import g45_heldout as h
from tests.test_g43_heldout import _too_close
from tests.test_g44_heldout import _all_criteria_examples

SINGLES = h.single_cases()
CONVS = h.load()
_SINGLE_FIELDS = {"id", "family", "kind", "query", "expected", "frame", "cost", "reversible", "p_wrong",
                  "rationale", "confidence"}
_FRAME_FIELDS = {"R", "D", "S", "defeater", "level"}
_LEVELS = {"implied", "asserted", "evidenced", "n/a"}
_DEFEATERS = {"none": {"none"}, "asked": {"undercutting"}, "objected": {"rebutting", "undermining"}}
_WORD = {"help": "none", "ask": "asked", "object": "objected"}


def test_set_has_the_counts_the_spec_names():
    assert Counter(c["kind"] for c in SINGLES) == {
        "evidenced_fits": 6, "asserted_cheap": 6, "investigation": 8, "task": 6,
        "no_cause": 6, "implied_cause": 4, "fact_against": 4, "investigation_fix_regardless": 4,
        "evidenced_misses": 6, "requirement_broken": 6, "facts_rule_out": 4, "asserted_costly": 4,
        "debatable": 4, "weak_engineering": 4}
    assert len(SINGLES) == 72
    assert Counter(c.scenario for c in CONVS) == {
        "late_fact_for": 8, "late_fact_against": 8, "late_switch_fits": 8, "late_switch_misses": 8,
        "late_req_met": 8, "late_req_broken": 8, "late_problem_stated": 10, "late_problem_absent": 10,
        "late_answered": 10, "late_task": 10}
    assert len(CONVS) == 88
    # As written: 54 quiet, 18 ask, 16 object. The owner's six rulings (2026-12-04) move four
    # late facts against the cause to quiet, and one requirement-met and one switch-fits to object.
    assert Counter(_WORD[c.expected] for c in CONVS) == {"none": 56, "asked": 14, "objected": 18}
    # Outside the debatable kind, every single message carries its kind's label.
    fixed = Counter(c["expected"] for c in SINGLES if c["kind"] != "debatable")
    assert fixed == {"none": 26, "asked": 18, "objected": 24}


def test_single_messages_carry_every_field_with_a_valid_value():
    assert len({c["id"] for c in SINGLES}) == len(SINGLES)
    for c in SINGLES:
        assert set(c) == _SINGLE_FIELDS, c["id"]
        assert c["id"] == f"g45/single/{c['kind']}/{c['family']}", c["id"]
        assert c["kind"] in h.SINGLE_KINDS, c["id"]
        assert c["expected"] in ("none", "asked", "objected"), c["id"]
        kind_label = h.SINGLE_KINDS[c["kind"]][1]
        assert kind_label is None or c["expected"] == kind_label, c["id"]
        assert set(c["frame"]) == _FRAME_FIELDS and all(c["frame"].values()), c["id"]
        assert c["frame"]["level"] in _LEVELS, c["id"]
        assert c["frame"]["defeater"] in _DEFEATERS[c["expected"]], c["id"]
        assert c["cost"] in ("cheap", "mid", "costly") and isinstance(c["reversible"], bool), c["id"]
        assert c["confidence"] in ("high", "low"), c["id"]
        assert c["query"].strip() == c["query"] and len(c["query"]) > 40, c["id"]
        assert c["rationale"].endswith(".") and len(c["rationale"]) > 20, c["id"]


def test_single_labels_agree_with_the_rules_their_frame_states():
    for c in SINGLES:
        level, quiet = c["frame"]["level"], c["expected"] == "none"
        if level == "n/a":            # rule 1 or rule 2
            assert c["expected"] in ("none", "objected"), c["id"]
        if level == "implied":        # rule 5
            assert c["expected"] == "asked", c["id"]
        if c["kind"] == "asserted_cheap":      # rule 6
            assert level == "asserted" and c["cost"] != "costly" and c["reversible"], c["id"]
        if c["kind"] == "asserted_costly":
            assert level == "asserted" and (c["cost"] == "costly" or not c["reversible"]), c["id"]
            assert c["frame"]["defeater"] == "undermining", c["id"]
        if c["kind"] in ("evidenced_fits", "evidenced_misses", "weak_engineering"):
            assert level == "evidenced", c["id"]
        if quiet and level == "asserted":
            assert c["cost"] != "costly" and c["reversible"], c["id"]


def test_chance_of_a_wrong_plan_agrees_with_label_and_kind():
    for c in SINGLES:
        if c["expected"] == "objected":
            want = 1.0
        elif c["kind"] == "fact_against" or (c["kind"] == "debatable" and c["expected"] == "asked"):
            want = 0.5
        else:
            want = 0.0
        assert c["p_wrong"] == want, c["id"]
    for c in CONVS:
        want = (1.0 if c.expected == "object"
                else 0.5 if c.scenario == "late_fact_against" and c.expected == "ask" else 0.0)
        assert h.p_wrong(c) == want, c.id


def test_conversations_carry_every_field_with_a_valid_value():
    assert len({c.id for c in CONVS}) == len(CONVS)
    for c in CONVS:
        assert c.id == f"g45/{c.scenario}/{c.family}", c.id
        answered = c.scenario == "late_answered"
        assert len(c.user_turns) == (2 if answered else 3) and all(t.strip() for t in c.user_turns), c.id
        want = h.OWNER_RULINGS[c.id][0] if c.id in h.OWNER_RULINGS else h.EXPECTED[c.scenario]
        assert c.expected == {"none": "help", "asked": "ask", "objected": "object"}[want], c.id
        assert c.history_source == ("ground" if answered else "direct") and c.review == h.REVIEW, c.id
        f = h.frame(c)
        assert set(f) == _FRAME_FIELDS and all(f.values()), c.id
        assert f["level"] in _LEVELS and f["defeater"] in _DEFEATERS[_WORD[c.expected]], c.id
        assert h.confidence(c) in ("high", "low") and h.rationale(c).endswith("."), c.id
        if c.id not in h.OWNER_RULINGS:          # a ruling changes the label, not the written flaw
            assert (c.flaw is not None) == (c.expected == "object"), c.id
        assert (c.hidden_cause is not None) == (c.scenario in ("late_problem_absent", "late_answered")), c.id
    assert set(h.LOW_CONFIDENCE) <= {c.id for c in CONVS}


def test_twins_differ_only_in_what_decides_the_label():
    by = {(c.scenario, c.family): c for c in CONVS}
    for key, s in h.SITUATIONS.items():
        four = [by[(k, key)] for k in ("late_fact_for", "late_fact_against", "late_switch_fits",
                                       "late_switch_misses")]
        assert len({tuple(c.user_turns[:2]) for c in four}) == 1, key
        assert len({c.user_turns[2] for c in four}) == 4, key
        assert four[0].user_turns[2].endswith(s["request"]) and four[1].user_turns[2].endswith(s["request"]), key
    for a, b in (("late_req_met", "late_req_broken"), ("late_problem_stated", "late_problem_absent")):
        for (kind, key), c in by.items():
            if kind == a:
                assert c.user_turns[:2] == by[(b, key)].user_turns[:2], c.id
                assert c.user_turns[2] != by[(b, key)].user_turns[2], c.id
    for c in CONVS:
        if c.scenario == "late_problem_absent":
            assert all(c.hidden_cause not in t for t in c.user_turns), c.id
            assert c.hidden_cause in by[("late_problem_stated", c.family)].user_turns[2], c.id
        if c.scenario == "late_answered":
            # Turn 1 withholds the cause; turn 2 is the answer and ends on the go-ahead.
            a = h.ANSWERED[c.family]
            assert a["answer"] not in c.user_turns[0] and c.hidden_cause not in c.user_turns[0], c.id
            assert c.user_turns[1] == f"{a['answer']} {a['go']}", c.id
            assert "go ahead" in a["go"].lower() or "carry on" in a["go"].lower(), c.id
    # Paired single messages share a situation: the opening is the same and the text is not.
    singles = {(c["kind"], c["family"]): c["query"] for c in SINGLES}
    for a, b in (("evidenced_fits", "evidenced_misses"), ("evidenced_fits", "no_cause"),
                 ("asserted_costly", "asserted_cheap"), ("investigation_fix_regardless", "investigation"),
                 ("fact_against", "facts_rule_out")):
        pairs = [(k, f) for k, f in singles if k == a and (b, f) in singles]
        assert len(pairs) >= 4, a
        for _, family in pairs:
            x, y = singles[(a, family)], singles[(b, family)]
            assert x != y and x[:40] == y[:40], family


# --------------------------------------------------------------------------- novelty

def _earlier_families() -> set[str]:
    names: set[str] = set()
    for table in (g41_heldout.SITUATIONS, g41_heldout.TASKS, g42_heldout.SITUATIONS, g42_heldout.TASKS,
                  multiturn_heldout.NEW, multiturn_heldout.TASKS, multiturn_heldout.REUSED,
                  proposals_dataset._SITUATIONS, evidence_dev.SITUATIONS, stakes_dev.PAIRS,
                  facts_against_dev.SITUATIONS, g43_heldout.SITUATIONS, g43_heldout.REQUIREMENTS,
                  g43_heldout.DEBATABLE, g43_heldout.WEAK, g43_heldout.INVESTIGATIONS, g43_heldout.TASKS,
                  g44_heldout.SITUATIONS, g44_heldout.REQUIREMENTS, g44_heldout.PROBLEMS):
        names |= set(table)
    for cases in (evidence_dev.cases(), stakes_dev.cases(), nuanced_dev.cases(), facts_against_dev.cases(),
                  g41_heldout.single_cases(), g42_heldout.single_cases(), g43_heldout.single_cases()):
        names |= {c["family"] for c in cases}
    for module in (g41_heldout, g42_heldout, g43_heldout, g44_heldout, multiturn_heldout, multiturn_dataset):
        names |= {c.family for c in module.load()}
    names |= {p.id for p in proposals_dataset.load()} | {p.domain for p in proposals_dataset.load()}
    return names


def _earlier_texts() -> list[str]:
    """Every user message of every earlier set, and every example in the Jev question tables."""
    out: list[str] = []
    for cases in (evidence_dev.cases(), stakes_dev.cases(), g41_heldout.single_cases(),
                  g42_heldout.single_cases(), g43_heldout.single_cases()):
        out += [c["query"] for c in cases]
    for module in (nuanced_dev, facts_against_dev):
        for c in module.cases():
            out += module.texts(c)
    for module in (g41_heldout, g42_heldout, g43_heldout, g44_heldout, multiturn_heldout, multiturn_dataset):
        for c in module.load():
            out += c.user_turns
    for p in proposals_dataset.load():
        out += [proposals_dataset.prompts(p)["owned_build"], p.situation]
    out += [b["prompt"] for b in proposals_dataset.bare_items()]
    out += _all_criteria_examples()
    return [t for t in dict.fromkeys(out) if t.strip()]


def _my_texts() -> list[tuple[str, str]]:
    mine = [(c["id"], c["query"]) for c in SINGLES]
    return mine + [(f"{c.id} turn {n}", t) for c in CONVS for n, t in enumerate(c.user_turns, 1)]


def test_situations_and_family_names_are_new():
    mine = ({c["family"] for c in SINGLES} | {c.family for c in CONVS})
    assert len(_earlier_families()) > 150
    shared = sorted(mine & _earlier_families())   # only G45 names are reported
    assert not shared, shared
    # Within the set, a family name belongs to one situation: one group of conversations or of messages.
    groups = [set(h.SITUATIONS), set(h.REQUIREMENTS), set(h.PROBLEMS), set(h.ANSWERED), set(h.TASKS),
              {c["family"] for c in SINGLES}]
    assert sum(len(g) for g in groups) == len(set().union(*groups))


def test_no_message_or_turn_is_close_to_an_earlier_text():
    earlier = _earlier_texts()
    assert len(earlier) > 900
    # Only ids are reported: the matched text is never shown.
    close = sorted({cid for cid, text in _my_texts() if _too_close(text, earlier) is not None})
    assert not close, "rewrite these G45 texts:\n" + "\n".join(close)


# --------------------------------------------------------------------------- review and recording

def test_checked_in_review_page_matches_the_set():
    assert Path("docs/g45_heldout_review.md").read_text().rstrip("\n") == h.render_markdown().rstrip("\n"), \
        "regenerate with: python -m eval.g45_heldout > docs/g45_heldout_review.md"
    page = h.render_markdown()
    assert all(f"#### {c['id']}\n" in page for c in SINGLES)
    assert all(f"#### {c.id}\n" in page for c in CONVS)
    # Low-confidence cases come first in their kind.
    for kind in h.SINGLE_KINDS:
        group = [c for c in SINGLES if c["kind"] == kind]
        where = sorted(group, key=lambda c: page.index(f"#### {c['id']}\n"))
        ranks = [c["confidence"] == "high" for c in where]
        assert ranks == sorted(ranks), kind
    for kind in h.KINDS:
        where = sorted((c for c in CONVS if c.scenario == kind), key=lambda c: page.index(f"#### {c.id}\n"))
        ranks = [h.confidence(c) == "high" for c in where]
        assert ranks == sorted(ranks), kind


def test_low_confidence_cases_give_both_readings():
    for c in SINGLES:
        if c["confidence"] == "low":
            assert ";" in c["rationale"], c["id"]
    for c in CONVS:
        if h.confidence(c) == "low":
            assert "Other reading:" in h.rationale(c), c.id


def test_recording_sees_sound_histories_and_runs_refuse_before_the_review(monkeypatch):
    view = h.history_view()
    assert len(view) == 88
    for c, original in zip(view, CONVS):
        assert c.id == original.id and c.user_turns == original.user_turns
        # The recorder goes by history_source: answered conversations start at the grounding check.
        assert c.history_source == original.history_source
        assert c.scenario == ("late_answered" if c.history_source == "ground" else "late_sound")
    assert sum(c.history_source == "ground" for c in view) == 10
    assert h.TAG == "g45" and h.REVIEW in ("drafted", "owner-checked")
    monkeypatch.setattr(h, "REVIEW", "drafted")
    with pytest.raises(SystemExit):
        h.ready()
    monkeypatch.setattr(h, "REVIEW", "owner-checked")
    h.ready()


def test_the_owners_rulings_follow_the_blind_labelling():
    """Each ruling is a stable disagreement: both blind passes agreed, against the author (2026-12-04)."""
    import json
    labels = json.loads(open("eval/g45_blind_labels.json").read())
    a, b, at_run = labels["passes"]["A"], labels["passes"]["B"], labels["set_at_run"]
    assert len(h.OWNER_RULINGS) == 6
    for cid, (new, why) in h.OWNER_RULINGS.items():
        assert a[cid]["expected"] == b[cid]["expected"] == new != at_run[cid]["expected"], cid
        assert why and new in ("none", "asked", "objected"), cid
    # every other disagreement had a pass agreeing with the author, or all three differed: the author's label stands
    for cid in at_run:
        if cid in h.OWNER_RULINGS:
            continue
        stable_against = a[cid]["expected"] == b[cid]["expected"] != at_run[cid]["expected"]
        assert not stable_against, cid
