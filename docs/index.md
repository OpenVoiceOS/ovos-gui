# ovos-gui documentation
<!-- agent-hint
covers: the flow of a display request and the reading order of the pages
source: ovos_gui/namespace.py, ovos_gui/service.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, running.md
-->

`ovos-gui` takes display requests from the OVOS MessageBus and gives them to each installed GUI adapter plugin.

```mermaid
flowchart LR
    A[Skill or application] -->|gui.value.set, gui.page.show| S[ovos-gui: one stack for each session]
    S -->|hook calls| P1[Adapter plugin]
    S -->|hook calls| P2[Adapter plugin]
    P1 --> D1[Display]
    P2 --> D2[Display]
```

## Quickstart

Install the service as the [README](../README.md#install) shows. With a MessageBus running, start the service:

```bash
ovos-gui-service
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Run the service](running.md) | Start and stop, configuration keys, status checks and the debug client |
| [Display state](display-state.md) | What a show request does, templates, persistence and known limits |
| [Bus messages](bus-messages.md) | Each message that the service reads, sends and forwards |
| [Write an adapter](adapters.md) | A plugin that draws the requests, and the hooks that the service calls |
