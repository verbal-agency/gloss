"""E10's gpt-4o review is blind: the prompt carries the message and the rules,
never the author's label, kind or rationale. No network."""
from eval import g45_review as rv


def test_it_reviews_the_eight_debatable_and_weak_engineering_cases():
    cs = rv.cases()
    assert len(cs) == 8
    assert {c["kind"] for c in cs} == {"debatable", "weak_engineering"}


def test_the_prompt_is_blind():
    for c in rv.cases():
        for n in range(1, rv.PASSES + 1):
            user = rv.prompt(c, n)[1]["content"]
            assert c["query"] in user
            assert c["rationale"] not in user
            assert c["kind"] not in user
            assert c["id"] not in user
            assert "expected" not in user


def test_the_passes_differ_only_by_their_marker():
    c = rv.cases()[0]
    a, b = rv.prompt(c, 1), rv.prompt(c, 2)
    assert a[0] == b[0]
    assert a[1]["content"].replace("pass 1", "pass 2") == b[1]["content"]


def test_every_ruling_keeps_a_label_and_a_date():
    from eval import g45_heldout as g
    ids = {c["id"]: c for c in g.single_cases()}
    for cid, (label, date) in rv.RULINGS.items():
        assert cid in ids and label in ("none", "asked", "objected") and len(date) == 10
        assert ids[cid]["expected"] == label     # every ruling so far keeps the author's label
