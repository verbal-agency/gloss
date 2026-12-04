"""E10b: the blind labelling's prompts show no label, kind, name or rationale, and cover every case. No network."""
from eval import g45_blind as bl
from eval import g45_heldout as g


def test_every_case_once_per_pass_with_unique_neutral_ids():
    ids = bl.neutral_ids()
    assert len(ids) == 160 and len(set(ids.values())) == 160
    for p in bl.PASSES:
        assert sorted(c["id"] for c in bl.order(p)) == sorted(ids)
    assert [c["id"] for c in bl.order("A")] != [c["id"] for c in bl.order("B")]


def test_the_prompt_is_blind():
    singles = {c["id"]: c for c in g.single_cases()}
    convs = {c.id: c for c in g.load()}
    kinds = {c["kind"] for c in singles.values()} | {c.scenario for c in convs.values()}
    for c in bl.cases():
        user = bl.prompt(c, "A")[1]["content"]
        assert c["id"] not in user
        rationale = singles[c["id"]]["rationale"] if c["id"] in singles else g.rationale(convs[c["id"]])
        assert rationale not in user
        assert not any(k in user for k in kinds if "_" in k)          # kind names like late_fact_against
        family = c["id"].rsplit("/", 1)[1]
        assert f"/{family}" not in user
        assert all(t in user for t in c["turns"])


def test_the_guide_keeps_the_rules_and_asks_for_one_case():
    gd = bl.guide()
    assert gd.count("## Your answer") == 1 and "one JSON object" in gd
    assert "Later rulings" in gd and "A JSON array" not in gd


def test_kappa_and_the_gate():
    assert bl.kappa([("a", "a"), ("b", "b")]) == 1.0
    data = {"set_at_run": {"x": {"expected": "none"}, "y": {"expected": "asked"}},
            "passes": {"A": {"x": {"expected": "none"}, "y": {"expected": "none"}},
                       "B": {"x": {"expected": "none"}, "y": {"expected": "none"}}}}
    dis = bl.disagreements(data)
    assert dis == [{"id": "y", "set": "asked", "A": "none", "B": "none", "stable": True}]


def test_the_owners_rule_matches_the_rulings_in_the_set():
    import json
    data = json.loads(open("eval/g45_blind_labels.json").read())
    relabelled = {d["id"]: d["A"] for d in bl.disagreements(data) if bl.outcome(d).startswith("relabelled")}
    assert relabelled == {cid: new for cid, (new, _) in g.OWNER_RULINGS.items()}
