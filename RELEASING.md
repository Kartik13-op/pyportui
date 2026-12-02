# Release and package management

## Prepare a release

1. Update `version` in `pyproject.toml` using `MAJOR.MINOR.PATCH` versioning.
2. Update release notes with user-visible changes and compatibility notes.
3. Run tests and build locally:

   ```bash
   python -m pip install -e ".[dev]" build
   python -m pytest
   python -m build
   ```

4. Push a version tag such as `v0.2.0` and create a GitHub Release for that tag.
5. Publishing workflow builds source and wheel distributions and publishes them to PyPI using trusted publishing.
6. Verify the release on PyPI, then install it in a clean environment and run a basic import check.

Do not reuse a version already published to PyPI. PyPI releases are immutable; correct a bad release with a new version.

## Configure PyPI trusted publishing

Create the project on PyPI, then add a trusted publisher with:

- Owner: this GitHub account or organization
- Repository: this repository name
- Workflow: `publish.yml`
- Environment: `pypi`

Create a GitHub environment named `pypi`. The workflow uses OIDC and does not require a long-lived PyPI token. The workflow runs after a GitHub Release is published; tags alone do not publish.

## GitHub release contents

Use the release title `pyportui X.Y.Z` and summarize changes, upgrade notes, and known limitations. Attachments are optional because the workflow publishes wheel and source archives to PyPI.
