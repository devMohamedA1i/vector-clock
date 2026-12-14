import json

from dist_vector_clock import DotVersionVector, VectorClock
from dist_vector_clock.cli import main


def test_causal_order():
    a = VectorClock("n1")
    a.tick()
    b = VectorClock("n2").merge(a).tick()
    assert a.compare(b) == "before"
    assert b.compare(a) == "after"
    assert a.happens_before(b)


def test_concurrent_branches():
    left = VectorClock("n1").tick()
    right = VectorClock("n2").tick()
    assert left.compare(right) == "concurrent"
    merged = left.merge(right)
    assert merged.clock == {"n1": 1, "n2": 1}
    assert left.compare(merged) == "before"


def test_dvv_merge_keeps_dots():
    a = DotVersionVector("n1").tick()
    b = DotVersionVector("n2").tick()
    merged = a.merge(b)
    assert ("n1", 1) in merged.dots
    assert ("n2", 1) in merged.dots
    assert merged.compare(a) == "after"


def test_cli(capsys):
    assert main(["--a", '{"n1": 2}', "--b", '{"n2": 1}', "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["relation"] == "concurrent"
