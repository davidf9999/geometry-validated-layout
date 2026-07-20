---
name: geometry-validated-layout-rules
description: Build, review, or extend deterministic coordinate-based layout projects that validate geometry before rendering. Use for shell polygons, wall-anchored objects, parent-child containment, operational envelopes, module runs, clearances, reports, examples, or CLI workflows in geometry-validated-layout.
---

# Validated Layout Rules

This skill is for reusable geometry-first layout workflows. It is not a
kitchen-design skill and must stay domain-neutral.

## Core Contract

1. Keep the measured shell authoritative. Do not alter shell coordinates to make
   a proposal fit.
2. Represent every placed object and every constraint in structured data. Do not
   hide coordinates in rendering code.
3. Use centimetres internally.
4. Derive validation geometry and SVG output from the same coordinates and one
   transform.
5. Validate before rendering. If a hard validation check fails, refuse render.
6. Keep examples synthetic. Do not copy private site geometry, addresses, PDFs,
   Drive links, Sheets IDs, supplier documents, photos, or generated workbooks.

## Generic Geometry Concepts

Use these domain-neutral concepts:

- `shell`: a boundary polygon plus named segments.
- `segment`: a wall or open/protected boundary. A `keep_clear` segment must not
  be touched by object footprints.
- `object`: a physical or bookkeeping item with explicit width, depth, height,
  elevation, and either a wall/segment anchor or a polygon.
- `parent`: a relationship such as `supported_by`, `inset_into`, or
  `contained_by`.
- `operation`: an opening/use envelope projected from the closed front.
- `clearance`: a measured minimum distance between closed footprints.
- `module_run`: a declared list of object widths that must sum exactly to a
  target segment/run length.

Kitchen-specific appliance counts, plumbing bans, metrage, cabinet supplier
rules, and workbooks belong in a downstream domain package or private project.

## Validation Rules

Hard-fail when:

- a physical footprint leaves the shell;
- a physical footprint touches a `keep_clear` boundary;
- two physical objects overlap while their vertical intervals overlap, unless
  one is an ancestor of the other;
- a child footprint is not contained by its parent;
- a child vertical interval is incompatible with its parent relationship;
- an operation envelope leaves the shell or intersects another fixed object;
- a clearance is below its declared minimum;
- a module run does not sum exactly to its declared target.

Report every pass and failure in both machine-readable and human-readable form.

## Rendering

Render SVG deterministically from validated geometry. Show:

- the shell;
- keep-clear boundaries;
- closed footprints;
- child/contained objects with distinguishable styling;
- opening and use envelopes with distinct translucent dashed styles;
- object IDs.

Rendering is a view of validated data, not an independent source of truth.

## Example Policy

The public-candidate repository should demonstrate:

- one passing synthetic irregular layout;
- one deliberate failing layout;
- render refusal for failing layouts;
- tests that assert both success and failure behavior.

Do not use the private kitchen project as a public example.

## Verification

Run from the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
geometry-validated-layout validate examples/irregular_kitchen/project.yaml
geometry-validated-layout render examples/irregular_kitchen/project.yaml --output /tmp/irregular_kitchen.svg
geometry-validated-layout render examples/failing_cooktop/project.yaml --output /tmp/failing.svg
```

The final command must fail and print `Rendering refused because validation
failed.`
