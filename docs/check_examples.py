#!/usr/bin/env python3
"""Compare the names in README.md and docs/ with the source of ovos_gui.

Standard library only. The source files are read as an AST; nothing is imported.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []


def tree(name):
    return ast.parse((ROOT / "ovos_gui" / name).read_text(encoding="utf-8"))


def assigned(module, name):
    """The value node of a module level assignment."""
    for node in module.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return node.value
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", None) == name:
            return node.value
    raise KeyError(name)


def strings(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def page(name):
    return (ROOT / name).read_text(encoding="utf-8")


def section(text, start, stop="\n## "):
    begin = text.index(start) + len(start)
    end = text.find(stop, begin)
    return text[begin:] if end < 0 else text[begin:end]


def first_cells(text):
    return re.findall(r"^\| `([^`]+)`", text, re.M)


def ticked(text):
    return re.findall(r"`([^`\n]+)`", text)


def check(label, documented, source):
    documented, source = sorted(documented), sorted(source)
    print(f"{label}: {len(documented)} documented, {len(source)} in source")
    if documented != source:
        only_docs = [x for x in documented if x not in source]
        only_code = [x for x in source if x not in documented]
        failures.append(f"{label}: only in docs {only_docs}, only in source {only_code}")


gui1 = tree("gui1.py")
namespace = tree("namespace.py")
focus_topic = assigned(tree("page_focus.py"), "FOCUS_TOPIC").value

# commands
project = tomllib.loads(page("pyproject.toml"))["project"]
running = page("docs/running.md")
check("console commands", first_cells(section(running, "## Commands")), project["scripts"])

# status checks, adapter configuration key, installer name
service = tree("service.py")


def calls(module, name):
    return [n for n in ast.walk(module)
            if isinstance(n, ast.Call) and getattr(n.func, "id", None) == name]


status_name = calls(service, "ProcessStatus")[0].args[0].value
requests = [f"mycroft.{status_name}.is_alive", f"mycroft.{status_name}.is_ready"]
requests += [t for t in strings(namespace) if t == "gui.status.request"]
status_rows = re.findall(r"^\| `([^`]+)` \| `([^`]+)` \|", section(running, "## Status checks"), re.M)
check("status checks", [f"{send}>{reply}" for send, reply in status_rows],
      [f"{t}>{t}.response" for t in requests])

adapter_config = assigned(next(n for n in ast.walk(service)
                               if isinstance(n, ast.FunctionDef) and n.name == "_load_adapter_plugins"),
                          "adapter_config")
adapter_key = ".".join(reversed(strings(adapter_config)))
check("adapter config key",
      [k.rsplit(".", 1)[0] for k in first_cells(section(running, "## Configuration")) if not k.startswith("skills.")],
      [adapter_key])

installer = {k.arg: k.value.value for k in calls(service, "ServiceInstaller")[0].keywords if k.arg == "service_name"}
check("installer service name", re.findall(r'"service_name": "([^"]+)"', running), installer.values())

# debug client address
tui = tree("tui.py")
init = next(n for n in ast.walk(tui) if isinstance(n, ast.FunctionDef) and n.name == "__init__")
defaults_by_name = dict(zip([a.arg for a in init.args.args[-len(init.args.defaults):]],
                            [d.value for d in init.args.defaults]))
route = next(k.value.value for n in calls(tui, "get_websocket") for k in n.keywords if k.arg == "route")
check("debug client address",
      re.findall(r"host `([^`]+)`, port `(\d+)`, route `([^`]+)`", running),
      [(defaults_by_name["host"], str(defaults_by_name["port"]), route)])

# topics that the service subscribes to by name, and topics that it sends
read, sent = [], []
for node in ast.walk(namespace):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "on" and node.args:
            arg = node.args[0]
            if isinstance(arg, ast.Constant):
                read.append(arg.value)
            elif getattr(arg, "id", None) == "FOCUS_TOPIC":
                read.append(focus_topic)
    if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "Message" and node.args:
        sent.extend(strings(node.args[0]))
    if isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "reply":
        sent.extend(strings(node.args[0]))

bus = page("docs/bus-messages.md")
check("topics read", first_cells(section(bus, "## Messages that the service reads")), read)
check("topics sent", first_cells(section(bus, "## Messages that the service sends")), sent)

# status events
legacy = None
for node in ast.walk(namespace):
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "legacy_topics":
        legacy = strings(node.value)
enclosure_node = assigned(namespace, "ENCLOSURE_TOPICS")
enclosure = []
for node in ast.walk(enclosure_node):
    if isinstance(node, ast.ListComp):
        prefix = node.elt.values[0].value
        enclosure += [prefix + s.value for s in node.generators[0].iter.elts]
    elif isinstance(node, ast.List) and all(isinstance(e, ast.Constant) for e in node.elts):
        enclosure += [e.value for e in node.elts if e.value.startswith("enclosure.")]
events = legacy + enclosure
for name in ("STATUS_TOPICS", "NOTIFICATION_TOPICS", "AMBIENT_TOPICS"):
    events += strings(assigned(gui1, name))
documented = [t for t in ticked(section(bus, "## Status events")) if t != "on_status_event"]
check("status events", documented, events)

# templates and aliases
display = page("docs/display-state.md")
templates = [t for t in ticked(section(display, "## Templates")) if re.fullmatch(r"SYSTEM_\w+", t)]
check("templates", set(templates), strings(assigned(gui1, "SPEC_TEMPLATES")))

aliases = assigned(gui1, "LEGACY_TO_SPEC")
rows = re.findall(r"^\| `(SYSTEM_\w+)` \| `(SYSTEM_\w+)` \|", display, re.M)
check("page name aliases", [f"{a}>{b}" for a, b in rows],
      [f"{k.value}>{v.value}" for k, v in zip(aliases.keys, aliases.values)])

# default persistence
parse = next(n for n in ast.walk(namespace)
             if isinstance(n, ast.FunctionDef) and n.name == "_parse_persistence")
defaults = {str(r.value.elts[1].value) for r in ast.walk(parse)
            if isinstance(r, ast.Return) and isinstance(r.value.elts[0], ast.Constant)
            and r.value.elts[0].value is False and isinstance(r.value.elts[1], ast.Constant)}
check("default persistence", re.findall(r"absent \| (\d+) seconds", display), defaults)

# adapter hooks
hooks = []
for node in ast.walk(namespace):
    if not isinstance(node, ast.Call) or len(node.args) < 2 or not isinstance(node.args[1], ast.Constant):
        continue
    called = getattr(node.func, "attr", None) or getattr(node.func, "id", None)
    if called in ("_safe_call", "getattr") and getattr(node.args[0], "id", None) == "adapter":
        hooks.append(node.args[1].value)
for node in ast.walk(tree("page_dispatch.py")):
    if isinstance(node, ast.FunctionDef) and node.name == "dispatch_entry":
        hooks += [s for s in strings(node) if s in ("dispatch_template", "on_legacy_page")]
adapters = page("docs/adapters.md")
check("adapter hooks",
      [h.split("(")[0] for h in first_cells(section(adapters, "## Hooks"))], set(hooks))

# the README example uses topics that the service reads and templates that it knows
example = re.search(r"```python\n(.*?)```", page("README.md"), re.S).group(1)
used = [n.args[0].value for n in ast.walk(ast.parse(example))
        if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "Message"]
unknown = [t for t in used if t not in read]
unknown += [t for t in re.findall(r"SYSTEM_\w+", example)
            if t not in strings(assigned(gui1, "SPEC_TEMPLATES"))]
print(f"README example: {len(used)} messages")
if unknown:
    failures.append(f"README example uses unknown names {unknown}")

for failure in failures:
    print("FAIL", failure)
print(f"failures: {len(failures)}")
sys.exit(1 if failures else 0)
