---
name: geometry-validated-layout
description: Create, validate, render, review, or extend deterministic coordinate-based spatial layouts with geometry-validated-layout. Use for shell polygons, wall anchors, explicit footprints, parent-child containment, vertical intervals, operational envelopes, clearances, module runs, validation reports, render refusal, synthetic examples, or package CLI changes.
---

# Geometry-Validated Layout

Keep this workflow domain-neutral. Put appliance policy, room-specific rules,
commercial calculations, and private project data in downstream applications.

## Workflow

1. Read `AGENTS.md`, `STATUS.md`, and the relevant structured project file.
2. Treat measured shell coordinates as authoritative. Change a proposal rather
   than changing a shell to make it fit.
3. Represent objects and constraints in YAML or typed Python models. Do not hide
   placement coordinates in rendering code.
4. Use centimetres internally and one transform at the rendering boundary.
5. Run validation before rendering. Refuse output when a hard check fails.
6. Add focused passing and failing tests for every validation behavior change.
7. Keep public-repository examples synthetic and free of downstream private
   geometry, identifiers, documents, links, photos, and workbooks.

## Geometry Contract

- Model a shell as a boundary polygon plus named wall or protected segments.
- Give each physical object a positive height and either an anchored rectangle
  or explicit polygon.
- Classify nonphysical run entries as `gap` or `bookkeeping`.
- Type parent relationships as `supported_by`, `inset_into`, or `contained_by`.
- Check plan overlap only when vertical intervals overlap.
- Project opening and use envelopes from the closed front of operable objects.
- Measure configured clearances between closed footprints.
- Require module widths to sum exactly to each declared run target.

Read `references/model-and-limitations.md` when authoring project YAML,
diagnosing validation failures, or deciding whether behavior belongs in the
generic package.

## Hard Failures

Fail when a physical footprint leaves the shell, touches a protected boundary,
overlaps an unrelated physical object at the same elevation, violates a parent
relationship, has a blocked or out-of-shell operation envelope, misses a
clearance, or breaks a module sum.

Report passes and failures in machine-readable and human-readable forms.

## Rendering

Render only geometry that passed validation. Derive the shell, closed
footprints, child objects, protected boundaries, and operation envelopes from
the same model used by validation. Rendering is never a second source of truth.

## Verification

Run from the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
geometry-validated-layout validate examples/complete_kitchen/project.yaml
geometry-validated-layout render examples/complete_kitchen/project.yaml --output /tmp/complete.svg
geometry-validated-layout render examples/failing_cooktop/project.yaml --output /tmp/failing.svg
```

Require the tests and passing example to succeed. Require the final command to
fail with `Rendering refused because validation failed.`
