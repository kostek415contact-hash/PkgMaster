"""Health of the system, boot time, Flatpak permissions, firmware, and ways back."""
import os
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QApplication, QFileDialog, QPlainTextEdit
from ...core import desktop_settings, services, tools
from ...core.commands import HELPER
from ...i18n import tr
from .. import root, tasks, toast
from ..inline import InlineBar
from ..parts import Listing, button, buttons, note, value
from ..rows import Combo, SettingRow, Sections, Switch

class DiagnosticsPage(Sections):
    request = pyqtSignal(str, object, list)

    def __init__(self):
        super().__init__()
        self.loaders = []
        self.add_group(tr("g_health"))
        self.health(self.add(tr("t_health"), "help"))
        self.boot(self.add(tr("t_boot"), "history"))
        self.report(self.add(tr("t_report"), "list"))
        self.add_group(tr("g_tools"))
        self.permissions(self.add(tr("t_perms"), "box"))
        self.firmware(self.add(tr("t_firmware"), "update"))
        self.restore(self.add(tr("t_restore"), "history"))

    def showEvent(self, event):
        super().showEvent(event)
        loaders, self.loaders = self.loaders, []
        for load in loaders:
            load()

    def health(self, column):
        listing, disks, status = Listing(), Listing(), note()
        column.addWidget(listing)
        def show(found):
            failed, errors, temperatures = found
            listing.clear()
            listing.add(tr("failed_units"), value(", ".join(failed) or tr("none_ok")))
            for name, degrees in temperatures:
                listing.add(tr("temperature", name), value(f"{degrees:.0f} °C"))
            listing.text(tr("errors_title", len(errors)))
            for line, count in errors[:15]:
                listing.text((f"{count}×  " if count > 1 else "") + line[:300])
        def load():
            listing.clear()
            listing.text(tr("working"))
            tasks.run(lambda: (tools.failed_units(), tools.errors(), tools.temperatures()), show)
        self.loaders.append(load)
        def smart():
            disks.clear()
            disks.text(tr("working"))
            def check(paths):
                disks.clear()
                for path in paths:
                    def done(code, text, path=path):
                        good = "PASSED" in text or ": OK" in text
                        disks.add(path, value(tr("disk_ok" if good else "disk_unknown" if code == 127 else "disk_bad")))
                    root.ask(["smart", path], done)
                if not paths:
                    disks.text(tr("none_found"))
            tasks.run(tools.disks, check)
        column.addWidget(buttons(("refresh", load), ("check_disks", smart)))
        column.addWidget(disks)
        column.addWidget(status)

    def boot(self, column):
        listing = Listing()
        column.addWidget(note(tr("boot_note")))
        column.addWidget(listing)
        def show(found):
            total, slow = found
            listing.clear()
            listing.text(total)
            for took, unit in slow:
                title = unit + ("  ·  " + tr("can_disable") if unit in services.OPTIONAL else "")
                listing.add(title, value(took))
        self.loaders.append(lambda: tasks.run(lambda: (tools.boot_summary(), tools.boot_blame()), show))

    def report(self, column):
        column.addWidget(note(tr("report_note")))
        text = QPlainTextEdit(readOnly=True, objectName="term")
        text.setMinimumHeight(260)
        def make():
            text.setPlainText(tr("searching"))
            tasks.run(lambda: tools.report([(tr(key), text) for key, text in desktop_settings.about()], tools.failed_units(), tools.errors(),
                                           host=os.uname().nodename), text.setPlainText)
        def save():
            path, _ = QFileDialog.getSaveFileName(self, tr("save_file"), "pkgmaster-report.txt", "*.txt")
            if path:
                try:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(text.toPlainText())
                except OSError as error:
                    toast.show(str(error))
                else:
                    toast.show(tr("saved", path))
        column.addWidget(buttons(("make_report", make), ("copy_info", lambda: (QApplication.clipboard().setText(text.toPlainText()), toast.show(tr("copied_ok")))),
                                 ("save_file", save)))
        column.addWidget(text)

    def permissions(self, column):
        column.addWidget(note(tr("perms_note")))
        box = Combo()
        column.addWidget(SettingRow(tr("program"), box))
        listing = Listing()
        column.addWidget(listing)
        def show(app, allowed):
            if app != box.currentData():
                return
            listing.clear()
            for key, *_ in tools.PERMISSIONS:
                switch = Switch()
                switch.setChecked(allowed[key])
                switch.setEnabled(allowed[key])         # only taking away; "defaults" gives it all back
                switch.toggled.connect(lambda on, k=key: not on and tasks.run(lambda: tools.forbid(app, k), lambda _: load()))
                listing.add(tr(key), switch)
        def load(*_):
            app = box.currentData()
            if app:
                tasks.run(lambda: tools.permissions(app), lambda allowed: show(app, allowed))
        def apps(found):
            box.clear()
            for app, name in found:
                box.addItem(name, app)
            if not found:
                listing.text(tr("none_found"))
            load()
        box.activated.connect(load)
        def defaults():
            app = box.currentData()
            if app:
                tasks.run(lambda: tools.restore(app), lambda _: (toast.show(tr("done_ok")), load()), toast.show)
        column.addWidget(buttons(("defaults", defaults)))
        self.loaders.append(lambda: tasks.run(tools.flatpaks, apps))

    def firmware(self, column):
        column.addWidget(note(tr("firmware_note")))
        listing = Listing()
        column.addWidget(listing)
        waiting = []
        def show(found):
            listing.clear()
            waiting[:] = found or []
            if found is None:
                listing.text(tr("no_fwupd"))
                return
            for device, now, new in found:
                listing.add(device, value(f"{now}  →  {new}"))
            if not found:
                listing.text(tr("up_to_date"))
        def load():
            listing.clear()
            listing.text(tr("searching"))
            tasks.run(tools.firmware, show)
        self.loaders.append(load)
        column.addWidget(buttons(("refresh", load),
                                 ("update_firmware", lambda: waiting and self.request.emit("t_firmware", None, list(tools.FIRMWARE_UPDATE)))))

    def restore(self, column):
        # package history: dnf can return the set of packages to an earlier point
        column.addWidget(note(tr("rollback_note")))
        history = Listing()
        column.addWidget(history)
        def back(number):
            self.request.emit("rollback", [*HELPER, "preview", "rollback", number], [[*HELPER, "run", "rollback", number]])
        def show(rows):
            history.clear()
            for number, text in rows:
                history.add(f"#{number}  {text[:90]}", button(tr("back_to"), lambda n=number: back(n)))
            if not rows:
                history.text(tr("none_found"))
        self.loaders.append(lambda: tasks.run(tools.transactions, show))

        column.addWidget(note(tr("snapshots_note")))
        snapshots, ask = Listing(), InlineBar()
        column.addWidget(ask)
        def show_snapshots(code, text):
            snapshots.clear()
            if code:
                snapshots.text(tr("no_snapper"))
                return
            for number, date, description in tools.parse_snapshots(text)[:20]:
                snapshots.add(f"#{number}  {date}  {description}", button(tr("delete_snap"), lambda n=number: delete(n)))
        def listed():
            root.ask(["snapshots"], show_snapshots)
        def change(argv):
            toast.show(tr("working"), 8000)
            def done(code, _):
                toast.show(tr("failed_op", code) if code else tr("done_ok"))
                listed()
            root.ask(argv, done)
        def delete(number):
            ask.confirm(tr("delete_snapshot", number), lambda: change(["snap-delete", number]))
        column.addWidget(buttons(
            ("show_snapshots", listed),
            ("new_snapshot", lambda: change(["snapshot"])),
            ("setup_snapshots", lambda: self.request.emit("setup_snapshots", None,
                                                          [[*HELPER, "run", "snap-install"], [*HELPER, "run", "snap-setup"]]))))
        schedule = Combo()
        schedule.addItem(tr("choose"), "")
        for key in ("off", "daily", "weekly"):
            schedule.addItem(tr("weekly_up" if key == "weekly" else key), key)
        schedule.activated.connect(lambda _: schedule.currentData() and root.ask(
            ["snap-timer", schedule.currentData()], lambda code, _: toast.show(tr("failed_op", code) if code else tr("saved_now"))))
        column.addWidget(SettingRow(tr("snap_schedule"), schedule))
        column.addWidget(snapshots)
