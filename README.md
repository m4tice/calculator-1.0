# Calculator

A small Python calculator library and command-line application used to learn
Python packaging, Docker, and GitHub Actions.

## Run from the repository

```powershell
python -m app.cli add 1 2
```

## Install locally

```powershell
python -m pip install -e .
calculator add 1 2
```

## Use the library

```python
from app.calculator import Calculator

calculator = Calculator()
print(calculator.multiply(4, 5))
```

## Run tests

```powershell
python -m pip install ".[dev]"
python -m pytest
```

## Self-hosted runner checks

The local runner workflow checks out the repository, then runs the Python
checks in `scripts/runner_checks.py`. The runner must have Python on its PATH
and pip installed; the workflow installs the `dev` dependencies, including Colorama,
before running the checks.
The workflow lists PVER directories under `D:\workspace\18_ENVS\PVERs` and
reports whether each contains a `workunit.db3` file directly inside it. Invalid
PVERs do not fail the step, but an inaccessible or missing parent directory
does. Update the path in the workflow if your environments are elsewhere.

## Build the package

```powershell
python -m pip install ".[dev]"
python -m build
```

The wheel and source distribution are created in `dist/`.