# Development status

Last reviewed: 2026-07-22.

This file is the canonical continuation point for unfinished and planned work.
Update it whenever scope, architecture, or release readiness changes. Do not
leave material plans only in chat history.

## Current state

- Repository visibility: private; the reviewed public developer-preview
  candidate was merged into `main` through PR #1. The final privacy,
  clean-clone, package, and documentation audit passed on 2026-07-22.
  Visibility remains unchanged pending explicit publication authorization.
- Package and CLI: `geometry-validated-layout` version `0.1.0`.
- Python import: `geometry_validated_layout`.
- Test baseline: 10 tests, with CI coverage for Python 3.10 through 3.14.
- CI: tests, passing examples, deterministic rendering, and failing-render
  refusal run on every push and pull request.
- Complete example: `examples/complete_kitchen/` contains synthetic YAML,
  validation JSON, SVG, and usage notes.
- Integration guide: `docs/INTEGRATION.md` covers CLI, Python, adapters, service
  wrappers, and coding-agent tools.
- Downstream proof: the private `kitchen-layout` project pins this package and
  validates three real layouts through a supported conversion adapter.
- Repo-scoped Codex skill: `.agents/skills/geometry-validated-layout/`.

## Supported scope

- Shell polygons and named wall/protected segments.
- Wall-anchored rectangles and explicit polygons.
- Physical, gap, and bookkeeping roles.
- Parent containment and typed vertical relationships.
- Height-aware overlap and operation-blocker checks.
- Straight operation/use projections, clearances, and exact module sums.
- Machine/human reports and validation-gated deterministic SVG.

## Known limitations

- Operation modes are limited to `approach_only` and `straight_projection`.
- Operable objects must be wall anchored; explicit-polygon operations are not
  modeled.
- Generic validation does not cover circulation connectivity, diagonal gates,
  conditional/site-verification status, domain rules, 3D, or workbooks.
- Child rectangle inference is intentionally simple; complex children should
  use explicit polygons.
- There is no generated JSON Schema, `init` command, compatibility policy, or
  published package artifact.

## Next engineering work

1. Add schema export and field-level data-model documentation.
2. Add a project scaffolding command and generated-artifact consistency test.
3. Decide and document post-1.0 public API/versioning guarantees.
4. Add formatting/type checks when the package grows enough to justify them.
5. Generalize additional operation geometry only when a second downstream use
   case proves the abstraction.

## Deferred publication work

- Change visibility only after explicit repository-owner authorization.
- After the visibility change, enable the public-repository security settings
  and create the tagged GitHub prerelease described in
  `docs/RELEASE_READINESS.md`.
- Optional later PyPI publication; the package name was unclaimed when checked
  on 2026-07-22.
- Contributor-facing issue templates and broader compatibility testing.
- Plugin packaging for distributing the generic and kitchen workflow skills.

## Architecture decisions

- Keep the core domain-neutral.
- Do not create a kitchen-domain repository until at least two independent
  kitchen projects share a stable synthetic-data API and release needs.
- Keep reusable algorithms in the Python package. Skill scripts may orchestrate
  package commands but must not duplicate validation logic.
- Keep real kitchen geometry and document links out of this repository.
