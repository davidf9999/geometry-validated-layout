# Model and current limitations

## Project model

- `shell.units`: currently `cm`.
- `shell.points`: named coordinate pairs.
- `shell.boundary`: point IDs in polygon order.
- `shell.segments`: named start/end references; set `keep_clear` for protected
  boundaries.
- `objects`: physical, gap, or bookkeeping entries. Physical objects use
  `anchor_segment` plus dimensions or an explicit `polygon_cm`.
- `parent` and `parent_relationship`: declare containment and vertical intent.
- `operation`: `approach_only` or `straight_projection` opening/use geometry.
- `module_runs`: exact sums of referenced object widths.
- `clearances`: minimum closed-footprint distance between two objects.

Use `examples/complete_kitchen/project.yaml` as the most complete synthetic
example and the `examples/failing_*` projects as failure diagnostics.

## Failure remediation

- Outside shell: change object placement or dimensions; do not alter a verified
  shell to hide the failure.
- Protected-boundary contact: add real clearance from the protected segment.
- Object overlap: move an object, correct its elevation, or declare a genuine
  typed parent relationship.
- Parent failure: correct the child footprint and vertical interval.
- Blocked operation: move the blocker or use evidence-based operation geometry.
- Clearance failure: change the proposal or explicitly change the configured
  requirement with a documented decision.
- Module-sum failure: add the missing physical module, filler, or explicit gap.

## Deliberate current limits

- No domain-specific appliance, plumbing, cabinet, or metrage rules.
- No circulation-connectivity or diagonal bottleneck engine.
- No conditional/site-verification status model.
- No hinged or corner-operation modes beyond generic straight projection.
- No 3D viewer, workbook generation, or external document integration.
- No generated JSON Schema or project-scaffolding command yet.
- No published package release; downstream private projects pin a Git commit.

Consult repository `STATUS.md` for the canonical prioritized backlog. Add new
known limitations there rather than leaving them only in a chat or code comment.
