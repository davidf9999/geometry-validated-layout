# Integration guide

`geometry-validated-layout` is a Python package and command-line tool. It is not
a browser library, CAD file parser, or hosted service. Integrating applications
provide structured layout data and decide how domain policy, storage, editing,
and final presentation work around the generic validation boundary.

Version 0.1.0 is a developer preview. Prefer the CLI when a stable process
boundary matters. Pin an exact release or commit and review upgrades
deliberately.

## Install from Git

After the first public tag, install the source release directly:

```bash
pip install \
  "geometry-validated-layout @ git+https://github.com/davidf9999/geometry-validated-layout.git@v0.1.0"
```

The equivalent `pyproject.toml` dependency is:

```toml
dependencies = [
  "geometry-validated-layout @ git+https://github.com/davidf9999/geometry-validated-layout.git@v0.1.0",
]
```

PyPI publication is intentionally deferred. Until a tag exists, use an exact
reviewed commit instead of a moving branch.

## Choose an Integration Boundary

| Situation | Recommended boundary |
| --- | --- |
| Shell, CI, Node, Java, Ruby, or another language | CLI subprocess |
| New Python backend using the generic schema | `LayoutProject` and `validate_project` |
| Existing CAD, configurator, or domain application | Explicit adapter into `LayoutProject` |
| Browser or mobile application | Python HTTP service or background worker |
| Coding agent | Tool wrapper that validates before allowing render |

## CLI and Subprocess Integration

Write a YAML project and invoke validation:

```bash
geometry-validated-layout validate project.yaml --json validation.json
```

The command writes a human-readable report to standard output. With `--json`,
it also writes a structured report containing:

- `hard_pass` and `geometry_pass`;
- passed checks, warnings, and errors;
- module-run sums;
- measured clearances;
- operation-envelope blockers.

Exit code `0` means hard validation passed. A hard validation failure returns
`1`; malformed input also exits nonzero. Treat any nonzero result as a refusal,
then read the report or process error before changing the proposal.

Rendering repeats validation and creates no SVG after a hard failure:

```bash
geometry-validated-layout render project.yaml --output plan.svg
```

An application calling the CLI should use an argument array rather than a shell
string and should write each request to an isolated working directory.

## Direct Python Integration

Construct the typed model from an application payload and inspect the report:

```python
from geometry_validated_layout import LayoutProject, validate_project


def validate_payload(payload: dict) -> dict:
    project = LayoutProject.model_validate(payload)
    report, geometry = validate_project(project)
    return {
        "report": report.as_dict(),
        "geometry_available": bool(geometry),
    }
```

To produce the package's deterministic diagnostic SVG after a pass:

```python
from pathlib import Path

from geometry_validated_layout.render_svg import render_svg

report, _ = validate_project(project)
if not report.hard_pass:
    raise ValueError(report.as_dict())

render_svg(project, Path("plan.svg"))
```

The CLI is the preferred compatibility boundary for 0.1.x. Direct imports are
useful, but Python API compatibility is not guaranteed before 1.0.

## Adapting an Existing Application

Do not replace a mature application's domain model merely to use this package.
Add an adapter that exports the generic subset:

```text
existing domain objects
        |
        | explicit, tested conversion
        v
LayoutProject
        |
        +--> validate_project() --> machine/human report
        |
        +--> render_svg() only when the generic diagnostic drawing is useful
```

Map the following explicitly:

- authoritative shell points, boundary order, and protected segments;
- closed object footprints or wall anchors in centimetres;
- elevation bottoms and heights;
- typed parent relationships;
- operation and use depths that fit the supported generic modes;
- required object-to-object clearances;
- exact module-run memberships and targets;
- assumptions and conversion limitations.

Keep domain rules downstream. Appliance counts, plumbing restrictions, local
codes, pricing, product installation instructions, site verification, and
commercial reports do not belong in the generic model.

The adapter should have regression tests proving that known passing and failing
domain projects produce the expected generic result. `kitchen-layout` uses this
pattern to run generic validation alongside its authoritative kitchen-specific
validator.

## HTTP Service Wrapper

A browser or mobile application can call a small Python service. For example,
with FastAPI supplied by the host application:

```python
from fastapi import FastAPI

from geometry_validated_layout import LayoutProject, validate_project

app = FastAPI()


@app.post("/validate-layout")
def validate_layout(project: LayoutProject) -> dict:
    report, _ = validate_project(project)
    return report.as_dict()
```

Keep authentication, request-size limits, rate limiting, persistence, and
tenant isolation in the host service. A geometrically invalid proposal is a
successful validation request with `hard_pass: false`, not a server failure.

## Coding-Agent Tool

Expose validation and rendering as separate tools. The render tool must call
validation again rather than trusting a previous agent statement.

```python
from geometry_validated_layout import LayoutProject, validate_project


def validate_layout_tool(arguments: dict) -> dict:
    project = LayoutProject.model_validate(arguments["project"])
    report, _ = validate_project(project)
    return report.as_dict()
```

At runtime, frameworks that accept JSON Schema can derive the current model
schema with `LayoutProject.model_json_schema()`. A checked-in, versioned schema
artifact is planned but is not part of 0.1.0.

An agent workflow should:

1. Preserve the authoritative shell.
2. Propose changes only in structured layout data.
3. Run validation and inspect specific errors.
4. Amend the proposal rather than weakening constraints.
5. Render only after `hard_pass` is true.

## CAD and Geometry Frameworks

The package does not parse IFC, DXF, SVG, or proprietary CAD files. Integrators
must convert those formats into shell points, polygons, vertical intervals, and
relationships. Keep source-object IDs in the generic object IDs so validation
errors can be mapped back to the originating application.

The returned Shapely-backed geometry is useful inside Python, but it is not a
stable serialization contract. Cross-language applications should depend on the
input project format and JSON validation report instead.

## Current Limits

Before integrating, review `STATUS.md` and
`.agents/skills/geometry-validated-layout/references/model-and-limitations.md`.
In particular, 0.1.0 does not provide circulation connectivity, domain rules,
3D rendering, workbooks, site-verification status, or complex hinged-operation
geometry.
