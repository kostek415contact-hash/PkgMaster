from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (QFileDialog, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton,
    QVBoxLayout, QWidget)
from ...core import about, profiles
from ...core.commands import FLATHUB, HELPER
from ...i18n import tr
from ..cards import Card, CardList
from ..details import Details
from ..icons import icon
from ..inline import InlineBar

ICONS = {"p_games": "applications-games", "p_office": "applications-office", "p_media": "applications-multimedia",
         "p_graphics": "applications-graphics", "p_dev": "applications-development",
         "p_cad": "applications-engineering", "p_net": "applications-internet", "p_tools": "applications-utilities"}

class ProfilesPage(QWidget):
    install = pyqtSignal(str, list, list)
    task = pyqtSignal(str, object, list)

    def __init__(self, packages):
        super().__init__()
        self.packages = packages        # callable returning the last scan
        outer = QHBoxLayout(self)
        left, right = QVBoxLayout(), QVBoxLayout()
        outer.addLayout(left)
        outer.addLayout(right, 1)
        self.list = QListWidget()
        self.list.setFixedWidth(200)
        left.addWidget(self.list, 1)
        self.button(left, "p_new", "list-add", self.new)
        self.button(left, "p_save", "document-save", self.snapshot)
        self.button(left, "p_load", "document-open", self.load)
        self.title = QLabel(objectName="heading")
        right.addWidget(self.title)
        right.addWidget(QLabel(tr("welcome"), objectName="hint", wordWrap=True))
        sources = QHBoxLayout()
        for key, command in (("rpmfusion", [*HELPER, "run", "rpmfusion"]), ("flathub", FLATHUB)):
            self.button(sources, key, "list-add", lambda k=key, c=command: self.task.emit(k, None, [list(c)]))
        sources.addStretch()
        self.button(sources, "p_base", "edit-undo", self.base)
        self.button(sources, "p_all", "edit-select-all", lambda: self.mark(True))
        self.button(sources, "p_none", "edit-select-none", lambda: self.mark(False))
        right.addLayout(sources)
        self.ask = InlineBar()
        right.addWidget(self.ask)
        self.filters = QHBoxLayout()
        self.filters.setSpacing(6)
        right.addLayout(self.filters)
        self.group, self.every = "", []
        self.cards = CardList()
        right.addWidget(self.cards, 1)
        self.details = Details()
        right.addWidget(self.details)
        self.cards.opened.connect(lambda c: self.details.show_program(c.name, c.data[0], c.title, c.text))
        foot = QHBoxLayout()
        self.button(foot, "p_add", "list-add", self.add)
        self.button(foot, "p_remove", "list-remove", self.remove)
        self.button(foot, "p_export", "document-export", self.export)
        self.drop = self.button(foot, "p_delete", "edit-delete", self.delete)
        foot.addStretch()
        self.go = self.button(foot, "p_apply", "download", self.apply)
        self.go.setObjectName("primary")
        right.addLayout(foot)
        self.list.currentRowChanged.connect(self.show_profile)
        self.cards.ticked.connect(self.count)
        self.reload()

    def button(self, layout, key, theme_icon, action):
        button = QPushButton(tr(key))
        button.setIcon(icon(theme_icon))
        button.clicked.connect(lambda _: action())
        layout.addWidget(button)
        return button

    def reload(self, select=None):
        self.entries = [(tr(k), profiles.clean(v), ICONS[k], False) for k, v in profiles.BUILTIN.items()]
        self.entries += [(n, p, "bookmarks", True) for n, p in profiles.own().items()]
        self.list.blockSignals(True)
        self.list.clear()
        for name, _, picture, mine in self.entries:
            QListWidgetItem(icon(picture), f"{name} {tr('p_own')}" if mine else name, self.list)
        self.list.blockSignals(False)
        row = next((i for i, e in enumerate(self.entries) if e[0] == select and e[3]), 0)
        self.list.setCurrentRow(row)
        self.show_profile()

    def current(self):
        row = self.list.currentRow()
        return self.entries[row] if 0 <= row < len(self.entries) else None

    def show_profile(self, *_):
        self.ask.hide()
        self.details.hide()
        self.group = ""
        self.show_filters()
        self.fill()

    def fill(self, ticks={}):
        entry = self.current()
        if not entry:
            return
        name, profile, picture, mine = entry
        self.title.setText(f"{name} · {sum(len(profile[k]) for k in profiles.KINDS)}")
        self.drop.setEnabled(mine)
        have = {(p.source, p.name) for p in self.packages()}
        cards = []
        for kind in profiles.KINDS:
            source, extra = "flatpak" if kind.endswith("flatpaks") else "rpm", kind.startswith("extra_")
            for program in profile[kind]:
                there = (source, program) in have
                title, text = about.program(program)
                chips = [(source, "#9db6d0")]
                if extra:
                    chips.append((tr("p_extra"), "#e3c58a"))
                if there:
                    chips.append((tr("have"), "#8fb89a"))
                cards.append(Card(program, title, text, chips, checked=None if there else ticks.get((source, program), not extra),
                                  data=(source, kind)))
        self.every = cards
        self.show_group()

    def groups(self):
        entry = self.current()
        key = next((k for k in profiles.BUILTIN if tr(k) == entry[0]), "") if entry and not entry[3] else ""
        return {name: set(names.split()) for name, names in profiles.GROUPS.get(key, ())}

    def show_filters(self):
        while self.filters.count():
            widget = self.filters.takeAt(0).widget()
            if widget:
                widget.hide()
                widget.deleteLater()
        groups = self.groups()
        if not groups:
            return
        for name in ("", *groups):
            button = QPushButton(tr(name or "gr_all"), objectName="chip", checkable=True)
            button.setChecked(name == self.group)
            button.setAutoExclusive(True)
            button.clicked.connect(lambda _, n=name: self.choose_group(n))
            self.filters.addWidget(button)
        self.filters.addStretch()

    def choose_group(self, name):
        self.group = name
        self.show_group()

    def show_group(self):
        """Ticks live in self.every, so filtering never loses them."""
        wanted = self.groups().get(self.group)
        self.cards.show_cards([c for c in self.every if wanted is None or c.name in wanted])
        self.count()

    def refresh(self):
        """A new scan: the user's ticks and an open question stay."""
        self.fill({(card.data[0], card.name): card.checked for card in self.every if card.checked is not None})

    def set_ticks(self, value):
        """value(card) for every program that is not installed yet."""
        for card in self.every:
            if card.checked is not None:
                card.checked = value(card)
        self.cards.repaint_cards()

    def mark(self, on):
        self.set_ticks(lambda card: on)

    def base(self):
        self.set_ticks(lambda card: not card.data[1].startswith("extra_"))

    def wanted(self):
        return [(card.name, card.data[0]) for card in self.every if card.checked]

    def count(self, *_):
        number = len(self.wanted())
        self.go.setText(tr("p_install", number))
        self.go.setEnabled(bool(number) and bool(self.packages()))

    def keep(self, name, profile):
        try:
            profiles.store(name, profile)
        except OSError as error:
            self.ask.message(str(error))
            return
        self.reload(profiles.safe_name(name))

    def ask_name(self, default, then):
        def named(text):
            name = profiles.safe_name(text)
            if name:
                then(name)
        self.ask.ask_text(tr("p_name"), default, named)

    def new(self):
        self.ask_name("", lambda name: self.keep(name, {}))

    def snapshot(self):
        if self.packages():
            self.ask_name("", lambda name: self.keep(name, profiles.current(self.packages())))

    def change(self, edit):
        """Edit the current profile; a built-in one is first copied to the user's own."""
        name, profile, _, mine = self.current()
        def save(target):
            edit(profile)
            self.keep(target, profile)
        if mine:
            save(name)
        else:
            self.ask_name(name, save)

    def add(self):
        def added(text):
            program = text.strip()
            if profiles.NAME.fullmatch(program):
                kind = "flatpaks" if program.count(".") >= 2 else "rpms"
                self.change(lambda p: p[kind].append(program) if program not in p[kind] else None)
        self.ask.ask_text(tr("find"), "", added)

    def remove(self):
        card = self.cards.current()
        if card:
            self.change(lambda p: p[card.data[1]].remove(card.name))

    def delete(self):
        name, _, _, mine = self.current()
        def gone():
            (profiles.FOLDER / f"{name}.json").unlink(missing_ok=True)
            self.reload()
        if mine:
            self.ask.confirm(f"{tr('p_delete')}: {name}?", gone)

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("p_export"), "profile.json", "*.json")
        if path:
            try:
                profiles.save(path, self.current()[1])
            except OSError as error:
                self.ask.message(str(error))

    def load(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("p_load"), "", "*.json")
        if not path:
            return
        try:
            data = profiles.load(path)
        except (OSError, ValueError) as error:
            self.ask.message(str(error))
            return
        self.ask_name(path.rsplit("/", 1)[-1][:-5], lambda name: self.keep(name, data))

    def apply(self):
        profile = self.current()[1]
        if profile["settings"]:
            profiles.apply_settings(profile)
        wanted = self.wanted()
        self.install.emit("setup", [n for n, s in wanted if s == "rpm"],
                          [(n, "flathub") for n, s in wanted if s == "flatpak"])
