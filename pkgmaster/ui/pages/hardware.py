"""Settings sections for hardware, network, shortcuts and a few system-wide things."""
import os
from pathlib import Path
from PyQt6.QtCore import QProcess, QTimer
from ...core import devices
from ...core.commands import HELPER
from ...i18n import tr
from .. import root, tasks, toast
from ..inline import InlineBar
from ..parts import Listing, button, buttons, note, value
from ..rows import Combo, SettingRow, Switch

REVERT_AFTER = 15

def sections(page):
    screen(page, page.add(tr("h_monitor"), "box", tr("h_system")))
    sound(page, page.add(tr("h_sound"), "play", tr("h_system")))
    bluetooth(page, page.add(tr("h_bluetooth"), "globe", tr("h_system")))
    network(page, page.add(tr("h_network"), "globe", tr("h_system")))
    keys(page, page.add(tr("h_keys"), "settings", tr("h_system")))
    system(page, page.add(tr("h_computer"), "tool", tr("h_system")))

def screen(page, column):
    listing = Listing()
    column.addWidget(listing)
    column.addWidget(note(tr("monitor_note")))
    # a mode the screen cannot show must undo itself
    undo, keep = Listing(), {"left": 0, "back": None}
    column.addWidget(undo)
    timer = QTimer(column.parentWidget(), interval=1000)
    countdown = note()
    def stop(revert):
        timer.stop()
        undo.clear()
        if revert and keep["back"]:
            devices.set_mode(*keep["back"])
            load()
        keep["back"] = None
    def tick():
        keep["left"] -= 1
        countdown.setText(tr("revert_in", keep["left"]))
        if keep["left"] <= 0:
            stop(True)
    timer.timeout.connect(tick)
    def change(monitor, box):
        if keep["back"]:
            stop(False)
        keep.update(back=(monitor["name"], monitor["current"]), left=REVERT_AFTER)
        devices.set_mode(monitor["name"], box.currentData())
        undo.clear()
        nonlocal countdown
        countdown = note(tr("revert_in", REVERT_AFTER))
        undo.box.addWidget(countdown)
        undo.box.addWidget(buttons(("keep", lambda: stop(False)), ("revert", lambda: stop(True))))
        timer.start()
    def show(monitors):
        listing.clear()
        for monitor in monitors:
            box = Combo()
            for identifier, label in monitor["modes"]:
                box.addItem(label, identifier)
            box.setCurrentIndex(max(0, box.findData(monitor["current"])))
            box.activated.connect(lambda _, m=monitor, b=box: change(m, b))
            listing.add(monitor["name"], box)
        if not monitors:
            listing.text(tr("none_found"))
    def load():
        tasks.run(devices.monitors, show)
    page.on_first_show(load)

def sound(page, column):
    boxes = {}
    for kind in ("sinks", "sources"):
        box = boxes[kind] = Combo()
        box.setEnabled(False)
        column.addWidget(SettingRow(tr("s_" + kind), box))
        box.activated.connect(lambda _, k=kind, b=box: tasks.run(lambda d=b.currentData(), k=k: devices.set_sound(k, d),
                                                             lambda _: toast.show(tr("saved_now"))))
    def show(found):
        for kind, (current, items) in found.items():
            box = boxes[kind]
            box.clear()
            for name, label in items:
                box.addItem(label, name)
            box.setCurrentIndex(max(0, box.findData(current)))
            box.setEnabled(bool(items))
    def load():
        tasks.run(lambda: {kind: devices.sound(kind) for kind in ("sinks", "sources")}, show)
    page.on_first_show(load)
    column.addWidget(buttons(("refresh", lambda: (load(), toast.show(tr("refreshed"))))))

def bluetooth(page, column):
    power = Switch()
    power.setEnabled(False)
    column.addWidget(SettingRow(tr("bt_power"), power))
    listing = Listing()
    column.addWidget(listing)
    def toggle(address, on):
        toast.show(tr("working"), 8000)
        tasks.run(lambda: devices.bluetooth_connect(address, on), lambda _: (toast.show(tr("done_ok")), load()), toast.show)
    def show(found):
        powered, paired = found
        listing.clear()
        power.blockSignals(True)
        power.setEnabled(powered is not None)
        power.setChecked(bool(powered))
        power.blockSignals(False)
        if powered is None:
            listing.text(tr("bt_none"))
        for address, name, connected in paired:
            listing.add(name, button(tr("disconnect" if connected else "connect"),
                                     lambda a=address, c=connected: toggle(a, not c)))
    def load():
        tasks.run(devices.bluetooth, show)
    power.toggled.connect(lambda on: tasks.run(lambda: devices.bluetooth_power(on), lambda _: load()))
    page.on_first_show(load)
    column.addWidget(buttons(("refresh", lambda: (load(), toast.show(tr("refreshed"))))))

def network(page, column):
    box = Combo()
    for key in (*devices.DNS, "own"):
        box.addItem(tr("dns_" + key), key)
    box.setEnabled(False)
    name = value("")
    column.addWidget(SettingRow(tr("connection"), name))
    column.addWidget(SettingRow(tr("dns"), box, tr("d_dns")))
    ask = InlineBar()
    column.addWidget(ask)
    wall = Switch()
    wall.setEnabled(False)
    column.addWidget(SettingRow(tr("firewall"), wall, tr("d_firewall")))
    state = {"name": ""}

    def apply(v4, v6=""):
        first, second = devices.dns_commands(state["name"], v4, v6)
        box.setEnabled(False)
        def work():
            from ...core.scanner import run
            run(first)
            run(second)
        toast.show(tr("working"), 8000)
        tasks.run(work, lambda _: (toast.show(tr("saved_now")), load()), toast.show)

    def chosen(_):
        key = box.currentData()
        if key == "own":
            ask.ask_text(tr("dns_ask"), "", lambda text: devices.valid_dns(text) and apply(devices.valid_dns(text)))
        else:
            apply(*devices.DNS[key])
    box.activated.connect(chosen)

    def set_wall(on):
        def send():
            wall.setEnabled(False)
            root.ask(["firewall", "enable" if on else "disable"], lambda *_: load())
        if on:
            send()
        else:
            wall.blockSignals(True)
            wall.setChecked(True)           # stays on until confirmed
            wall.blockSignals(False)
            ask.confirm(tr("firewall_off"), send)
    wall.toggled.connect(set_wall)

    def show(found):
        (connection, dns), active = found
        state["name"] = connection
        name.setText(connection or tr("none_found"))
        preset = next((k for k, (v4, _) in devices.DNS.items() if v4 == dns), "own")
        box.setCurrentIndex(box.findData(preset))
        box.setEnabled(bool(connection))
        wall.blockSignals(True)
        wall.setEnabled(active is not None)
        wall.setChecked(bool(active))
        wall.blockSignals(False)
    def load():
        tasks.run(lambda: (devices.connection(), devices.firewall()), show)
    page.on_first_show(load)

def keys(page, column):
    column.addWidget(buttons(("edit_keys", lambda: QProcess.startDetached("kcmshell6", ["kcm_keys"]))))
    listing = Listing()
    column.addWidget(listing)
    def show(rows):
        listing.clear()
        for program, action, pressed in rows:
            listing.add(f"{program} · {action}", value(pressed))
        if not rows:
            listing.text(tr("none_found"))
    page.on_first_show(lambda: tasks.run(devices.shortcuts, show))

def zones(folder="/usr/share/zoneinfo"):
    result = []
    for region in ("Africa", "America", "Asia", "Atlantic", "Australia", "Europe", "Pacific"):
        base = Path(folder, region)
        result += sorted(f"{region}/{p.relative_to(base)}" for p in base.rglob("*") if p.is_file())
    return result + ["UTC"]

def system(page, column):
    ask = InlineBar()
    status = note()

    def send(argv):
        status.setText(tr("searching"))
        root.ask(argv, lambda code, text: status.setText(tr("done_ok") if not code else tr("failed_op", code) + "\n" + text[-300:]))

    host = value(os.uname().nodename)
    column.addWidget(SettingRow(tr("hostname"), host))
    def rename(text):
        name = text.strip().lower()
        if name:
            send(["hostname", name])
    column.addWidget(buttons(("change_hostname", lambda: ask.ask_text(tr("hostname_ask"), host.text(), rename))))

    zone = Combo()
    current = os.path.realpath("/etc/localtime").partition("zoneinfo/")[2]
    names = zones()
    zone.addItems(names if not current or current in names else [current, *names])
    zone.setCurrentIndex(max(0, zone.findText(current)))
    zone.activated.connect(lambda _: send(["timezone", zone.currentText()]))
    column.addWidget(SettingRow(tr("timezone"), zone))

    grub = Combo()
    grub.addItem(tr("choose"), 0)
    for seconds in (1, 3, 5, 10, 30):
        grub.addItem(f"{seconds} s", seconds)
    def set_grub(_):
        seconds = grub.currentData()
        if seconds:
            ask.confirm(tr("grub_ask", seconds), lambda: send(["grub-timeout", str(seconds)]))
    grub.activated.connect(set_grub)
    column.addWidget(SettingRow(tr("grub"), grub, tr("d_grub")))

    column.addWidget(SettingRow(tr("old_kernels"), button(tr("show_list"), lambda: page.request.emit(
        "old_kernels", [*HELPER, "preview", "kernels"], [[*HELPER, "run", "kernels"]])), tr("d_old_kernels")))
    column.addWidget(ask)
    column.addWidget(status)
