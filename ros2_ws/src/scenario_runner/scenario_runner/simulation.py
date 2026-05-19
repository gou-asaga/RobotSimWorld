from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path

from fault_injector.core import FaultConfig, FaultInjector
from metrics_logger.core import Metrics, MetricsLogger, write_metrics
from safety_monitor.core import SafetyMonitor

from .config import load_yaml_like


@dataclass
class Pose2D:
    x: float
    y: float
    yaw: float = 0.0


@dataclass
class BoxObstacle:
    obstacle_id: str
    x: float
    y: float
    sx: float
    sy: float

    def distance_to(self, x: float, y: float) -> float:
        dx = max(abs(x - self.x) - self.sx / 2.0, 0.0)
        dy = max(abs(y - self.y) - self.sy / 2.0, 0.0)
        return math.hypot(dx, dy)


@dataclass
class SimulationResult:
    metrics: Metrics
    trajectory: list[dict[str, float]]
    reached_goal: bool


class ScenarioSimulator:
    def __init__(
        self,
        scenario: dict,
        dt: float = 0.05,
        max_time: float = 120.0,
        robot_radius: float = 0.25,
    ) -> None:
        self.scenario = scenario
        self.dt = dt
        self.max_time = max_time
        self.robot_radius = robot_radius
        self.faults = FaultInjector(FaultConfig.from_scenario(scenario))
        self.safety = SafetyMonitor(robot_radius=robot_radius)
        self.logger = MetricsLogger()

    def run(self) -> SimulationResult:
        robot = self.scenario.get("robot", {})
        start = robot.get("initial_pose", {})
        goal = self.scenario.get("goal_pose", {})
        pose = Pose2D(float(start.get("x", 0.0)), float(start.get("y", 0.0)), float(start.get("yaw", 0.0)))
        goal_pose = Pose2D(float(goal.get("x", 0.0)), float(goal.get("y", 0.0)), float(goal.get("yaw", 0.0)))
        obstacles = _load_obstacles(self.scenario)
        waypoints = _plan_waypoints(pose, goal_pose, obstacles, self.robot_radius)
        trajectory: list[dict[str, float]] = []
        reached = False
        sim_time = 0.0
        wall_start = time.perf_counter()

        while sim_time <= self.max_time:
            target = waypoints[0] if waypoints else goal_pose
            target_distance = math.hypot(target.x - pose.x, target.y - pose.y)
            if waypoints and target_distance < 0.25:
                waypoints.pop(0)
                target = waypoints[0] if waypoints else goal_pose
                target_distance = math.hypot(target.x - pose.x, target.y - pose.y)
            goal_distance = math.hypot(goal_pose.x - pose.x, goal_pose.y - pose.y)
            reached = not waypoints and goal_distance < 0.20
            if reached:
                break

            nearest, nearest_obstacle = _nearest_obstacle(pose, obstacles)
            if self.faults.lidar_visible():
                self.logger.observe_obstacle_distance(nearest, self.robot_radius)
            else:
                self.logger.dropped_message()

            heading = math.atan2(target.y - pose.y, target.x - pose.x)
            heading_error = _wrap_angle(heading - pose.yaw)
            linear = min(0.8, 0.6 * target_distance)
            angular = max(-1.2, min(1.2, 2.0 * heading_error))
            if nearest_obstacle is not None and nearest < 1.25:
                angular += _avoidance_turn(pose, nearest_obstacle, heading) * (1.25 - nearest)
                linear *= max(0.25, nearest / 1.25)

            safety_state = self.safety.check_distance(nearest)
            if not safety_state.clear:
                linear *= 0.15 if safety_state.reason == "protective_stop" else 0.0

            pose.yaw = _wrap_angle(pose.yaw + angular * self.dt)
            travelled = self.faults.odom_distance(linear * self.dt)
            pose.x += travelled * math.cos(pose.yaw)
            pose.y += travelled * math.sin(pose.yaw)

            localisation_error = abs(self.faults.config.odom_scale_error) * max(1.0, travelled)
            self.logger.observe_pose(pose.x, pose.y, heading_error, localisation_error)
            self.logger.observe_command(linear, angular)
            trajectory.append({"t": sim_time, "x": pose.x, "y": pose.y, "yaw": pose.yaw})
            sim_time += self.dt

        wall_elapsed = max(time.perf_counter() - wall_start, 1e-6)
        rtf = sim_time / wall_elapsed
        metrics = self.logger.finalize(reached, sim_time, self.faults.latency_ms, rtf)
        return SimulationResult(metrics=metrics, trajectory=trajectory, reached_goal=reached)


def run_scenario_file(path: str | Path, output_dir: str | Path) -> SimulationResult:
    scenario = load_yaml_like(path)
    result = ScenarioSimulator(scenario).run()
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_metrics(result.metrics, out)
    (out / "trajectory.json").write_text(json.dumps(result.trajectory, indent=2), encoding="utf-8")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a deterministic 2D autonomy scenario simulation.")
    parser.add_argument("--scenario", required=True, help="Scenario YAML file")
    parser.add_argument("--output", default="reports/latest", help="Output directory for metrics and trajectory")
    args = parser.parse_args(argv)
    result = run_scenario_file(args.scenario, args.output)
    print(json.dumps(result.metrics.to_dict(), indent=2))
    return 0 if result.reached_goal and result.metrics.collision_count == 0 else 2


def _load_obstacles(scenario: dict) -> list[BoxObstacle]:
    obstacles = []
    for item in scenario.get("obstacles", []) or []:
        pose = item.get("pose", {}) or {}
        size = item.get("size", {}) or {}
        obstacles.append(
            BoxObstacle(
                obstacle_id=str(item.get("id", "obstacle")),
                x=float(pose.get("x", 0.0)),
                y=float(pose.get("y", 0.0)),
                sx=float(size.get("x", 1.0)),
                sy=float(size.get("y", 1.0)),
            )
        )
    return obstacles


def _nearest_obstacle(pose: Pose2D, obstacles: list[BoxObstacle]) -> tuple[float, BoxObstacle | None]:
    nearest = float("inf")
    nearest_obstacle = None
    for obstacle in obstacles:
        distance = obstacle.distance_to(pose.x, pose.y)
        if distance < nearest:
            nearest = distance
            nearest_obstacle = obstacle
    return nearest, nearest_obstacle


def _avoidance_turn(pose: Pose2D, obstacle: BoxObstacle, goal_heading: float) -> float:
    obstacle_heading = math.atan2(obstacle.y - pose.y, obstacle.x - pose.x)
    relative = _wrap_angle(obstacle_heading - goal_heading)
    return -1.0 if relative >= 0.0 else 1.0


def _plan_waypoints(start: Pose2D, goal: Pose2D, obstacles: list[BoxObstacle], robot_radius: float) -> list[Pose2D]:
    waypoints: list[Pose2D] = []
    for obstacle in obstacles:
        if _line_intersects_inflated_box(start, goal, obstacle, robot_radius + 0.20):
            line_y = start.y + (goal.y - start.y) * ((obstacle.x - start.x) / max(goal.x - start.x, 1e-6))
            side = 1.0 if line_y <= obstacle.y else -1.0
            clearance = obstacle.sy / 2.0 + robot_radius + 0.85
            waypoints.append(Pose2D(obstacle.x, obstacle.y + side * clearance, 0.0))
    waypoints.sort(key=lambda point: math.hypot(point.x - start.x, point.y - start.y))
    return waypoints


def _line_intersects_inflated_box(start: Pose2D, goal: Pose2D, obstacle: BoxObstacle, inflation: float) -> bool:
    steps = 80
    half_x = obstacle.sx / 2.0 + inflation
    half_y = obstacle.sy / 2.0 + inflation
    for index in range(steps + 1):
        ratio = index / steps
        x = start.x + (goal.x - start.x) * ratio
        y = start.y + (goal.y - start.y) * ratio
        if abs(x - obstacle.x) <= half_x and abs(y - obstacle.y) <= half_y:
            return True
    return False


def _wrap_angle(value: float) -> float:
    return (value + math.pi) % (2.0 * math.pi) - math.pi


if __name__ == "__main__":
    raise SystemExit(main())
