# Contributing to OptiQLab

Thanks for your interest in the project! This guide explains how to
suggest an improvement, report a bug, or submit code.

By participating, you agree to follow our
[Code of Conduct](CODE_OF_CONDUCT.md).

## Reporting a bug or suggesting an idea

- First, check that no existing [issue](../../issues) already covers it.
- Use the provided templates (bug report or feature request).
- For a bug: include the version, operating system, steps to reproduce,
  and the expected behavior.
- For a security vulnerability, **do not open a public issue**: follow
  [SECURITY.md](SECURITY.md).
- For a simple question, use [Discussions](../../discussions).

## Setting up your environment

```bash
git clone https://github.com/MathisROY/OptiQLab.git
cd OptiQLab

python3 -m venv .venv

source .venv/bin/activate   # Mac/Linux
.venv\Scripts\activate      # Windows

pip install -e ".[dev]"
```

## Submitting a change

1. Fork the repository (external contributors) or create a branch directly (maintainers).
2. Make your changes, adding tests if you change behavior.
3. Check that everything passes locally (pytest, ruff, mutmut).
   ```bash
   pytest
   ruff check
   mutmut run
   ```
4. Open a pull request against `main` and fill in the Pull Request template.

## Conventions

**Commits and Pull Request titles**: [Conventional Commits](https://www.conventionalcommits.org/) format

## License of contributions

This project is distributed under the [MPL 2.0 license](LICENSE). By
submitting a contribution, you agree that it will be released under the
same license.

New Python source files must start with the following header:

```python
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
```
