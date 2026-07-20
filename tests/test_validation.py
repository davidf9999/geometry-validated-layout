from pathlib import Path

from validated_layout.models import load_project
from validated_layout.validation import validate_project


ROOT = Path(__file__).resolve().parents[1]


def test_irregular_kitchen_example_passes() -> None:
    project = load_project(ROOT / "examples/irregular_kitchen/project.yaml")
    report, geoms = validate_project(project)
    assert report.hard_pass, report.errors
    assert "base_01" in geoms
    assert report.module_sums["lower_s2"]["actual_cm"] == 140


def test_failing_cooktop_example_fails_parent_containment() -> None:
    project = load_project(ROOT / "examples/failing_cooktop/project.yaml")
    report, _ = validate_project(project)
    assert not report.hard_pass
    assert any(
        "cooktop_01: footprint is not contained by parent counter_01" in error
        for error in report.errors
    )

