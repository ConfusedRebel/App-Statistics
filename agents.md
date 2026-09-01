# Agent Guide

## Project overview

This is a Spanish-language applied statistics project. Reusable statistical
functions live in `estadistica/`; runnable examples are in `ejemplos/` and
`scripts/`; the HTTP API and Textual terminal UI are in `api/`.

The API and TUI share the calculation catalog in `api/catalogo.py`. Keep that
catalog as the source of truth when adding or changing supported variables,
hypotheses, or calculation capabilities.

## Common commands

Run the application from the repository root:

```bash
./scripts/start_api.sh
```

Useful modes:

```bash
python -m api --tui-only
python -m api --api-only
python -m unittest discover -s tests -v
```

The launcher waits for Enter after an interactive exit so a terminal opened
directly with the script stays visible. Preserve that behavior and the
launcher’s exit status when modifying it.

## Layout and UI conventions

- `api/tui.py` contains the Textual application.
- Keep Variables in the left column and Hipótesis in the right column.
- Keep the central calculation selector, result, equation, and status output
  in the middle; calculation is automatic as the user types.
- The TUI lets the user select one calculation at a time, hides unrelated
  inputs from the calculation, and shows the solved result in the center
  column. All catalog fields remain visible for context.
- Keep user-facing labels and messages in Spanish unless the user requests a
  language change.
- Check the layout at both a normal terminal size and a compact size such as
  80×24.

## Change and verification guidelines

- Preserve unrelated user changes in the working tree.
- Prefer small, focused edits and use `apply_patch` for manual file changes.
- Avoid changing statistical formulas without adding or updating tests.
- After Python changes, run compilation and the unit test suite. For UI
  changes, also run a Textual smoke test or manually verify the three-column
  layout and button actions.
- The HTTP test binds to localhost; if the sandbox blocks sockets, rerun that
  test with the required local-network permission rather than changing the
  test or server solely to bypass the restriction.
