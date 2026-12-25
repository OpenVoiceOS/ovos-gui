# Display state
<!-- agent-hint
covers: namespaces, sessions, show requests, templates, page name aliases, persistence, removal
source: ovos_gui/namespace.py, ovos_gui/gui1.py, ovos_gui/page_focus.py
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md, adapters.md
-->

This page tells what the service keeps for each display and what a request changes.

## Namespaces and sessions

A **namespace** holds the session data and the page list of one application. Its name is the `skill_id` of the message context. The service also accepts the name in `data["__from"]` when the context has none. It ignores a request with no name and logs an error.

A **session** holds one stack of namespaces. The top namespace is the one on the screen. The session is `context["session"]["session_id"]`, and `default` when the message has none. Displays that must show the same content use one `session_id`.

The service has no home screen and no idle namespace. An empty stack is the resting state, and each adapter decides what to show then.

## Session data

`gui.value.set` merges its keys into the namespace. A `null` value removes the key. The keys `__from` and `__idle` are not session data. The service gives the merged data to `on_session_update` of each adapter, also when the namespace is not on the screen.

## A show request

`gui.page.show` carries `page_names`, a list that must not be empty. It can carry `index` and `persist`.

1. The service changes each old page name to its template name.
2. It limits `index` to the list. A value that is not a positive integer becomes 0.
3. The first name in the list selects the path. A `SYSTEM_` name is a template. Each other name is a legacy page.
4. The service gives only the entry at `index` to the adapters.
5. It moves the namespace to the top of the stack.
6. It removes each namespace below the top that is not persistent.

A legacy page goes to the `on_legacy_page` hook, and the service logs one warning for each namespace and page. A list that mixes the two kinds of name also gets a warning.

## Templates

The service knows these template names:

`SYSTEM_animated_image`, `SYSTEM_audio_player`, `SYSTEM_clock`, `SYSTEM_confirm`, `SYSTEM_error`, `SYSTEM_face`, `SYSTEM_grid`, `SYSTEM_html`, `SYSTEM_idle`, `SYSTEM_image`, `SYSTEM_input`, `SYSTEM_list`, `SYSTEM_loading`, `SYSTEM_map`, `SYSTEM_media_player`, `SYSTEM_select`, `SYSTEM_status`, `SYSTEM_table`, `SYSTEM_text`, `SYSTEM_timer`, `SYSTEM_url`, `SYSTEM_video_player`, `SYSTEM_weather`.

[OVOS-GUI-1](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md#34-catalogue) gives the data keys of each template, except `SYSTEM_idle`, which it does not list. The service gives an unknown `SYSTEM_` name to the adapters and logs a warning.

## Old page names

The `GUIInterface` of `ovos-bus-client` sends some older names. The service changes them.

| Page name in the request | Template that the adapters get |
| :--- | :--- |
| `SYSTEM_TextFrame` | `SYSTEM_text` |
| `SYSTEM_ImageFrame` | `SYSTEM_image` |
| `SYSTEM_AnimatedImageFrame` | `SYSTEM_animated_image` |
| `SYSTEM_HtmlFrame` | `SYSTEM_html` |
| `SYSTEM_UrlFrame` | `SYSTEM_url` |
| `SYSTEM_Status` | `SYSTEM_status` |
| `SYSTEM_Loading` | `SYSTEM_loading` |
| `SYSTEM_Face` | `SYSTEM_face` |

## Persistence

`persist` sets how long the namespace stays. The service reads `__idle` when the request has no `persist`.

| `persist` | The namespace stays |
| :--- | :--- |
| `true` | Until a request removes it |
| A number | That number of seconds, rounded to a whole number |
| `false`, `null` or absent | 30 seconds |
| A number that is negative after the rounding | 30 seconds, and the service logs an error |

Each show request of a namespace starts its time again. A touch (`gui.page_interaction`) and a page request (`gui.page.focus`) start it again too.

## Removal

A namespace leaves the stack in these cases:

- `gui.clear.namespace` names it.
- `mycroft.gui.screen.close` names it in `data["skill_id"]`. Without a `skill_id`, this message removes the top namespace.
- Its time ends.
- A show request of another namespace replaces it, and it is not persistent.

A removal request for a namespace that is not on a stack does not change the stack or the data.

The service then deletes the data of the namespace and calls `on_namespace_deactivated`. When the removed namespace was on top, the namespace below it gets `on_namespace_activated`. When the stack becomes empty, the adapters get `on_idle` for that session.

## Known limits

- `show_input_box()` of `ovos-bus-client` sends `SYSTEM_InputBox`. The service does not change this name to `SYSTEM_input`, and it logs an unknown template warning ([issue 159](https://github.com/OpenVoiceOS/ovos-gui/issues/159)).
- `show_status_animation()` of `ovos-bus-client` sends the key `status`. It does not send the key `success` of `SYSTEM_status` ([issue 161](https://github.com/OpenVoiceOS/ovos-gui/issues/161)).

---
[← Prev](running.md) · [Home](index.md) · [Next →](bus-messages.md)
