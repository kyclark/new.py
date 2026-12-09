# Releasing new-py

new-py is published to PyPI as [`new-py`](https://pypi.org/project/new-py/);
users install it with `uv tool install new-py` and run `new.py`.

PyPI changes only when a `vX.Y.Z` tag is pushed. Commits to `main` run the
tests (`.github/workflows/ci.yml`) but publish nothing, and installed
copies do not update themselves (`uv tool upgrade new-py`).

## Release steps

1. Make sure CI passes on `main` (https://github.com/kyclark/new.py/actions)
   and `make test lint` passes locally.
2. Bump `version` in `pyproject.toml` (e.g., `0.1.6`) and run `uv lock`
   so `uv.lock` matches.
3. Commit, tag, and push:
   ```
   git commit -am "Bump version to 0.1.6"
   git tag -a v0.1.6 -m "Release new-py version 0.1.6"
   git push origin main v0.1.6
   ```
4. The tag runs `.github/workflows/pypi.yml`, which:
   - checks that the tag matches the `pyproject.toml` version
     (`.github/check-version.sh`; run it yourself before tagging),
   - runs the full CI tests and linters,
   - builds the wheel and sdist with `uv build`,
   - uploads to PyPI only if all of the above passed.
5. Check https://pypi.org/project/new-py/ for the new version.

## If something goes wrong

- **A version can never be re-uploaded to PyPI**, even after deleting it.
  Fix the problem and release the next version. A broken release can be
  "yanked" on pypi.org so that pip skips it unless pinned.
- **The upload fails with an authentication error**: the workflow uses
  PyPI trusted publishing (no token). On pypi.org, new-py → Settings →
  Publishing must list owner `kyclark`, repository `new.py`, workflow
  `pypi.yml`, environment `pypi`. Renaming the workflow file breaks this.
- **macOS jobs cancelled for "capacity constraints"**: GitHub had no
  macOS runner free. Re-run the failed jobs: `gh run rerun <run-id> --failed`.
