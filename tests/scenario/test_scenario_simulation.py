from scenario_runner.simulation import run_scenario_file


def test_example_scenario_reaches_goal_without_collision(tmp_path):
    result = run_scenario_file("configs/scenario_example.yaml", tmp_path)
    assert result.reached_goal
    assert result.metrics.success_rate == 1.0
    assert result.metrics.collision_count == 0
    assert (tmp_path / "metrics.json").exists()
    assert (tmp_path / "metrics.csv").exists()
    assert (tmp_path / "trajectory.json").exists()

