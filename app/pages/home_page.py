from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget

from app.widgets.module_card import ModuleCard


class HomePage(QWidget):
    navigate_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        page = QVBoxLayout(self)
        page.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        page.addWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)
        root = QVBoxLayout(container)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("工作台")
        title.setObjectName("PageTitle")
        date = QLabel(datetime.now().strftime("%Y-%m-%d"))
        date.setObjectName("WorkspaceDate")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(date, alignment=Qt.AlignVCenter)
        root.addLayout(header)

        modules = (
            ("invoice", "发票中心", "扫描原始发票、合并货件并检查批次结果。"),
            ("reconciliation", "货件数据核对", "粘贴货代报数，找出超限并需要申请重测的货件。"),
            ("inquiry", "询价中心", "汇总发货明细，生成给物流商的询价表。"),
            ("tracking", "发货追踪", "按 FBA 查看发货记录、运单和物流进度。"),
            ("watchlist", "重点追踪", "按店铺和品名查看最近 60 天的重点运输记录。"),
            ("customs", "发票报关修改", "按区域规则预览并修改发票中的报关字段。"),
            ("batch_edit", "批量修改单元格值", "批量修改 Excel 单元格，或按规则调整物流渠道。"),
            ("sensitive", "敏感词检查", "检查产品品名和材质是否命中物流敏感词。"),
            ("maintain", "维护", "查看和打开中央物流地址库等公共文件。"),
        )

        cards = QGridLayout()
        cards.setHorizontalSpacing(14)
        cards.setVerticalSpacing(14)
        for index, (route, label, description) in enumerate(modules):
            card = ModuleCard(route, label, description, featured=route == "invoice")
            card.clicked.connect(self.navigate_requested)
            row, column = divmod(index, 3)
            cards.addWidget(card, row, column)
        for column in range(3):
            cards.setColumnStretch(column, 1)
        root.addLayout(cards)
        root.addStretch()
