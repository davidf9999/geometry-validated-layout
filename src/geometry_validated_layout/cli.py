from __future__ import annotations

import argparse
import json
from pathlib import Path

from geometry_validated_layout.models import load_project
from geometry_validated_layout.render_svg import render_svg
from geometry_validated_layout.validation import human_report, validate_project


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="geometry-validated-layout")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="validate a layout project")
    validate_parser.add_argument("project", type=Path)
    validate_parser.add_argument("--json", dest="json_path", type=Path)

    render_parser = subparsers.add_parser("render", help="validate and render a layout project to SVG")
    render_parser.add_argument("project", type=Path)
    render_parser.add_argument("--output", "-o", type=Path, required=True)

    args = parser.parse_args(argv)
    project = load_project(args.project)
    report, _ = validate_project(project)

    if args.command == "validate":
        print(human_report(report), end="")
        if args.json_path:
            args.json_path.write_text(json.dumps(report.as_dict(), indent=2) + "\n", encoding="utf-8")
        return 0 if report.hard_pass else 1

    if not report.hard_pass:
        print(human_report(report), end="")
        print("Rendering refused because validation failed.")
        return 1
    render_svg(project, args.output)
    print(f"Rendered {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
