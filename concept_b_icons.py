from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PyQt5.QtWidgets import QPushButton


def line_icon(name, color="#242c39", size=20):
    pixmap = QPixmap(size * 2, size * 2)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / 24, size / 24)
    p.setPen(QPen(QColor(color), 1.65, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))

    def line(*points):
        path = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            path.lineTo(*point)
        p.drawPath(path)

    def box(x, y, w, h, radius=1.5):
        p.drawRoundedRect(QRectF(x, y, w, h), radius, radius)

    if name == "overview":
        line((3, 11), (12, 3), (21, 11))
        line((5, 10), (5, 21), (10, 21), (10, 15), (14, 15), (14, 21), (19, 21), (19, 10))
    elif name == "cleanup":
        for x in (4, 13):
            for y in (4, 13):
                box(x, y, 7, 7)
    elif name == "apps":
        box(3, 4, 18, 13)
        line((12, 17), (12, 21))
        line((8, 21), (16, 21))
    elif name == "startup":
        line((6, 4), (20, 12), (6, 20), (6, 4))
    elif name == "storage":
        line((3, 6), (21, 6))
        line((9, 6), (9, 3), (15, 3), (15, 6))
        line((5, 6), (6, 21), (18, 21), (19, 6))
        line((10, 10), (10, 17))
        line((14, 10), (14, 17))
    elif name == "tools":
        path = QPainterPath(QPointF(14, 5))
        path.cubicTo(16, 2, 19, 2, 21, 3)
        path.lineTo(17, 7)
        path.lineTo(18, 10)
        path.lineTo(22, 6)
        path.cubicTo(23, 11, 19, 14, 15, 13)
        path.lineTo(7, 21)
        path.cubicTo(4, 24, 1, 20, 4, 17)
        path.lineTo(12, 9)
        path.cubicTo(12, 8, 12, 6, 14, 5)
        p.drawPath(path)
    elif name == "settings":
        line((10, 3), (14, 3), (15, 6), (18, 6), (21, 9), (19, 12),
             (21, 15), (18, 18), (15, 18), (14, 21), (10, 21), (9, 18),
             (6, 18), (3, 15), (5, 12), (3, 9), (6, 6), (9, 6), (10, 3))
        p.drawEllipse(QRectF(9, 9, 6, 6))
    elif name == "about":
        p.drawEllipse(QRectF(3, 3, 18, 18))
        p.drawPoint(QPointF(12, 8))
        line((12, 11), (12, 16))
    elif name == "preview":
        path = QPainterPath(QPointF(2, 12))
        path.cubicTo(8, 4, 16, 4, 22, 12)
        path.cubicTo(16, 20, 8, 20, 2, 12)
        p.drawPath(path)
        p.drawEllipse(QRectF(9, 9, 6, 6))
    elif name == "shield":
        path = QPainterPath(QPointF(12, 3))
        path.lineTo(20, 6)
        path.lineTo(20, 12)
        path.cubicTo(20, 16, 16, 20, 12, 22)
        path.cubicTo(8, 20, 4, 16, 4, 12)
        path.lineTo(4, 6)
        path.closeSubpath()
        p.drawPath(path)
        line((8, 12), (11, 15), (16, 10))
    elif name == "search":
        p.drawEllipse(QRectF(4, 4, 12, 12))
        line((14.5, 14.5), (21, 21))
    elif name == "database":
        p.drawEllipse(QRectF(4, 3, 16, 6))
        p.drawArc(QRectF(4, 10, 16, 6), 180 * 16, 180 * 16)
        p.drawArc(QRectF(4, 15, 16, 6), 180 * 16, 180 * 16)
        line((4, 6), (4, 18))
        line((20, 6), (20, 18))
    elif name == "check":
        line((4, 12), (9, 17), (20, 6))
    p.end()
    return QIcon(pixmap)


class NavigationTab(QPushButton):
    def __init__(self, section):
        super().__init__()
        self.setCheckable(True)
        self.setMinimumHeight(58)
        self.setCursor(Qt.PointingHandCursor)
        self.normal_icon = line_icon(section)
        self.active_icon = line_icon(section, "#0068ed")

    def paintEvent(self, event):
        active = self.isChecked()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.underMouse():
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#f3f6fa"))
            p.drawRoundedRect(self.rect(), 7, 7)
        if active:
            p.setPen(QPen(QColor("#0068ed"), 3, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(14, self.height() - 2, self.width() - 14, self.height() - 2)
        icon = self.active_icon if active else self.normal_icon
        x = self.width() // 2 - 10
        icon.paint(p, x, 8, 20, 20)
        font = self.font()
        font.setPixelSize(13)
        font.setBold(active)
        p.setFont(font)
        p.setPen(QColor("#0054c6" if active else "#202a38"))
        p.drawText(0, 31, self.width(), 19, Qt.AlignCenter, self.text())
        if self.hasFocus():
            p.setPen(QPen(QColor("#4385db"), 1, Qt.DotLine))
            p.drawRoundedRect(self.rect().adjusted(2, 2, -3, -3), 5, 5)
