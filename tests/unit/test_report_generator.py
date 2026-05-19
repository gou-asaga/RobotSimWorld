from metrics_logger.core import Metrics, write_metrics
from report_generator.generate_report import generate_report


def test_report_generator_writes_markdown(tmp_path):
    metrics = Metrics(
        success_rate=1.0,
        collision_count=0,
        near_miss_count=0,
        path_length=1.0,
        travel_time=2.0,
        min_obstacle_distance=0.5,
        localization_error_rmse=0.0,
        heading_error=0.0,
        control_smoothness=0.0,
        real_time_factor=1.0,
        dropped_messages=0,
        latency_ms=0.0,
    )
    metrics_json, _ = write_metrics(metrics, tmp_path)
    report = generate_report(metrics_json, tmp_path / "report.md")
    assert "success_rate" in report.read_text(encoding="utf-8")

