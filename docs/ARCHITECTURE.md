# Architecture and domain extensions

`geometry-validated-layout` is the domain-neutral geometry layer. It owns the
data model and deterministic behavior shared by spatial-layout applications:

- shells, segments, polygons, and wall anchoring;
- horizontal and vertical containment;
- overlap, clearance, and keep-clear checks;
- operation and use envelopes;
- exact module-run sums;
- validation-gated reports and SVG rendering.

Domain policy belongs downstream. For example, a kitchen application may add
appliance counts, plumbing restrictions, cabinet metrage, window-specific
rules, supplier schedules, and site-verification statuses while calling this
package for generic geometry.

## Repository boundary

The current intended dependency direction is:

```text
geometry-validated-layout  <-  private kitchen-layout
       generic geometry          project data and kitchen policy
```

No separate kitchen-domain repository is needed yet. Reusable kitchen policy
should first be developed and tested in a downstream package namespace. Split
it into its own repository only when all of the following are true:

1. At least two independent kitchen projects consume the same rules.
2. The rules have a stable public schema rather than references to one room,
   supplier, workbook, or document workflow.
3. The rules need releases or contributors independent of the geometry core.
4. Synthetic examples can exercise the package without private project data.

This keeps the generic core small without creating an additional repository
whose API is only speculative.

## Dependency policy

Downstream applications should install this as a Python package and import
`geometry_validated_layout`. They must not modify `sys.path` or assume the
repository is checked out in a neighboring directory.

Until the package is published, a private downstream project may pin a Git
commit. Once public releases exist, use a normal compatible version constraint
and update it deliberately.

See `STATUS.md` for the current limitations and prioritized continuation work.
