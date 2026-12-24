# AGENTS.md

`ovos-gui` is the OVOS service that keeps the display state and gives each display request to the installed `opm.gui_adapter` plugins. It draws nothing and runs no display server. Code for one platform goes into an adapter plugin.

## Map

| Path | Holds |
| :--- | :--- |
| `ovos_gui/__main__.py` | `ovos-gui-service` entry point and its hooks |
| `ovos_gui/service.py` | `GUIService`: bus client, adapter loading, package installer |
| `ovos_gui/namespace.py` | `NamespaceManager`: stacks, sessions, timers, bus handlers, adapter calls |
| `ovos_gui/gui1.py` | Template names, old page name aliases, status topic tables |
| `ovos_gui/page_dispatch.py` | Hook selection, `index`, `page_count`, old hook signatures |
| `ovos_gui/page_focus.py` | `gui.page.focus` |
| `ovos_gui/message_types.py` | `GUIMessageType` enum |
| `ovos_gui/tui.py` | `ovos-gui-debug-tui`, a client of the mycroft-gui websocket |
| `test/unittests/` | Unit tests |
| `test/end2end/` | Tests with a real `NamespaceManager`, fake bus and adapters |
| `protocol.md` | The mycroft-gui websocket protocol. An adapter serves it, not this service |
| `docs/` | User and adapter pages, with `docs/check_examples.py` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest --cov=ovos_gui --cov-report xml test/unittests
.venv/bin/pytest test/
uvx ruff check .
python3 docs/check_examples.py
```

- `.github/workflows/unit_tests.yml` runs `test/unittests` on pull requests to `dev` and on pushes to `dev` and `master`.
- `.github/workflows/build_tests.yml` builds the package, installs it with the `test` extra and runs `test/`.
- `.github/workflows/coverage.yml` runs `test/unittests` on pushes to `dev`.
- `.github/workflows/lint.yml` runs ruff and actionlint through `OpenVoiceOS/gh-automations`, which pins both versions. A ruff finding does not fail the job. An actionlint finding in a workflow file fails it.

## Rules

- `test/unittests/test_workflow_ci.py` checks two workflow rules. `build_tests.yml` and `unit_tests.yml` run on pushes to `dev`. `coverage.yml` runs `uv venv` before `uv pip install`, and runs pytest with `uv run --no-sync`.
- Release automation writes `ovos_gui/version.py` and `CHANGELOG.md`. Do not edit them.
- `docs/check_examples.py` compares the topics, template names, aliases, hooks, commands, configuration key, status checks and debug client address in the pages with the source. No workflow runs it, so run it when you change these in the code.
