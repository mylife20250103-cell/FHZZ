from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from app.ui_icons import navigation_icon


class ModuleCard(QFrame):
    """工作台上的模块入口。"""

    clicked = Signal(str)

    def __init__(self, route: str, title: str, description: str, *, featured: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("ModuleCard")
        self.setProperty("featured", featured)
        self.setMinimumHeight(156)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 14)
        root.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(12)
        icon = QLabel()
        icon.setObjectName("ModuleIcon")
        icon.setFixedSize(40, 40)
        icon.setAlignment(Qt.AlignCenter)
        icon.setPixmap(navigation_icon(route, color="#1559D1").pixmap(QSize(22, 22)))

        title_box = QVBoxLayout()
        title_box.setSpacing(4)
        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        description_label = QLabel(description)
        description_label.setObjectName("SecondaryText")
        description_label.setWordWrap(True)
        title_box.addWidget(title_label)
        title_box.addWidget(description_label)
        header.addWidget(icon, alignment=Qt.AlignTop)
        header.addLayout(title_box, 1)
        root.addLayout(header)
        root.addStretch()

        button = QPushButton(f"打开{title}  ›")
        button.setObjectName("PrimaryButton" if featured else "SecondaryButton")
        button.setCursor(Qt.PointingHandCursor)
        button.clicked.connect(lambda: self.clicked.emit(route))
        root.addWidget(button, alignment=Qt.AlignLeft)
