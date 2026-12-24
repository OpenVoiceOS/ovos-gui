# Run the service
<!-- agent-hint
covers: console commands, configuration keys, status checks, package installer, debug client
source: pyproject.toml, ovos_gui/__main__.py, ovos_gui/service.py, ovos_gui/tui.py
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md, adapters.md
-->

This page shows how to start the service, how to configure it and how to see that it runs.

## Commands

| Command | What it does |
| :--- | :--- |
| `ovos-gui-service` | Starts the service. `python -m ovos_gui` does the same. |
| `ovos-gui-debug-tui` | Prints the data that a GUI websocket sends. |

Neither command reads an argument. The service runs until it gets an exit signal, for example from `Ctrl+C`.

At start, the service connects to the MessageBus and waits for the connection. Then it loads each installed adapter plugin. An adapter that fails to load is logged, and the service starts without it.

## Configuration

The service reads `mycroft.conf`.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `gui.adapters.<entry point name>` | empty | The `config` dictionary of the adapter with that entry point name |
| `skills.installer.allow_pip` | off | Lets bus messages install and remove Python packages (see below) |

No key selects an adapter: the service loads each installed one. For example:

```json
{
  "gui": {
    "adapters": {
      "my-terminal-gui": {
        "colour": "green"
      }
    }
  }
}
```

The service reads no other key of the `gui` section, and it does not read `gui_websocket`. An adapter can read such keys. The connection to the MessageBus uses the `websocket` section.

## Status checks

| Send | Reply | Data of the reply |
| :--- | :--- | :--- |
| `mycroft.gui_service.is_alive` | `mycroft.gui_service.is_alive.response` | `status`: the process is alive |
| `mycroft.gui_service.is_ready` | `mycroft.gui_service.is_ready.response` | `status`: the service is ready |
| `gui.status.request` | `gui.status.request.response` | `connected`: an adapter has a client |

`connected` is true when `any_client_connected()` of at least one adapter returns true.

## Install packages from the bus

A container can run the service in its own Python environment. The package installer of [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils) lets you change that environment with a bus message.

- Send `ovos.pip.install` or `ovos.pip.uninstall` with `{"packages": ["<name>"], "service_name": "ovos_gui"}`.
- The reply is `ovos.pip.install.complete` or `ovos.pip.install.failed`. Removal has the same pair with `uninstall`.

Without `service_name`, the installer of every OVOS service on the bus acts on the request. An installer from `ovos-utils` before 0.15.0a1, or from `ovos-core` before 3.4.4a1, does not read `service_name`. It acts on the request too.

The topics `ovos.pip.install.ovos_gui` and `ovos.pip.uninstall.ovos_gui` also address this service only. From `ovos-utils` 0.15.0a1 they are deprecated, and the service logs a warning.

The service refuses each request unless `skills.installer.allow_pip` is true. Restart the service after you install an adapter, because it loads adapters only at start.

## Debug client

`ovos-gui-debug-tui` is a client of the [mycroft-gui websocket protocol](../protocol.md). It connects to host `0.0.0.0`, port `18181`, route `/gui`. It prints the active skill, the page and the session data.

The service does not serve this websocket. An adapter that serves the protocol must run for the command to show data.

---
[Home](index.md) · [Next →](display-state.md)
