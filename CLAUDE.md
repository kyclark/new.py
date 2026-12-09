# new-py

`new.py` writes a new argparse-based Python program from a template.
All code is in `src/new_py/main.py`; `__init__.py` only re-exports it.
The generated program, test, and Makefile are the `PROGRAM`, `TEST`, and
`MAKEFILE` templates there (`string.Template`, so `$name` placeholders and
no brace escaping).

## Development

- `make test` (`uv run pytest -xv`) and `make lint` (flake8 and pylint).
  CI runs both on Python 3.10–3.14, so keep the code 3.10-compatible.
- The tests run `new.py`, then the program it generated and that
  program's own generated tests. When changing a template, also check
  that a generated program passes flake8 and pylint.

## Releases

Read `RELEASING.md` before changing the version, tags, or
`.github/workflows/`. Pushing a `vX.Y.Z` tag publishes to PyPI
immediately, and PyPI never allows a version to be re-uploaded, so do not
push tags or publish without the user's explicit go-ahead. The version
lives only in `pyproject.toml`.
