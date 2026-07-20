from __future__ import annotations

from pathlib import Path

from shapely.geometry import Polygon

from geometry_validated_layout.geometry import geometry_objects, operational_geometries, shell_polygon
from geometry_validated_layout.models import LayoutProject


def _points_attr(points: list[tuple[float, float]], minx: float, maxy: float, scale: float, margin: float) -> str:
    return " ".join(
        f"{(x - minx) * scale + margin:.2f},{(maxy - y) * scale + margin:.2f}"
        for x, y in points
    )


def _polygon_points(polygon: Polygon) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y in list(polygon.exterior.coords)[:-1]]


def render_svg(project: LayoutProject, output_path: Path) -> None:
    room = shell_polygon(project.shell)
    geoms = geometry_objects(project)
    operations = operational_geometries(project, geoms)
    minx, miny, maxx, maxy = room.bounds
    margin = 28
    scale = 2.0
    width = (maxx - minx) * scale + margin * 2
    height = (maxy - miny) * scale + margin * 2

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width:.2f} {height:.2f}" width="{width:.0f}" height="{height:.0f}">',
        "<style>",
        ".shell{fill:#f7f7f2;stroke:#172126;stroke-width:2}",
        ".obj{fill:#b7d7c5;stroke:#315b4b;stroke-width:1.5}",
        ".child{fill:#d7b76a;stroke:#7c5d14;stroke-width:1.2}",
        ".use{fill:#68b6cf;fill-opacity:.16;stroke:#0d536f;stroke-width:1;stroke-dasharray:5 4}",
        ".open{fill:#d56b5f;fill-opacity:.16;stroke:#8b1e16;stroke-width:1;stroke-dasharray:2 3}",
        ".keep{stroke:#8b1e16;stroke-width:3;stroke-dasharray:8 5}",
        ".txt{font:12px Arial,sans-serif;fill:#172126}",
        "</style>",
        f'<polygon class="shell" points="{_points_attr(_polygon_points(room), minx, maxy, scale, margin)}"/>',
    ]

    for segment in project.shell.segments:
        if not segment.keep_clear:
            continue
        p1 = project.shell.points[segment.start]
        p2 = project.shell.points[segment.end]
        lines.append(
            f'<line class="keep" x1="{(p1[0]-minx)*scale+margin:.2f}" y1="{(maxy-p1[1])*scale+margin:.2f}" '
            f'x2="{(p2[0]-minx)*scale+margin:.2f}" y2="{(maxy-p2[1])*scale+margin:.2f}"/>'
        )

    for obj_id, operation in operations.items():
        if operation.use_envelope is not None:
            lines.append(
                f'<polygon class="use" points="{_points_attr(_polygon_points(operation.use_envelope), minx, maxy, scale, margin)}"/>'
            )
        if operation.opening_envelope is not None:
            lines.append(
                f'<polygon class="open" points="{_points_attr(_polygon_points(operation.opening_envelope), minx, maxy, scale, margin)}"/>'
            )

    for obj_id, geom in geoms.items():
        cls = "child" if geom.obj.parent else "obj"
        points = _points_attr(_polygon_points(geom.polygon), minx, maxy, scale, margin)
        centroid = geom.polygon.centroid
        lines.append(f'<polygon class="{cls}" points="{points}"/>')
        lines.append(
            f'<text class="txt" x="{(centroid.x-minx)*scale+margin:.2f}" '
            f'y="{(maxy-centroid.y)*scale+margin:.2f}" text-anchor="middle">{obj_id}</text>'
        )

    lines.append("</svg>")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
