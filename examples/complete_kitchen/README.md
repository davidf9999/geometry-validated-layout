# Complete synthetic kitchen example

This fictional project demonstrates how a downstream kitchen application can
use the domain-neutral geometry package. Appliance names are opaque object
`kind` values to the core; no kitchen policy is implemented here.

The example exercises:

- five wall/opening segments around one measured shell;
- three independently checked module runs;
- wall-anchored and explicit-polygon objects;
- lower and upper objects sharing plan area at separate elevations;
- `supported_by`, `inset_into`, and `contained_by` relationships;
- opening and human-use projections on three walls;
- a protected open boundary;
- closed-footprint clearance checks;
- deterministic validation-gated SVG output.

Run:

```bash
geometry-validated-layout validate examples/complete_kitchen/project.yaml \
  --json examples/complete_kitchen/validation.json
geometry-validated-layout render examples/complete_kitchen/project.yaml \
  --output examples/complete_kitchen/plan.svg
```

Both generated artifacts are checked in so the complete input, machine report,
and inspectable drawing can be reviewed without executing the project first.
