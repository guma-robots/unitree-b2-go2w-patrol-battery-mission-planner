"""Public exports for unitree_patrol_energy."""

from typing import List, Optional

from .planner import (
    PATROL_ENERGY_PROFILES,
    PatrolEnergyPlan,
    build_demo_patrol_mission_json,
    plan_patrol_energy,
    plan_patrol_file,
    plan_patrol_json_text,
)


def cli_main(argv: Optional[List[str]] = None) -> int:
    from .cli import main

    return main(argv)


__all__ = [
    "PATROL_ENERGY_PROFILES",
    "PatrolEnergyPlan",
    "build_demo_patrol_mission_json",
    "cli_main",
    "plan_patrol_energy",
    "plan_patrol_file",
    "plan_patrol_json_text",
]
__version__ = "1.0.0"
