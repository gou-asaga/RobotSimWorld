from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass
class FaultConfig:
    lidar_dropout_rate: float = 0.0
    lidar_delay_ms: float = 0.0
    imu_gyro_bias: float = 0.0
    imu_accel_bias: float = 0.0
    network_delay_ms: float = 0.0
    odom_scale_error: float = 0.0

    @classmethod
    def from_scenario(cls, scenario: dict) -> "FaultConfig":
        faults = scenario.get("faults", {}) or {}
        lidar = faults.get("lidar", {}) or {}
        imu = faults.get("imu", {}) or {}
        network = faults.get("network", {}) or {}
        odom = faults.get("odom", {}) or {}
        return cls(
            lidar_dropout_rate=float(lidar.get("dropout_rate", 0.0)),
            lidar_delay_ms=float(lidar.get("delay_ms", 0.0)),
            imu_gyro_bias=float(imu.get("gyro_bias", 0.0)),
            imu_accel_bias=float(imu.get("accel_bias", 0.0)),
            network_delay_ms=float(network.get("delay_ms", 0.0)),
            odom_scale_error=float(odom.get("scale_error", 0.0)),
        )


class FaultInjector:
    def __init__(self, config: FaultConfig, seed: int = 7) -> None:
        self.config = config
        self._rng = random.Random(seed)

    def lidar_visible(self) -> bool:
        return self._rng.random() >= self.config.lidar_dropout_rate

    def odom_distance(self, distance_m: float) -> float:
        return distance_m * (1.0 + self.config.odom_scale_error)

    @property
    def latency_ms(self) -> float:
        return self.config.lidar_delay_ms + self.config.network_delay_ms

