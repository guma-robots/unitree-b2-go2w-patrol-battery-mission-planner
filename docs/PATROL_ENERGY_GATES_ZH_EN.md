# Patrol Energy, Cold Derating & IP67/Ex Spec (ZH / EN)

Offline mission energy and safety gates enforced by `unitree-patrol-energy` (`v1.0.0`).

## 1. Wh/km Energy & Cold Battery Derating / 单位公里能耗与低温折减

1. Effective consumption per km scales as `base_wh_per_km * (1 + 0.35 * payload_kg / max_payload_kg) * (1 + 0.022 * avg_grade_pct)`.
2. Ambient temperature `>= 5 C` retains `1.00` capacity; `-10 C` derates to `0.85`; down to `-30 C` derates linearly toward `0.65` (with minimum floor `0.60` down to `-40 C`).
3. Any mission projecting end SoC `< reserve_floor_pct` (`20%` default) fails with `REJECT` (`exit 1`).

## 2. Standard IP67 vs. Certified Ex Boundary / 标准 IP67 与防爆认证区红线

1. Standard `B2`, `B2-W`, and `Go2-W` carry `IP67` weatherproofing only and are **not** explosion-proof (`non-Ex`).
2. Entering hazardous zones (`atex`, `atex_ex`, `explosive_gas`, `zone1`, `zone2`) rejects unless `platform_profile="b2"` and `certified_ex_unit=True`.
