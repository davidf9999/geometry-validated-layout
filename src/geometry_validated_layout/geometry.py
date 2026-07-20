from __future__ import annotations

from dataclasses import dataclass
from math import isclose

from shapely.geometry import LineString, Polygon

from geometry_validated_layout.models import LayoutObject, LayoutProject, OperationMode, Shell

EPSILON = 1e-7


@dataclass(frozen=True)
class GeometryObject:
    obj: LayoutObject
    polygon: Polygon


@dataclass(frozen=True)
class OperationalGeometry:
    obj: LayoutObject
    opening_envelope: Polygon | None
    use_envelope: Polygon


def shell_polygon(shell: Shell) -> Polygon:
    return Polygon(shell.boundary_points())


def segment_line(shell: Shell, segment_id: str) -> LineString:
    segment = shell.segment(segment_id)
    return LineString([shell.points[segment.start], shell.points[segment.end]])


def segment_vectors(shell: Shell, segment_id: str) -> tuple[tuple[float, float], tuple[float, float]]:
    segment = shell.segment(segment_id)
    start = shell.points[segment.start]
    end = shell.points[segment.end]
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = (dx * dx + dy * dy) ** 0.5
    if length <= EPSILON:
        raise ValueError(f"{segment_id}: segment has zero length")
    along = (dx / length, dy / length)
    inward = (-along[1], along[0])
    return along, inward


def anchored_rectangle(
    shell: Shell,
    segment_id: str,
    offset_cm: float,
    width_cm: float,
    depth_cm: float,
    wall_setback_cm: float = 0,
) -> Polygon:
    segment = shell.segment(segment_id)
    start = shell.points[segment.start]
    along, inward = segment_vectors(shell, segment_id)
    a = (
        start[0] + along[0] * offset_cm + inward[0] * wall_setback_cm,
        start[1] + along[1] * offset_cm + inward[1] * wall_setback_cm,
    )
    b = (a[0] + along[0] * width_cm, a[1] + along[1] * width_cm)
    c = (b[0] + inward[0] * depth_cm, b[1] + inward[1] * depth_cm)
    d = (a[0] + inward[0] * depth_cm, a[1] + inward[1] * depth_cm)
    return Polygon([a, b, c, d])


def child_rectangle(parent: Polygon, obj: LayoutObject) -> Polygon:
    if obj.inset_from_left_cm is None or obj.inset_from_front_cm is None:
        raise ValueError(f"{obj.id}: child object requires left and front insets")
    if obj.depth_cm is None:
        raise ValueError(f"{obj.id}: child object requires depth_cm")
    minx, miny, maxx, maxy = parent.bounds
    if (maxx - minx) >= (maxy - miny):
        x0 = minx + obj.inset_from_left_cm
        y0 = miny + obj.inset_from_front_cm
        return Polygon([
            (x0, y0),
            (x0 + obj.width_cm, y0),
            (x0 + obj.width_cm, y0 + obj.depth_cm),
            (x0, y0 + obj.depth_cm),
        ])
    x0 = minx + obj.inset_from_front_cm
    y0 = miny + obj.inset_from_left_cm
    return Polygon([
        (x0, y0),
        (x0 + obj.depth_cm, y0),
        (x0 + obj.depth_cm, y0 + obj.width_cm),
        (x0, y0 + obj.width_cm),
    ])


def geometry_objects(project: LayoutProject) -> dict[str, GeometryObject]:
    result: dict[str, GeometryObject] = {}
    for obj in project.objects:
        if not obj.is_physical:
            continue
        if obj.polygon_cm is not None:
            polygon = Polygon(obj.polygon_cm)
        elif obj.parent:
            parent = result[obj.parent].polygon
            polygon = child_rectangle(parent, obj)
        else:
            if obj.anchor_segment is None or obj.offset_cm is None or obj.depth_cm is None:
                raise ValueError(f"{obj.id}: anchored object requires segment, offset, and depth")
            polygon = anchored_rectangle(
                project.shell,
                obj.anchor_segment,
                obj.offset_cm,
                obj.width_cm,
                obj.depth_cm,
                obj.wall_setback_cm,
            )
        if not polygon.is_valid or polygon.area <= EPSILON:
            raise ValueError(f"{obj.id}: footprint polygon is invalid")
        result[obj.id] = GeometryObject(obj=obj, polygon=polygon)
    return result


def front_projection(
    shell: Shell,
    segment_id: str,
    offset_cm: float,
    width_cm: float,
    closed_depth_cm: float,
    projection_cm: float,
) -> Polygon:
    segment = shell.segment(segment_id)
    start = shell.points[segment.start]
    along, inward = segment_vectors(shell, segment_id)
    a = (
        start[0] + along[0] * offset_cm + inward[0] * closed_depth_cm,
        start[1] + along[1] * offset_cm + inward[1] * closed_depth_cm,
    )
    b = (a[0] + along[0] * width_cm, a[1] + along[1] * width_cm)
    c = (b[0] + inward[0] * projection_cm, b[1] + inward[1] * projection_cm)
    d = (a[0] + inward[0] * projection_cm, a[1] + inward[1] * projection_cm)
    return Polygon([a, b, c, d])


def operational_geometries(
    project: LayoutProject,
    geoms: dict[str, GeometryObject] | None = None,
) -> dict[str, OperationalGeometry]:
    closed = geoms if geoms is not None else geometry_objects(project)
    result: dict[str, OperationalGeometry] = {}
    for obj in project.objects:
        if obj.operation is None:
            continue
        if obj.id not in closed:
            raise ValueError(f"{obj.id}: operable object requires a closed footprint")
        if obj.anchor_segment is None or obj.offset_cm is None or obj.depth_cm is None:
            raise ValueError(f"{obj.id}: operable object requires segment, offset, and depth")
        op = obj.operation
        width = op.front_width_cm or obj.width_cm
        if op.front_offset_within_item_cm + width > obj.width_cm + EPSILON:
            raise ValueError(f"{obj.id}: operation front span exceeds object width")
        if op.mode is OperationMode.approach_only:
            opening = None
        else:
            opening = front_projection(
                project.shell,
                obj.anchor_segment,
                obj.offset_cm + op.front_offset_within_item_cm,
                width,
                obj.depth_cm + obj.wall_setback_cm,
                op.opening_depth_cm,
            )
        use = front_projection(
            project.shell,
            obj.anchor_segment,
            obj.offset_cm + op.front_offset_within_item_cm,
            width,
            obj.depth_cm + obj.wall_setback_cm,
            op.use_depth_cm,
        )
        result[obj.id] = OperationalGeometry(obj=obj, opening_envelope=opening, use_envelope=use)
    return result


def elevation_interval(obj: LayoutObject) -> tuple[float, float]:
    height = obj.height_cm or 0
    return obj.elevation_bottom_cm, obj.elevation_bottom_cm + height


def vertical_intervals_overlap(left: LayoutObject, right: LayoutObject) -> bool:
    left_bottom, left_top = elevation_interval(left)
    right_bottom, right_top = elevation_interval(right)
    return min(left_top, right_top) - max(left_bottom, right_bottom) > EPSILON


def nearly_equal(left: float, right: float) -> bool:
    return isclose(left, right, abs_tol=EPSILON)
