# ovos-gui
<!-- agent-hint
covers: what the service does, install, start, one bus example, links into docs/
source: pyproject.toml, ovos_gui/__main__.py, ovos_gui/service.py, ovos_gui/namespace.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) service keeps the display state of an assistant. A skill or an application says what to show. The service keeps one stack of namespaces for each session. A namespace holds the pages and the data of one skill or application. The service gives each request to the installed GUI adapter plugins. The service draws nothing and runs no display server.

## Install

```bash
uv pip install --prerelease=allow ovos-gui
```

Only prereleases of `ovos-gui` load GUI adapter plugins. The newest stable release has its own websocket server, and these pages do not describe it.

A screen needs an adapter plugin, and this package contains none. The Qt adapter, [ovos-legacy-mycroft-gui-plugin](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin), has no release on PyPI. For this reason, do not install the `gui` extra, which names that package. Without an adapter the service runs and shows nothing.

## Start

The service needs a running OVOS MessageBus.

```bash
ovos-gui-service
```

The command takes no options. Without an adapter, the log holds this text:

```text
No GUI adapters installed; running headless.
```

The log holds `GUI Service Ready` when the service accepts requests.

## Example

This program sets the data of a text page and shows the page for 10 seconds.

```python
from ovos_bus_client import Message, MessageBusClient

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait()

context = {"skill_id": "my-app.example"}
bus.emit(Message("gui.value.set", {"title": "Greeting", "text": "Hello"}, context))
bus.emit(Message("gui.page.show", {"page_names": ["SYSTEM_text"], "persist": 10}, context))
bus.close()
```

The log of the service then holds this text:

```text
Namespace 'my-app.example' persistent=False duration=10s
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Run the service](docs/running.md) | Configuration keys, status checks and the debug client |
| [Display state](docs/display-state.md) | Namespaces, sessions, templates and persistence |
| [Bus messages](docs/bus-messages.md) | Each message that the service reads and sends |
| [Write an adapter](docs/adapters.md) | The hooks that the service calls, with an example plugin |
| [OVOS technical manual: GUI service](https://openvoiceos.github.io/beta-technical-manual/gui-service/) | The service in OpenVoiceOS, in the stable release and in the prereleases |

## Related projects

- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) holds the adapter base class and the adapter loader.
- [ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client) is a Python library that sends display requests to this service.
- [OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md) is the specification of the display subsystem.

## License

This project uses the [Apache License 2.0](LICENSE.md).
