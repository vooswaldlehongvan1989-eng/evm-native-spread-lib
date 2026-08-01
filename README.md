# evm-native-spread-lib

Plan (and optionally send) native-coin **top-ups** from a few funded "hub" wallets to many wallets running low — for testnet fleets, faucet distribution, keeping a set of workers gassed.

The interesting part is the **planning**, and it's a pure function: given hub and target balances, decide who sends how much to whom so every needy wallet reaches a minimum, each hub keeps a reserve, and load is spread round-robin across hubs. No chain access — easy to dry-run and test.

## Usage

```python
from evm_native_spread_lib import plan_transfers, send_plan

plan = plan_transfers(
    hubs={"0xHubA": 5.0, "0xHubB": 2.0},
    targets={"0xW1": 0.0, "0xW2": 0.001, "0xW3": 1.0},
    amount=0.1, reserve=0.5, min_balance=0.05,
)
# [Transfer(src="0xHubA", dst="0xW1", amount=0.1), ...]  (W3 skipped: already funded)

# sending is a thin wrapper you own — inject a send_fn(src, dst, amount) -> tx_hash
hashes = send_plan(plan, my_send_fn)
```

`plan_transfers` raises `ValueError` if the hubs can't cover every needy target (so you find out before sending, not halfway through). The library owns **no keys** and talks to **no node** — you inject the sender.

## License
MIT — see [LICENSE](LICENSE).
