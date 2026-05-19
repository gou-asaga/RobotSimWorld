from scenario_runner.config import load_yaml_like


def test_loads_example_scenario():
    scenario = load_yaml_like("configs/scenario_example.yaml")
    assert scenario["scenario_name"] == "office_navigation_static"
    assert scenario["robot"]["initial_pose"]["x"] == 0.0
    assert scenario["obstacles"][0]["id"] == "static_box_001"
    assert scenario["faults"]["network"]["delay_ms"] == 30

