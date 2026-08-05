"""Run: python example.py"""
from evm_native_spread_lib import plan_transfers, send_plan

plan = plan_transfers(
    hubs={"0xHubA": 5.0, "0xHubB": 2.0},
    targets={"0xW1": 0.0, "0xW2": 0.001, "0xW3": 1.0},
    amount=0.1, reserve=0.5, min_balance=0.05,
)
for t in plan:
    print(f"  {t.src} -> {t.dst}  {t.amount}")

# dry sender that just prints instead of touching a chain
hashes = send_plan(plan, lambda s, d, a: f"0xtx({s}->{d})")
print("tx hashes:", len(hashes))
