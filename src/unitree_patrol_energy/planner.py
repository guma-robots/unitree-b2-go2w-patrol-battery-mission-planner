"""Zero-dependency patrol Wh/km energy, cold derating & IP67 vs Ex-zone planner."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
from typing import Any, Dict, List


PATROL_ENERGY_PROFILES: Dict[str, Dict[str, float]] = {
    "b2": {
        "battery_wh": 2250.0,
        "base_wh_per_km": 220.0,
        "speed_kmh": 3.6,
        "max_payload_kg": 40.0,
        "charge_min": 150.0,
    },
    "b2w": {
        "battery_wh": 2250.0,
        "base_wh_per_km": 175.0,
        "speed_kmh": 5.4,
        "max_payload_kg": 40.0,
        "charge_min": 150.0,
    },
    "go2w": {
        "battery_wh": 384.0,
        "base_wh_per_km": 58.0,
        "speed_kmh": 3.2,
        "max_payload_kg": 7.0,
        "charge_min": 90.0,
    },
}


@dataclass
class PatrolEnergyPlan:
    mission_name: str
    platform_profile: str
    ingress_rating: str
    route_distance_km: float
    payload_kg: float
    avg_grade_pct: float
    ambient_temp_c: float
    cold_derate_factor: float
    effective_wh_per_km: float
    usable_battery_wh: float
    estimated_route_wh: float
    max_safe_range_km: float
    estimated_loop_minutes: float
    recharges_per_8h_shift: int
    projected_end_soc_pct: float
    status: str  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        lines = [
            f"Unitree Patrol Energy & Battery Mission Plan [{self.status}]",
            f"  Mission / Model  : {self.mission_name} | profile={self.platform_profile} ({self.ingress_rating}) | route={self.route_distance_km:.2f} km",
            f"  Load / Climate   : payload={self.payload_kg:.1f} kg | grade={self.avg_grade_pct:.1f}% | temp={self.ambient_temp_c:.1f} C (derate={self.cold_derate_factor:.2f}x)",
            f"  Energy Budget    : {self.effective_wh_per_km:.1f} Wh/km | route={self.estimated_route_wh:.1f} Wh vs usable={self.usable_battery_wh:.1f} Wh (end_SoC={self.projected_end_soc_pct:.1f}%)",
            f"  Endurance        : max_range={self.max_safe_range_km:.2f} km | loop_time={self.estimated_loop_minutes:.1f} min | recharges_per_8h={self.recharges_per_8h_shift}",
        ]
        for w in self.warnings:
            lines.append(f"  [WARN]   {w}")
        for r in self.reject_reasons:
            lines.append(f"  [REJECT] {r}")
        return "\n".join(lines)


def _finite_float(val: Any, context: str) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{context}: expected finite number, got '{val}'.") from exc
    if not math.isfinite(f):
        raise ValueError(f"{context}: non-finite NaN/Inf value (fail-closed).")
    return f


def _cold_derate(temp_c: float) -> float:
    if temp_c >= 5.0:
        return 1.00
    if temp_c >= -10.0:
        # Linear interpolation from 1.00 at 5C to 0.85 at -10C
        return 0.85 + 0.15 * ((temp_c + 10.0) / 15.0)
    # Linear interpolation from 0.85 at -10C down to 0.65 at -30C
    return max(0.60, 0.85 - 0.20 * ((-10.0 - temp_c) / 20.0))


def plan_patrol_energy(
    *,
    mission_name: str = "industrial_patrol_route",
    platform_profile: str = "b2w",
    route_distance_km: float = 4.5,
    payload_kg: float = 4.0,
    avg_grade_pct: float = 5.0,
    ambient_temp_c: float = 15.0,
    start_soc_pct: float = 95.0,
    reserve_floor_pct: float = 20.0,
    hazardous_zone: str = "none",
    certified_ex_unit: bool = False,
) -> PatrolEnergyPlan:
    prof = platform_profile.strip().lower().replace("-", "")
    if prof not in PATROL_ENERGY_PROFILES:
        raise ValueError(f"Unsupported platform_profile '{platform_profile}'. Expected {sorted(PATROL_ENERGY_PROFILES)}.")

    dist_km = _finite_float(route_distance_km, "route_distance_km")
    pay_kg = _finite_float(payload_kg, "payload_kg")
    grade = _finite_float(avg_grade_pct, "avg_grade_pct")
    temp_c = _finite_float(ambient_temp_c, "ambient_temp_c")
    start_soc = _finite_float(start_soc_pct, "start_soc_pct")
    floor_pct = _finite_float(reserve_floor_pct, "reserve_floor_pct")

    if dist_km <= 0.0:
        raise ValueError("route_distance_km must be > 0.")
    if pay_kg < 0.0:
        raise ValueError("payload_kg must be >= 0.")
    if grade < 0.0 or grade > 100.0:
        raise ValueError("avg_grade_pct must be within [0, 100].")
    if temp_c < -40.0 or temp_c > 55.0:
        raise ValueError(f"ambient_temp_c={temp_c} outside supported operating envelope [-40, 55] C.")
    if not (0.0 < start_soc <= 100.0) or not (0.0 <= floor_pct < start_soc):
        raise ValueError("Invalid start_soc_pct / reserve_floor_pct bounds.")

    spec = PATROL_ENERGY_PROFILES[prof]
    warnings: List[str] = []
    rejects: List[str] = []

    hz = str(hazardous_zone or "none").strip().lower()
    ingress = "Certified Ex (B2-Ex)" if (prof == "b2" and certified_ex_unit) else "IP67 Standard (Non-Ex)"

    if hz in {"atex", "atex_ex", "explosive_gas", "zone1", "zone2"}:
        if not (prof == "b2" and certified_ex_unit):
            rejects.append(
                f"Hazardous zone '{hz}' requires certified Ex unit (e.g. B2-Ex); standard {prof.upper()} ({ingress}) is strictly non-explosion-proof."
            )

    if pay_kg > spec["max_payload_kg"]:
        rejects.append(
            f"Payload {pay_kg:.1f} kg exceeds {prof.upper()} continuous patrol payload limit {spec['max_payload_kg']:.1f} kg."
        )

    cold_factor = _cold_derate(temp_c)
    if temp_c < 0.0:
        warnings.append(f"Low ambient temperature ({temp_c:.1f} C) derates usable battery capacity to {cold_factor*100:.0f}%.")

    # Wh/km scales with payload ratio and climb grade
    payload_factor = 1.0 + 0.35 * (pay_kg / spec["max_payload_kg"])
    grade_factor = 1.0 + 0.022 * grade
    eff_wh_km = spec["base_wh_per_km"] * payload_factor * grade_factor

    usable_frac = (start_soc - floor_pct) / 100.0
    nominal_derated_wh = spec["battery_wh"] * cold_factor
    usable_wh = nominal_derated_wh * usable_frac
    route_wh = dist_km * eff_wh_km
    max_range_km = usable_wh / eff_wh_km
    loop_min = (dist_km / spec["speed_kmh"]) * 60.0

    end_soc = start_soc - (100.0 * route_wh / nominal_derated_wh)
    if end_soc < floor_pct:
        rejects.append(
            f"Route energy {route_wh:.1f} Wh exceeds usable budget {usable_wh:.1f} Wh (projected end SoC {end_soc:.1f}% < {floor_pct:.1f}% floor)."
        )
    elif end_soc < floor_pct + 10.0:
        warnings.append(f"Tight energy margin: projected end SoC {end_soc:.1f}% is within 10% of reserve floor.")

    # Recharges needed across an 8h shift assuming continuous route loops
    safe_loop_hours = max(0.25, (max_range_km / spec["speed_kmh"]))
    recharges_8h = max(0, int(math.ceil(8.0 / safe_loop_hours)) - 1)

    status = "REJECT" if rejects else ("WARN" if warnings else "PASS")
    return PatrolEnergyPlan(
        mission_name=mission_name,
        platform_profile=prof,
        ingress_rating=ingress,
        route_distance_km=round(dist_km, 3),
        payload_kg=round(pay_kg, 2),
        avg_grade_pct=round(grade, 2),
        ambient_temp_c=round(temp_c, 1),
        cold_derate_factor=round(cold_factor, 3),
        effective_wh_per_km=round(eff_wh_km, 2),
        usable_battery_wh=round(usable_wh, 2),
        estimated_route_wh=round(route_wh, 2),
        max_safe_range_km=round(max_range_km, 2),
        estimated_loop_minutes=round(loop_min, 1),
        recharges_per_8h_shift=recharges_8h,
        projected_end_soc_pct=round(end_soc, 2),
        status=status,
        warnings=warnings,
        reject_reasons=rejects,
    )


def plan_patrol_json_text(text: str) -> PatrolEnergyPlan:
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed patrol mission JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise ValueError("Root JSON must be an object.")
    return plan_patrol_energy(**obj)


def plan_patrol_file(path: str | Path) -> PatrolEnergyPlan:
    return plan_patrol_json_text(Path(path).read_text(encoding="utf-8"))


def build_demo_patrol_mission_json() -> str:
    """Return a clean Unitree B2-W 4.5 km industrial perimeter patrol energy config."""
    demo = {
        "mission_name": "perimeter_grid_b2w_demo",
        "platform_profile": "b2w",
        "route_distance_km": 4.5,
        "payload_kg": 4.5,
        "avg_grade_pct": 5.0,
        "ambient_temp_c": 14.0,
        "start_soc_pct": 95.0,
        "reserve_floor_pct": 20.0,
        "hazardous_zone": "none",
        "certified_ex_unit": False,
    }
    return json.dumps(demo, indent=2) + "\n"
