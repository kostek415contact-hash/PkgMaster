"""Sections of the settings page that change KDE and the session."""
from PyQt6.QtCore import QProcess
from PyQt6.QtWidgets import QApplication, QLabel, QPushButton
from ...core import desktop_settings as d, devices, kde
from ...i18n import LANG, tr
from .. import tasks, toast
from ..rows import Combo, SettingRow, Switch

SECTIONS = (("screen", "x_screen", "history"), ("windows", "x_windows", "box"), ("input", "x_input", "settings"),
            ("files", "x_files", "profile"))

def about_computer(column):
    labels, facts = {}, []
    for key in ("i_system", "i_plasma", "i_kernel", "i_cpu", "i_ram", "i_gpu", "i_disk"):
        labels[key] = QLabel(tr("searching"), wordWrap=True)
        column.addWidget(SettingRow(tr(key), labels[key]))
        labels[key].setFixedWidth(430)
    copy = QPushButton(tr("copy_info"), enabled=False)
    column.addWidget(copy)
    def show(found):
        facts.extend(found)
        for key, value in found:
            labels[key].setText(value or "-")
        copy.setEnabled(True)
    tasks.run(d.about, show)
    copy.clicked.connect(lambda _: QApplication.clipboard().setText("\n".join(f"{tr(k)}: {v}" for k, v in facts)))

def apply(change, *args):
    """Change a setting off the UI thread and say that it happened."""
    tasks.run(lambda: change(*args), lambda _: toast.show(tr("saved_now")), toast.show)

def default_programs(column):
    boxes = {}
    for role, _ in d.ROLES:
        box = boxes[role] = Combo()
        box.setEnabled(False)
        column.addWidget(SettingRow(tr(role), box))
        box.activated.connect(lambda _, r=role, b=box: b.currentData() and apply(d.set_handler, r, b.currentData()))
    def show(found):
        programs, current = found
        for role, box in boxes.items():
            box.addItem(tr("choose"), "")
            for name, desktop in programs[role]:
                box.addItem(name, desktop)
            box.setCurrentIndex(max(0, box.findData(current[role])))
            box.setEnabled(bool(programs[role]))
    tasks.run(lambda: (d.handlers(lang=LANG), d.current_handlers()), show)

def power(column):
    box = Combo()
    box.setEnabled(False)
    row = SettingRow(tr("x_power"), box, tr("d_x_power"))
    column.addWidget(row)
    def show(found):
        current, available = found
        for name in available:
            box.addItem(tr("x_" + name.replace("-", "_")), name)
        box.setCurrentIndex(max(0, box.findData(current)))
        box.setEnabled(bool(available))
    tasks.run(d.power, show)
    box.activated.connect(lambda _: apply(d.set_power, box.currentData()))

def virtual_desktops(page, column):
    box = Combo()
    box.addItems([str(n) for n in range(1, 11)])
    box.setEnabled(False)
    column.addWidget(SettingRow(tr("x_desktops"), box))
    def show(number):
        if number:
            box.setCurrentIndex(min(number, 10) - 1)
            box.setEnabled(True)
    page.on_first_show(lambda: tasks.run(devices.desktops, show))
    box.activated.connect(lambda i: apply(devices.set_desktops, i + 1))

def kde_sections(page):
    """One section per group of ITEMS; values are read once, in the background."""
    controls = {}
    for section, title, picture in SECTIONS:
        column = page.add(tr(title), picture, tr("h_system"))
        if section == "screen":
            power(column)
        for key, where, kind, *_, default, choices in d.ITEMS:
            if where.split("_")[0] != section:
                continue
            if kind == d.SWITCH:
                control = Switch()
            else:
                control = Combo()
                for value, label in choices:
                    control.addItem(tr(label) if label.startswith("x_") else label, value)
            control.setEnabled(False)
            row = SettingRow(tr(key), control)
            column.addWidget(row)
            controls[key] = (control, row, kind, default, choices)
        if section == "windows":
            virtual_desktops(page, column)
    def show(values):
        for key, (control, row, kind, default, choices) in controls.items():
            value = values[key]
            if kind == d.SWITCH:
                on, off = choices
                control.setChecked(value != off)
                control.toggled.connect(lambda state, k=key, a=on, b=off: d.write(k, a if state else b))
                row.default(control.isChecked, control.setChecked, default != off, control.toggled)
            else:
                if control.findData(value) < 0:
                    control.addItem(value, value)       # set by hand to something unusual
                control.setCurrentIndex(control.findData(value))
                control.currentIndexChanged.connect(lambda _, k=key, c=control: d.write(k, c.currentData()))
                row.default(control.currentData, lambda v, c=control: c.setCurrentIndex(c.findData(v)), default,
                            control.currentIndexChanged)
            control.setEnabled(True)
    if kde.available():
        tasks.run(d.read_all, show)

def icon_themes(column):
    for key, file, group, entry, default, command in (
            ("x_icons", "kdeglobals", "Icons", "Theme", "breeze", ["/usr/libexec/plasma-changeicons"]),
            ("x_cursor", "kcminputrc", "Mouse", "cursorTheme", "breeze_cursors", ["plasma-apply-cursortheme"])):
        box = Combo()
        box.setEnabled(False)
        column.addWidget(SettingRow(tr(key), box))
        def load(k=key, f=file, g=group, e=entry, v=default):
            return d.themes()[0 if k == "x_icons" else 1], kde.read(f, g, e, v)
        def show(found, b=box):
            names, current = found
            b.addItems(names)
            b.setCurrentIndex(max(0, b.findText(current)))
            b.setEnabled(bool(names) and kde.available())
        tasks.run(load, show)
        box.activated.connect(lambda _, b=box, c=command: QProcess.startDetached(c[0], [b.currentText()]))
