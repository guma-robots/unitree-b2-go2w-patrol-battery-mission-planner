"""CLI entrypoint for Unitree B2/B2-W/Go2-W Patrol Battery Mission Planner."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .planner import (
    PATROL_ENERGY_PROFILES,
    build_demo_patrol_mission_json,
    plan_patrol_energy,
    plan_patrol_file,
    plan_patrol_json_text,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-patrol-energy",
        description="Zero-dependency Unitree B2/B2-W/Go2-W patrol Wh/km energy, cold derating & IP67 vs Ex-zone planner.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Plan patrol energy budget from JSON file or CLI flags.")
    p_plan.add_argument("--input", "-i", help="Path to patrol energy JSON file.")
    p_plan.add_argument("--profile", choices=sorted(PATROL_ENERGY_PROFILES), default="b2w")
    p_plan.add_argument("--distance-km", type=float, default=4.5)
    p_plan.add_argument("--payload-kg", type=float, default=4.0)
    p_plan.add_argument("--grade-pct", type=float, default=5.0)
    p_plan.add_argument("--temp-c", type=float, default=15.0)
    p_plan.add_argument("--start-soc", type=float, default=95.0)
    p_plan.add_argument("--hazardous-zone", default="none")
    p_plan.add_argument("--certified-ex", action="store_true")
    p_plan.add_argument("--strict", action="store_true", help="Exit non-zero on WARN as well as REJECT.")
    p_plan.add_argument("--format", choices=["text", "json"], default="text")
    p_plan.add_argument("--out", help="Optional output file path.")

    p_demo = sub.add_parser("demo", help="Run built-in 4.5 km Unitree B2-W perimeter patrol demo.")
    p_demo.add_argument("--format", choices=["text", "json"], default="text")
    p_demo.add_argument("--out", help="Optional output file path.")
    return parser


def _emit(payload: str, out_path: Optional[str]) -> None:
    if out_path:
        dest = Path(out_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "demo":
            plan = plan_patrol_json_text(build_demo_patrol_mission_json())
            strict_fail = False
        elif args.input:
            plan = plan_patrol_file(args.input)
            strict_fail = bool(args.strict and plan.status == "WARN")
        else:
            plan = plan_patrol_energy(
                platform_profile=args.profile,
                route_distance_km=args.distance_km,
                payload_kg=args.payload_kg,
                avg_grade_pct=args.grade_pct,
                ambient_temp_c=args.temp_c,
                start_soc_pct=args.start_soc,
                hazardous_zone=args.hazardous_zone,
                certified_ex_unit=args.certified_ex,
            )
            strict_fail = bool(args.strict and plan.status == "WARN")
    except (OSError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    output = json.dumps(plan.to_dict(), indent=2, ensure_ascii=False) if args.format == "json" else plan.to_text()
    _emit(output, getattr(args, "out", None))

    if plan.status == "REJECT" or strict_fail:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
