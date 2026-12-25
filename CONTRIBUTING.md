# Contributing

Thank you for considering a contribution.

1. Install the development dependencies: `pip install -e ".[dev]"`.
2. Keep changes small and focused. Public functions and classes need docstrings and type hints.
3. Add tests for every algorithm change. Tests must run offline and use fixed seeds.
4. Before opening a pull request, run `ruff check .`, `ruff format --check .`, `mypy src`
   and `pytest -q`.
