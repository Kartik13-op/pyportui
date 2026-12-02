# Contributing

## Set up

Use Python 3.9 or newer and install the project with its development tools:

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

For a local package build, install `build` and run `python -m build`. pywebview may need a platform-specific GUI runtime; check its installation guide before opening a window.

## Changes

- Open an issue for a larger feature before investing in implementation.
- Add or update tests for behavior changes.
- Keep HTML/JavaScript bridge calls limited to explicitly registered Python functions.
- Run pytest and build the distribution before opening a pull request.
- Describe user-visible changes and any platform limitations in the pull request.

## Releases

Maintainers should follow [RELEASING.md](RELEASING.md). PyPI publishing runs only for a published GitHub Release.
