# Public release readiness

Last reviewed: 2026-07-22.

This is the canonical go/no-go record for the first public developer preview.
The target is a small, honestly scoped source release, not a claim of stable API
or construction suitability.

## Completed repository checks

- The current tree contains synthetic examples only.
- Full Git path history contains no PDFs, office documents, photos, private
  kitchen files, construction plans, or removed binary assets.
- Automated history searches found no Drive or Sheets URLs, site IP addresses,
  machine paths, repository credentials, private keys, or common token forms.
- A private downstream project installs the package at an exact commit and runs
  the generic validator against three substantial layouts.
- README, architecture, security, contributing, status, skill, license, and CI
  files exist in the repository.
- CI validates passing examples, refuses a failing render, tests the declared
  Python range, and builds/checks installable distributions.

Automated searches reduce risk but do not replace the repository owner's final
privacy review.

## Required before visibility changes

- [x] Repository owner approved publishing the existing Git author name and
  email; no history rewrite is required.
- [x] Name `David Front` as the MIT copyright holder in `LICENSE`.
- [x] Complete the clean-clone procedure below from the pushed release branch.
- [x] Confirm GitHub CI passes on the candidate, including Python 3.10 through
  3.14 and package installation outside the checkout.
- [x] Repository owner reviewed the public-facing material and authorized the
  release branch merge.
- [x] Merge `release/public-preview` into `main` through reviewed PR #1.
- [x] Re-run the privacy, clean-clone, package, and documentation-link audit
  against the merged `main` branch.
- [ ] Change repository visibility only after all preceding items pass.

## Immediately after visibility changes

- [ ] Enable GitHub private vulnerability reporting and verify the reporting
  language in `SECURITY.md`.
- [ ] Protect `main` against force pushes and require the CI checks supported by
  the repository plan.
- [ ] Create a `v0.1.0` GitHub prerelease with the developer-preview boundary
  and known limitations from `STATUS.md`.

## Clean-clone procedure

Run without a sibling checkout or pre-existing virtual environment:

```bash
git clone --branch main \
  https://github.com/davidf9999/geometry-validated-layout.git
cd geometry-validated-layout
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
geometry-validated-layout validate examples/complete_kitchen/project.yaml
geometry-validated-layout render examples/complete_kitchen/project.yaml \
  --output /tmp/complete.svg
! geometry-validated-layout render examples/failing_cooktop/project.yaml \
  --output /tmp/failing.svg
```

Build and inspect release archives separately:

```bash
python -m pip install build twine
python -m build
python -m twine check dist/*
tar -tf dist/*.tar.gz
unzip -l dist/*.whl
```

## Deferred until after publication

- PyPI publication.
- JSON Schema export and an `init` command.
- Hosted interactive demonstrations.
- Formal stable-API guarantees.
- A kitchen-domain package without a second independent downstream project.
