from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

def card(icon, title, text, button, action):
    frame = QFrame(objectName="card")
    row = QHBoxLayout(frame)
    picture = QLabel()
    picture.setPixmap(QIcon.fromTheme(icon).pixmap(40, 40))
    words = QVBoxLayout()
    words.addWidget(QLabel(title, objectName="title"))
    words.addWidget(QLabel(text, objectName="hint", wordWrap=True))
    push = QPushButton(button, objectName="primary")
    push.clicked.connect(lambda _: action())
    row.addWidget(picture)
    row.addLayout(words, 1)
    row.addWidget(push)
    return frame
