# Write an adapter
<!-- agent-hint
covers: an example GUI adapter plugin, registration, hooks, page index, rules
source: ovos_gui/service.py, ovos_gui/namespace.py, ovos_gui/page_dispatch.py
generated: no
verify: python3 docs/check_examples.py
see: display-state.md, bus-messages.md
-->

An adapter is a plugin that draws the display requests on one kind of screen. This page shows one and lists what the service calls.

## Example

The base class is `AbstractGUIPlugin` of `ovos-plugin-manager`, from version 3.3.0a1. This adapter prints text pages to the output of the service:

```python
from ovos_plugin_manager.templates.gui import AbstractGUIPlugin


class TerminalGUIPlugin(AbstractGUIPlugin):
    def handle_show_text(self, skill_id, data, session_id="default"):
        print(data.get("title", ""), data.get("text", ""), flush=True)

    def on_idle(self, session_id="default"):
        print("idle:", session_id, flush=True)

    def any_client_connected(self):
        return True
```

Register the class in the `pyproject.toml` of your package:

```toml
[project.entry-points."opm.gui_adapter"]
"my-terminal-gui" = "my_package:TerminalGUIPlugin"
```

Install your package into the environment of the service and restart the service. The log then holds `Loaded GUI adapter plugin: my-terminal-gui`.

## Construction

The service creates the class as `TerminalGUIPlugin(config, bus=bus)`. `config` is the `gui.adapters.my-terminal-gui` section of `mycroft.conf`, or an empty dictionary. `bus` is the MessageBus client of the service.

The service creates all adapters before it handles requests. Keep `__init__` short, and start a server on a thread of its own.

## Hooks

The service calls each hook on each adapter. It skips a hook that the adapter does not have. For `any_client_connected`, it stops at the first adapter that returns true.

| Hook | Called when |
| :--- | :--- |
| `dispatch_template(template, skill_id, data, session_id)` | A template page becomes active |
| `on_legacy_page(skill_id, page, data, session_id)` | A legacy page becomes active |
| `on_session_update(skill_id, data, session_id)` | `gui.value.set` arrives |
| `on_namespace_activated(skill_id, session_id)` | A namespace goes to the top of a stack |
| `on_namespace_deactivated(skill_id, session_id)` | A namespace leaves a stack |
| `on_idle(session_id)` | The stack of a session becomes empty |
| `on_status_event(event_name, data, session_id)` | A [status event](bus-messages.md#status-events) arrives |
| `any_client_connected()` | `gui.status.request` arrives |

The base class maps each template name to a `handle_show_*` method, so override only those that you draw. It has no method for `SYSTEM_input`: it logs `unknown template` and drops the page. To draw that page, override `dispatch_template`.

The base class has no `on_legacy_page` and no `any_client_connected`. Its `on_idle` takes no argument. The service reads the signature of your `on_idle` and passes `session_id` when the method accepts it.

## Page index

The service can tell an adapter which entry of `page_names` is active. It passes `index` and `page_count` as keyword arguments to `dispatch_template` and `on_legacy_page`, when the signature of the hook accepts them.

The `dispatch_template` of the base class does not accept them. To get the values for templates, override it:

```python
    def dispatch_template(self, template, skill_id, data, session_id="default",
                          index=0, page_count=1):
        super().dispatch_template(template, skill_id, data, session_id)
```

## Rules

- For one message or one timer, the service calls the hooks one after the other. Do not wait in a hook for a user, a network or a disk.
- A hook can run on the thread that reads the MessageBus or on a timer thread. Two hooks of one adapter can run at the same time, so protect their shared state with a lock.
- The service logs an exception from a hook and continues with the next adapter. `any_client_connected` is different: an exception there stops the status reply.
- The service routes by `session_id`. Draw a page only on the clients of that session.
- Keep a copy of the data that a late client needs. The `NamespaceManager` of the service has query methods, but an adapter gets no reference to it.

## Events from a client

When a client of your adapter does something, send a message on `self.bus`. Put the session of the client in `context["session"]["session_id"]`.

| Send | When |
| :--- | :--- |
| `gui.page.focus` | The user asks for another page. Send it only after you got `index` and `page_count`. |
| `gui.page_interaction` | The user touches the page. |
| `mycroft.gui.screen.close` | The user closes the page. |

[Bus messages](bus-messages.md) gives the data of each one.

---
[← Prev](bus-messages.md) · [Home](index.md)
