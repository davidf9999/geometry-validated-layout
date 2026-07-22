from pathlib import Path

import pytest

from geometry_validated_layout.models import load_project
from geometry_validated_layout.validation import validate_project


ROOT = Path(__file__).resolve().parents[1]


def test_irregular_kitchen_example_passes() -> None:
    project = load_project(ROOT / "examples/irregular_kitchen/project.yaml")
    report, geoms = validate_project(project)
    assert report.hard_pass, report.errors
    assert "base_01" in geoms
    assert report.module_sums["lower_s2"]["actual_cm"] == 140


def test_complete_kitchen_example_exercises_full_generic_contract() -> None:
    project = load_project(ROOT / "examples/complete_kitchen/project.yaml")
    report, geoms = validate_project(project)

    assert report.hard_pass, report.errors
    assert len(geoms) == 13
    assert set(report.operations) == {"lower_drawers", "sink_base", "left_tall", "right_tall"}
    assert set(report.module_sums) == {"lower_s2", "tall_s1", "tall_s3"}
    assert set(report.clearances) == {"lower_run_to_island", "island_to_right_tall"}
    assert report.clearances["lower_run_to_island"]["actual_cm"] == 150
    assert report.clearances["island_to_right_tall"]["passes"] is True


def test_failing_cooktop_example_fails_parent_containment() -> None:
    project = load_project(ROOT / "examples/failing_cooktop/project.yaml")
    report, _ = validate_project(project)
    assert not report.hard_pass
    assert any(
        "cooktop_01: footprint is not contained by parent counter_01" in error
        for error in report.errors
    )


def test_failing_outside_shell_example_fails() -> None:
    project = load_project(ROOT / "examples/failing_outside_shell/project.yaml")
    report, _ = validate_project(project)
    assert not report.hard_pass
    assert any("base_outside: footprint is not fully inside the shell" in error for error in report.errors)


def test_failing_overlap_example_fails() -> None:
    project = load_project(ROOT / "examples/failing_overlap/project.yaml")
    report, _ = validate_project(project)
    assert not report.hard_pass
    assert any("base_a: overlaps base_b" in error for error in report.errors)


def test_failing_keep_clear_example_fails() -> None:
    project = load_project(ROOT / "examples/failing_keep_clear/project.yaml")
    report, _ = validate_project(project)
    assert not report.hard_pass
    assert any("island_touches_opening: footprint touches keep-clear segment O1" in error for error in report.errors)


def test_failing_operation_blocked_example_fails() -> None:
    project = load_project(ROOT / "examples/failing_operation_blocked/project.yaml")
    report, _ = validate_project(project)
    assert not report.hard_pass
    assert any("drawer_base: operational envelope is blocked by island_blocker" in error for error in report.errors)


def test_operation_under_upper_cabinet_passes_when_vertical_intervals_do_not_overlap() -> None:
    project = load_project(ROOT / "examples/operation_under_upper/project.yaml")
    report, _ = validate_project(project)
    assert report.hard_pass, report.errors
    assert report.operations["drawer_base"]["blockers"] == []


def test_failing_module_sum_example_fails() -> None:
    project = load_project(ROOT / "examples/failing_module_sum/project.yaml")
    report, _ = validate_project(project)
    assert not report.hard_pass
    assert any("lower_s2: module sum 140 cm != 160 cm" in error for error in report.errors)


def test_explicit_child_polygon_is_validated_without_recomputing_rectangle() -> None:
    project = load_project(ROOT / "examples/irregular_kitchen/project.yaml")
    data = project.model_dump(mode="json")
    cooktop = next(obj for obj in data["objects"] if obj["id"] == "cooktop_02")
    cooktop["polygon_cm"] = [
        [105, -216],
        [155, -216],
        [155, -174],
        [105, -174],
    ]
    adjusted = type(project).model_validate(data)
    report, geoms = validate_project(adjusted)
    assert report.hard_pass, report.errors
    assert list(geoms["cooktop_02"].polygon.exterior.coords)[0] == (105.0, -216.0)


def test_self_parent_relationship_is_rejected() -> None:
    project = load_project(ROOT / "examples/irregular_kitchen/project.yaml")
    data = project.model_dump(mode="json")
    base = next(obj for obj in data["objects"] if obj["id"] == "base_01")
    base["parent"] = "base_01"
    base["parent_relationship"] = "contained_by"

    with pytest.raises(ValueError, match=r"parent relationships contain a cycle: base_01 -> base_01"):
        type(project).model_validate(data)


def test_multi_object_parent_cycle_is_rejected() -> None:
    project = load_project(ROOT / "examples/irregular_kitchen/project.yaml")
    data = project.model_dump(mode="json")
    base_01 = next(obj for obj in data["objects"] if obj["id"] == "base_01")
    base_02 = next(obj for obj in data["objects"] if obj["id"] == "base_02")
    base_01["parent"] = "base_02"
    base_01["parent_relationship"] = "contained_by"
    base_02["parent"] = "base_01"
    base_02["parent_relationship"] = "contained_by"

    with pytest.raises(
        ValueError,
        match=r"parent relationships contain a cycle: base_01 -> base_02 -> base_01",
    ):
        type(project).model_validate(data)
