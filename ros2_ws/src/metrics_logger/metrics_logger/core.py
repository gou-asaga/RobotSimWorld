from __future__ import annotations

import csv
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Metrics:
    success_rate: float
    collision_count: int
    near_miss_count: int
    path_length: float
    travel_time: float
    min_obstacle_distance: float
    localization_error_rmse: float
    heading_error: float
    control_smoothness: float
    real_time_factor: float
    dropped_messages: int
    latency_ms: float

    def to_dict(self) -> dict:
        data = asdict(self)
        for key, value in data.items():
            if isinstance(value, float) and (math.isinf(value) or math.isnan(value)):
                data[key] = None
        return data


class MetricsLogger:
    def __init__(self) -> None:
        self.positions: list[tuple[float, float]] = []
        self.heading_errors: list[float] = []
        self.localisation_errors: list[float] = []
        self.cmd_velocities: list[tuple[float, float]] = []
        self.collision_count = 0
        self.near_miss_count = 0
        self.min_obstacle_distance = float("inf")
        self.dropped_messages = 0

    def observe_pose(self, x: float, y: float, heading_error: float, localisation_error: float) -> None:
        self.positions.append((x, y))
        self.heading_errors.append(abs(heading_error))
        self.localisation_errors.append(localisation_error)

    def observe_obstacle_distance(self, distance: float, robot_radius: float, near_miss_margin: float = 0.20) -> None:
        self.min_obstacle_distance = min(self.min_obstacle_distance, distance)
        if distance <= robot_radius:
            self.collision_count += 1
        elif distance <= robot_radius + near_miss_margin:
            self.near_miss_count += 1

    def observe_command(self, linear: float, angular: float) -> None:
        self.cmd_velocities.append((linear, angular))

    def dropped_message(self) -> None:
        self.dropped_messages += 1

    def finalize(self, reached_goal: bool, travel_time: float, latency_ms: float, real_time_factor: float = 1.0) -> Metrics:
        return Metrics(
            success_rate=1.0 if reached_goal else 0.0,
            collision_count=self.collision_count,
            near_miss_count=self.near_miss_count,
            path_length=_path_length(self.positions),
            travel_time=travel_time,
            min_obstacle_distance=self.min_obstacle_distance,
            localization_error_rmse=_rmse(self.localisation_errors),
            heading_error=sum(self.heading_errors) / max(1, len(self.heading_errors)),
            control_smoothness=_smoothness(self.cmd_velocities),
            real_time_factor=real_time_factor,
            dropped_messages=self.dropped_messages,
            latency_ms=latency_ms,
        )


def write_metrics(metrics: Metrics, output_dir: str | Path) -> tuple[Path, Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    data = metrics.to_dict()
    json_path = out / "metrics.json"
    csv_path = out / "metrics.csv"
    json_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(data.keys()))
        writer.writeheader()
        writer.writerow(data)
    return json_path, csv_path


def _path_length(points: list[tuple[float, float]]) -> float:
    return sum(math.hypot(bx - ax, by - ay) for (ax, ay), (bx, by) in zip(points, points[1:]))


def _rmse(values: list[float]) -> float:
    if not values:
        return 0.0
    return math.sqrt(sum(v * v for v in values) / len(values))


def _smoothness(commands: list[tuple[float, float]]) -> float:
    if len(commands) < 2:
        return 0.0
    return sum(abs(bl - al) + abs(ba - aa) for (al, aa), (bl, ba) in zip(commands, commands[1:])) / (len(commands) - 1)

