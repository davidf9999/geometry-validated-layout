from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from shapely.ops import unary_union

from geometry_validated_layout.geometry import (
    EPSILON,
    elevation_interval,
    geometry_objects,
    nearly_equal,
    operational_geometries,
    segment_line,
    shell_polygon,
    vertical_intervals_overlap,
)
from geometry_validated_layout.models import LayoutProject, ParentRelationship


@dataclass
class ValidationReport:
    project_name: str
    hard_pass: bool = True
    geometry_pass: bool = True
    passed: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    module_sums: dict[str, dict[str, Any]] = field(default_factory=dict)
    clearances: dict[str, dict[str, Any]] = field(default_factory=dict)
    operations: dict[str, dict[str, Any]] = field(default_factory=dict)

    def pass_check(self, message: str) -> None:
        self.passed.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def error(self, message: str) -> None:
        self.hard_pass = False
        self.geometry_pass = False
        self.errors.append(message)

    def as_dict(self) -> dict[str, Any]:
        return {
            "project_name": self.project_name,
            "hard_pass": self.hard_pass,
            "geometry_pass": self.geometry_pass,
            "passed": self.passed,
            "warnings": self.warnings,
            "errors": self.errors,
            "module_sums": self.module_sums,
            "clearances": self.clearances,
            "operations": self.operations,
        }


def _is_parent_child(project: LayoutProject, left_id: str, right_id: str) -> bool:
    current = project.object(right_id)
    while current.parent is not None:
        if current.parent == left_id:
            return True
        current = project.object(current.parent)
    return False


def validate_project(project: LayoutProject) -> tuple[ValidationReport, dict[str, Any]]:
    report = ValidationReport(project_name=project.name)
    room = shell_polygon(project.shell)

    try:
        geoms = geometry_objects(project)
        operations = operational_geometries(project, geoms)
    except Exception as exc:
        report.error(str(exc))
        return report, {}

    for obj_id, geom in geoms.items():
        if room.buffer(EPSILON).covers(geom.polygon):
            report.pass_check(f"{obj_id}: footprint is inside the shell")
        else:
            report.error(f"{obj_id}: footprint is not fully inside the shell")

        for segment in project.shell.segments:
            if not segment.keep_clear:
                continue
            line = segment_line(project.shell, segment.id)
            if geom.polygon.intersects(line):
                report.error(f"{obj_id}: footprint touches keep-clear segment {segment.id}")
            else:
                report.pass_check(f"{obj_id}: keep-clear segment {segment.id} remains clear")

    _validate_parent_relationships(project, geoms, report)
    _validate_object_overlaps(project, geoms, report)
    _validate_operations(project, room, geoms, operations, report)
    _validate_clearances(project, geoms, report)
    _validate_module_runs(project, report)

    if report.hard_pass:
        report.pass_check("All hard validation checks passed; rendering is permitted")
    return report, geoms


def _validate_parent_relationships(project, geoms, report: ValidationReport) -> None:
    for child in project.objects:
        if child.parent is None:
            continue
        child_geom = geoms.get(child.id)
        parent_geom = geoms.get(child.parent)
        if child_geom is None or parent_geom is None:
            report.error(f"{child.id}: parent-child geometry is missing")
            continue
        if not parent_geom.polygon.buffer(EPSILON).covers(child_geom.polygon):
            report.error(f"{child.id}: footprint is not contained by parent {child.parent}")
            continue

        child_bottom, child_top = elevation_interval(child)
        parent_bottom, parent_top = elevation_interval(parent_geom.obj)
        relationship = child.parent_relationship
        vertical_ok = False
        if relationship is ParentRelationship.supported_by:
            vertical_ok = nearly_equal(child_bottom, parent_top)
        elif relationship is ParentRelationship.inset_into:
            vertical_ok = min(child_top, parent_top) - max(child_bottom, parent_bottom) > EPSILON
        elif relationship is ParentRelationship.contained_by:
            vertical_ok = child_bottom + EPSILON >= parent_bottom and child_top - EPSILON <= parent_top

        if vertical_ok:
            report.pass_check(f"{child.id}: {relationship.value} relationship with {child.parent} is valid")
        else:
            report.error(f"{child.id}: vertical interval is incompatible with parent {child.parent}")


def _validate_object_overlaps(project, geoms, report: ValidationReport) -> None:
    for left_id, left in geoms.items():
        for right_id, right in geoms.items():
            if left_id >= right_id:
                continue
            related = _is_parent_child(project, left_id, right_id) or _is_parent_child(project, right_id, left_id)
            if related:
                continue
            if vertical_intervals_overlap(left.obj, right.obj) and left.polygon.intersection(right.polygon).area > EPSILON:
                report.error(f"{left_id}: overlaps {right_id}")
    if not any("overlaps" in error for error in report.errors):
        report.pass_check("No object overlaps except declared parent-child containment")


def _validate_operations(project, room, geoms, operations, report: ValidationReport) -> None:
    fixed = {
        obj_id: geom.polygon
        for obj_id, geom in geoms.items()
    }
    for obj_id, operation in operations.items():
        blockers = []
        envelopes = [operation.use_envelope]
        if operation.opening_envelope is not None:
            envelopes.append(operation.opening_envelope)
        envelope_union = unary_union(envelopes)
        for other_id, polygon in fixed.items():
            if other_id == obj_id:
                continue
            if not vertical_intervals_overlap(operation.obj, geoms[other_id].obj):
                continue
            if envelope_union.intersection(polygon).area > EPSILON:
                blockers.append(other_id)
        inside = room.buffer(EPSILON).covers(envelope_union)
        report.operations[obj_id] = {
            "inside_shell": inside,
            "blockers": blockers,
            "passes": inside and not blockers,
        }
        if not inside:
            report.error(f"{obj_id}: operational envelope is not fully inside the shell")
        if blockers:
            report.error(f"{obj_id}: operational envelope is blocked by {', '.join(sorted(blockers))}")
        if inside and not blockers:
            report.pass_check(f"{obj_id}: operational envelope is inside the shell and unobstructed")


def _validate_clearances(project, geoms, report: ValidationReport) -> None:
    for clearance in project.clearances:
        left_id, right_id = clearance.between
        actual = geoms[left_id].polygon.distance(geoms[right_id].polygon)
        passes = actual + EPSILON >= clearance.minimum_cm
        report.clearances[clearance.id] = {
            "between": [left_id, right_id],
            "minimum_cm": clearance.minimum_cm,
            "actual_cm": round(actual, 6),
            "label": clearance.label,
            "passes": passes,
        }
        if passes:
            report.pass_check(f"{clearance.id}: {actual:g} cm clearance >= {clearance.minimum_cm:g} cm")
        else:
            report.error(f"{clearance.id}: {actual:g} cm clearance < {clearance.minimum_cm:g} cm")


def _validate_module_runs(project, report: ValidationReport) -> None:
    for run in project.module_runs:
        actual = sum(project.object(module_id).width_cm for module_id in run.modules)
        passes = nearly_equal(actual, run.target_cm)
        report.module_sums[run.id] = {
            "segment": run.segment,
            "target_cm": run.target_cm,
            "actual_cm": actual,
            "modules": run.modules,
            "passes": passes,
        }
        if passes:
            report.pass_check(f"{run.id}: module widths sum exactly to {actual:g} cm")
        else:
            report.error(f"{run.id}: module sum {actual:g} cm != {run.target_cm:g} cm")


def human_report(report: ValidationReport) -> str:
    lines = [
        f"Project: {report.project_name}",
        f"hard_pass: {str(report.hard_pass).lower()}",
        f"geometry_pass: {str(report.geometry_pass).lower()}",
        "",
        "Passed checks:",
    ]
    lines.extend(f"- {message}" for message in report.passed)
    lines.append("")
    lines.append("Warnings:")
    lines.extend(f"- {message}" for message in report.warnings)
    lines.append("")
    lines.append("Errors:")
    lines.extend(f"- {message}" for message in report.errors)
    return "\n".join(lines) + "\n"
