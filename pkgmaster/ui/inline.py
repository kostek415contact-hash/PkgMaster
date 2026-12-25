"""Questions asked inside the page, instead of popup windows."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QCompleter, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton
from .rows import Combo
from ..i18n import tr

class InlineBar(QFrame):
    def __init__(self):
        super().__init__(objectName="ask")
        row = QHBoxLayout(self)
        self.label = QLabel(wordWrap=True)
        self.field = QLineEdit()
        self.choice = Combo()
        self.choice.setEditable(True)
        self.choice.setInsertPolicy(Combo.InsertPolicy.NoInsert)
        self.choice.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.choice.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.ok = QPushButton(tr("ok"), objectName="primary")
        self.cancel = QPushButton(tr("cancel_ask"))
        row.addWidget(self.label, 1)
        for widget in (self.field, self.choice, self.ok, self.cancel):
            row.addWidget(widget)
        self.answer = None
        self.ok.clicked.connect(lambda _: self.accept())
        self.cancel.clicked.connect(lambda _: self.hide())
        self.field.returnPressed.connect(self.accept)
        self.hide()

    def _open(self, text, answer, field=False, choice=False, cancel=True):
        self.answer = answer
        self.label.setText(text)
        self.field.setVisible(field)
        self.choice.setVisible(choice)
        self.cancel.setVisible(cancel)
        self.show()

    def ask_text(self, text, default, then):
        self.field.setText(default)
        self._open(text, lambda: then(self.field.text()), field=True)
        self.field.setFocus()
        self.field.selectAll()

    def ask_choice(self, text, choices, then):
        self.choice.clear()
        self.choice.addItems(choices)
        self._open(text, lambda: then(self.choice.currentText()), choice=True)
        self.choice.setFocus()

    def confirm(self, text, then):
        self._open(text, then)
        self.cancel.setFocus()

    def message(self, text):
        self._open(text, lambda: None, cancel=False)

    def accept(self):
        answer, self.answer = self.answer, None
        self.hide()             # before the answer, which may ask the next question
        if answer:
            answer()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()
        else:
            super().keyPressEvent(event)
