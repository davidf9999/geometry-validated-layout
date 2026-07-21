# AGENTS.md

## Project Rules

- Read `STATUS.md` before planning package scope or continuation work.
- Treat examples as synthetic; do not copy private site geometry, PDFs, Drive links, or generated supplier workbooks into this repository.
- Validate before rendering. If validation fails, do not produce design drawings as if they passed.
- Keep the core package domain-neutral. Kitchen-specific concepts belong in a separate domain package or downstream private project.
- Use centimetres internally.
- Use deterministic code for all SVG output.
- Prefer structured YAML examples over hard-coded project data in Python.

## Verification

Run:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
geometry-validated-layout validate examples/irregular_kitchen/project.yaml
geometry-validated-layout validate examples/complete_kitchen/project.yaml
geometry-validated-layout validate examples/failing_cooktop/project.yaml
```

The failing example must fail and rendering must be refused.
