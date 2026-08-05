import pytest
from evm_native_spread_lib import plan_transfers, send_plan, Transfer

def test_only_needy_funded():
    plan = plan_transfers({"H": 5.0}, {"a": 0.0, "b": 1.0}, amount=0.1,
                          reserve=0.0, min_balance=0.05)
    assert [t.dst for t in plan] == ["a"]   # b already above min

def test_round_robin_across_hubs():
    plan = plan_transfers({"H1": 1.0, "H2": 1.0}, {f"w{i}": 0 for i in range(4)},
                          amount=0.1, reserve=0.0)
    srcs = [t.src for t in plan]
    assert srcs.count("H1") == 2 and srcs.count("H2") == 2

def test_reserve_respected():
    # hub has 0.55, reserve 0.5 -> only 0.05 headroom -> can fund nobody at 0.1
    with pytest.raises(ValueError):
        plan_transfers({"H": 0.55}, {"a": 0}, amount=0.1, reserve=0.5)

def test_insufficient_raises():
    with pytest.raises(ValueError):
        plan_transfers({"H": 0.25}, {"a": 0, "b": 0, "c": 0}, amount=0.1, reserve=0.0)

def test_send_plan_calls_sender():
    calls = []
    plan = [Transfer("H", "a", 0.1), Transfer("H", "b", 0.1)]
    hashes = send_plan(plan, lambda s, d, a: calls.append((s, d, a)) or f"0x{d}")
    assert hashes == ["0xa", "0xb"] and len(calls) == 2
