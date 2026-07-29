# -*- coding: utf-8 -*-
"""evm-native-spread — plan (and optionally send) native-coin top-ups from a few
funded "hub" wallets to many wallets that are running low.

The interesting part is the **planning**: given hub balances and target
balances, decide who sends how much to whom so that every needy wallet reaches a
minimum, each hub keeps a reserve, and the load is spread round-robin across
hubs. That's a pure function with no chain access — easy to test and dry-run.

    from evm_native_spread_lib import plan_transfers, Transfer

    plan = plan_transfers(
        hubs={"0xHubA": 5.0, "0xHubB": 2.0},
        targets={"0xW1": 0.0, "0xW2": 0.001, "0xW3": 1.0},
        amount=0.1, reserve=0.5, min_balance=0.05,
    )
    # -> [Transfer(src="0xHubA", dst="0xW1", amount=0.1), ...]

Sending is a thin wrapper you wire to your own web3 client — see ``send_plan``.
"""
from __future__ import annotations

from dataclasses import dataclass

__all__ = ["plan_transfers", "Transfer", "send_plan"]


@dataclass(frozen=True)
class Transfer:
    src: str
    dst: str
    amount: float


def plan_transfers(hubs: dict[str, float], targets: dict[str, float], *,
                   amount: float, reserve: float = 0.0,
                   min_balance: float | None = None) -> list[Transfer]:
    """Build a transfer plan.

    * ``hubs`` / ``targets`` map address -> current native balance.
    * A target is funded (``amount`` sent) if its balance is below
      ``min_balance`` (defaults to ``amount``).
    * Each hub never drops below ``reserve``.
    * Targets are assigned to hubs round-robin by remaining capacity.

    Raises ``ValueError`` if the hubs can't cover every needy target.
    """
    thresh = amount if min_balance is None else min_balance
    needy = [addr for addr, bal in targets.items() if bal < thresh]

    # available headroom per hub, richest first for stable, sensible assignment
    avail = {h: bal - reserve for h, bal in hubs.items() if bal - reserve >= amount}
    order = sorted(avail, key=lambda h: avail[h], reverse=True)
    if not order:
        raise ValueError("no hub has enough balance above its reserve")

    plan: list[Transfer] = []
    i = 0
    for dst in needy:
        placed = False
        for _ in range(len(order)):
            src = order[i % len(order)]
            i += 1
            if avail[src] >= amount:
                plan.append(Transfer(src, dst, amount))
                avail[src] -= amount
                placed = True
                break
        if not placed:
            raise ValueError(
                f"hubs cannot cover all targets: ran out at {dst} "
                f"({len(plan)}/{len(needy)} funded)")
    return plan


def send_plan(plan: list[Transfer], send_fn) -> list[str]:
    """Execute a plan by calling ``send_fn(src, dst, amount) -> tx_hash`` for
    each transfer. ``send_fn`` is yours — it wraps web3/ethers, nonce handling,
    gas, etc. Returns the list of tx hashes.

    This deliberately owns *no* keys and talks to *no* node; you inject the
    sender so the library stays testable and side-effect-free by itself.
    """
    return [send_fn(t.src, t.dst, t.amount) for t in plan]
