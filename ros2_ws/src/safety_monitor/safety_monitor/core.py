from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyState:
    clear: bool
    reason: str = ""


class SafetyMonitor:
    def __init__(self, robot_radius: float = 0.25, stop_distance: float = 0.35) -> None:
        self.robot_radius = robot_radius
        self.stop_distance = stop_distance

    def check_distance(self, obstacle_distance: float) -> SafetyState:
        if obstacle_distance <= self.robot_radius:
            return SafetyState(False, "collision")
        if obstacle_distance <= self.stop_distance:
            return SafetyState(False, "protective_stop")
        return SafetyState(True)

