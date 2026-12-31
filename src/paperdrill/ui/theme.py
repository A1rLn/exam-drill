# -*- coding: utf-8 -*-
"""刷题匠 PaperDrill —— Qt 视觉主题（设计令牌 + QSS 生成）。

设计要点
--------
* **令牌集中**：颜色、间距、圆角、字号只在 :data:`PALETTES` 里定义一次，
  QSS 与自绘控件（``ProgressRing`` 等）都从这里取值，改一处即可全局生效；
* **三档主题**：``light`` / ``dark`` / ``system``（跟随系统深浅色）；
* **可校验**：提供对比度计算，测试可断言正文对比度满足 WCAG AA（≥ 4.5:1）；
* Qt 6 默认启用高 DPI 缩放，尺寸一律使用**逻辑像素**。
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Iterable

from PySide6.QtGui import QColor, QFont, QPalette

__all__ = [
    "Theme", "LIGHT", "DARK", "PALETTES", "THEME_MODES",
    "contrast_ratio", "relative_luminance", "resolve_mode",
    "font_family", "build_stylesheet", "apply_theme", "theme_for",
]


# ---------------------------------------------------------------- 字体
FONT_CANDIDATES = (
    "Microsoft YaHei UI",
    "Microsoft YaHei",
    "PingFang SC",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
)


def font_family() -> str:
    """返回本机可用的首个中文字体族；都不可用时交给 Qt 默认字体。"""
    try:
        from PySide6.QtGui import QFontDatabase

        families = set(QFontDatabase.families())
        for name in FONT_CANDIDATES:
            if name in families:
                return name
    except Exception:
        pass
    return FONT_CANDIDATES[0]


@dataclass(frozen=True)
class Theme:
    """一套主题的设计令牌。"""

    name: str
    dark: bool

    # 背景层次
    bg: str
    surface: str
    surface_alt: str
    surface_hover: str
    border: str
    border_strong: str

    # 文本
    text: str
    text_muted: str
    text_faint: str
    text_inverse: str

    # 语义色
    primary: str
    primary_hover: str
    primary_weak: str
    success: str
    success_weak: str
    danger: str
    danger_weak: str
    warning: str
    warning_weak: str
    focus: str
    selection: str        # 表格/列表选中行底色（比 primary_weak 更实，保证"看得出选中"）

    # 尺寸与排版
    radius: int = 9
    radius_card: int = 14
    space_xs: int = 4
    space_sm: int = 8
    space_md: int = 12
    space_lg: int = 16
    space_xl: int = 24
    font_size: int = 12
    font_size_stem: int = 13
    font_size_small: int = 11
    font_size_title: int = 15
    font_size_hero: int = 30

    # ------------------------------------------------------------ 便捷
    def color(self, key: str) -> QColor:
        return QColor(getattr(self, key))

    def css_color(self, key: str) -> str:
        return getattr(self, key)

    def to_font(self, size: int | None = None, bold: bool = False) -> QFont:
        font = QFont(font_family(), int(size or self.font_size))
        font.setBold(bool(bold))
        try:
            font.setHintingPreference(QFont.PreferFullHinting)
        except Exception:
            pass
        return font


LIGHT = Theme(
    name="light",
    dark=False,
    bg="#F1F5F9",
    surface="#FFFFFF",
    surface_alt="#EEF2F6",
    surface_hover="#E0E7FF",
    border="#CBD5E1",
    border_strong="#94A3B8",
    text="#0F172A",
    text_muted="#475569",
    text_faint="#64748B",
    text_inverse="#FFFFFF",
    # 晨雾靛蓝：#FFFFFF on #4338CA ≈ 7.9:1，远超 WCAG AA
    primary="#4338CA",
    primary_hover="#3730A3",
    primary_weak="#EEF2FF",
    success="#059669",
    success_weak="#ECFDF5",
    danger="#DC2626",
    danger_weak="#FEF2F2",
    warning="#D97706",
    warning_weak="#FFFBEB",
    focus="#6366F1",
    selection="#E0E7FF",
)

DARK = Theme(
    name="dark",
    dark=True,
    bg="#0D1117",
    surface="#161B26",
    surface_alt="#1F2736",
    surface_hover="#283247",
    border="#2D374B",
    border_strong="#475569",
    text="#F1F5F9",
    text_muted="#B4C0D3",
    text_faint="#7F8EA3",
    text_inverse="#0B0F1A",
    primary="#818CF8",
    primary_hover="#A5B4FC",
    primary_weak="#1E2346",
    success="#34D399",
    success_weak="#0F2E24",
    danger="#FB7185",
    danger_weak="#381822",
    warning="#FBBF24",
    warning_weak="#362912",
    focus="#818CF8",
    selection="#262D59",
)

PALETTES = {"light": LIGHT, "dark": DARK}
THEME_MODES = ("system", "light", "dark")


def theme_for(mode: str) -> Theme:
    """把 ``system``/``light``/``dark`` 解析为具体主题对象。"""
    return PALETTES["dark" if resolve_mode(mode) == "dark" else "light"]


def resolve_mode(mode: str) -> str:
    """``system`` → 依据系统配色解析为 ``light`` 或 ``dark``；非法值按 ``system``。"""
    mode = (mode or "system").strip().lower()
    if mode in ("light", "dark"):
        return mode
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QGuiApplication

        hints = QGuiApplication.styleHints() if QGuiApplication.instance() else None
        if hints is not None:
            try:
                scheme = hints.colorScheme()
                if scheme == Qt.ColorScheme.Dark:
                    return "dark"
                if scheme == Qt.ColorScheme.Light:
                    return "light"
            except Exception:
                pass
        # 退化：用调色板窗口色的亮度推断
        app = QGuiApplication.instance()
        if app is not None:
            col = app.palette().color(QPalette.Window)
            return "dark" if col.lightness() < 128 else "light"
    except Exception:
        pass
    return "light"


# ---------------------------------------------------------------- 对比度
def _channel(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4


def relative_luminance(color: "str | QColor") -> float:
    """WCAG 相对亮度（0=黑，1=白）。"""
    c = QColor(color) if not isinstance(color, QColor) else color
    r, g, b = _channel(c.redF()), _channel(c.greenF()), _channel(c.blueF())
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(foreground: "str | QColor", background: "str | QColor") -> float:
    """WCAG 对比度（1:1 ~ 21:1）；正文建议 ≥ 4.5。"""
    l1 = relative_luminance(foreground)
    l2 = relative_luminance(background)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


# ---------------------------------------------------------------- 自绘小图标
_ARROW_CACHE: dict[tuple[str, str], str] = {}
_CHECK_CACHE: dict[str, str] = {}
_RADIO_CACHE: dict[str, str] = {}


def _arrow_icon(color: str, up: bool) -> str:
    """生成 spinbox / combobox 上下箭头的小 PNG（QSS 一旦美化子控件就不再画原生箭头）。

    画到系统临时目录（ASCII 路径，避免中文路径在 QSS url 里出问题），按颜色缓存。
    任何异常都返回空串，让样式退化为"没有箭头"而不是崩溃。
    """
    key = (color, "up" if up else "down")
    cached = _ARROW_CACHE.get(key)
    if cached:
        return cached
    try:
        import tempfile
        from pathlib import Path

        from PySide6.QtCore import QPoint, Qt
        from PySide6.QtGui import QColor, QPainter, QPixmap, QPolygon

        size = 14
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setBrush(QColor(color))
        painter.setPen(Qt.NoPen)
        if up:
            points = [QPoint(3, 9), QPoint(11, 9), QPoint(7, 4)]
        else:
            points = [QPoint(3, 5), QPoint(11, 5), QPoint(7, 10)]
        painter.drawPolygon(QPolygon(points))
        painter.end()

        out = Path(tempfile.gettempdir()) / "paperdrill_ui" / \
            f"arrow_{key[1]}_{color.lstrip('#')}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        pixmap.save(str(out), "PNG")
        _ARROW_CACHE[key] = out.as_posix()
        return _ARROW_CACHE[key]
    except Exception:
        return ""


def _check_icon(color: str) -> str:
    """生成复选框勾选态的对勾 PNG，写到系统临时目录并按颜色缓存。"""
    cached = _CHECK_CACHE.get(color)
    if cached:
        return cached
    try:
        import tempfile
        from pathlib import Path

        from PySide6.QtCore import QPointF, Qt
        from PySide6.QtGui import QColor, QPainter, QPen, QPixmap

        size = 14
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing, True)
        pen = QPen(QColor(color), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        painter.drawLine(QPointF(2.8, 7.2), QPointF(5.8, 10.3))
        painter.drawLine(QPointF(5.8, 10.3), QPointF(11.3, 3.8))
        painter.end()

        out = Path(tempfile.gettempdir()) / "paperdrill_ui" / f"check_{color.lstrip('#')}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        pixmap.save(str(out), "PNG")
        _CHECK_CACHE[color] = out.as_posix()
        return _CHECK_CACHE[color]
    except Exception:
        return ""


def _radio_dot_icon(color: str) -> str:
    """生成单选框选中态的居中圆点 PNG，写到系统临时目录并按颜色缓存。"""
    cached = _RADIO_CACHE.get(color)
    if cached:
        return cached
    try:
        import tempfile
        from pathlib import Path

        from PySide6.QtCore import QPointF, Qt
        from PySide6.QtGui import QColor, QPainter, QPixmap

        size = 14
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setBrush(QColor(color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(7.0, 7.0), 3.3, 3.3)
        painter.end()

        out = Path(tempfile.gettempdir()) / "paperdrill_ui" / f"radio_{color.lstrip('#')}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        pixmap.save(str(out), "PNG")
        _RADIO_CACHE[color] = out.as_posix()
        return _RADIO_CACHE[color]
    except Exception:
        return ""


# ---------------------------------------------------------------- QSS
def build_stylesheet(theme: Theme) -> str:
    """按设计令牌生成整窗 QSS。"""
    t = theme
    family = font_family()
    up_icon = _arrow_icon(t.text, True)
    down_icon = _arrow_icon(t.text, False)
    check_icon = _check_icon(t.text_inverse)
    radio_icon = _radio_dot_icon(t.text_inverse)
    arrow_css = ""
    if up_icon and down_icon:
        arrow_css = (
            f'QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{up_icon}");'
            f' width: 9px; height: 9px; }}\n'
            f'QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{down_icon}");'
            f' width: 9px; height: 9px; }}\n'
            f'QComboBox::down-arrow {{ image: url("{down_icon}");'
            f' width: 10px; height: 10px; }}\n'
        )
    check_img_css = f'    image: url("{check_icon}");\n' if check_icon else ""
    radio_img_css = f'    image: url("{radio_icon}");\n' if radio_icon else ""
    if t.dark:
        primary_grad = "qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #939DFB, stop:1 #7C87F7)"
        primary_hover_grad = "qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #A5B4FC, stop:1 #818CF8)"
        btn_bg = "#222B3D"
        btn_border = "#334155"
        btn_bottom = "#475569"
        ghost_border = "#373E73"
        danger_border = "#9F1239"
        disabled_bg = "#131824"
        disabled_border = "#232C3F"
        table_head_bg = "#1B2333"
    else:
        primary_grad = "qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #4F46E5, stop:1 #4338CA)"
        primary_hover_grad = "qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #4338CA, stop:1 #3730A3)"
        btn_bg = "#FFFFFF"
        btn_border = "#CBD5E1"
        btn_bottom = "#94A3B8"
        ghost_border = "#C7D2FE"
        danger_border = "#FCA5A5"
        disabled_bg = "#F1F5F9"
        disabled_border = "#E2E8F0"
        table_head_bg = "#F8FAFC"
    return f"""
/* ---------------- 基础 ---------------- */
QWidget {{
    background: transparent;
    color: {t.text};
    font-family: "{family}";
    font-size: {t.font_size}px;
}}
QMainWindow, QDialog, #AppRoot {{
    background: {t.bg};
}}
QToolTip {{
    background: {t.surface};
    color: {t.text};
    border: 1px solid {t.border};
    border-radius: {t.radius}px;
    padding: 6px 10px;
}}

/* ---------------- 侧边导航 ---------------- */
#SideBar {{
    background: {t.surface};
    border-right: 1px solid {t.border};
}}
#SideBarBrand {{
    color: {t.primary};
    font-size: {t.font_size_title + 3}px;
    font-weight: 700;
}}
#SideBarSub {{
    color: {t.text_faint};
    font-size: {t.font_size_small}px;
}}
QPushButton#NavButton {{
    background: {t.bg};
    border: 1px solid transparent;
    border-radius: 10px;
    color: {t.text};
    padding: 11px 16px;
    text-align: left;
    font-size: {t.font_size}px;
    font-weight: 600;
}}
QPushButton#NavButton:hover {{
    background: {t.primary_weak};
    border-color: {ghost_border};
    color: {t.primary};
}}
QPushButton#NavButton:focus {{
    outline: none;
    border: 1.5px solid {t.focus};
}}
QPushButton#NavButton[active="true"] {{
    background: {primary_grad};
    border: 1px solid {t.primary};
    color: {t.text_inverse};
    font-weight: 700;
}}

/* ---------------- 卡片 ---------------- */
#Card {{
    background: {t.surface};
    border: 1px solid {t.border};
    border-radius: {t.radius_card}px;
}}
#CardTitle {{
    color: {t.text};
    font-size: {t.font_size + 1}px;
    font-weight: 700;
}}
#CardHint {{
    color: {t.text_muted};
    font-size: {t.font_size_small}px;
}}
#SectionLabel {{
    color: {t.text_muted};
    font-size: {t.font_size_small}px;
    font-weight: 600;
    letter-spacing: 0.4px;
}}
#HeroNumber {{
    color: {t.text};
    font-size: {t.font_size_hero}px;
    font-weight: 700;
}}
#Muted {{
    color: {t.text_muted};
}}
#Faint {{
    color: {t.text_faint};
    font-size: {t.font_size_small}px;
}}
#Feedback[state="correct"] {{ color: {t.success}; font-weight: 700; }}
#Feedback[state="wrong"]   {{ color: {t.danger};  font-weight: 700; }}
#Feedback[state="reveal"]  {{ color: {t.warning}; font-weight: 700; }}
#Feedback[state="info"]    {{ color: {t.primary}; font-weight: 600; }}
#Feedback[state="empty"]   {{ color: {t.text_muted}; font-weight: 600; }}
#Feedback[state="idle"]    {{ color: {t.text_muted}; }}
#AnalysisText {{ color: {t.text_muted}; }}
#StemText {{
    color: {t.text};
    font-size: {t.font_size_stem}px;
}}
#TopBar {{
    background: {t.surface};
    border-bottom: 1px solid {t.border};
}}
#StatusBar {{
    background: {t.surface};
    border-top: 1px solid {t.border};
    color: {t.text_muted};
    font-size: {t.font_size_small}px;
}}

/* ---------------- 按钮 ---------------- */
QPushButton {{
    background: {btn_bg};
    border: 1px solid {btn_border};
    border-bottom: 2px solid {btn_bottom};
    border-radius: {t.radius}px;
    color: {t.text};
    font-weight: 600;
    padding: 7px 16px;
    min-height: 20px;
}}
QPushButton:hover {{
    background: {t.primary_weak};
    border-color: {t.primary};
    color: {t.primary};
}}
QPushButton:pressed {{
    background: {t.selection};
    border-bottom-width: 1px;
}}
QPushButton:focus {{
    outline: none;
    border: 1.5px solid {t.focus};
}}
QPushButton:disabled {{
    color: {t.text_faint};
    background: {disabled_bg};
    border: 1px solid {disabled_border};
    font-weight: 400;
}}
QPushButton[kind="primary"] {{
    background: {primary_grad};
    border: 1px solid {t.primary_hover};
    color: {t.text_inverse};
    font-weight: 700;
}}
QPushButton[kind="primary"]:hover {{
    background: {primary_hover_grad};
    border-color: {t.primary_hover};
    color: {t.text_inverse};
}}
QPushButton[kind="primary"]:disabled {{
    background: {disabled_bg};
    border: 1px solid {disabled_border};
    color: {t.text_faint};
    font-weight: 400;
}}
QPushButton[kind="ghost"] {{
    background: {t.primary_weak};
    border: 1px solid {ghost_border};
    color: {t.primary};
    font-weight: 600;
}}
QPushButton[kind="ghost"]:hover {{
    background: {t.selection};
    border-color: {t.primary};
    color: {t.primary};
}}
QPushButton[kind="ghost"]:disabled {{
    background: {disabled_bg};
    border: 1px solid {disabled_border};
    color: {t.text_faint};
    font-weight: 400;
}}
QPushButton[kind="danger"] {{
    background: {t.danger_weak};
    border: 1px solid {danger_border};
    color: {t.danger};
    font-weight: 600;
}}
QPushButton[kind="danger"]:hover {{
    background: {t.danger};
    border-color: {t.danger};
    color: {t.text_inverse};
}}
QPushButton[kind="danger"]:disabled {{
    background: {disabled_bg};
    border: 1px solid {disabled_border};
    color: {t.text_faint};
    font-weight: 400;
}}

/* ---------------- 菜单栏 ---------------- */
QMenuBar {{
    background: {t.surface};
    color: {t.text};
    border-bottom: 1px solid {t.border};
    padding: 3px 6px;
}}
QMenuBar::item {{
    background: transparent;
    padding: 5px 10px;
    border-radius: 6px;
}}
QMenuBar::item:selected {{
    background: {t.primary_weak};
    color: {t.primary};
    font-weight: 600;
}}
QMenuBar::item:pressed {{
    background: {t.selection};
}}

/* ---------------- 输入 ---------------- */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background: {t.surface};
    border: 1px solid {t.border_strong};
    border-radius: {t.radius}px;
    padding: 5px 10px;
    color: {t.text};
    selection-background-color: {t.primary};
    selection-color: {t.text_inverse};
    min-height: 20px;
}}
QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{
    border-color: {t.focus};
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
    border: 1.5px solid {t.primary};
}}
QComboBox::drop-down {{
    subcontrol-origin: border;
    subcontrol-position: center right;
    width: 24px;
    margin: 1px 1px 1px 0;
    background: transparent;
    border-left: 1px solid {t.border};
    border-top-right-radius: {t.radius - 1}px;
    border-bottom-right-radius: {t.radius - 1}px;
}}
QComboBox::drop-down:hover {{
    background: {t.primary_weak};
}}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 18px;
    margin: 2px 2px 0 0;
    border: none;
    border-radius: 4px;
    background: {t.surface_alt};
}}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 18px;
    margin: 0 2px 2px 0;
    border: none;
    border-radius: 4px;
    background: {t.surface_alt};
}}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
    background: {t.primary_weak};
}}
{arrow_css}QComboBox QAbstractItemView {{
    background: {t.surface};
    border: 1px solid {t.border};
    selection-background-color: {t.selection};
    selection-color: {t.text};
    outline: none;
}}
QCheckBox, QRadioButton {{
    spacing: 8px;
    color: {t.text};
    font-weight: 500;
}}
QCheckBox:hover, QRadioButton:hover {{
    color: {t.primary};
}}
/* 勾选框/单选框：自绘 indicator + 反白对勾/圆点图标，深浅主题都清晰柔和。 */
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1.5px solid {t.border_strong};
    border-radius: 5px;
    background: {t.surface};
}}
QCheckBox::indicator:hover {{ border-color: {t.primary}; }}
QCheckBox::indicator:checked {{
    background: {t.primary};
    border-color: {t.primary};
{check_img_css}}}
QRadioButton::indicator {{
    width: 16px;
    height: 16px;
    border: 1.5px solid {t.border_strong};
    border-radius: 9px;
    background: {t.surface};
}}
QRadioButton::indicator:hover {{ border-color: {t.primary}; }}
QRadioButton::indicator:checked {{
    background: {t.primary};
    border: 1.5px solid {t.primary};
    border-radius: 9px;
{radio_img_css}}}
QCheckBox:disabled, QRadioButton:disabled {{ color: {t.text_faint}; }}

/* ---------------- 表格与列表 ---------------- */
QTableView, QTreeView, QListView {{
    background: {t.surface};
    alternate-background-color: {table_head_bg};
    border: 1px solid {t.border};
    border-radius: {t.radius}px;
    gridline-color: {t.border};
    selection-background-color: {t.selection};
    selection-color: {t.text};
    outline: none;
}}
QTableView::item, QTreeView::item {{
    padding: 6px 10px;
    border: none;
}}
/* 选中行：整行柔和靛蓝高亮，无杂乱逐格竖条 */
QTableView::item:selected, QTreeView::item:selected, QListView::item:selected {{
    background: {t.selection};
    color: {t.text};
    border: none;
}}
QTableView::item:selected:!active, QTreeView::item:selected:!active,
QListView::item:selected:!active {{
    background: {t.surface_alt};
    color: {t.text_muted};
    border: none;
}}
QHeaderView::section {{
    background: {table_head_bg};
    color: {t.text_muted};
    border: none;
    border-bottom: 1px solid {t.border};
    padding: 7px 10px;
    font-weight: 600;
}}
QTableCornerButton::section {{
    background: {table_head_bg};
    border: none;
}}

/* ---------------- 滚动条 ---------------- */
QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: {t.border_strong};
    border-radius: 4px;
    min-height: 28px;
}}
QScrollBar::handle:vertical:hover {{ background: {t.primary}; }}
QScrollBar:horizontal {{
    background: transparent;
    height: 8px;
    margin: 2px;
}}
QScrollBar::handle:horizontal {{
    background: {t.border_strong};
    border-radius: 4px;
    min-width: 28px;
}}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

/* ---------------- 其它 ---------------- */
QScrollArea {{ border: none; background: transparent; }}
QSplitter::handle {{ background: {t.bg}; }}
QSplitter::handle:horizontal {{ width: 8px; }}
QSplitter::handle:hover {{ background: {t.border}; }}
QProgressBar {{
    background: {t.surface_alt};
    border: 1px solid {t.border};
    border-radius: 5px;
    height: 10px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: {t.primary};
    border-radius: 5px;
}}
QTabWidget::pane {{
    border: 1px solid {t.border};
    border-radius: {t.radius}px;
    background: {t.surface};
}}
QTabBar::tab {{
    background: {t.surface_alt};
    color: {t.text_muted};
    padding: 7px 16px;
    border: 1px solid {t.border};
    border-bottom: none;
    border-top-left-radius: 7px;
    border-top-right-radius: 7px;
    margin-right: 4px;
    font-weight: 600;
}}
QTabBar::tab:hover {{
    background: {t.primary_weak};
    color: {t.primary};
}}
QTabBar::tab:selected {{
    background: {t.primary_weak};
    color: {t.primary};
    border-color: {t.primary};
    border-bottom: 3px solid {t.primary};
    font-weight: 700;
}}
QMenu {{
    background: {t.surface};
    border: 1px solid {t.border};
    border-radius: {t.radius}px;
    padding: 4px;
}}
QMenu::item {{
    padding: 6px 24px 6px 20px;
    border-radius: 6px;
}}
QMenu::item:selected {{
    background: {t.primary_weak};
    color: {t.primary};
}}
QMenu::separator {{
    height: 1px;
    background: {t.border};
    margin: 4px 8px;
}}
QMessageBox, QFileDialog {{ background: {t.bg}; }}
"""


def _build_palette(theme: Theme) -> QPalette:
    """同步原生绘制的调色板（工具提示、滚动条箭头等）。"""
    pal = QPalette()
    pal.setColor(QPalette.Window, theme.color("bg"))
    pal.setColor(QPalette.WindowText, theme.color("text"))
    pal.setColor(QPalette.Base, theme.color("surface"))
    pal.setColor(QPalette.AlternateBase, theme.color("surface_alt"))
    pal.setColor(QPalette.Text, theme.color("text"))
    pal.setColor(QPalette.Button, theme.color("surface_alt"))
    pal.setColor(QPalette.ButtonText, theme.color("text"))
    pal.setColor(QPalette.Highlight, theme.color("primary"))
    pal.setColor(QPalette.HighlightedText, theme.color("text_inverse"))
    pal.setColor(QPalette.ToolTipBase, theme.color("surface"))
    pal.setColor(QPalette.ToolTipText, theme.color("text"))
    pal.setColor(QPalette.PlaceholderText, theme.color("text_faint"))
    pal.setColor(QPalette.Disabled, QPalette.Text, theme.color("text_faint"))
    pal.setColor(QPalette.Disabled, QPalette.ButtonText, theme.color("text_faint"))
    pal.setColor(QPalette.Disabled, QPalette.WindowText, theme.color("text_faint"))
    return pal


def apply_theme(app, mode: str = "system", *, force: bool = False) -> Theme:
    """把主题应用到 ``QApplication``，返回实际生效的主题对象。

    若该主题已经是当前生效主题（``app`` 上的 ``paperdrill_theme`` 属性），
    默认直接返回、不重设整窗 QSS：设置 QSS 会让已有控件全部重新 polish，
    700+ 控件时实测约 0.2 s。启动路径由 ``create_application`` 先应用一次主题，
    主窗口构造时再调用一次，重复应用正是启动耗时里白白丢掉的一段。
    需要强制重建（例如主题令牌被外部改动）时传 ``force=True``。
    """
    theme = theme_for(mode)
    if not force:
        try:
            if app.property("paperdrill_theme") == theme.name:
                return theme
        except Exception:
            pass
    try:
        app.setStyleSheet(build_stylesheet(theme))
        app.setPalette(_build_palette(theme))
    except Exception:
        pass
    try:
        app.setProperty("paperdrill_theme", theme.name)
    except Exception:
        pass
    return theme


def theme_field_names() -> Iterable[str]:
    """令牌字段名（测试用来断言两套主题字段齐全）。"""
    return tuple(f.name for f in fields(Theme) if f.name not in ("name", "dark"))
