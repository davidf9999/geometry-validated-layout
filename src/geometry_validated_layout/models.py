from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator


Point = tuple[float, float]


class Segment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    start: str
    end: str
    kind: str = "wall"
    wall: bool = True
    keep_clear: bool = False
    length_cm: float | None = Field(default=None, gt=0)


class Shell(BaseModel):
    model_config = ConfigDict(extra="forbid")

    units: Literal["cm"] = "cm"
    points: dict[str, Point]
    boundary: list[str]
    segments: list[Segment]

    @model_validator(mode="before")
    @classmethod
    def coerce_points(cls, data: Any) -> Any:
        if isinstance(data, dict):
            data = dict(data)
            data["points"] = {
                name: tuple(value) for name, value in data.get("points", {}).items()
            }
        return data

    @model_validator(mode="after")
    def boundary_points_exist(self) -> "Shell":
        missing = [point_id for point_id in self.boundary if point_id not in self.points]
        if missing:
            raise ValueError("boundary references missing points: " + ", ".join(missing))
        for segment in self.segments:
            if segment.start not in self.points or segment.end not in self.points:
                raise ValueError(f"{segment.id}: segment references a missing point")
        return self

    def segment(self, segment_id: str) -> Segment:
        for segment in self.segments:
            if segment.id == segment_id:
                return segment
        raise KeyError(segment_id)

    def boundary_points(self) -> list[Point]:
        return [self.points[point_id] for point_id in self.boundary]


class GeometryRole(str, Enum):
    physical = "physical"
    bookkeeping = "bookkeeping"
    gap = "gap"


class ParentRelationship(str, Enum):
    supported_by = "supported_by"
    inset_into = "inset_into"
    contained_by = "contained_by"


class OperationMode(str, Enum):
    approach_only = "approach_only"
    straight_projection = "straight_projection"


class Operation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: OperationMode
    opening_depth_cm: float = Field(ge=0)
    use_depth_cm: float = Field(gt=0)
    front_offset_within_item_cm: float = Field(default=0, ge=0)
    front_width_cm: float | None = Field(default=None, gt=0)
    approximation: str

    @model_validator(mode="after")
    def use_depth_covers_opening(self) -> "Operation":
        if self.use_depth_cm < self.opening_depth_cm:
            raise ValueError("use_depth_cm must be at least opening_depth_cm")
        if self.mode is OperationMode.approach_only and self.opening_depth_cm != 0:
            raise ValueError("approach-only operation requires zero opening depth")
        return self


class LayoutObject(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    label: str | None = None
    kind: str
    role: GeometryRole = GeometryRole.physical
    anchor_segment: str | None = None
    offset_cm: float | None = Field(default=None, ge=0)
    width_cm: float = Field(gt=0)
    depth_cm: float | None = Field(default=None, ge=0)
    height_cm: float | None = Field(default=None, gt=0)
    elevation_bottom_cm: float = Field(default=0, ge=0)
    wall_setback_cm: float = Field(default=0, ge=0)
    polygon_cm: list[Point] | None = Field(default=None, min_length=3)
    parent: str | None = None
    parent_relationship: ParentRelationship | None = None
    inset_from_left_cm: float | None = Field(default=None, ge=0)
    inset_from_front_cm: float | None = Field(default=None, ge=0)
    operation: Operation | None = None

    @model_validator(mode="before")
    @classmethod
    def coerce_polygon(cls, data: Any) -> Any:
        if isinstance(data, dict) and isinstance(data.get("polygon_cm"), list):
            data = dict(data)
            data["polygon_cm"] = [tuple(point) for point in data["polygon_cm"]]
        return data

    @model_validator(mode="after")
    def role_and_relationships_are_valid(self) -> "LayoutObject":
        if self.role is GeometryRole.physical:
            if self.depth_cm is None and self.polygon_cm is None:
                raise ValueError(f"{self.id}: physical objects require depth_cm or polygon_cm")
            if self.height_cm is None:
                raise ValueError(f"{self.id}: physical objects require height_cm")
        if self.role is GeometryRole.gap and self.kind != "gap":
            raise ValueError(f"{self.id}: gap role requires kind=gap")
        if self.parent is None and self.parent_relationship is not None:
            raise ValueError(f"{self.id}: parent_relationship requires parent")
        if self.parent is not None and self.parent_relationship is None:
            raise ValueError(f"{self.id}: parent requires parent_relationship")
        return self

    @property
    def is_physical(self) -> bool:
        return self.role is GeometryRole.physical


class ModuleRun(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    segment: str
    target_cm: float = Field(gt=0)
    modules: list[str]


class ClearanceCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    between: tuple[str, str]
    minimum_cm: float = Field(gt=0)
    label: str


class LayoutProject(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    assumptions: dict[str, Any] = Field(default_factory=dict)
    shell: Shell
    objects: list[LayoutObject]
    module_runs: list[ModuleRun] = Field(default_factory=list)
    clearances: list[ClearanceCheck] = Field(default_factory=list)

    @model_validator(mode="after")
    def object_references_are_valid(self) -> "LayoutProject":
        object_ids = [obj.id for obj in self.objects]
        duplicates = sorted(obj_id for obj_id in set(object_ids) if object_ids.count(obj_id) > 1)
        if duplicates:
            raise ValueError("object IDs must be unique: " + ", ".join(duplicates))
        object_set = set(object_ids)
        for obj in self.objects:
            if obj.parent is not None and obj.parent not in object_set:
                raise ValueError(f"{obj.id}: parent object does not exist")

        parents = {obj.id: obj.parent for obj in self.objects if obj.parent is not None}
        for obj_id in object_ids:
            path: list[str] = []
            positions: dict[str, int] = {}
            current = obj_id
            while current in parents:
                if current in positions:
                    cycle = path[positions[current]:] + [current]
                    raise ValueError(
                        "parent relationships contain a cycle: " + " -> ".join(cycle)
                    )
                positions[current] = len(path)
                path.append(current)
                current = parents[current]

        for run in self.module_runs:
            missing = [module_id for module_id in run.modules if module_id not in object_set]
            if missing:
                raise ValueError(f"{run.id}: module run references missing objects: {', '.join(missing)}")
        for clearance in self.clearances:
            missing = [obj_id for obj_id in clearance.between if obj_id not in object_set]
            if missing:
                raise ValueError(f"{clearance.id}: clearance references missing objects: {', '.join(missing)}")
        return self

    def object(self, object_id: str) -> LayoutObject:
        for obj in self.objects:
            if obj.id == object_id:
                return obj
        raise KeyError(object_id)


def load_project(path: Path) -> LayoutProject:
    return LayoutProject.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
