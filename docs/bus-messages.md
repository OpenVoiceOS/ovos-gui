# Bus messages
<!-- agent-hint
covers: messages that the service reads, sends and forwards to adapters
source: ovos_gui/namespace.py, ovos_gui/gui1.py
generated: no
verify: python3 docs/check_examples.py
see: display-state.md, adapters.md
-->

This page lists the MessageBus messages of the display subsystem. [Run the service](running.md) lists the status and installer messages.

## Messages that the service reads

For each message, the session comes from `context["session"]["session_id"]`.

| Message | Data | What the service does |
| :--- | :--- | :--- |
| `gui.value.set` | session keys | Merges the keys into the namespace of the context `skill_id` |
| `gui.page.show` | `page_names`, `index`, `persist` | Shows a page of the namespace of the context `skill_id` |
| `gui.clear.namespace` | none | Removes the namespace of the context `skill_id` |
| `mycroft.gui.screen.close` | `skill_id`, optional | Removes that namespace, or the top one |
| `gui.page.focus` | `namespace`, `page_number` | Makes another entry of the top namespace active |
| `gui.page_interaction` | `skill_id` | Starts the removal time of that namespace again |
| `gui.page_gained_focus` | `skill_id` | Writes a debug log line only |
| `gui.status.request` | none | Replies with the connection state |

`gui.page.focus` applies only to the namespace on top and to an entry in the list. `page_number` starts at 0. The service gives the new entry to the adapters and starts the removal time again. It logs a warning for a request that is not valid, and ignores it.

## Messages that the service sends

| Message | Data | When |
| :--- | :--- | :--- |
| `gui.namespace.displayed` | `skill_id` of the top namespace | A namespace is activated, or a removal request leaves a top namespace |
| `gui.namespace.removed` | `skill_id` | A namespace leaves the stack |
| `gui.status.request.response` | `connected` | A reply to `gui.status.request` |

The first two carry the session in `context["session"]["session_id"]`.

## Status events

The service gives each of these messages to `on_status_event` of each adapter. The hook gets the message type, the data and the session.

The signals of OVOS-GUI-1:

`ovos.listener.wakeword`, `ovos.listener.record.started`, `ovos.listener.record.ended`, `ovos.stt.failed`, `ovos.utterance.handle`, `ovos.intent.handler.start`, `ovos.intent.handler.complete`, `ovos.intent.handler.error`, `ovos.intent.unmatched`, `ovos.utterance.handled`, `ovos.utterance.speak`, `ovos.audio.output.visemes`, `ovos.audio.output.started`, `ovos.audio.output.ended`, `ovos.listener.sleep`, `ovos.listener.awoken`

Notifications:

`ovos.notification.set`, `ovos.notification.clear`

Ambient data. The service also keeps the last data of each of these topics:

`gui.ambient.weather`, `gui.ambient.notifications`

Legacy topics:

`ovos.utterance.cancelled`, `mycroft.skill.handler.start`, `mycroft.skill.handler.complete`, `complete_intent_failure`, `speak`, `recognizer_loop:audio_output_start`, `recognizer_loop:audio_output_end`, `recognizer_loop:wake_up`, `recognizer_loop:utterance`, `recognizer_loop:wakeword`, `recognizer_loop:record_begin`, `recognizer_loop:record_end`, `recognizer_loop:speech.recognition.unknown`

Faceplate topics of the legacy enclosure:

`enclosure.eyes.on`, `enclosure.eyes.off`, `enclosure.eyes.blink`, `enclosure.eyes.narrow`, `enclosure.eyes.look`, `enclosure.eyes.color`, `enclosure.eyes.level`, `enclosure.eyes.volume`, `enclosure.eyes.spin`, `enclosure.eyes.timedspin`, `enclosure.eyes.reset`, `enclosure.eyes.setpixel`, `enclosure.eyes.fill`, `enclosure.mouth.events.activate`, `enclosure.mouth.events.deactivate`, `enclosure.mouth.talk`, `enclosure.mouth.think`, `enclosure.mouth.listen`, `enclosure.mouth.smile`, `enclosure.mouth.viseme`, `enclosure.mouth.viseme_list`, `enclosure.mouth.reset`, `enclosure.mouth.text`, `enclosure.mouth.display`, `enclosure.weather.display`

## Messages that the service does not read

The service does not act on these messages:

- `gui.page.delete` and `gui.page.delete.all`
- `gui.event.send`
- `gui.value.replace` of OVOS-GUI-1
- `ovos.gui.screen.close`

An adapter can subscribe to them on `self.bus`.

The `GUIMessageType` enum of the `ovos_gui` package is a list of names. A name in that enum does not mean that the service reads the message.

---
[← Prev](display-state.md) · [Home](index.md) · [Next →](adapters.md)
