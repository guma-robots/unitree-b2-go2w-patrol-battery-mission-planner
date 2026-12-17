import json
from pathlib import Path
import tempfile
import unittest

from unitree_patrol_energy import (
    build_demo_patrol_mission_json,
    cli_main,
    plan_patrol_energy,
    plan_patrol_json_text,
)


class TestPatrolEnergy(unittest.TestCase):
    def test_01_demo_b2w_perimeter_passes(self) -> None:
        plan = plan_patrol_json_text(build_demo_patrol_mission_json())
        self.assertEqual(plan.status, "PASS")
        self.assertEqual(plan.platform_profile, "b2w")
        self.assertEqual(plan.ingress_rating, "IP67 Standard (Non-Ex)")
        self.assertGreater(plan.projected_end_soc_pct, 20.0)

    def test_02_standard_ip67_b2w_rejected_in_atex_ex_zone(self) -> None:
        plan = plan_patrol_energy(
            platform_profile="b2w",
            route_distance_km=2.0,
            hazardous_zone="atex_ex",
            certified_ex_unit=False,
        )
        self.assertEqual(plan.status, "REJECT")
        self.assertTrue(any("non-explosion-proof" in r for r in plan.reject_reasons))

    def test_03_certified_b2_ex_allowed_in_atex_zone(self) -> None:
        plan = plan_patrol_energy(
            platform_profile="b2",
            route_distance_km=2.5,
            hazardous_zone="atex_ex",
            certified_ex_unit=True,
        )
        self.assertEqual(plan.status, "PASS")
        self.assertEqual(plan.ingress_rating, "Certified Ex (B2-Ex)")

    def test_04_cold_temperature_derates_capacity_and_warns(self) -> None:
        warm = plan_patrol_energy(platform_profile="b2", route_distance_km=3.0, ambient_temp_c=15.0)
        cold = plan_patrol_energy(platform_profile="b2", route_distance_km=3.0, ambient_temp_c=-15.0)
        self.assertLess(cold.cold_derate_factor, warm.cold_derate_factor)
        self.assertLess(cold.max_safe_range_km, warm.max_safe_range_km)
        self.assertEqual(cold.status, "WARN")
        self.assertTrue(any("Low ambient temperature" in w for w in cold.warnings))

    def test_05_go2w_payload_overload_rejected(self) -> None:
        plan = plan_patrol_energy(platform_profile="go2w", route_distance_km=1.5, payload_kg=12.0)
        self.assertEqual(plan.status, "REJECT")
        self.assertTrue(any("payload limit" in r for r in plan.reject_reasons))

    def test_06_route_exceeding_usable_battery_rejected(self) -> None:
        plan = plan_patrol_energy(
            platform_profile="go2w",
            route_distance_km=6.0,
            payload_kg=4.0,
            avg_grade_pct=8.0,
            ambient_temp_c=-10.0,
        )
        self.assertEqual(plan.status, "REJECT")
        self.assertLess(plan.projected_end_soc_pct, 20.0)

    def test_07_tight_soc_margin_triggers_warn(self) -> None:
        # Tune distance so projected end SoC falls in [20%, 30%)
        plan = plan_patrol_energy(
            platform_profile="go2w",
            route_distance_km=3.8,
            payload_kg=2.0,
            avg_grade_pct=5.0,
            ambient_temp_c=15.0,
            start_soc_pct=95.0,
        )
        self.assertGreaterEqual(plan.projected_end_soc_pct, 20.0)
        self.assertLess(plan.projected_end_soc_pct, 30.0)
        self.assertEqual(plan.status, "WARN")

    def test_08_b2w_higher_efficiency_than_legged_b2(self) -> None:
        legged = plan_patrol_energy(platform_profile="b2", route_distance_km=4.0, payload_kg=5.0)
        wheeled = plan_patrol_energy(platform_profile="b2w", route_distance_km=4.0, payload_kg=5.0)
        self.assertLess(wheeled.effective_wh_per_km, legged.effective_wh_per_km)
        self.assertGreater(wheeled.max_safe_range_km, legged.max_safe_range_km)

    def test_09_8h_shift_recharges_computed(self) -> None:
        plan = plan_patrol_energy(platform_profile="go2w", route_distance_km=2.0)
        self.assertGreaterEqual(plan.recharges_per_8h_shift, 4)

    def test_10_extreme_temp_or_nan_fails_closed(self) -> None:
        with self.assertRaises(ValueError):
            plan_patrol_energy(ambient_temp_c=-55.0)
        with self.assertRaises(ValueError):
            plan_patrol_energy(route_distance_km=float("nan"))

    def test_11_invalid_profile_or_negative_distance_fails_closed(self) -> None:
        with self.assertRaises(ValueError):
            plan_patrol_energy(platform_profile="unknown_quad")
        with self.assertRaises(ValueError):
            plan_patrol_energy(route_distance_km=-2.0)

    def test_12_cli_demo_plan_strict_and_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "cold_warn.json"
            out_json = Path(tmp) / "plan.json"
            cfg.write_text(
                json.dumps(
                    {
                        "mission_name": "cold_patrol_warn",
                        "platform_profile": "b2",
                        "route_distance_km": 3.0,
                        "ambient_temp_c": -12.0,
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(cli_main(["demo"]), 0)
            self.assertEqual(cli_main(["plan", "--input", str(cfg), "--format", "json", "--out", str(out_json)]), 0)
            payload = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "WARN")
            self.assertEqual(cli_main(["plan", "--input", str(cfg), "--strict"]), 1)


if __name__ == "__main__":
    unittest.main()
