"""发票系统的桌面主题与现有页面使用的样式常量。"""

from pathlib import Path
from string import Template

NAV_ICON_COLOR = "#A6BBDA"
NAV_ICON_ACTIVE_COLOR = "#FFFFFF"

_COLORS = {
    "workspace": "#F0F4FA",
    "surface": "#FFFFFF",
    "text": "#17263A",
    "muted": "#51637B",
    "border": "#D8E2EF",
    "control_border": "#BAC9DD",
    "primary": "#1559D1",
    "primary_hover": "#124CB5",
    "primary_pressed": "#113E91",
    "focus": "#1677FF",
    "selected": "#E6F0FF",
    "selected_text": "#154598",
    "wash": "#F6F9FD",
    "disabled_surface": "#EDF2F8",
    "disabled_text": "#657487",
    "nav_text": NAV_ICON_COLOR,
}


def _theme(stylesheet: str) -> str:
    return Template(stylesheet).substitute(_COLORS)


_SECONDARY_RULES = """
@button {
    background:$surface; color:$text; border:1px solid $control_border;
    border-radius:6px; padding:6px 12px; min-height:20px; font-weight:500;
}
@button:hover { background:$wash; color:$selected_text; border-color:#8DA9D1; }
@button:pressed { background:$selected; border-color:$primary; }
@button:focus { border-color:$focus; }
@button:disabled { background:$disabled_surface; color:$disabled_text; border-color:$border; }
"""

_PRIMARY_RULES = """
@button {
    background:$primary; color:#FFFFFF; border:1px solid $primary;
    border-radius:6px; padding:6px 16px; min-height:20px; font-weight:600;
}
@button:hover { background:$primary_hover; border-color:$primary_hover; }
@button:pressed { background:$primary_pressed; border-color:$primary_pressed; }
@button:focus { border-color:#9FC7FF; }
@button:disabled { background:$disabled_surface; color:$disabled_text; border-color:$border; }
"""

PRIMARY_BUTTON_STYLE = _theme(_PRIMARY_RULES.replace("@button", "QPushButton"))
SECONDARY_BUTTON_STYLE = _theme(_SECONDARY_RULES.replace("@button", "QPushButton"))

CAUTION_BUTTON_STYLE = _theme("""
QPushButton {
    background:#FFF5DF; color:#74420D; border:1px solid #E8C690;
    border-radius:6px; padding:6px 16px; min-height:20px; font-weight:600;
}
QPushButton:hover { background:#FFEDC6; border-color:#BE8B4C; }
QPushButton:pressed { background:#F7DDB3; }
QPushButton:focus { border-color:#9A5B0A; }
QPushButton:disabled { background:$disabled_surface; color:$disabled_text; border-color:$border; }
""")

STATUS_IDLE_STYLE = _theme("padding:9px 12px; color:$muted; background:$wash; border:1px solid $border; border-radius:6px;")
STATUS_INFO_STYLE = "padding:9px 12px; color:#174889; background:#EAF3FF; border:1px solid #C9DFFF; border-radius:6px;"
STATUS_SUCCESS_STYLE = "padding:9px 12px; color:#16643D; background:#E9F7EE; border:1px solid #BAE2CB; border-radius:6px;"
STATUS_ERROR_STYLE = "padding:9px 12px; color:#A62224; background:#FFF0F0; border:1px solid #F2C6C6; border-radius:6px;"
STATUS_WARNING_STYLE = "padding:9px 12px; color:#78490F; background:#FFF5DF; border:1px solid #F1D7A5; border-radius:6px;"

STEP_ACTIVE_STYLE = _theme(
    "color:#FFFFFF; background:$primary; border:1px solid $primary;"
    "border-radius:6px; padding:6px 8px; font-size:12px; font-weight:600;"
)
STEP_DONE_STYLE = (
    "color:#16643D; background:#E9F7EE; border:1px solid #C5E6D2;"
    "border-radius:6px; padding:6px 8px; font-size:12px; font-weight:600;"
)
STEP_PENDING_STYLE = _theme(
    "color:$muted; background:$wash; border:1px solid $border;"
    "border-radius:6px; padding:6px 8px; font-size:12px;"
)
METRIC_STYLE = _theme("font-size:19px; font-weight:600; color:$text;")
METRIC_ID_STYLE = _theme("font-size:15px; font-weight:600; color:$text; min-height:25px;")
PATH_STYLE = _theme(
    "font-size:12px; color:$muted; background:$wash;"
    "border:1px solid $border; border-radius:6px; padding:9px 12px;"
)


def style_table(table) -> None:
    """统一表格的视觉密度，保留编辑、选择、排序和列宽设置。"""
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.verticalHeader().setDefaultSectionSize(34)


_CORE_RULES = """
QMainWindow, QDialog { background:$workspace; }
QWidget { font-family:"Microsoft YaHei UI","Segoe UI"; font-size:13px; color:$text; }
QStackedWidget#PageStack { background:$workspace; }
QLabel { background:transparent; }
QLabel#PageTitle { font-size:27px; font-weight:700; color:$text; }
QLabel#PageSubtitle, QLabel#SecondaryText { font-size:12px; color:$muted; }
QLabel#CardTitle { font-size:15px; font-weight:700; color:$text; }

QFrame#Sidebar { background:#132641; border-right:1px solid #203956; }
QLabel#BrandMark { background:$primary; border:1px solid #3979EA; border-radius:8px; }
QLabel#AppTitle { font-size:17px; font-weight:700; color:#F5F8FF; }
QLabel#AppVersion { font-size:11px; color:$nav_text; }
QLabel#SidebarSection { font-size:11px; font-weight:600; color:$nav_text; padding:4px 8px; }
QFrame#SidebarFooter { background:#1B3150; border:1px solid #2D4766; border-radius:8px; }
QLabel#SidebarInfo { font-size:11px; color:#C4D2E8; }
QPushButton#NavButton {
    background:transparent; border:1px solid transparent; border-radius:6px;
    text-align:left; color:#D7E3F5; padding:7px 10px; font-size:13px; min-height:20px;
}
QPushButton#NavButton:hover { background:#233D60; color:#FFFFFF; }
QPushButton#NavButton:checked { background:#2156AE; color:#FFFFFF; font-weight:700; }
QPushButton#NavButton:pressed { background:#294B77; }
QPushButton#NavButton:focus { border-color:#8BBCFF; }

QFrame#Card, QFrame#ModuleCard {
    background:$surface; border:1px solid $border; border-radius:10px;
}
QFrame#ModuleCard:hover { border-color:#8DA9D1; }
QFrame#ModuleCard[featured="true"] { border-color:#91B8F2; }
QFrame#ModuleCard[featured="true"]:hover { border-color:$primary; }
QLabel#ModuleIcon {
    background:$selected; border:1px solid #D5E5FC; border-radius:8px;
}
QLabel#WorkspaceDate {
    background:$surface; color:$muted; border:1px solid $border;
    border-radius:6px; padding:6px 10px; font-size:12px;
}

QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
    background:$surface; color:$text; border:1px solid $control_border; border-radius:6px;
    padding:5px 8px; min-height:18px; selection-background-color:$primary; selection-color:#FFFFFF;
}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color:$focus;
}
QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {
    background:$disabled_surface; color:$disabled_text; border-color:$border;
}
QComboBox { padding-right:25px; }
QComboBox::drop-down { border:none; width:22px; }
QComboBox::down-arrow, QDateEdit::down-arrow { image:url("__CHEVRON__"); width:12px; height:12px; }
QDateEdit { min-width:110px; max-width:140px; padding-right:23px; }
QDateEdit::drop-down { border:none; width:22px; }
QComboBox QAbstractItemView {
    background:$surface; border:1px solid $control_border; padding:4px;
    selection-background-color:$selected; selection-color:$selected_text;
}
QCheckBox, QRadioButton { spacing:6px; color:$muted; }
QCheckBox:disabled, QRadioButton:disabled { color:$disabled_text; }
QTextEdit, QPlainTextEdit, QListWidget {
    background:$wash; border:1px solid $border; border-radius:6px; padding:6px;
    selection-background-color:$selected; selection-color:$text;
}
QTextEdit:focus, QPlainTextEdit:focus, QListWidget:focus { border-color:$focus; }
QTextEdit:disabled, QPlainTextEdit:disabled, QListWidget:disabled {
    background:$disabled_surface; color:$disabled_text;
}
QListWidget::item { padding:4px 6px; border-radius:4px; }
QListWidget::item:selected { background:$selected; color:$selected_text; }
QMenu { background:$surface; border:1px solid $control_border; padding:5px; }
QMenu::item { padding:6px 22px 6px 12px; border-radius:4px; }
QMenu::item:selected { background:$selected; color:$selected_text; }
QMenu::item:disabled { color:$disabled_text; }
QToolTip { background:$surface; color:$text; border:1px solid $control_border; padding:5px 8px; }

QTabWidget::pane { border:1px solid $border; border-radius:6px; background:$surface; }
QTabBar::tab {
    background:$wash; color:$muted; padding:8px 12px;
    border:1px solid $border; border-top-left-radius:6px; border-top-right-radius:6px;
}
QTabBar::tab:hover { color:$primary; }
QTabBar::tab:selected { color:$selected_text; background:$surface; border-bottom:2px solid $primary; }
QTabBar::tab:focus { border-color:$focus; }
QTabBar::tab:disabled { color:$disabled_text; background:$disabled_surface; }

QTableWidget {
    background:$surface; alternate-background-color:$wash; border:none;
    gridline-color:$border; selection-background-color:$selected; selection-color:$text;
}
QTableWidget::item { padding:4px 8px; border:none; }
QTableWidget::item:selected { background:$selected; color:$text; }
QTableWidget::item:focus { border:1px solid $focus; }
QHeaderView::section {
    background:#EAF0F8; color:#354C68; border:none; border-bottom:1px solid #C5D4E7;
    padding:8px 8px; font-size:12px; font-weight:600;
}
QTableCornerButton::section { background:#EAF0F8; border:none; }
QCalendarWidget QWidget#qt_calendar_navigationbar { background:$wash; }
QCalendarWidget QToolButton { color:$text; background:transparent; border:none; padding:4px; }
QCalendarWidget QAbstractItemView { background:$surface; selection-background-color:$primary; selection-color:#FFFFFF; }

QScrollArea { background:$workspace; border:none; }
QScrollArea > QWidget > QWidget { background:$workspace; }
QScrollBar:vertical { background:transparent; border:none; width:9px; margin:2px 0; }
QScrollBar:horizontal { background:transparent; border:none; height:9px; margin:0 2px; }
QScrollBar::handle:vertical { background:#A8B8CD; border-radius:4px; min-height:30px; }
QScrollBar::handle:horizontal { background:#A8B8CD; border-radius:4px; min-width:30px; }
QScrollBar::handle:hover { background:#7C95B5; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width:0; }
QScrollBar::add-page, QScrollBar::sub-page { background:transparent; }
"""

APP_STYLE = _theme(
    _SECONDARY_RULES.replace("@button", "QPushButton")
    + _PRIMARY_RULES.replace("@button", "QPushButton#PrimaryButton")
    + _CORE_RULES
).replace("__CHEVRON__", (Path(__file__).parent / "assets" / "ui" / "chevron-down.svg").as_posix())
