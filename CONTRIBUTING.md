# Contributing

Bug reports and focused changes are welcome during the developer-preview phase.
Open an issue before undertaking a broad API or schema redesign so the intended
domain-neutral boundary can be agreed first.

Before proposing changes:

- keep project examples synthetic;
- add or update tests for validation behavior;
- avoid domain-specific rules in `geometry_validated_layout`;
- keep rendering deterministic and derived from the same coordinates used for
  validation;
- document breaking model or CLI changes explicitly.

Run the required checks from the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
geometry-validated-layout validate examples/complete_kitchen/project.yaml
geometry-validated-layout render examples/complete_kitchen/project.yaml --output /tmp/complete.svg
```

Also confirm that rendering `examples/failing_cooktop/project.yaml` is refused.
