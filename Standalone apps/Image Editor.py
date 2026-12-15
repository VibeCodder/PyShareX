#!/usr/bin/env python3
"""
Image Editor - standalone image annotation / editing tool (PySide6)
Wyodrębniony z PyshareX (osobna aplikacja).
"""

import sys
import os
import math
import time
import platform
import tempfile
import urllib.request
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QAbstractSpinBox, QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QMenu, QFileDialog, QDialog, QLineEdit,
    QComboBox, QCheckBox, QGroupBox, QScrollArea, QFrame,
    QMessageBox, QListWidget, QListWidgetItem,
    QDialogButtonBox, QSpinBox, QTabWidget, QRadioButton, QButtonGroup,
    QTextEdit, QSizePolicy, QStackedWidget, QColorDialog, QInputDialog,
    QGraphicsScene, QGraphicsView, QGraphicsItem, QGraphicsRectItem,
    QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsPathItem, QGraphicsTextItem,
    QWidgetAction, QTabBar, QGridLayout, QFormLayout, QSlider
)
from PySide6.QtCore import (
    QPointF, Qt, QThread, Signal, QTimer, QSize, QRect, QPoint,
    QElapsedTimer, QLineF, QRectF, QSizeF, QObject, QEvent
)
from PySide6.QtGui import (
    QIcon, QKeySequence, QAction, QMouseEvent, QPixmap, QPainter, QColor,
    QFont, QPen, QBrush, QCursor, QPainterPath, QImage, QPainterPathStroker,
    QFontMetricsF, QShortcut
)
from PySide6.QtSvg import QSvgRenderer

try:
    from PIL import Image, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

IS_WINDOWS = platform.system() == "Windows"
IS_LINUX   = platform.system() == "Linux"


# ── SVG icons ──
_SVG_SELECT = """<svg width="77.068" height="77.068" version="1.1" viewBox="0 0 18.496 18.496" xmlns="http://www.w3.org/2000/svg">
 <path d="m3.8616 1.6312v15.048l3.9126-3.9126 3.0097 4.665 2.3325-1.5048-2.7242-4.3081 4.7557-0.35688z" fill="#fff" stroke="#000" stroke-width="1.5048"/>
</svg>"""

_SVG_RECT_TOOL = """<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
 <rect x="2.6" y="2.6" width="18.8" height="18.8" stroke="#ea3323" stroke-width="2.6"/>
</svg>"""

_SVG_CIRCLE_TOOL = """<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
 <circle cx="12" cy="12" r="9.4" stroke="#ea3323" stroke-width="2.6"/>
</svg>"""

_SVG_LINE_TOOL = """<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
 <line x1="3.5" y1="20.5" x2="20.5" y2="3.5" stroke="#ea3323" stroke-width="2.6" stroke-linecap="round"/>
</svg>"""

_SVG_ARROW_TOOL = """<svg width="32" height="32" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
 <path d="M2 9 H14 V4 L22 12 L14 20 V15 H2 Z" fill="#fff" stroke="#000" stroke-width="1" stroke-linejoin="round"/>
</svg>"""

_SVG_PIXELATE_TOOL = """<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
 <rect x="3" y="3" width="6" height="6" fill="#4a4a4a"/><rect x="9" y="3" width="6" height="6" fill="#9a9a9a"/><rect x="15" y="3" width="6" height="6" fill="#d0d0d0"/>
 <rect x="3" y="9" width="6" height="6" fill="#9a9a9a"/><rect x="9" y="9" width="6" height="6" fill="#d0d0d0"/><rect x="15" y="9" width="6" height="6" fill="#4a4a4a"/>
 <rect x="3" y="15" width="6" height="6" fill="#d0d0d0"/><rect x="9" y="15" width="6" height="6" fill="#4a4a4a"/><rect x="15" y="15" width="6" height="6" fill="#9a9a9a"/>
 <rect x="1.8" y="1.8" width="20.4" height="20.4" stroke="#ea3323" stroke-width="1.6"/>
</svg>"""

_SVG_SPOTLIGHT_TOOL = """<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
 <circle cx="12" cy="12" r="8.6" fill="#b3b3b3"/>
 <g stroke="#333333" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round">
  <path d="M5.8 15.4 L9.2 8.6 L10.2 15.4 M7.3 12.9 H9.9"/>
  <path d="M10.2 15.4 L13.6 8.6 L14.6 15.4 M11.7 12.9 H14.3"/>
  <path d="M14.6 15.4 L18 8.6 L19 15.4 M16.1 12.9 H18.7"/>
 </g>
 <circle cx="12" cy="12" r="9.3" stroke="#ffff00" stroke-width="1.7" stroke-dasharray="3.6 2.3"/>
</svg>"""

_SVG_SMART_ERASER_TOOL = """<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
 <rect x="0.5" y="4" width="23" height="16" fill="#666666"/>
 <g stroke="#333333" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">
  <path d="M3 18.5 L6.2 8.5 L7.6 18.5 M4.2 15.5 H7.2"/>
  <path d="M8.5 18.5 L11.7 8.5 L13.1 18.5 M9.7 15.5 H12.7"/>
  <ellipse cx="16.4" cy="15.2" rx="1.9" ry="2.6"/>
  <ellipse cx="21" cy="15.2" rx="1.9" ry="2.6"/>
 </g>
 <rect x="2.2" y="5.2" width="12.6" height="10.6" fill="#666666" stroke="#2fd10b" stroke-width="1.6" stroke-dasharray="3.2 2"/>
</svg>"""

_SVG_CROP = """<svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
 <path d="M6 1v15a2 2 0 0 0 2 2h15" stroke="#000" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
 <path d="M18 23V8a2 2 0 0 0-2-2H1" stroke="#000" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

_SVG_EMPTY_CANVAS = """<svg width="24" height="24" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
 <path d="M7 21.5 9.6 5.5M17 21.5 14.4 5.5M3.5 21.5h17" stroke="#8a8a8a" stroke-width="1.3" stroke-linecap="round"/>
 <rect x="4.3" y="2.5" width="15.4" height="12" rx="0.6" fill="#ffffff" stroke="#5b5b5b" stroke-width="1.4"/>
</svg>"""

_SVG_ERASER = """<svg width="32" height="32" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
 <defs
     id="defs1">
    <linearGradient
       id="linearGradient4">
      <stop
         style="stop-color:#ffffff;stop-opacity:1;"
         offset="0.5"
         id="stop4" />
      <stop
         style="stop-color:#ef5da8;stop-opacity:1;"
         offset="0.5"
         id="stop5" />
    </linearGradient>
    <clipPath
       id="eraserBodyClip">
      <rect
         x="4"
         y="6"
         width="16"
         height="11"
         rx="2.4000001"
         id="rect1" />
    </clipPath>
    <linearGradient
       xlink:href="#linearGradient4"
       id="linearGradient5"
       x1="3.3000021"
       y1="11.499998"
       x2="20.700001"
       y2="11.499998"
       gradientUnits="userSpaceOnUse" />
  </defs>
  <path
     d="M 3,21.5 H 9"
     stroke="#ffffff"
     stroke-width="1.8"
     stroke-linecap="round"
     id="path1" />
  <g
     transform="rotate(-35,12,12)"
     id="g4">
    <rect
       x="4"
       y="6"
       width="16"
       height="11"
       rx="2.4000001"
       fill="#ffffff"
       id="rect2"
       style="display:none" />
    <rect
       x="4"
       y="6"
       width="16"
       height="5.5"
       fill="#ef5da8"
       clip-path="url(#eraserBodyClip)"
       id="rect3"
       style="display:none" />
    <path
       id="rect4"
       style="display:inline;fill:url(#linearGradient5);stroke:#1a1a1a;stroke-width:1.4"
       d="M 6.4000001,6 H 17.6 C 18.9296,6 20,7.0704 20,8.4000001 V 14.6 C 20,15.9296 18.9296,17 17.6,17 H 6.4000001 C 5.0704,17 4,15.9296 4,14.6 V 8.4000001 C 4,7.0704 5.0704,6 6.4000001,6 Z" />
  </g>
</svg>"""

_SVG_COLOR_TOOLS = """<svg width="52" height="24" viewBox="0 0 52 24" xmlns="http://www.w3.org/2000/svg">
 <path d="M12 2.2C6.2 2.2 2 6.4 2 11.6c0 5.4 4.4 9.6 9.6 9.6 1.5 0 2.3-.9 2.3-2 0-.6-.3-1.1-.6-1.5-.4-.5-.6-.9-.6-1.5 0-1.1.9-2 2-2h2.6c3 0 5.2-2.2 5.2-5.1C22.5 5.5 18 2.2 12 2.2z" fill="#ffffff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/>
 <circle cx="6.6" cy="11" r="1.9" fill="#ea3323" stroke="#000" stroke-width="0.5"/>
 <circle cx="9.4" cy="6.6" r="1.9" fill="#f5c518" stroke="#000" stroke-width="0.5"/>
 <circle cx="14.6" cy="5.8" r="1.9" fill="#2ecc40" stroke="#000" stroke-width="0.5"/>
 <circle cx="18.4" cy="9.6" r="1.9" fill="#3b82f6" stroke="#000" stroke-width="0.5"/>
 <line x1="23.4" y1="22" x2="29" y2="2" stroke="#000" stroke-width="3.6" stroke-linecap="round"/>
 <line x1="23.4" y1="22" x2="29" y2="2" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/>
 <g transform="translate(29.5 0)">
  <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" fill="#cfd4dc" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/>
 </g>
</svg>"""


def _svg_icon(svg_str: str, size: int = 32, height: int | None = None) -> QIcon:
    """Render an SVG string to a QIcon of the given pixel size."""
    renderer = QSvgRenderer(svg_str.encode())
    pm = QPixmap(size, height or size)
    pm.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pm)
    renderer.render(painter)
    painter.end()
    return QIcon(pm)


def _script_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).parent


def _tray_icon():
    pm = QPixmap(32, 32)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QBrush(QColor(30, 30, 46)))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(2, 6, 28, 22, 4, 4)
    p.setBrush(QBrush(QColor(137, 180, 250))); p.drawEllipse(11, 13, 10, 10)
    p.setBrush(QBrush(QColor(30, 30, 46))); p.drawEllipse(13, 15, 6, 6)
    p.end()
    return QIcon(pm)


def load_app_icon() -> QIcon:
    base = _script_dir()
    for name in ("Image Editor.ico", "ImageEditor.ico", "icon.ico"):
        for d in (base / "icons", base):
            if (d / name).exists():
                return QIcon(str(d / name))
    return _tray_icon()


class _DialogDragMover(QObject):
    """Lets a window-manager-less dialog be moved with the mouse.

    On Linux the dialogs opened above the Capture overlay use X11BypassWindowManagerHint
    (otherwise they hide behind it), which also removes the title bar, so they could not
    be moved at all. While the dialog is shown, pressing the left button on its background,
    on a label or on a group-box frame and dragging moves the whole window. Buttons,
    sliders, spin boxes, colour pickers etc. are never hijacked."""
    _GRAB = (QDialog, QLabel, QGroupBox)

    def __init__(self, dlg):
        super().__init__(dlg)
        self._dlg = dlg
        self._start = None            # (global press point, window pos at press)
        self._on = True
        app = QApplication.instance()
        app.installEventFilter(self)
        # Bez metody-odbiorcy: ten obiekt jest dzieckiem `dlg`, więc przy niszczeniu okna
        # bywa już usunięty, zanim dotrze sygnał -> PySide6 wypisywał
        # "AttributeError: Slot '_DialogDragMover::' not found". Funkcja bez odbiorcy
        # QObject nie ma tego problemu.
        dlg.finished.connect(lambda *_a, _s=self: _s._remove())
        dlg.destroyed.connect(lambda *_a, _s=self: _s._remove())

    def _remove(self, *_):
        if not self._on:
            return
        self._on = False
        app = QApplication.instance()
        if app is not None:
            try:
                app.removeEventFilter(self)
            except RuntimeError:
                pass

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t not in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseMove,
                     QEvent.Type.MouseButtonRelease):
            return False
        try:
            if not isinstance(obj, QWidget) or obj.window() is not self._dlg or not self._dlg.isVisible():
                return False
            if t == QEvent.Type.MouseButtonPress:
                if ev.button() == Qt.MouseButton.LeftButton and isinstance(obj, self._GRAB):
                    self._start = (ev.globalPosition().toPoint(), self._dlg.pos())
                return False                       # the widget still gets its normal press
            if t == QEvent.Type.MouseMove:
                if self._start is not None and (ev.buttons() & Qt.MouseButton.LeftButton):
                    gp = ev.globalPosition().toPoint()
                    self._dlg.move(self._start[1] + (gp - self._start[0]))
                    return True
                self._start = None
                return False
            self._start = None                      # release
            return False
        except RuntimeError:                        # dialog already deleted
            self._remove()
            return False


def _install_drag_move(dlg):
    """Make *dlg* draggable when it has no window-manager title bar (Linux overlay dialogs)."""
    if IS_LINUX and dlg is not None and getattr(dlg, '_drag_mover', None) is None:
        dlg._drag_mover = _DialogDragMover(dlg)


def _set_dialog_on_top(dlg):
    """Set dialog window flags so it appears above fullscreen overlays on all platforms.
    On Linux, X11BypassWindowManagerHint is required to float above fullscreen windows."""
    flags = Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint
    if IS_LINUX:
        flags |= Qt.WindowType.X11BypassWindowManagerHint
    dlg.setWindowFlags(flags)
    _install_drag_move(dlg)
    dlg.raise_()
    dlg.activateWindow()


def _show_color_dialog(initial_color: QColor, parent=None,
                       alpha: bool = True, force_opaque: bool = False) -> QColor | None:
    """Show a QColorDialog that stays above fullscreen overlays on Linux.
    Returns the selected QColor, or None if cancelled.
    If force_opaque=True, alpha is forced to 255 regardless of user selection."""
    color_to_show = QColor(initial_color)
    if force_opaque:
        color_to_show.setAlpha(255)
    elif IS_LINUX and alpha and color_to_show.alpha() == 0:
        # On Linux, QColorDialog defaults alpha to 0 if the initial color has
        # alpha=0. Force it to 255 so the picker opens fully opaque by default.
        color_to_show.setAlpha(255)

    dlg = QColorDialog(color_to_show, parent)
    dlg.setOption(QColorDialog.ColorDialogOption.ShowAlphaChannel, alpha)
    dlg.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
    if IS_LINUX:
        dlg.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.X11BypassWindowManagerHint
        )
        _install_drag_move(dlg)
        # On Linux the alpha spin-box may still show 0 even after passing a
        # color with alpha=255 to the constructor — set it explicitly.
        if alpha:
            dlg.setCurrentColor(color_to_show)
    dlg.raise_()
    dlg.activateWindow()
    if dlg.exec():
        c = dlg.selectedColor()
        if c.isValid():
            if force_opaque:
                c.setAlpha(255)
            return c
    return None



def _swatch_icon(color: QColor, size: int = 14) -> QIcon:
    """Tiny filled-square icon (with checkerboard under transparent colours)
    used on the colour tabs so each tab shows its current value."""
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    half = size // 2
    p.fillRect(0, 0, size, size, QColor(255, 255, 255))
    p.fillRect(0, 0, half, half, QColor(190, 190, 190))
    p.fillRect(half, half, size - half, size - half, QColor(190, 190, 190))
    p.fillRect(0, 0, size, size, color)
    p.setPen(QPen(QColor(0, 0, 0, 200), 1))
    p.drawRect(0, 0, size - 1, size - 1)
    p.end()
    return QIcon(pm)


def _swatch_css(c: QColor) -> str:
    """Stylesheet fragment painting a colour swatch (alpha-aware)."""
    return (f"background:rgba({c.red()},{c.green()},{c.blue()},{c.alphaF():.2f}); "
            f"border:1px solid white; border-radius:3px;")


class _ToolPrefs:
    """Remembers the settings of every annotation tool *separately*.

    Keys are tool names ('rect', 'circle', 'line', 'arrow', 'freehand',
    'highlight', 'bubble', 'marker', 'text'). Values are plain dicts; QColor
    values are always copied on the way in and out, so no two tools (or a
    tool and an item on the canvas) ever share a mutable colour object.
    """
    def __init__(self, width: int = 3, font_size: int = 18):
        red = QColor(255, 0, 0)
        self._d = {
            'rect':      {'color': QColor(red), 'width': width, 'radius': 0.0, 'fill': False,
                          'fill_color': None},
            'circle':    {'color': QColor(red), 'width': width, 'fill': False,
                          'fill_color': None},
            'line':      {'color': QColor(red), 'width': width},
            'arrow':     {'color': QColor(red), 'width': round(width * 1.6),
                          'head': ArrowItem.HEAD_SINGLE},
            'freehand':  {'color': QColor(red), 'width': round(width * 1.6)},
            'highlight': {'color': QColor(255, 255, 0, 100)},
            'pixelate_blur': {'mode': 'pixelate', 'pixel': 12, 'blur': 10},
            'spotlight': {'blur': 2, 'ol_on': False, 'ol_w': 3, 'ol': QColor(255, 0, 0), 'defer': True},
            'bubble':    {'fg': QColor(red), 'bg': QColor(230, 230, 230, 240)},
            'marker':    {'bg': QColor(255, 0, 0), 'fg': QColor(255, 255, 255), 'scale': 1.0},
            'text':      {'color': QColor(red), 'size': font_size,
                          'hl': QColor(255, 255, 0, 255), 'hl_on': True, 'hl_pad': 0,
                          'ol': QColor(0, 0, 0), 'ol_on': False, 'ol_w': 2},
        }

    @staticmethod
    def _cp(v):
        return QColor(v) if isinstance(v, QColor) else v

    def get(self, tool: str, key: str):
        return self._cp(self._d[tool][key])

    def set(self, tool: str, key: str, value):
        if tool in self._d:
            self._d[tool][key] = self._cp(value)

    def update(self, tool: str, **kw):
        for k, v in kw.items():
            self.set(tool, k, v)

    def all(self, tool: str) -> dict:
        return {k: self._cp(v) for k, v in self._d[tool].items()}


def _prefs_key_for_item(item):
    """Which tool's prefs does a canvas item belong to? (None = no tool)"""
    if isinstance(item, ArrowItem):             return 'arrow'
    if isinstance(item, LineItem):              return 'line'
    if isinstance(item, FreehandItem):          return 'freehand'
    if isinstance(item, HighlightRectItem):     return 'highlight'
    if isinstance(item, SmartEraserItem):       return None      # no options
    if isinstance(item, SpotlightItem):         return 'spotlight'
    if isinstance(item, PixelateBlurItem):      return 'pixelate_blur'
    if isinstance(item, TextBubbleItem):        return 'bubble'
    if isinstance(item, _MarkerItem):           return 'marker'
    if isinstance(item, ResizableEllipseItem):  return 'circle'
    if isinstance(item, ResizableRectItem):     return 'rect'
    if isinstance(item, QGraphicsTextItem):     return 'text'
    return None


def _host_prefs(item):
    """_ToolPrefs of the window (overlay / editor) that owns *item*, or None."""
    host = _find_options_host(item)
    if host is None:
        return None
    if hasattr(host, '_prefs'):
        return host._prefs
    return getattr(getattr(host, 'canvas', None), 'prefs', None)


def _find_options_host(item):
    """Window (Capture Region overlay / Image Editor) that owns *item*'s scene
    and knows how to edit it through the shared options window."""
    sc = item.scene()
    if sc is not None:
        for view in sc.views():
            win = view.window()
            if win is not None and hasattr(win, '_edit_item'):
                return win
    return None


class _ToolOptionsDialog(QDialog):
    """Base window for every tool's options.

    Subclass recipe::

        class MyDialog(_ToolOptionsDialog):
            def __init__(self, ..., parent=None, target_item=None):
                super().__init__("Edit thing", parent, target_item)
                self.main_lay.addWidget(...)          # tool-specific settings
                self.add_color_slot('a', "Line", color, alpha=False)
                self.add_color_slot('b', "Fill", color2, alpha=True)
                self.finish()                         # builds tabs + colour panel + OK/Cancel

    * With ONE colour slot there are no tabs; with 2+ the user gets one tab per
      colour and the single embedded colour panel is re-pointed at the active
      slot (values are stored per slot, so nothing is lost when switching).
    * Live preview: override ``_apply_preview()`` (called on every change) and
      ``_restore_original()`` (called on Cancel).
    """
    SHOW_OPACITY = True       # subclasses set False to drop the opacity slider

    def __init__(self, title: str, parent=None, target_item=None):
        super().__init__(parent, Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle(title)
        self._target_item = target_item
        self._positioned = False
        self._slots = {}          # key -> {'color': QColor, 'alpha': bool, 'label': str}
        self._order = []          # slot keys in tab order
        self._active = None       # key of the slot the colour panel currently edits
        self._loading = False     # True while the panel is being re-pointed (ignore its signal)
        self._finished = False
        self._root = QVBoxLayout(self)
        self.main_lay = QVBoxLayout()
        self.main_lay.setContentsMargins(0, 0, 0, 0)
        self._root.addLayout(self.main_lay)

    # ── colour slots ─────────────────────────────────────────────────────────
    def add_color_slot(self, key: str, label: str, color: QColor, alpha: bool = True):
        self._slots[key] = {'color': QColor(color), 'alpha': alpha, 'label': label}
        self._order.append(key)

    def slot_color(self, key: str) -> QColor:
        return QColor(self._slots[key]['color'])

    def set_slot_color(self, key: str, color: QColor):
        """Programmatically change a slot (also refreshes the panel / tab)."""
        self._slots[key]['color'] = QColor(color)
        if self._finished:
            self._refresh_tab(key)
            if key == self._active:
                self._point_panel_at(key)

    def _coerce_color(self, key: str, c: QColor) -> QColor:
        """Panel colours are RGB only — keep the opacity the slider gave this slot."""
        c = QColor(c)
        c.setAlpha(self._slots[key]['color'].alpha())
        return c

    # ── build the bottom half (tabs + colour panel + buttons) ────────────────
    def finish(self):
        self._tabs = QTabBar()
        self._tabs.setExpanding(False)
        self._tabs.setDrawBase(False)            # no baseline under the tabs
        for key in self._order:
            self._tabs.addTab(_swatch_icon(self._slots[key]['color']),
                              self._slots[key]['label'])
        # A single colour needs no tab strip — just a caption.
        if len(self._order) == 1:
            self._tabs.hide()
            self._root.addWidget(QLabel(self._slots[self._order[0]]['label'] + ":"))
        else:
            self._root.addWidget(self._tabs)
            self._restyle_tabs(self.palette().window().color())

        # Opacity of the colour currently shown in the panel (per tab)
        self._op_row = QHBoxLayout()
        self._op_row.addWidget(QLabel("Opacity:"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(0, 255)
        self.opacity_slider.setValue(255)
        self.opacity_label = QLabel("100%")
        self.opacity_label.setFixedWidth(40)
        self._op_row.addWidget(self.opacity_slider, 1)
        self._op_row.addWidget(self.opacity_label)
        self._root.addLayout(self._op_row)

        # Embedded colour panel: a QColorDialog is a QWidget underneath, so with
        # plain Widget flags it folds into this dialog; its own OK/Cancel row is
        # hidden (NoButtons) because this dialog's button box covers that. Its
        # alpha field is hidden too — the opacity slider above replaces it.
        self.color_dialog = QColorDialog(self)
        self.color_dialog.setWindowFlags(Qt.WindowType.Widget)
        self.color_dialog.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        self.color_dialog.setOption(QColorDialog.ColorDialogOption.NoButtons, True)
        self.color_dialog.setOption(QColorDialog.ColorDialogOption.ShowAlphaChannel, False)
        self._root.addWidget(self.color_dialog)

        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                              QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        self._root.addWidget(bb)

        self._finished = True
        if self._order:
            self._active = self._order[0]
            self._point_panel_at(self._active)
            self.color_dialog.currentColorChanged.connect(self._on_panel_color_changed)
            self._tabs.currentChanged.connect(self._on_tab_changed)
            self.opacity_slider.valueChanged.connect(self._on_opacity_changed)
        else:
            self.color_dialog.hide()
        if not self._order or not self.SHOW_OPACITY:
            for i in range(self._op_row.count()):
                w = self._op_row.itemAt(i).widget()
                if w is not None:
                    w.hide()

    def _restyle_tabs(self, bg: QColor):
        """Active tab = exactly the dialog background, no outline underneath,
        so it reads as part of the page; inactive tabs are a shade apart."""
        dark = bg.lightness() < 128
        inactive = bg.darker(140) if dark else bg.darker(110)
        hover = bg.darker(120) if dark else bg.darker(105)
        fg_on = "#e6e6e6" if dark else "#141414"
        fg_off = "#8d8fa0" if dark else "#6c6c6c"
        # subtle outline on left / top / right only (never underneath)
        edge = bg.lighter(235) if dark else bg.darker(130)
        edge_off = bg.lighter(190) if dark else bg.darker(118)
        self._tabs.setStyleSheet(f"""
            QTabBar {{ background: transparent; qproperty-drawBase: 0; }}
            QTabBar::tab {{ background:{inactive.name()}; color:{fg_off}; border:none;
                border-top:1px solid {edge_off.name()}; border-left:1px solid {edge_off.name()};
                border-right:1px solid {edge_off.name()}; border-bottom:none;
                padding:6px 13px; margin:0 2px 0 0;
                border-top-left-radius:7px; border-top-right-radius:7px;
                border-bottom-left-radius:0; border-bottom-right-radius:0; }}
            QTabBar::tab:selected {{ background:{bg.name()}; color:{fg_on}; border:none;
                border-top:1px solid {edge.name()}; border-left:1px solid {edge.name()};
                border-right:1px solid {edge.name()}; border-bottom:none; }}
            QTabBar::tab:hover:!selected {{ background:{hover.name()}; }}
        """)

    def _sample_bg_and_restyle(self):
        """Read the dialog's real background (global QSS or palette) from a
        rendered pixel so the active tab matches it exactly."""
        if len(self._order) < 2:
            return
        try:
            bg = self.grab().toImage().pixelColor(1, 1)
        except Exception:
            bg = self.palette().window().color()
        if bg.alpha() == 0:
            bg = self.palette().window().color()
        self._restyle_tabs(bg)

    def _point_panel_at(self, key: str):
        """Load a slot's value into the (single) colour panel + opacity slider
        without triggering the change handlers."""
        self._loading = True
        try:
            col = self._slots[key]['color']
            shown = QColor(col)
            shown.setAlpha(255)                 # panel edits RGB only
            self.color_dialog.setCurrentColor(shown)
            self.opacity_slider.blockSignals(True)
            self.opacity_slider.setValue(col.alpha())
            self.opacity_slider.blockSignals(False)
            self.opacity_label.setText(f"{int(round(col.alpha() / 255 * 100))}%")
        finally:
            self._loading = False

    def _on_opacity_changed(self, val: int):
        if self._loading or self._active is None:
            return
        c = self.slot_color(self._active)
        c.setAlpha(int(val))
        self._slots[self._active]['color'] = c
        self.opacity_label.setText(f"{int(round(val / 255 * 100))}%")
        self._refresh_tab(self._active)
        self._on_slot_changed(self._active)
        self._apply_preview()

    def _refresh_tab(self, key: str):
        idx = self._order.index(key)
        self._tabs.setTabIcon(idx, _swatch_icon(self._slots[key]['color']))

    def _on_tab_changed(self, idx: int):
        if idx < 0 or idx >= len(self._order):
            return
        self._active = self._order[idx]
        self._point_panel_at(self._active)

    def _on_panel_color_changed(self, color: QColor):
        if self._loading or self._active is None:
            return
        self._slots[self._active]['color'] = self._coerce_color(self._active, color)
        self._refresh_tab(self._active)
        self._on_slot_changed(self._active)
        self._apply_preview()

    def _on_slot_changed(self, key: str):
        """Hook for subclasses (e.g. refresh a preview label)."""

    # ── live preview plumbing ────────────────────────────────────────────────
    def _apply_preview(self, *_):
        """Override: push the dialog's current state onto ``self._target_item``."""

    def _restore_original(self):
        """Override: put ``self._target_item`` back as it was before previewing."""

    def restore_original(self):
        """Public: hosts call this on OK so the undo snapshot is taken from the
        pristine (pre-preview) state."""
        self._restore_original()

    def reject(self):
        self._restore_original()
        super().reject()

    # ── show on whichever monitor holds the cursor ───────────────────────────
    def showEvent(self, event):
        super().showEvent(event)
        if not self._positioned:
            self._positioned = True
            screen = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
            if screen is not None:
                geo = screen.geometry()
                size = self.sizeHint()
                self.move(geo.x() + (geo.width() - size.width()) // 2,
                          geo.y() + (geo.height() - size.height()) // 2)
            QTimer.singleShot(0, self._sample_bg_and_restyle)

    # ── small helper used by several subclasses ──────────────────────────────
    def _make_width_row(self, label: str, value: int, lo: int = 1, hi: int = 100):
        """Label + slider + spin box kept in sync. Returns (row_layout, spin)."""
        self.main_lay.addWidget(QLabel(label))
        row = QHBoxLayout()
        spin = QSpinBox()
        spin.setRange(lo, hi)
        spin.setValue(max(lo, min(hi, int(value))))
        spin.setSuffix(" px")
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(lo, hi)
        slider.setValue(spin.value())
        row.addWidget(slider, 1)
        row.addWidget(spin)
        self.main_lay.addLayout(row)

        def _spin_changed(v):
            if slider.value() != v:
                slider.blockSignals(True); slider.setValue(v); slider.blockSignals(False)
            self._apply_preview()

        def _slider_changed(v):
            if spin.value() != v:
                spin.blockSignals(True); spin.setValue(v); spin.blockSignals(False)
            self._apply_preview()

        spin.valueChanged.connect(_spin_changed)
        slider.valueChanged.connect(_slider_changed)
        return row, spin


class _ColorSwatch(QWidget):
    """Small toolbar indicator showing the colour(s) of the active tool or the
    selected object. Two-colour objects show two halves, three-colour objects
    three stripes — so the swatch always mirrors what the options window edits."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._colors = [QColor(255, 0, 0)]
        self.setFixedSize(18, 18)
        self.setToolTip("Colour(s) of the active tool / selected object")

    def set_colors(self, colors):
        colors = [QColor(c) for c in colors] or [QColor(255, 0, 0)]
        self._colors = colors
        n = len(colors)
        self.setFixedSize(18 if n == 1 else 14 * n + 4, 18)
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        r = self.rect().adjusted(0, 0, -1, -1)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(r), 3, 3)
        p.setClipPath(clip)
        # checkerboard so transparent colours are visible as such
        p.fillRect(r, QColor(255, 255, 255))
        step = 5
        for yy in range(0, r.height() + 1, step):
            for xx in range(0, r.width() + 1, step):
                if ((xx // step) + (yy // step)) % 2:
                    p.fillRect(xx, yy, step, step, QColor(200, 200, 200))
        n = len(self._colors)
        w = r.width() / n
        for i, c in enumerate(self._colors):
            p.fillRect(QRectF(i * w, 0, w + 1, r.height() + 1), c)
        p.setClipping(False)
        p.setPen(QPen(QColor(255, 255, 255), 1))
        p.drawRoundedRect(QRectF(r), 3, 3)
        p.end()


class HighlightEditDialog(_ToolOptionsDialog):
    """Highlight: background colour + opacity (the shared opacity slider)."""
    def __init__(self, current_color: QColor, parent=None, target_item=None):
        super().__init__("Edit Highlight", parent, target_item)
        self._orig_color = QColor(current_color)
        self.add_color_slot('bg', "Background color", current_color)
        self.finish()

    @property
    def color(self) -> QColor:
        return self.slot_color('bg')

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None:
            return
        c = self.result_color()
        it._color = c
        it.setBrush(QBrush(c))
        it.update()

    def restore_original(self):
        it = self._target_item
        if it is None:
            return
        it._color = QColor(self._orig_color)
        it.setBrush(QBrush(self._orig_color))
        it.update()

    _restore_original = restore_original

    def result_color(self) -> QColor:
        return self.slot_color('bg')


class ArrowEditDialog(_ToolOptionsDialog):
    SHOW_OPACITY = False      # no transparency slider for this object
    """Arrow: head style + line width (main settings) and line colour.

    If *target_item* (an ArrowItem already on the canvas) is given, every
    change is applied to it live; Cancel restores the original values."""
    def __init__(self, current_width: int, current_color: QColor,
                 current_head_style: str = 'single', parent=None,
                 target_item=None):
        super().__init__("Edit Arrow", parent, target_item)
        self._orig_width = current_width
        self._orig_color = QColor(current_color)
        self._orig_head = current_head_style

        self.main_lay.addWidget(QLabel("Arrowhead:"))
        head_row = QHBoxLayout()
        self.rb_single       = QRadioButton("➡️ One head")
        self.rb_single_start = QRadioButton("⬅️ One head (other side)")
        self.rb_double       = QRadioButton("↔️ Two heads")
        self.rb_none         = QRadioButton("— No head")
        self._head_group = QButtonGroup(self)
        for rb in (self.rb_single, self.rb_single_start, self.rb_double, self.rb_none):
            self._head_group.addButton(rb)
            head_row.addWidget(rb)
        self.main_lay.addLayout(head_row)
        if current_head_style == ArrowItem.HEAD_DOUBLE:
            self.rb_double.setChecked(True)
        elif current_head_style == ArrowItem.HEAD_NONE:
            self.rb_none.setChecked(True)
        elif current_head_style == ArrowItem.HEAD_SINGLE_START:
            self.rb_single_start.setChecked(True)
        else:
            self.rb_single.setChecked(True)
        for rb in (self.rb_single, self.rb_single_start, self.rb_double, self.rb_none):
            rb.toggled.connect(self._apply_preview)

        _, self.spin_width = self._make_width_row("Line width:", current_width, 1, 100)
        self.add_color_slot('line', "Line color", current_color, alpha=False)
        self.finish()

    @property
    def _color(self) -> QColor:
        return self.slot_color('line')

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None:
            return
        pen = it.pen()
        pen.setWidth(self.spin_width.value())
        pen.setColor(self.slot_color('line'))
        it.setPen(pen)
        it.head_style = self.result_head_style()
        it.prepareGeometryChange()
        it.update()
        if it.scene() is not None:
            it.scene().update()

    def restore_original(self):
        it = self._target_item
        if it is None:
            return
        pen = it.pen()
        pen.setWidth(self._orig_width)
        pen.setColor(self._orig_color)
        it.setPen(pen)
        it.head_style = self._orig_head
        it.prepareGeometryChange()
        it.update()
        if it.scene() is not None:
            it.scene().update()

    _restore_original = restore_original

    def result_head_style(self) -> str:
        if self.rb_double.isChecked():
            return ArrowItem.HEAD_DOUBLE
        if self.rb_none.isChecked():
            return ArrowItem.HEAD_NONE
        if self.rb_single_start.isChecked():
            return ArrowItem.HEAD_SINGLE_START
        return ArrowItem.HEAD_SINGLE

    def result_data(self):
        """Returns (width, color, head_style)."""
        return self.spin_width.value(), self.slot_color('line'), self.result_head_style()


class _FillTabsMixin:
    """Shared by the dialogs of fillable shapes: a 'Fill shape' checkbox plus a
    second colour tab ('Background color') that is the fill. The tab is marked
    '(off)' while the checkbox is unchecked."""
    def _add_fill_controls(self, fill, fill_color, outline_color):
        self.chk_fill = None
        if fill is None:
            return
        self.chk_fill = QCheckBox("Fill shape")
        self.chk_fill.setChecked(bool(fill))
        self.main_lay.addWidget(self.chk_fill)
        self._fill_init = QColor(fill_color) if fill_color is not None else QColor(outline_color)

    def _add_fill_slot(self):
        if self.chk_fill is not None:
            self.add_color_slot('fill', "Background color", self._fill_init)

    def _connect_fill(self):
        if self.chk_fill is not None:
            self.chk_fill.toggled.connect(self._on_fill_toggled)
            self._update_fill_tab_title()

    def _on_fill_toggled(self, *_):
        self._update_fill_tab_title()
        self._apply_preview()

    def _update_fill_tab_title(self):
        if self.chk_fill is not None and 'fill' in self._order:
            i = self._order.index('fill')
            self._tabs.setTabText(i, "Background color" +
                                  ("" if self.chk_fill.isChecked() else " (off)"))

    def result_fill(self):
        return None if self.chk_fill is None else self.chk_fill.isChecked()

    def result_fill_color(self):
        return QColor(self.slot_color('fill')) if self.chk_fill is not None else None

    def _brush_for_preview(self):
        if self.chk_fill is not None and self.chk_fill.isChecked():
            return QBrush(self.slot_color('fill'))
        return QBrush(Qt.GlobalColor.transparent)


class StrokeEditDialog(_FillTabsMixin, _ToolOptionsDialog):
    """Width + colour for Line / Circle / Freehand. With ``fill`` given (not
    None) it also gets "Fill shape" and a second colour tab for the fill."""
    def __init__(self, title: str, current_width: int, current_color: QColor,
                 parent=None, target_item=None, alpha: bool = True,
                 fill=None, max_width: int = 100, color_label: str = "Line color",
                 fill_color=None):
        super().__init__(title, parent, target_item)
        self._orig_pen = QPen(target_item.pen()) if target_item is not None else None
        self._orig_brush = (QBrush(target_item.brush())
                            if target_item is not None and hasattr(target_item, 'brush') else None)
        _, self.spin_width = self._make_width_row("Line width:", current_width, 1, max_width)
        self._add_fill_controls(fill, fill_color, current_color)
        self.add_color_slot('line', color_label, current_color)
        self._add_fill_slot()
        self.finish()
        self._connect_fill()

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None:
            return
        pen = it.pen()
        pen.setWidth(self.spin_width.value())
        pen.setColor(self.slot_color('line'))
        it.setPen(pen)
        if self.chk_fill is not None and hasattr(it, 'setBrush'):
            it.setBrush(self._brush_for_preview())
        if hasattr(it, 'prepareGeometryChange'):
            it.prepareGeometryChange()
        it.update()

    def restore_original(self):
        it = self._target_item
        if it is None or self._orig_pen is None:
            return
        it.setPen(QPen(self._orig_pen))
        if self._orig_brush is not None and hasattr(it, 'setBrush'):
            it.setBrush(QBrush(self._orig_brush))
        if hasattr(it, 'prepareGeometryChange'):
            it.prepareGeometryChange()
        it.update()

    _restore_original = restore_original

    def result_data(self):
        """Returns (width, color)."""
        return self.spin_width.value(), self.slot_color('line')


class FreehandEditDialog(StrokeEditDialog):
    """Freehand strokes — line width and colour."""
    def __init__(self, current_width: int, current_color: QColor, parent=None,
                 target_item=None):
        super().__init__("Edit Freehand", current_width, current_color, parent, target_item)


class LineEditDialog(StrokeEditDialog):
    """Straight line — line width and colour."""
    def __init__(self, current_width: int, current_color: QColor, parent=None,
                 target_item=None):
        super().__init__("Edit Line", current_width, current_color, parent, target_item)


class CircleEditDialog(StrokeEditDialog):
    """Ellipse — width, outline colour, optional fill + background colour."""
    def __init__(self, current_width: int, current_color: QColor, parent=None,
                 target_item=None, fill=None, fill_color=None):
        super().__init__("Edit Circle", current_width, current_color, parent,
                         target_item, fill=fill, fill_color=fill_color,
                         color_label="Outline color")


class RectEditDialog(_FillTabsMixin, _ToolOptionsDialog):
    """Rectangle: line width + corner rounding + optional fill (main settings),
    'Outline color' and 'Background color' tabs.

    If `target_item` is given, changes are previewed live and restored on
    Cancel. On OK the caller should call `restore_original()` (so the undo
    snapshot is taken from the untouched state), push undo, then apply
    `result_data()` itself."""
    def __init__(self, current_width: int, current_color: QColor,
                 current_radius: float, parent=None, target_item=None,
                 fill=None, fill_color=None):
        super().__init__("Rectangle settings", parent, target_item)
        if target_item is not None:
            self._orig_pen = QPen(target_item.pen())
            self._orig_brush = QBrush(target_item.brush())
            self._orig_radius = float(getattr(target_item, 'corner_radius', 0.0))
        _, self.spin_width = self._make_width_row("Line width:", current_width, 1, 200)

        max_r = 1000
        if target_item is not None and hasattr(target_item, '_max_radius'):
            max_r = max(1, int(math.ceil(target_item._max_radius())))
        rad_row = QHBoxLayout()
        rad_row.addWidget(QLabel("Corner rounding:"))
        self.slider_radius = QSlider(Qt.Orientation.Horizontal)
        self.slider_radius.setRange(0, max_r)
        self.spin_radius = QSpinBox()
        self.spin_radius.setRange(0, max_r)
        self.spin_radius.setSuffix(" px")
        start_r = max(0, min(max_r, int(round(current_radius))))
        self.slider_radius.setValue(start_r)
        self.spin_radius.setValue(start_r)
        self.slider_radius.setToolTip(
            "Also adjustable by dragging the purple dot at the top-left corner "
            "of a selected rectangle (right = rounder)")
        rad_row.addWidget(self.slider_radius, 1)
        rad_row.addWidget(self.spin_radius)
        self.main_lay.addLayout(rad_row)
        self.slider_radius.valueChanged.connect(self._on_slider_radius)
        self.spin_radius.valueChanged.connect(self._on_spin_radius)

        self._add_fill_controls(fill, fill_color, current_color)
        self.add_color_slot('line', "Outline color", current_color)
        self._add_fill_slot()
        self.finish()
        self._connect_fill()

    def _on_slider_radius(self, v):
        self.spin_radius.blockSignals(True)
        self.spin_radius.setValue(v)
        self.spin_radius.blockSignals(False)
        self._apply_preview()

    def _on_spin_radius(self, v):
        self.slider_radius.blockSignals(True)
        self.slider_radius.setValue(v)
        self.slider_radius.blockSignals(False)
        self._apply_preview()

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None:
            return
        pen = it.pen()
        pen.setWidth(self.spin_width.value())
        pen.setColor(self.slot_color('line'))
        it.setPen(pen)
        if self.chk_fill is not None:
            it.setBrush(self._brush_for_preview())
        it.corner_radius = float(self.spin_radius.value())
        it.prepareGeometryChange()
        it.update()

    def restore_original(self):
        it = self._target_item
        if it is None:
            return
        it.setPen(QPen(self._orig_pen))
        it.setBrush(QBrush(self._orig_brush))
        it.corner_radius = self._orig_radius
        it.prepareGeometryChange()
        it.update()

    _restore_original = restore_original

    def result_data(self):
        """(line width, outline colour, corner radius in px)"""
        return (self.spin_width.value(), self.slot_color('line'),
                float(self.spin_radius.value()))


class _BubbleEditDialog(_ToolOptionsDialog):
    SHOW_OPACITY = False      # no transparency slider for this object
    """Text bubble: text (main setting) + two colour tabs (text / background).

    ``show_text=False`` is used when editing a tool's *defaults* (no text)."""
    def __init__(self, fg_color: QColor = None, bg_color: QColor = None,
                 text: str = "", parent=None, target_item=None,
                 title: str = "Edit Text Bubble", show_text: bool = True):
        super().__init__(title, parent, target_item)
        fg = QColor(fg_color) if fg_color else QColor(Qt.GlobalColor.black)
        bg = QColor(bg_color) if bg_color else QColor(230, 230, 230, 240)
        self._orig_fg, self._orig_bg = QColor(fg), QColor(bg)
        self.edit = QTextEdit()
        self.edit.setPlainText(text)
        self.edit.setFixedHeight(80)
        if show_text:
            self.main_lay.addWidget(QLabel("Text:"))
            self.main_lay.addWidget(self.edit)
        self.add_color_slot('fg', "Text color", fg, alpha=False)
        self.add_color_slot('bg', "Background color", bg, alpha=False)
        self.finish()

    fg_color = property(lambda s: s.slot_color('fg'),
                        lambda s, c: s.set_slot_color('fg', c))
    bg_color = property(lambda s: s.slot_color('bg'),
                        lambda s, c: s.set_slot_color('bg', c))

    def _update_btn_styles(self):          # legacy hook — panel/tabs refresh themselves
        self._refresh_tab('fg'); self._refresh_tab('bg')

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None:
            return
        it._fg_color = self.slot_color('fg')
        it._bg_color = self.slot_color('bg')
        it.update()

    def restore_original(self):
        it = self._target_item
        if it is None:
            return
        it._fg_color = QColor(self._orig_fg)
        it._bg_color = QColor(self._orig_bg)
        it.update()

    _restore_original = restore_original

    def result_data(self):
        return self.edit.toPlainText(), self.slot_color('fg'), self.slot_color('bg')


class _BubbleInputDialog(_BubbleEditDialog):
    """New text bubble (same window as editing one, but empty)."""
    def __init__(self, fg_color: QColor = None, parent=None, bg_color: QColor = None):
        super().__init__(fg_color, bg_color, "", parent, None, "Text Bubble", True)


class _MarkerPreview(QWidget):
    """Little numbered-circle preview for the marker options window."""
    def __init__(self, dlg, parent=None):
        super().__init__(parent)
        self._dlg = dlg
        self.setFixedHeight(46)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = 16
        cx, cy = self.width() / 2, self.height() / 2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(self._dlg.slot_color('bg')))
        p.drawEllipse(QPointF(cx, cy), r, r)
        p.setPen(QPen(self._dlg.slot_color('fg'), 1))
        p.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        p.drawText(QRectF(cx - r, cy - r, 2 * r, 2 * r), Qt.AlignmentFlag.AlignCenter, "1")
        p.end()


class _MarkerEditDialog(_ToolOptionsDialog):
    """Numbered marker: Size (main setting — the same value the item's round
    resize handle sets) + preview, and two colour tabs (background / number)."""
    SHOW_OPACITY = False      # no transparency slider for this object

    def __init__(self, bg_color: QColor = None, text_color: QColor = None,
                 parent=None, target_item=None, scale: float = None):
        super().__init__("Edit Marker", parent, target_item)
        bg = QColor(bg_color) if bg_color else QColor(220, 50, 50)
        fg = QColor(text_color) if text_color else QColor(Qt.GlobalColor.white)
        self._orig_bg, self._orig_fg = QColor(bg), QColor(fg)
        if scale is None:
            scale = target_item._scale if target_item is not None else 1.0
        self._orig_scale = float(scale)

        # Size in % of the default marker (100% = default size). The resize
        # handle on the marker sets the very same value (_scale).
        self.main_lay.addWidget(QLabel("Size:"))
        row = QHBoxLayout()
        # The marker's resize handle has no upper limit, so neither does this:
        # the range always covers the current value (min. 2000 %), otherwise
        # opening + OK-ing the dialog would silently shrink a big marker.
        lo = 20
        hi = max(2000, int(math.ceil(scale * 100)))
        pct = max(lo, int(round(scale * 100)))
        self.size_slider = QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setRange(lo, hi)
        self.size_slider.setValue(pct)
        self.size_spin = QSpinBox()
        self.size_spin.setRange(lo, hi)
        self.size_spin.setSuffix(" %")
        self.size_spin.setValue(pct)
        self.size_slider.setToolTip("Same as dragging the round handle on the left "
                                    "edge of a selected marker")
        row.addWidget(self.size_slider, 1)
        row.addWidget(self.size_spin)
        self.main_lay.addLayout(row)
        self.size_slider.valueChanged.connect(self._on_size_slider)
        self.size_spin.valueChanged.connect(self._on_size_spin)

        self.add_color_slot('bg', "Background color", bg)
        self.add_color_slot('fg', "Text color", fg)
        self._preview = _MarkerPreview(self)
        self.main_lay.addWidget(self._preview)
        self.finish()

    def _on_size_slider(self, v):
        self.size_spin.blockSignals(True); self.size_spin.setValue(v); self.size_spin.blockSignals(False)
        self._apply_preview()

    def _on_size_spin(self, v):
        self.size_slider.blockSignals(True); self.size_slider.setValue(v); self.size_slider.blockSignals(False)
        self._apply_preview()

    def result_scale(self) -> float:
        return self.size_spin.value() / 100.0

    bg_color = property(lambda s: s.slot_color('bg'),
                        lambda s, c: s.set_slot_color('bg', c))
    text_color = property(lambda s: s.slot_color('fg'),
                          lambda s, c: s.set_slot_color('fg', c))

    def _on_slot_changed(self, key):
        self._preview.update()

    def _update_styles(self):              # legacy hook
        self._preview.update()

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None:
            return
        it._bg_color = self.slot_color('bg')
        it._text_color = self.slot_color('fg')
        it.prepareGeometryChange()
        it._scale = self.result_scale()
        it.update()

    def restore_original(self):
        it = self._target_item
        if it is None:
            return
        it._bg_color = QColor(self._orig_bg)
        it._text_color = QColor(self._orig_fg)
        it.prepareGeometryChange()
        it._scale = self._orig_scale
        it.update()

    _restore_original = restore_original

    def result_data(self):
        return self.slot_color('bg'), self.slot_color('fg')


class _TextInputDialog(_ToolOptionsDialog):
    """Text annotation: text, size, highlight and outline options (main
    settings) + three colour tabs (text / highlight / outline).

    ``show_text=False`` is used when editing the Text tool's *defaults*."""
    def __init__(self, color, parent=None, show_text: bool = True, state: dict = None):
        super().__init__("Add Text", parent)
        self.edit = QTextEdit()
        self.edit.setFixedHeight(80)
        if show_text:
            self.main_lay.addWidget(QLabel("Text:"))
            self.main_lay.addWidget(self.edit)

        row = QHBoxLayout()
        row.addWidget(QLabel("Font size:"))
        self.sz = QSpinBox(); self.sz.setRange(6, 120); self.sz.setValue(18)
        row.addWidget(self.sz)
        row.addStretch()
        self.main_lay.addLayout(row)

        hl_row = QHBoxLayout()
        self.chk_hl = QCheckBox("Enable highlight")
        self.chk_hl.setChecked(True)
        hl_row.addWidget(self.chk_hl)
        hl_row.addWidget(QLabel("Padding:"))
        self.hl_pad = QSpinBox(); self.hl_pad.setRange(0, 40); self.hl_pad.setValue(0)
        self.hl_pad.setSuffix(" px")
        hl_row.addWidget(self.hl_pad)
        hl_row.addStretch()
        self.main_lay.addLayout(hl_row)

        ol_row = QHBoxLayout()
        self.chk_ol = QCheckBox("Enable outline")
        self.chk_ol.setChecked(False)
        ol_row.addWidget(self.chk_ol)
        ol_row.addWidget(QLabel("Width:"))
        self.ol_width = QSpinBox(); self.ol_width.setRange(1, 20); self.ol_width.setValue(2)
        self.ol_width.setSuffix(" px")
        ol_row.addWidget(self.ol_width)
        ol_row.addStretch()
        self.main_lay.addLayout(ol_row)

        self.add_color_slot('text', "Text color", QColor(color), alpha=False)
        self.add_color_slot('hl', "Highlight", QColor(255, 255, 0, 255), alpha=True)
        self.add_color_slot('ol', "Outline", QColor(0, 0, 0), alpha=False)
        self.finish()
        self.chk_hl.toggled.connect(self._update_tab_titles)
        self.chk_ol.toggled.connect(self._update_tab_titles)
        if state:
            self.apply_state(state)
        self._update_tab_titles()

    # legacy attribute names used by older call sites
    color = property(lambda s: s.slot_color('text'),
                     lambda s, c: s.set_slot_color('text', c))
    highlight = property(lambda s: s.slot_color('hl'),
                         lambda s, c: s.set_slot_color('hl', c))
    outline_color = property(lambda s: s.slot_color('ol'),
                             lambda s, c: s.set_slot_color('ol', c))

    def _update_btn_color(self):           # legacy hook
        for k in self._order:
            self._refresh_tab(k)
        self._point_panel_at(self._active)

    def _update_tab_titles(self, *_):
        names = {'text': "Text color",
                 'hl': "Highlight" + ("" if self.chk_hl.isChecked() else " (off)"),
                 'ol': "Outline" + ("" if self.chk_ol.isChecked() else " (off)")}
        for i, k in enumerate(self._order):
            self._tabs.setTabText(i, names[k])

    def apply_state(self, s: dict):
        """Load remembered Text-tool settings (see _ToolPrefs 'text')."""
        self.sz.setValue(int(s['size']))
        self.chk_hl.setChecked(bool(s['hl_on']))
        self.hl_pad.setValue(int(s['hl_pad']))
        self.chk_ol.setChecked(bool(s['ol_on']))
        self.ol_width.setValue(int(s['ol_w']))
        self.set_slot_color('text', s['color'])
        self.set_slot_color('hl', s['hl'])
        self.set_slot_color('ol', s['ol'])
        self._update_tab_titles()

    def state(self) -> dict:
        return {'color': self.slot_color('text'), 'size': self.sz.value(),
                'hl': self.slot_color('hl'), 'hl_on': self.chk_hl.isChecked(),
                'hl_pad': self.hl_pad.value(),
                'ol': self.slot_color('ol'), 'ol_on': self.chk_ol.isChecked(),
                'ol_w': self.ol_width.value()}

    def result_data(self):
        return (self.edit.toPlainText(), self.sz.value(), self.slot_color('text'),
                self.slot_color('hl'), self.chk_hl.isChecked(), self.hl_pad.value(),
                self.chk_ol.isChecked(), self.ol_width.value(), self.slot_color('ol'))


# ─────────────────────────────────────────────────────────────────────────────
#  Shared "build dialog / commit result" logic, used by BOTH the Capture Region
#  overlay and the Image Editor so the two behave identically.
# ─────────────────────────────────────────────────────────────────────────────
def _item_is_filled(item) -> bool:
    b = item.brush()
    return b.style() != Qt.BrushStyle.NoBrush and b.color().alpha() > 0


def _item_fill_color(item) -> QColor:
    """Background colour of a rect/ellipse: its current fill if filled, else the
    last one it had, else (legacy behaviour) its outline colour."""
    b = item.brush()
    if b.style() != Qt.BrushStyle.NoBrush and b.color().alpha() > 0:
        return QColor(b.color())
    c = getattr(item, '_fill_color', None)
    return QColor(c) if c is not None else QColor(item.pen().color())


def _prefs_fill_color(prefs, key) -> QColor:
    """Fill colour a tool uses for new shapes (None setting → follows outline)."""
    c = prefs.get(key, 'fill_color')
    return QColor(c) if c is not None else prefs.get(key, 'color')


def _build_options_dialog(key, parent, prefs, item=None, allow_fill=False):
    """Return the options window for tool *key*.

    * ``item`` given  → opens on that object's current values, with live preview.
    * ``item`` None   → opens on the tool's remembered defaults (no text box).
    """
    if key == 'rect':
        if item is not None:
            return RectEditDialog(item.pen().width(), item.pen().color(),
                                  item.corner_radius, parent, target_item=item,
                                  fill=_item_is_filled(item) if allow_fill else None,
                                  fill_color=_item_fill_color(item))
        p = prefs.all('rect')
        return RectEditDialog(p['width'], p['color'], p['radius'], parent,
                              fill=p['fill'] if allow_fill else None,
                              fill_color=_prefs_fill_color(prefs, 'rect'))
    if key == 'circle':
        if item is not None:
            return CircleEditDialog(item.pen().width(), item.pen().color(), parent,
                                    item, fill=_item_is_filled(item) if allow_fill else None,
                                    fill_color=_item_fill_color(item))
        p = prefs.all('circle')
        return CircleEditDialog(p['width'], p['color'], parent,
                                fill=p['fill'] if allow_fill else None,
                                fill_color=_prefs_fill_color(prefs, 'circle'))
    if key == 'line':
        if item is not None:
            return LineEditDialog(item.pen().width(), item.pen().color(), parent, item)
        p = prefs.all('line')
        return LineEditDialog(p['width'], p['color'], parent)
    if key == 'arrow':
        if item is not None:
            return ArrowEditDialog(item.pen().width(), item.pen().color(),
                                   getattr(item, 'head_style', ArrowItem.HEAD_SINGLE),
                                   parent, target_item=item)
        p = prefs.all('arrow')
        return ArrowEditDialog(p['width'], p['color'], p['head'], parent)
    if key == 'freehand':
        if item is not None:
            return FreehandEditDialog(item.pen().width(), item.pen().color(), parent, item)
        p = prefs.all('freehand')
        return FreehandEditDialog(p['width'], p['color'], parent)
    if key == 'highlight':
        if item is not None:
            return HighlightEditDialog(item._color, parent, target_item=item)
        return HighlightEditDialog(prefs.get('highlight', 'color'), parent)
    if key == 'spotlight':
        if item is not None:
            return SpotlightEditDialog(item.blur_radius, parent, target_item=item,
                                       outline_on=item.outline_enabled,
                                       outline_width=item.outline_width,
                                       outline_color=item.outline_color,
                                       defer_draw=item.defer_draw)
        return SpotlightEditDialog(prefs.get('spotlight', 'blur'), parent,
                                   outline_on=prefs.get('spotlight', 'ol_on'),
                                   outline_width=prefs.get('spotlight', 'ol_w'),
                                   outline_color=prefs.get('spotlight', 'ol'),
                                   defer_draw=prefs.get('spotlight', 'defer'))
    if key == 'pixelate_blur':
        if item is not None:
            return PixelateBlurEditDialog(item.mode, item.pixel_size, item.blur_radius,
                                          parent, target_item=item)
        p = prefs.all('pixelate_blur')
        return PixelateBlurEditDialog(p['mode'], p['pixel'], p['blur'], parent)
    if key == 'bubble':
        if item is not None:
            return _BubbleEditDialog(item._fg_color, item._bg_color, item._text,
                                     parent, target_item=item)
        p = prefs.all('bubble')
        return _BubbleEditDialog(p['fg'], p['bg'], "", parent,
                                 title="Text Bubble — defaults", show_text=False)
    if key == 'marker':
        if item is not None:
            return _MarkerEditDialog(
                QColor(item._bg_color),
                QColor(getattr(item, '_text_color', QColor(Qt.GlobalColor.white))),
                parent, target_item=item, scale=item._scale)
        p = prefs.all('marker')
        return _MarkerEditDialog(p['bg'], p['fg'], parent, scale=p['scale'])
    if key == 'text':
        p = prefs.all('text')
        if item is not None:
            dlg = _TextInputDialog(item.defaultTextColor(), parent, show_text=True)
            dlg.setWindowTitle("Edit Text")
            dlg.edit.setPlainText(item.toPlainText())
            dlg.sz.setValue(item.font().pointSize())
            dlg.chk_hl.setChecked(getattr(item, 'highlight_enabled', True))
            dlg.hl_pad.setValue(getattr(item, 'highlight_padding', 0))
            dlg.chk_ol.setChecked(getattr(item, 'outline_enabled', False))
            dlg.ol_width.setValue(getattr(item, 'outline_width', 2))
            dlg.set_slot_color('hl', QColor(getattr(item, 'highlight_color', p['hl'])))
            dlg.set_slot_color('ol', QColor(getattr(item, 'outline_color', p['ol'])))
            dlg._update_tab_titles()
            return dlg
        dlg = _TextInputDialog(p['color'], parent, show_text=False, state=p)
        dlg.setWindowTitle("Text — defaults")
        return dlg
    return None


def _store_dialog_in_prefs(key, dlg, prefs, allow_fill=False):
    """Remember what the user chose as the tool's defaults ("last used")."""
    if key == 'rect':
        w, c, r = dlg.result_data()
        prefs.update('rect', width=int(w), color=c, radius=float(r))
        if allow_fill and dlg.result_fill() is not None:
            prefs.set('rect', 'fill', bool(dlg.result_fill()))
            prefs.set('rect', 'fill_color', dlg.result_fill_color())
    elif key == 'circle':
        w, c = dlg.result_data()
        prefs.update('circle', width=int(w), color=c)
        if allow_fill and dlg.result_fill() is not None:
            prefs.set('circle', 'fill', bool(dlg.result_fill()))
            prefs.set('circle', 'fill_color', dlg.result_fill_color())
    elif key in ('line', 'freehand'):
        w, c = dlg.result_data()
        prefs.update(key, width=int(w), color=c)
    elif key == 'arrow':
        w, c, h = dlg.result_data()
        prefs.update('arrow', width=int(w), color=c, head=h)
    elif key == 'highlight':
        prefs.set('highlight', 'color', dlg.result_color())
    elif key == 'spotlight':
        b, ol_on, ol_w, ol_c, dfr = dlg.result_data()
        prefs.update('spotlight', blur=int(b), ol_on=bool(ol_on), ol_w=int(ol_w), ol=ol_c,
                     defer=bool(dfr))
    elif key == 'pixelate_blur':
        m, px, br = dlg.result_data()
        prefs.update('pixelate_blur', mode=m, pixel=int(px), blur=int(br))
    elif key == 'bubble':
        _t, fg, bg = dlg.result_data()
        prefs.update('bubble', fg=fg, bg=bg)
    elif key == 'marker':
        bg, fg = dlg.result_data()
        prefs.update('marker', bg=bg, fg=fg, scale=dlg.result_scale())
    elif key == 'text':
        prefs._d['text'].update(dlg.state())


def _commit_item_dialog(key, dlg, item, allow_fill=False):
    """Apply an accepted dialog's values to *item* (call AFTER restore_original
    + push_undo so the undo snapshot is the pristine state)."""
    if key in ('rect', 'circle'):
        if key == 'rect':
            w, c, r = dlg.result_data()
        else:
            (w, c), r = dlg.result_data(), None
        pen = item.pen(); pen.setWidth(int(w)); pen.setColor(QColor(c)); item.setPen(pen)
        fill = dlg.result_fill() if allow_fill else None
        if fill is not None:
            fc = dlg.result_fill_color()
            item._fill_color = QColor(fc)       # remembered even while fill is off
            item.setBrush(QBrush(fc) if fill else QBrush(Qt.GlobalColor.transparent))
        elif _item_is_filled(item):
            item.setBrush(QBrush(QColor(c)))
        if r is not None:
            item.corner_radius = float(r)
        item.prepareGeometryChange(); item.update()
    elif key in ('line', 'freehand'):
        w, c = dlg.result_data()
        pen = item.pen(); pen.setWidth(int(w)); pen.setColor(QColor(c)); item.setPen(pen)
        if hasattr(item, 'prepareGeometryChange'):
            item.prepareGeometryChange()
        item.update()
    elif key == 'arrow':
        w, c, h = dlg.result_data()
        pen = item.pen(); pen.setWidth(int(w)); pen.setColor(QColor(c)); item.setPen(pen)
        item.head_style = h
        item.prepareGeometryChange(); item.update()
    elif key == 'spotlight':
        b, ol_on, ol_w, ol_c, dfr = dlg.result_data()
        item.prepareGeometryChange()
        item.defer_draw = bool(dfr)
        item.blur_radius = int(b)
        item.outline_enabled, item.outline_width, item.outline_color = bool(ol_on), int(ol_w), QColor(ol_c)
        item.update()
    elif key == 'pixelate_blur':
        m, px, br = dlg.result_data()
        item.mode, item.pixel_size, item.blur_radius = m, int(px), int(br)
        item.update()
    elif key == 'highlight':
        c = dlg.result_color()
        item._color = c
        item.setPen(QPen(Qt.PenStyle.NoPen))
        item.setBrush(QBrush(c))
        item.update()
    elif key == 'bubble':
        txt, fg, bg = dlg.result_data()
        item._text, item._fg_color, item._bg_color = txt, fg, bg
        if hasattr(item, '_auto_grow'):
            item._auto_grow()
        item.prepareGeometryChange(); item.update()
    elif key == 'marker':
        bg, fg = dlg.result_data()
        item._bg_color, item._text_color = bg, fg
        item.prepareGeometryChange()
        item._scale = dlg.result_scale()
        item.update()
    elif key == 'text':
        txt, fsz, col, hl, hl_on, hl_pad, ol_on, ol_w, ol_col = dlg.result_data()
        item.setPlainText(txt)
        item.setFont(QFont("Arial", fsz))
        item.setDefaultTextColor(col)
        item.highlight_color, item.highlight_enabled = hl, hl_on
        item.highlight_padding = hl_pad
        item.outline_enabled, item.outline_width, item.outline_color = ol_on, ol_w, ol_col
        item.update()


def _item_swatch_colors(key, item):
    """Colours to show on the toolbar swatch for a selected object."""
    if key in ('rect', 'circle') and _item_is_filled(item):
        return [item.pen().color(), _item_fill_color(item)]
    if key in ('rect', 'circle', 'line', 'arrow', 'freehand'):
        return [item.pen().color()]
    if key == 'highlight':
        return [item._color]
    if key == 'bubble':
        return [item._fg_color, item._bg_color]
    if key == 'marker':
        return [item._bg_color, getattr(item, '_text_color', QColor(Qt.GlobalColor.white))]
    if key == 'text':
        cols = [item.defaultTextColor()]
        if getattr(item, 'highlight_enabled', False):
            cols.append(getattr(item, 'highlight_color', QColor(255, 255, 0)))
        return cols
    return []


def _prefs_swatch_colors(key, prefs):
    """Colours to show on the toolbar swatch for the active tool (no selection)."""
    if key in ('rect', 'circle') and prefs.get(key, 'fill'):
        return [prefs.get(key, 'color'), _prefs_fill_color(prefs, key)]
    if key in ('rect', 'circle', 'line', 'arrow', 'freehand', 'highlight'):
        return [prefs.get(key, 'color')]
    if key == 'bubble':
        return [prefs.get('bubble', 'fg'), prefs.get('bubble', 'bg')]
    if key == 'marker':
        return [prefs.get('marker', 'bg'), prefs.get('marker', 'fg')]
    if key == 'text':
        cols = [prefs.get('text', 'color')]
        if prefs.get('text', 'hl_on'):
            cols.append(prefs.get('text', 'hl'))
        return cols
    return []


class HighlightRectItem(QGraphicsRectItem):
    """Semi-transparent yellow highlight rectangle — with rotation handle."""
    HIGHLIGHT_COLOR = QColor(255, 255, 0, 90)

    def __init__(self, rect=QRectF(), parent=None):
        super().__init__(rect, parent)
        self._color = QColor(255, 255, 0, 100)  # Semi-transparent yellow
        self.setPen(QPen(Qt.PenStyle.NoPen))

    def boundingRect(self):
        r = super().boundingRect()
        # Guard: if rect is empty/zero-size, return a minimal valid rect
        # to prevent Qt painter crash on zero-dimension geometry
        if r.width() < 1 or r.height() < 1:
            return QRectF(r.x() - 5, r.y() - 5, 10, 10)
        return r.adjusted(-5, -50, 5, 5)

    def paint(self, painter, option, widget=None):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Use fillRect instead of drawRect to safely support QRectF bounding boxes without crashing
        painter.fillRect(self.rect(), QBrush(self._color))
        # Draw dashed selection border + handles when selected
        if self.isSelected():
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            sel_pen = QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine)
            sel_pen.setDashPattern([4, 3])
            painter.setPen(sel_pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(self.rect())

            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            r = self.rect()
            # Corner & edge resize handles
            handles = [r.topLeft(), r.topRight(), r.bottomLeft(), r.bottomRight(),
                       QPointF(r.center().x(), r.top()), QPointF(r.center().x(), r.bottom()),
                       QPointF(r.left(), r.center().y()), QPointF(r.right(), r.center().y())]
            for hp in handles:
                painter.setBrush(QBrush(Qt.GlobalColor.white))
                painter.setPen(QPen(QColor(60, 120, 255), 1.5))
                painter.drawEllipse(hp, 5, 5)
            # Rotation handle above top edge
            rot_pt = QPointF(r.center().x(), r.top() - 30)
            painter.setBrush(QBrush(QColor(180, 255, 180, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(rot_pt, 6, 6)
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DotLine))
            painter.drawLine(QPointF(r.center().x(), r.top()), rot_pt)
        painter.restore()

    # Width handle support (same as ResizableRectItem)
    def rect(self):
        return super().rect()

    def setRect(self, r):
        super().setRect(r)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._open_edit_dialog(event)
        else:
            super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu()
        edit_act = menu.addAction("✏️ Edit")
        del_act  = menu.addAction("🗑️ Delete")
        action = menu.exec(event.screenPos())
        if action == edit_act:
            self._open_edit_dialog(event)
        elif action == del_act:
            if self.scene():
                self.scene().removeItem(self)
        event.accept()

    def _open_edit_dialog(self, event=None):
        host = _find_options_host(self)
        if host is not None:
            host._edit_item(self)
            return
        dlg = HighlightEditDialog(self._color, target_item=self)   # standalone fallback
        _set_dialog_on_top(dlg)
        if event:
            dlg.move(event.screenPos())
        if dlg.exec() == QDialog.DialogCode.Accepted:
            dlg.restore_original()
            self._color = dlg.result_color()
            self.setPen(Qt.PenStyle.NoPen)
            self.setBrush(QBrush(self._color))
            self.update()


# ═════════════════════════════════════════════════════════════════════════════
#  Pixelate / Blur tool
#  ---------------------------------------------------------------------------
#  A rectangle that pixelates or blurs *whatever lies underneath it*:
#    • Capture Region overlay → the desktop snapshot taken when the overlay
#      opened (plus any annotations drawn below the rectangle),
#    • Image Editor           → the background image and every item below it.
#  The effect is computed live in paint(), so moving / resizing the rectangle,
#  or changing whatever is under it, always shows the correct result — and it
#  ends up in the saved image / screen grab exactly as it is shown.
# ═════════════════════════════════════════════════════════════════════════════
_pixblur_depth = [0]      # guards against runaway recursion between stacked effect items

_OVERLAY_DIM_ALPHA = 90   # darkening the Capture Region overlay lays over the desktop while annotating


def _overlay_dim_active(item) -> bool:
    """True while *item* sits on the Capture Region overlay and its dark dimming layer is
    visible. Annotations that reproduce the desktop (Smart Eraser, Pixelate/Blur, Spotlight)
    are computed from the UNdimmed snapshot, so on screen they must be dimmed too —
    otherwise they look lighter than their surroundings. (The dim is hidden before the real
    capture, so the saved image is unaffected.)"""
    sc = item.scene()
    if sc is None:
        return False
    for v in sc.views():
        ov = v.parent()
        if ov is not None and getattr(ov, '_desktop_snapshot', None) is not None:
            return not getattr(ov, '_hide_bg', True)
    return False


def _is_screen_painter(painter) -> bool:
    """On-screen painting (a widget viewport) as opposed to export / backdrop images."""
    return not isinstance(painter.device(), (QImage, QPixmap))


def _pixblur_effect_backdrop(item, scene_rect: QRectF):
    """Pixels lying UNDER *item* inside *scene_rect* (1 image px = 1 scene unit).

    Paints the host's base layer (desktop snapshot in the overlay; nothing in
    the editor, where the background image is an ordinary item) and then every
    item stacked BELOW *item*, so annotations above the effect stay crisp.
    Returns a QImage, or None when no base layer is available.
    """
    if _pixblur_depth[0] > 4:
        return None
    sc = item.scene()
    if sc is None or scene_rect.width() <= 0 or scene_rect.height() <= 0:
        return None
    from PySide6.QtWidgets import QStyleOptionGraphicsItem
    w = max(1, int(math.ceil(scene_rect.width())))
    h = max(1, int(math.ceil(scene_rect.height())))
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    p.scale(w / scene_rect.width(), h / scene_rect.height())
    p.translate(-scene_rect.topLeft())
    _pixblur_depth[0] += 1
    try:
        for view in sc.views():
            hook = getattr(view, 'paint_effect_base', None)
            if hook is not None:
                if not hook(p, scene_rect):
                    return None
                break
        for it in sc.items(Qt.SortOrder.AscendingOrder):      # back → front
            if it is item:
                break                                          # everything above stays untouched
            # NOTE: do NOT call it.parentItem() here. In PySide6 it makes shiboken
            # drop ownership of a top-level item that only the scene references,
            # so Python then DELETES it → every annotation (Smart Eraser, rectangles…)
            # silently vanished the first time a Pixelate/Spotlight/Smart-Eraser
            # backdrop was computed. topLevelItem() is side-effect free.
            if (not it.isVisible() or it.topLevelItem() is not it
                    or isinstance(it, CropOverlayItem)):
                continue
            if not it.sceneBoundingRect().intersects(scene_rect):
                continue
            opt = QStyleOptionGraphicsItem()
            opt.exposedRect = it.boundingRect()
            p.save()
            p.setOpacity(it.opacity())
            p.setTransform(it.sceneTransform(), True)
            it.paint(p, opt, None)
            p.restore()
    finally:
        _pixblur_depth[0] -= 1
        p.end()
    return img


def _pixblur_pixelate(img: QImage, block: int) -> QImage:
    """Mosaic: average every block×block cell, then blow it up with no smoothing."""
    w, h = img.width(), img.height()
    block = max(2, int(block))
    nx = max(1, int(round(w / block)))
    ny = max(1, int(round(h / block)))
    small = img.scaled(nx, ny, Qt.AspectRatioMode.IgnoreAspectRatio,
                       Qt.TransformationMode.SmoothTransformation)
    return small.scaled(w, h, Qt.AspectRatioMode.IgnoreAspectRatio,
                        Qt.TransformationMode.FastTransformation)


def _pixblur_blur(img: QImage, radius: int) -> QImage:
    """Gaussian blur (Pillow when available, a Qt down/up-scale fallback otherwise).
    The region is edge-extended first, so its borders don't fade out."""
    w, h = img.width(), img.height()
    f = 1.0
    if w * h > 2_500_000:                  # huge region: blur a reduced copy (keeps dragging smooth)
        f = math.sqrt(w * h / 2_500_000.0)
    if radius >= 8:                        # a wide Gaussian is smooth anyway → blur a reduced copy (~4px sigma)
        f = max(f, float(radius) / 4.0)
    work = img
    if f > 1.0:
        work = img.scaled(max(1, int(w / f)), max(1, int(h / f)),
                          Qt.AspectRatioMode.IgnoreAspectRatio,
                          Qt.TransformationMode.SmoothTransformation)
    r = max(0.5, float(radius) / f)
    pad = int(math.ceil(r * 3)) + 1
    ww, wh = work.width(), work.height()

    padded = QImage(ww + 2 * pad, wh + 2 * pad, QImage.Format.Format_ARGB32_Premultiplied)
    padded.fill(Qt.GlobalColor.transparent)
    pp = QPainter(padded)
    pp.drawImage(pad, pad, work)
    pp.drawImage(QRect(pad, 0, ww, pad),             work, QRect(0, 0, ww, 1))
    pp.drawImage(QRect(pad, pad + wh, ww, pad),      work, QRect(0, wh - 1, ww, 1))
    pp.drawImage(QRect(0, pad, pad, wh),             work, QRect(0, 0, 1, wh))
    pp.drawImage(QRect(pad + ww, pad, pad, wh),      work, QRect(ww - 1, 0, 1, wh))
    for dx, dy, sx, sy in ((0, 0, 0, 0), (pad + ww, 0, ww - 1, 0),
                           (0, pad + wh, 0, wh - 1), (pad + ww, pad + wh, ww - 1, wh - 1)):
        pp.drawImage(QRect(dx, dy, pad, pad), work, QRect(sx, sy, 1, 1))
    pp.end()

    blurred = None
    if PIL_AVAILABLE:
        try:
            from PIL import ImageFilter
            rgba = padded.convertToFormat(QImage.Format.Format_RGBA8888)
            pil = Image.frombytes("RGBA", (rgba.width(), rgba.height()), bytes(rgba.constBits()))
            pil = pil.filter(ImageFilter.GaussianBlur(r))
            blurred = QImage(pil.tobytes(), pil.width, pil.height, pil.width * 4,
                             QImage.Format.Format_RGBA8888).copy()
        except Exception as ex:
            print(f"[ImageEditor] blur (Pillow) failed, using Qt fallback: {ex}")
            blurred = None
    if blurred is None:
        s = max(1.0, r)
        small = padded.scaled(max(1, int(padded.width() / s)), max(1, int(padded.height() / s)),
                              Qt.AspectRatioMode.IgnoreAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
        blurred = small.scaled(padded.width(), padded.height(),
                               Qt.AspectRatioMode.IgnoreAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
    out = blurred.copy(pad, pad, ww, wh)
    if f > 1.0:
        out = out.scaled(w, h, Qt.AspectRatioMode.IgnoreAspectRatio,
                         Qt.TransformationMode.SmoothTransformation)
    return out


def _pixblur_draw_replacing(item, painter, target: QRectF, img: QImage, source: QRectF = None):
    """Draw an effect image so that it REPLACES what lies below instead of being laid on top.

    The effect is computed from the items underneath; with plain SourceOver, wherever the
    base is transparent (Image Editor canvas without a background picture) the effect
    comes out semi-transparent and the original sharp content shines through it — a
    "ghost" of the un-pixelated/un-blurred pixels. Alpha-capable targets (export /
    clipboard / backdrop images) therefore use CompositionMode_Source; the on-screen
    viewport (no alpha) first gets the view's own transparency background re-painted
    in the region (view hook ``paint_effect_clear``) and the effect is drawn over that.
    """
    painter.save()
    try:
        dev = painter.device()
        if isinstance(dev, (QImage, QPixmap)) and dev.hasAlphaChannel():
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        else:
            sc = item.scene()
            hook = None
            for v in (sc.views() if sc is not None else ()):
                hook = getattr(v, 'paint_effect_clear', None)
                if hook is not None:
                    break
            if hook is not None:
                inv, ok = item.sceneTransform().inverted()
                if ok:
                    painter.save()
                    painter.setClipRect(target, Qt.ClipOperation.IntersectClip)
                    painter.setWorldTransform(inv * painter.worldTransform())
                    hook(painter, item.mapRectToScene(target))
                    painter.restore()
        if source is not None:
            painter.drawImage(target, img, source)
        else:
            painter.drawImage(target, img)
        if _is_screen_painter(painter) and _overlay_dim_active(item):
            painter.fillRect(target, QColor(0, 0, 0, _OVERLAY_DIM_ALPHA))
    finally:
        painter.restore()


class PixelateBlurItem(QGraphicsRectItem):
    """Rectangle that pixelates ('pixelate') or blurs ('blur') everything below it.

    ``pixel_size`` = mosaic block size in px, ``blur_radius`` = Gaussian radius in px
    (both are the tool's "intensity"). Not rotatable — the effect is always
    axis-aligned — but movable and resizable like the other rectangles.
    """
    MODE_PIXELATE = 'pixelate'
    MODE_BLUR = 'blur'

    def __init__(self, rect=QRectF(), parent=None):
        super().__init__(rect, parent)
        self.mode = self.MODE_PIXELATE
        self.pixel_size = 12
        self.blur_radius = 10
        self.setPen(QPen(Qt.PenStyle.NoPen))

    def boundingRect(self):
        r = super().boundingRect()
        if r.width() < 1 or r.height() < 1:          # zero-size guard (see HighlightRectItem)
            return QRectF(r.x() - 8, r.y() - 8, 16, 16)
        return r.adjusted(-8, -8, 8, 8)              # room for the selection handles

    def _effect_image(self):
        r = self.rect()
        if r.width() < 1 or r.height() < 1:
            return None
        base = _pixblur_effect_backdrop(self, self.mapRectToScene(r))
        if base is None:
            return None
        if self.mode == self.MODE_BLUR:
            return _pixblur_blur(base, self.blur_radius)
        return _pixblur_pixelate(base, self.pixel_size)

    def paint(self, painter, option, widget=None):
        r = self.rect()
        if r.width() >= 1 and r.height() >= 1:
            img = self._effect_image()
            painter.save()
            if img is not None:
                _pixblur_draw_replacing(self, painter, r, img)
            else:                                     # no backdrop available → neutral placeholder
                painter.fillRect(r, QColor(110, 110, 110, 200))
            painter.restore()
        self._paint_selection(painter, r)

    def _paint_selection(self, painter, r):
        """Selection frame + resize handles (shared with SpotlightItem)."""
        if self.isSelected() and _pixblur_depth[0] == 0:   # never bake the frame/handles into a backdrop
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(0, 0, 0, 170), 1))
            painter.drawRect(r)
            sel_pen = QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine)
            sel_pen.setDashPattern([4, 3])
            painter.setPen(sel_pen)
            painter.drawRect(r)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            for hp in (r.topLeft(), r.topRight(), r.bottomLeft(), r.bottomRight(),
                       QPointF(r.center().x(), r.top()), QPointF(r.center().x(), r.bottom()),
                       QPointF(r.left(), r.center().y()), QPointF(r.right(), r.center().y())):
                painter.setBrush(QBrush(Qt.GlobalColor.white))
                painter.setPen(QPen(QColor(60, 120, 255), 1.5))
                painter.drawEllipse(hp, 5, 5)
            painter.restore()


def _clone_pixblur(item):
    """Detached copy of a PixelateBlurItem (used by every _clone_item)."""
    dup = type(item)()
    dup.setRect(QRectF(item.rect()))
    dup.mode = item.mode
    dup.pixel_size = int(item.pixel_size)
    dup.blur_radius = int(item.blur_radius)
    if hasattr(item, 'fill_color'):
        dup.fill_color = QColor(item.fill_color)
    if isinstance(item, SpotlightItem):
        dup.outline_enabled = bool(item.outline_enabled)
        dup.outline_width = int(item.outline_width)
        dup.outline_color = QColor(item.outline_color)
        dup.defer_draw = bool(item.defer_draw)
    dup.setFlags(item.flags())
    dup.setPos(item.pos())
    return dup


def _pixblur_add_mode_actions(menu, item):
    """Context-menu block:   Mode / ✓ Pixelate / Blur / ───.
    Returns (pixelate_action, blur_action); the active mode carries the check mark."""
    hdr = menu.addAction("Mode")
    hdr.setEnabled(False)
    act_pix = menu.addAction("Pixelate")
    act_pix.setCheckable(True)
    act_pix.setChecked(item.mode != PixelateBlurItem.MODE_BLUR)
    act_blur = menu.addAction("Blur")
    act_blur.setCheckable(True)
    act_blur.setChecked(item.mode == PixelateBlurItem.MODE_BLUR)
    menu.addSeparator()
    return act_pix, act_blur


def _pixblur_set_mode(item, mode, prefs=None):
    """Switch one item's mode (and remember it as the tool's default for new ones)."""
    item.mode = mode
    item.update()
    if prefs is not None:
        prefs.set('pixelate_blur', 'mode', mode)


class PixelateBlurEditDialog(_ToolOptionsDialog):
    """Pixelate / Blur: mode + one intensity slider for each mode."""
    SHOW_OPACITY = False

    def __init__(self, mode, pixel_size, blur_radius, parent=None, target_item=None):
        super().__init__("Pixelate / Blur", parent, target_item)
        self._orig = (mode, int(pixel_size), int(blur_radius))

        self.main_lay.addWidget(QLabel("Mode:"))
        mode_row = QHBoxLayout()
        self.rb_pixelate = QRadioButton("Pixelate")
        self.rb_blur = QRadioButton("Blur")
        (self.rb_blur if mode == PixelateBlurItem.MODE_BLUR else self.rb_pixelate).setChecked(True)
        self._mode_group = QButtonGroup(self)
        self._mode_group.addButton(self.rb_pixelate)
        self._mode_group.addButton(self.rb_blur)
        mode_row.addWidget(self.rb_pixelate)
        mode_row.addWidget(self.rb_blur)
        mode_row.addStretch(1)
        self.main_lay.addLayout(mode_row)

        _, self.spin_pixel = self._make_width_row("Pixelate intensity (block size):",
                                                  pixel_size, 2, 100)
        _, self.spin_blur = self._make_width_row("Blur intensity (radius):",
                                                 blur_radius, 1, 100)
        self.rb_pixelate.toggled.connect(self._apply_preview)
        self.finish()
        self._tabs.hide()            # no colours here → no (empty) tab strip

    def current_mode(self) -> str:
        return PixelateBlurItem.MODE_BLUR if self.rb_blur.isChecked() else PixelateBlurItem.MODE_PIXELATE

    def result_data(self):
        """(mode, pixelate block size px, blur radius px)"""
        return (self.current_mode(), self.spin_pixel.value(), self.spin_blur.value())

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None:
            return
        it.mode, it.pixel_size, it.blur_radius = self.result_data()
        it.update()

    def restore_original(self):
        it = self._target_item
        if it is None:
            return
        it.mode, it.pixel_size, it.blur_radius = self._orig
        it.update()

    _restore_original = restore_original


# ═════════════════════════════════════════════════════════════════════════════
#  Spotlight tool
#  ---------------------------------------------------------------------------
#  The inverse of Pixelate / Blur: the rectangle itself stays sharp, while
#  EVERYTHING ELSE on the canvas (the whole scene rect) is blurred. Built on
#  PixelateBlurItem so that handles, resizing, cloning, undo/redo and deleting
#  all work exactly like they do for the Pixelate / Blur rectangle.
#  Annotations stacked above the spotlight stay crisp, those below get blurred.
# ═════════════════════════════════════════════════════════════════════════════
def _spotlight_area(sc) -> QRectF:
    """Area a Spotlight blurs: the background image in the Image Editor (whose scene rect
    is a huge 100000×100000 free-pan rect — far too big to render), else the scene rect
    (Capture Region overlay: the overlay itself)."""
    for v in sc.views():
        bg = getattr(v, 'bg_item', None)
        if bg is not None:
            return bg.sceneBoundingRect()
    return sc.sceneRect()


class SpotlightItem(PixelateBlurItem):
    """Sharp rectangle; everything outside it (inside the scene rect) is blurred.
    ``blur_radius`` is the intensity."""
    MODE_SPOTLIGHT = 'spotlight'

    def __init__(self, rect=QRectF(), parent=None):
        super().__init__(rect, parent)
        self.mode = self.MODE_SPOTLIGHT
        self.blur_radius = 2
        self.outline_enabled = False            # optional frame around the sharp rectangle
        self.outline_width = 3
        self.outline_color = QColor(255, 0, 0)
        self.defer_draw = True       # while dragging: only a white dashed frame, blur on release
        self._manip = False          # True while the rectangle is being drawn / moved / resized
        self._last_geom = None
        self._poll_on = False
        self._blur_cache = None      # (radius, backdrop QImage, blurred QImage)

    def _canvas_rect(self):
        """Whole scene rect expressed in this item's own coordinates."""
        sc = self.scene()
        if sc is None:
            return QRectF()
        return self.mapRectFromScene(_spotlight_area(sc))

    def boundingRect(self):
        r = self.rect()
        if r.width() < 1 or r.height() < 1:
            base = QRectF(r.x() - 8, r.y() - 8, 16, 16)
        else:
            m = 8 + (self.outline_width if self.outline_enabled else 0)
            base = r.adjusted(-m, -m, m, m)
        c = self._canvas_rect()
        return base.united(c) if not c.isNull() else base

    def shape(self):
        # Only the sharp rectangle is clickable — the blurred surroundings must
        # not swallow clicks meant for other items or for the Select tool.
        path = QPainterPath()
        path.addRect(self.rect())
        return path

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            self.prepareGeometryChange()      # bounding rect follows the scene rect
        return super().itemChange(change, value)

    def _blurred(self, base: QImage) -> QImage:
        """Blurred copy of *base*, reused while neither the content underneath nor the
        intensity changed. Moving / resizing the spotlight rectangle does not change what
        is blurred (only which part is cut out), so dragging costs no blur at all."""
        radius = int(self.blur_radius)
        c = self._blur_cache
        if c is not None and c[0] == radius and c[1].size() == base.size() and c[1] == base:
            return c[2]
        img = _pixblur_blur(base, radius)
        self._blur_cache = (radius, base, img)
        return img

    def _poll_release(self):
        """Runs while a drag is in progress; repaints with the real effect once the left
        mouse button is let go (nothing else would trigger a repaint on release)."""
        try:
            if self.scene() is None:      # preview copy already replaced / removed → stop polling
                self._poll_on = False
                return
            if QApplication.mouseButtons() & Qt.MouseButton.LeftButton:
                QTimer.singleShot(30, self._poll_release)
                return
            self._poll_on = False
            self._manip = False
            self.update()
        except RuntimeError:              # item already deleted
            self._poll_on = False

    def _dragging_now(self) -> bool:
        """True while this spotlight's geometry changes with the left button held down."""
        pos = self.pos()
        r = self.rect()
        geom = (r.x(), r.y(), r.width(), r.height(), pos.x(), pos.y())
        down = bool(QApplication.mouseButtons() & Qt.MouseButton.LeftButton)
        # First paint with the button already held = the item is being drawn right now
        # (the Capture overlay builds a fresh preview item on every mouse move, so it
        # never has a previous geometry to compare with).
        if down and (self._last_geom is None or geom != self._last_geom):
            self._manip = True
        self._last_geom = geom
        if not down:
            self._manip = False
        if self._manip and not self._poll_on:
            self._poll_on = True
            QTimer.singleShot(30, self._poll_release)
        return self._manip

    def paint(self, painter, option, widget=None):
        r = self.rect()
        sc = self.scene()
        if (self.defer_draw and _pixblur_depth[0] == 0 and _is_screen_painter(painter)
                and self._dragging_now()):
            # fast path: no backdrop render, no blur — just the frame
            if r.width() >= 1 and r.height() >= 1 and not self.isSelected():
                painter.save()
                painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(QColor(0, 0, 0, 170), 1))
                painter.drawRect(r)
                dash = QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine)
                dash.setDashPattern([4, 3])
                painter.setPen(dash)
                painter.drawRect(r)
                painter.restore()
            self._paint_selection(painter, r)
            return
        if sc is not None and r.width() >= 1 and r.height() >= 1:
            scene_rect = _spotlight_area(sc)
            c = self.mapRectFromScene(scene_rect)
            # Only the part Qt actually asks for needs drawing (a drag repaints small areas)
            exp = option.exposedRect.intersected(c) if option is not None else c
            if not exp.isEmpty() and not (exp.width() <= r.width() and exp.height() <= r.height()
                                          and r.contains(exp)):      # fully inside the sharp rect → nothing to blur
                _t0 = time.monotonic()
                base = _pixblur_effect_backdrop(self, scene_rect)
                if base is not None:
                    img = self._blurred(base)
                    _dt = time.monotonic() - _t0
                    if _dt > 0.3:
                        print(f"[ImageEditor] Spotlight: przeliczenie rozmycia {base.width()}x{base.height()} "
                              f"zajęło {_dt:.2f}s (po undo/redo liczone od nowa)", flush=True)
                    sx = img.width() / max(c.width(), 1e-6)
                    sy = img.height() / max(c.height(), 1e-6)
                    src = QRectF((exp.x() - c.x()) * sx, (exp.y() - c.y()) * sy,
                                 exp.width() * sx, exp.height() * sy)
                    outside = QPainterPath()
                    outside.setFillRule(Qt.FillRule.OddEvenFill)
                    outside.addRect(c)
                    outside.addRect(r)
                    painter.save()
                    painter.setClipPath(outside, Qt.ClipOperation.IntersectClip)
                    _pixblur_draw_replacing(self, painter, exp, img, src)
                    painter.restore()
        if self.outline_enabled and r.width() >= 1 and r.height() >= 1:
            # frame sits just OUTSIDE the sharp area, so the spotlight content stays uncovered
            w = float(max(1, int(self.outline_width)))
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            pen = QPen(QColor(self.outline_color), w)
            pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
            painter.setPen(pen)
            painter.drawRect(r.adjusted(-w / 2, -w / 2, w / 2, w / 2))
            painter.restore()
        self._paint_selection(painter, r)


class SpotlightEditDialog(_ToolOptionsDialog):
    """Spotlight options: blur intensity of everything outside the selection,
    plus an optional outline (on/off, width, colour) around the sharp area."""
    SHOW_OPACITY = True

    def __init__(self, blur_radius, parent=None, target_item=None,
                 outline_on=False, outline_width=3, outline_color=None, defer_draw=True):
        super().__init__("Spotlight", parent, target_item)
        self._orig = (int(blur_radius), bool(outline_on), int(outline_width),
                      QColor(outline_color) if outline_color is not None else QColor(255, 0, 0),
                      bool(defer_draw))
        self.main_lay.addWidget(QLabel("Everything outside the selected area is blurred."))
        _, self.spin_blur = self._make_width_row("Blur intensity (radius):",
                                                 blur_radius, 1, 100)
        self.chk_defer = QCheckBox("Fast drawing: blur only after releasing the mouse "
                                   "(white dashed frame while dragging)")
        self.chk_defer.setChecked(bool(defer_draw))
        self.chk_defer.toggled.connect(self._apply_preview)
        self.main_lay.addWidget(self.chk_defer)
        self.chk_outline = QCheckBox("Outline around the selected area")
        self.chk_outline.setChecked(bool(outline_on))
        self.chk_outline.toggled.connect(self._apply_preview)
        self.main_lay.addWidget(self.chk_outline)
        _, self.spin_ol = self._make_width_row("Outline width:", outline_width, 1, 50)
        self.add_color_slot('ol', "Outline color", self._orig[3], alpha=True)
        self.finish()

    def result_data(self):
        """(blur radius px, outline on, outline width px, outline colour, deferred drawing)"""
        return (self.spin_blur.value(), self.chk_outline.isChecked(),
                self.spin_ol.value(), self.slot_color('ol'), self.chk_defer.isChecked())

    def _push(self, it, vals):
        b, on, w, c, dfr = vals
        it.prepareGeometryChange()
        it.defer_draw = bool(dfr)
        it.blur_radius = int(b)
        it.outline_enabled, it.outline_width, it.outline_color = bool(on), int(w), QColor(c)
        it.update()

    def _apply_preview(self, *_):
        it = self._target_item
        if it is None or not self._finished:
            return
        self._push(it, self.result_data())

    def restore_original(self):
        it = self._target_item
        if it is None:
            return
        self._push(it, self._orig)

    _restore_original = restore_original


# ═════════════════════════════════════════════════════════════════════════════
#  Smart Eraser tool
#  ---------------------------------------------------------------------------
#  Click = sample the colour of the pixel under the cursor (as currently shown,
#  annotations included); drag = a rectangle filled with exactly that colour,
#  drawn without antialiasing / outline so it blends seamlessly into flat areas.
#  Built on PixelateBlurItem → same handles, resizing, cloning, undo and delete.
# ═════════════════════════════════════════════════════════════════════════════
class SmartEraserItem(PixelateBlurItem):
    """Rectangle filled with one sampled colour (``fill_color``). No options."""
    MODE_SMART_ERASER = 'smart_eraser'

    def __init__(self, rect=QRectF(), parent=None):
        super().__init__(rect, parent)
        self.mode = self.MODE_SMART_ERASER
        self.fill_color = QColor(128, 128, 128)

    def paint(self, painter, option, widget=None):
        r = self.rect()
        if r.width() >= 1 and r.height() >= 1:
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            painter.fillRect(r.toAlignedRect(), self.fill_color)
            if _is_screen_painter(painter) and _overlay_dim_active(self):
                painter.fillRect(r.toAlignedRect(), QColor(0, 0, 0, _OVERLAY_DIM_ALPHA))
            painter.restore()
        self._paint_selection(painter, r)


_SMART_ERASER_SAMPLE_RADIUS = 3      # sampling window = (2*r+1)² px around the click


def _smart_eraser_sample(scene, pt: QPointF) -> QColor:
    """Background colour at scene point *pt* as currently displayed (host base layer +
    every item in the scene).

    A single pixel is a poor sample: anti-aliased text edges, JPEG noise or a soft
    gradient make it differ from the surrounding flat area, so the patch stood out.
    Instead a small window around the click is read and the per-channel MEDIAN is used —
    stray text/edge pixels are ignored and the dominant background colour wins."""
    rad = _SMART_ERASER_SAMPLE_RADIUS
    fx, fy = math.floor(pt.x()), math.floor(pt.y())
    n = 2 * rad + 1
    probe = SmartEraserItem()
    probe.setRect(QRectF(pt.x(), pt.y(), 1, 1))
    scene.addItem(probe)                    # topmost → everything else is "below" it
    try:
        img = _pixblur_effect_backdrop(probe, QRectF(fx - rad, fy - rad, n, n))
    finally:
        scene.removeItem(probe)
    if img is None or img.isNull():
        return QColor(128, 128, 128)
    rs, gs, bs = [], [], []
    for y in range(img.height()):
        for x in range(img.width()):
            c = img.pixelColor(x, y)          # un-premultiplied
            if c.alpha() < 200:               # outside the image / transparent → ignore
                continue
            rs.append(c.red()); gs.append(c.green()); bs.append(c.blue())
    if not rs:
        return QColor(128, 128, 128)
    mid = len(rs) // 2
    return QColor(sorted(rs)[mid], sorted(gs)[mid], sorted(bs)[mid])


class ArrowItem(QGraphicsLineItem):
    """Line (optionally curved) with an arrowhead at one or both ends, or no head at all.

    Handles when selected:
      - p1 / p2:  white-fill / blue-border circles at the two endpoints.
      - bend:     yellow-fill / dark-border circle at the curve's control point
                  (starts at the midpoint) — drag it to bend the arrow into a curve,
                  the same way a curve's break/control point works.
      - width:    black-fill / white-outline circle sitting between p1 and the
                  center of the arrow — drag it vertically to change stroke width.
    """
    ARROW_BASE_SIZE = 14  # base arrow size at pen width=1
    # Extra distance (local units) the shaft is drawn past the head's exact
    # geometric base, so the tail tucks a little way *under* the head
    # instead of stopping right at its edge. The head is painted on top of
    # the shaft, so this overlap is invisible — it just guarantees the seam
    # is always fully covered, whatever angle the head ends up at.
    SHAFT_HEAD_OVERLAP = 5.0
    HEAD_SINGLE   = 'single'          # head at p2 (end) only
    HEAD_SINGLE_START = 'single_start'  # head at p1 (start) only — the other side
    HEAD_DOUBLE   = 'double'          # head at both ends
    HEAD_NONE     = 'none'

    def __init__(self, line, canvas=None):
        super().__init__(line)
        self.canvas = canvas
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                      QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                      QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.active_handle = None
        self.head_style = self.HEAD_SINGLE
        # Offset of the curve's control point relative to the p1-p2 midpoint,
        # in item-local coordinates. (0, 0) == perfectly straight line.
        self._bend = QPointF(0.0, 0.0)

    # ------------------------------------------------------------------
    # Geometry helpers
    # ------------------------------------------------------------------
    def _control_point(self):
        """The bend handle's position — this is a true break/kink point:
        the curve is built so it actually passes through this point (see
        _bezier_control_point), not just gets pulled toward it."""
        p1, p2 = self.line().p1(), self.line().p2()
        mid = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
        bend = getattr(self, '_bend', QPointF(0.0, 0.0))
        return QPointF(mid.x() + bend.x(), mid.y() + bend.y())

    def _bezier_control_point(self):
        """The actual quadratic-bezier control point used to draw the curve.

        A quadratic bezier does NOT pass through its control point — at
        t=0.5 it only reaches halfway there (0.25*p1 + 0.5*C + 0.25*p2).
        That mismatch is what made the yellow bend handle look 'detached'
        from the drawn curve, especially on a big bend. To make the curve
        pass exactly through the handle position Q, mirror Q through the
        p1-p2 midpoint: C = 2*Q - mid.
        """
        p1, p2 = self.line().p1(), self.line().p2()
        mid = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
        q = self._control_point()
        return QPointF(2 * q.x() - mid.x(), 2 * q.y() - mid.y())

    def _build_path(self):
        """Quadratic bezier path from p1 to p2 that passes through the
        bend/break point at its midpoint."""
        p1, p2 = self.line().p1(), self.line().p2()
        path = QPainterPath(p1)
        path.quadTo(self._bezier_control_point(), p2)
        return path

    def _width_handle_pos(self):
        """Position of the thickness handle: 1/4 of the way along the curve
        from p1 toward the center."""
        path = self._build_path()
        if path.length() <= 0:
            return self.line().p1()
        return path.pointAtPercent(0.25)

    def boundingRect(self):
        extra = (self.pen().width() + self._arrow_size() + 30) / (self.canvas.transform().m11() if self.canvas else 1)
        r = super().boundingRect().adjusted(-extra, -extra, extra, extra)
        # Include both the handle's own position and the real (further-out)
        # bezier control point, since the curve is bounded by the convex
        # hull of p1 / bezier-control / p2, not by the handle position alone.
        for pt in (self._control_point(), self._bezier_control_point()):
            r = r.united(QRectF(pt.x() - extra, pt.y() - extra, extra * 2, extra * 2))
        return r

    def _arrow_size(self):
        """Arrow head size scales with pen width."""
        w = max(1, self.pen().width())
        return self.ARROW_BASE_SIZE + (w - 1) * 3

    def _head_length(self):
        """Distance from the arrowhead's tip back to its flat base — shared
        by the triangle geometry and by the shaft-cut clip below, so the two
        always agree on exactly where the head's base sits."""
        return self._arrow_size() * 1.15

    def _head_triangle(self, tip, fwd):
        """Return the two base points of an arrowhead triangle whose point is
        at *tip*, facing along unit vector *fwd* (pointing from the head's
        back toward the tip).

        *fwd* is deliberately the straight chord from the shaft's cut point
        to the tip — NOT the curve's own tangent at the cut point. Tangent-
        based orientation was tried and reverted: on a sharp bend the curve's
        tangent at the cut point can point tens of degrees away from where
        the tip actually is, which swings the whole triangle off to one
        side — the head then folds back over the shaft in a self-
        intersecting sliver that looks like it's been twisted out of the
        page (in 3D) rather than just rotated flat. The chord always points
        the triangle straight at the tip, so it can never fold like that,
        on any bend. The (much smaller) seam gap that a chord-oriented head
        can leave against the shaft's flat-capped edge is closed separately
        by drawing the shaft a little way past this triangle's base, tucked
        underneath it (see SHAFT_HEAD_OVERLAP / _shaft_trim_percents)
        instead of trying to make the two edges perfectly coincide.

        Length and half-width are set independently (instead of deriving
        both from one sweep angle) so the head comes out as a blocky,
        flat-backed triangle — length roughly equal to width — matching a
        classic arrow-icon silhouette rather than a thin, wide sliver."""
        sz = self._arrow_size()
        length = self._head_length()
        half_width = sz * 0.62
        back = QPointF(tip.x() - length * fwd.x(), tip.y() - length * fwd.y())
        perp = QPointF(-fwd.y(), fwd.x())
        p_left  = QPointF(back.x() + half_width * perp.x(), back.y() + half_width * perp.y())
        p_right = QPointF(back.x() - half_width * perp.x(), back.y() - half_width * perp.y())
        return p_left, p_right

    @staticmethod
    def _unit_vector(src, dst):
        """Unit vector pointing from *src* to *dst*, or None if they coincide."""
        dx, dy = dst.x() - src.x(), dst.y() - src.y()
        d = math.hypot(dx, dy)
        if d <= 1e-6:
            return None
        return QPointF(dx / d, dy / d)

    @staticmethod
    def _angle_vector(angle_rad):
        """Unit vector for an angle in standard math convention (radians)."""
        return QPointF(math.cos(angle_rad), -math.sin(angle_rad))

    def _shaft_endpoints(self, path):
        """Compute (t_start, t_end) — the arc-length percentAtLength cut
        points shared by both the shaft (_shaft_paint_path) and the
        arrowhead geometry (paint), so the two always meet at the exact
        same on-curve point instead of being computed independently by
        two different methods (arc-length walk vs. straight projection)."""
        total_len = path.length()
        if total_len <= 0:
            return 0.0, 1.0
        head_style = getattr(self, 'head_style', self.HEAD_SINGLE)
        length = self._head_length()
        t_start, t_end = 0.0, 1.0
        if head_style in (self.HEAD_SINGLE_START, self.HEAD_DOUBLE) and total_len > length:
            t_start = path.percentAtLength(length)
        if head_style in (self.HEAD_SINGLE, self.HEAD_DOUBLE) and total_len > length:
            t_end = path.percentAtLength(total_len - length)
        return t_start, t_end

    def _shaft_trim_percents(self, path):
        """Like _shaft_endpoints, but the shaft is trimmed
        SHAFT_HEAD_OVERLAP units short of the head's exact base instead of
        flush with it — i.e. the shaft is drawn a little way *into* the
        head's footprint. The head is always painted on top afterwards, so
        that overlap is invisible; what it buys is a seam that's always
        fully covered no matter how the head's base happens to be angled,
        instead of depending on the shaft's edge and the head's edge
        landing on exactly the same line."""
        total_len = path.length()
        if total_len <= 0:
            return 0.0, 1.0
        head_style = getattr(self, 'head_style', self.HEAD_SINGLE)
        length = max(0.0, self._head_length() - self.SHAFT_HEAD_OVERLAP)
        t_start, t_end = 0.0, 1.0
        if head_style in (self.HEAD_SINGLE_START, self.HEAD_DOUBLE) and total_len > length:
            t_start = path.percentAtLength(length)
        if head_style in (self.HEAD_SINGLE, self.HEAD_DOUBLE) and total_len > length:
            t_end = path.percentAtLength(total_len - length)
        return t_start, t_end

    def _shaft_paint_path(self, path):
        """The actual path used to stroke the shaft: the same curve as
        *path*, but shortened by the arrowhead's length (minus a small
        overlap — see _shaft_trim_percents) at whichever end(s) have a
        head — so the shaft simply never reaches past the head's zone,
        rather than being drawn there and then patched up.

        First attempt at this used a straight guillotine clip (a flat cut
        line positioned via the tip's tangent direction). That works for
        straight or gently-bent arrows, but falls apart once the bend
        gets sharp: the cut line is derived from the tangent *at the
        tip*, projected backward in a straight line, while the curve
        itself may hook back through a completely different area of the
        canvas over that same stretch. On a tight hook, the straight cut
        can end up slicing through the wrong part of the curve entirely
        — chopping out a visible chunk of shaft instead of just the bit
        behind the head — which is exactly the "head looks torn away
        from the line" glitch this caused.

        Fix: don't approximate with a straight line at all — walk the
        correct arc-length distance back *along the curve itself* using
        Qt's own arc-length parametrization (percentAtLength +
        pointAtPercent, which are defined consistently with each other
        regardless of how sharply the path bends), then rebuild that
        trimmed span as a sampled polyline. This follows the actual
        curve shape no matter how tightly it's hooked."""
        total_len = path.length()
        if total_len <= 0:
            return None

        t_start, t_end = self._shaft_trim_percents(path)
        if t_end <= t_start:
            # The arrow is shorter than its head(s) — no shaft left to draw
            # (the head triangle itself is drawn separately regardless).
            return None

        # Sample the trimmed span as a polyline. Step count scales with
        # the fraction of the curve being drawn, so a full-length arrow
        # still gets a smooth curve while a mostly-clipped sliver doesn't
        # waste samples.
        steps = max(2, int(24 * (t_end - t_start)) + 2)
        shaft = QPainterPath()
        for i in range(steps + 1):
            t = t_start + (t_end - t_start) * (i / steps)
            pt = path.pointAtPercent(t)
            if i == 0:
                shaft.moveTo(pt)
            else:
                shaft.lineTo(pt)
        return shaft

    def paint(self, painter, option, widget=None):
        path = self._build_path()

        # Draw the shaft (straight or curved), trimmed short of any head
        # end (see _shaft_paint_path) so it never has to be patched up
        # after the fact. IMPORTANT: force a flat cap — Qt's default pen
        # cap is SquareCap, which extends the stroke by half the pen
        # width *past* whichever endpoint it's drawn to; FlatCap ends the
        # stroke exactly there instead.
        shaft_pen = QPen(self.pen())
        shaft_pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        painter.setPen(shaft_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        shaft_path = self._shaft_paint_path(path)
        if shaft_path is not None:
            painter.drawPath(shaft_path)

        # Draw arrowhead(s) on top, per the selected head style
        head_style = getattr(self, 'head_style', self.HEAD_SINGLE)
        draw_head_p2 = head_style in (self.HEAD_SINGLE, self.HEAD_DOUBLE)
        draw_head_p1 = head_style in (self.HEAD_SINGLE_START, self.HEAD_DOUBLE)
        if (draw_head_p2 or draw_head_p1) and path.length() > 0:
            painter.setBrush(QBrush(self.pen().color()))
            painter.setPen(Qt.PenStyle.NoPen)

            # Same arc-length cut points used to trim the shaft (see
            # _shaft_endpoints). The head's direction is derived from the
            # vector *cut-point -> tip*, not from the curve's own tangent
            # at the tip, so the head always points exactly at the spot
            # where the visible shaft ends, even on a sharp bend — see
            # _head_triangle for why the chord (not the tangent) is what
            # keeps the head flat/2D instead of folding on tight bends.
            t_start, t_end = self._shaft_endpoints(path)
            has_length_for_head = path.length() > self._head_length()

            if draw_head_p2:
                # Head at p2 — faces from the shaft's cut point toward p2
                tip2 = self.line().p2()
                fwd2 = None
                if has_length_for_head:
                    cut2 = path.pointAtPercent(t_end)
                    fwd2 = self._unit_vector(cut2, tip2)
                if fwd2 is None:
                    fwd2 = self._angle_vector(math.radians(path.angleAtPercent(1.0)))
                pl, pr = self._head_triangle(tip2, fwd2)
                head_path = QPainterPath()
                head_path.moveTo(tip2); head_path.lineTo(pl); head_path.lineTo(pr)
                head_path.closeSubpath()
                painter.drawPath(head_path)

            if draw_head_p1:
                # Head at p1 — faces from the shaft's cut point toward p1
                tip1 = self.line().p1()
                fwd1 = None
                if has_length_for_head:
                    cut1 = path.pointAtPercent(t_start)
                    fwd1 = self._unit_vector(cut1, tip1)
                if fwd1 is None:
                    fwd1 = self._angle_vector(math.radians(path.angleAtPercent(0.0)) + math.pi)
                pl, pr = self._head_triangle(tip1, fwd1)
                head_path = QPainterPath()
                head_path.moveTo(tip1); head_path.lineTo(pl); head_path.lineTo(pr)
                head_path.closeSubpath()
                painter.drawPath(head_path)

        if self.isSelected():
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            # Handle size: 16px screen-space, scale-independent
            s = 16 / (self.canvas.transform().m11() if self.canvas else 1)
            r = s / 2
            # p1 endpoint handle — white fill, blue border
            painter.setBrush(QBrush(Qt.GlobalColor.white))
            painter.setPen(QPen(Qt.GlobalColor.blue, 2.0))
            painter.drawEllipse(self.line().p1(), r, r)
            # p2 endpoint handle — white fill, blue border
            painter.drawEllipse(self.line().p2(), r, r)
            # Bend/curve control handle — black fill, white outline
            painter.setBrush(QBrush(Qt.GlobalColor.black))
            painter.setPen(QPen(Qt.GlobalColor.white, 2.0))
            painter.drawEllipse(self._control_point(), r, r)
            # Width (thickness) handle — yellow fill, dark border (matches
            # the width-handle color used by every other shape)
            painter.setBrush(QBrush(QColor(255, 220, 50, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 2.0))
            painter.drawEllipse(self._width_handle_pos(), r, r)

    def _handle_hit_radius(self):
        """Hit-test radius for endpoint/width handles, in item-local coords.
        Fixed at 18px screen-space so handles are easy to grab regardless of zoom."""
        return 18 / (self.canvas.transform().m11() if getattr(self, 'canvas', None) else 1)

    def shape(self):
        """Override shape() so Qt's scene hit-testing covers the full handle surfaces,
        not just the thin line geometry. Includes a fat stroke along the curve body
        plus circular regions at p1, p2, the bend control point, and the width handle."""
        r = self._handle_hit_radius()
        path = self._build_path()
        p1, p2 = self.line().p1(), self.line().p2()
        ctrl = self._control_point()
        whandle = self._width_handle_pos()

        # Fat stroke along the curve body
        stroker = QPainterPathStroker()
        stroker.setWidth(max(self.pen().width() + 4, r * 2))
        result = stroker.createStroke(path)

        # Add circular hit zones for each handle
        for pt in (p1, p2, ctrl, whandle):
            circle = QPainterPath()
            circle.addEllipse(pt, r, r)
            result = result.united(circle)

        return result

    def mousePressEvent(self, event):
        p = event.pos()
        p1, p2 = self.line().p1(), self.line().p2()
        ctrl = self._control_point()
        whandle = self._width_handle_pos()
        r = self._handle_hit_radius()

        # Pick the closest handle within the hit radius (checked in priority
        # order: endpoints first, then the width handle, then the bend point,
        # since the width handle sits close to p1).
        candidates = [
            ('p1', p1),
            ('p2', p2),
            ('width', whandle),
            ('bend', ctrl),
        ]
        best_name, best_d = None, r
        for name, pt in candidates:
            d = math.hypot(p.x() - pt.x(), p.y() - pt.y())
            if d <= best_d:
                best_name, best_d = name, d

        if best_name:
            self.active_handle = best_name
            if best_name == 'width':
                self._width_drag_start_pos = p
                self._width_drag_start_w = self.pen().width()
            event.accept()
        else:
            self.active_handle = None
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        handle = getattr(self, 'active_handle', None)
        if handle in ('p1', 'p2'):
            # Shift held: move the whole arrow (as if dragging it with the mouse)
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                d = event.scenePos() - event.lastScenePos()
                self.setPos(self.pos() + d)
                event.accept()
                return
            self.prepareGeometryChange()
            line = self.line()
            new_pos = event.pos()

            # 45-degree angle snapping constraint
            alt = bool(event.modifiers() & Qt.KeyboardModifier.AltModifier)
            mid = QPointF((line.p1().x() + line.p2().x()) / 2,
                          (line.p1().y() + line.p2().y()) / 2)
            if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                # Alt: the midpoint is the anchor (line is resized from its center)
                anchor = mid if alt else (line.p2() if handle == 'p1' else line.p1())
                dx, dy = new_pos.x() - anchor.x(), new_pos.y() - anchor.y()
                snapped_angle = round(math.degrees(math.atan2(dy, dx)) / 45) * 45
                d = math.hypot(dx, dy)
                new_pos = QPointF(anchor.x() + d * math.cos(math.radians(snapped_angle)),
                                  anchor.y() + d * math.sin(math.radians(snapped_angle)))

            mirrored = QPointF(2 * mid.x() - new_pos.x(), 2 * mid.y() - new_pos.y())
            if handle == 'p1':
                line.setP1(new_pos)
                if alt:
                    line.setP2(mirrored)
            else:
                line.setP2(new_pos)
                if alt:
                    line.setP1(mirrored)

            self.setLine(line)
            event.accept()

        elif handle == 'bend':
            self.prepareGeometryChange()
            p1, p2 = self.line().p1(), self.line().p2()
            mid = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
            new_pos = event.pos()
            self._bend = QPointF(new_pos.x() - mid.x(), new_pos.y() - mid.y())
            self.update()
            event.accept()

        elif handle == 'width':
            line = self.line()
            if line.length() > 0:
                start_pos = getattr(self, '_width_drag_start_pos', event.pos())
                start_w = getattr(self, '_width_drag_start_w', self.pen().width())
                dy = event.pos().y() - start_pos.y()
                new_w = max(1, int(start_w + dy * 0.3))

                pen = self.pen()
                pen.setWidth(new_w)
                self.setPen(pen)
                self.prepareGeometryChange()
                self.update()

                if hasattr(self, 'canvas') and self.canvas:
                    win = self.canvas.window() if hasattr(self.canvas, 'window') else None
                    if win and hasattr(win, 'spin'):
                        win.spin.blockSignals(True)
                        win.spin.setValue(new_w)
                        win.spin.blockSignals(False)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        # Always fully release the state flag on mouse up
        if getattr(self, 'active_handle', None):
            self.active_handle = None
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class TextBubbleItem(QGraphicsItem):
    """Square text bubble with a draggable cone (spike) handle.
    Cone offset is stored relative to the box centre so it scales
    automatically when the box is resized — same logic as _MarkerItem spike.
    Double-click or right-click → Edit to change text and colors.
    """
    

    # ── Class-level constants ──────────────────────────────────────────
    MIN_SIZE  = 40     # minimum box width / height in pixels
    PADDING   = 10     # inner padding between box edge and text
    HANDLE_R  = 7      # radius of the cone-tip and resize handles

    def __init__(self, text: str, fg_color: QColor = None, bg_color: QColor = None):
        super().__init__()
        self._text     = text
        self._fg_color = fg_color or QColor(Qt.GlobalColor.black)
        self._bg_color = bg_color or QColor(230, 230, 230, 240)
        self._w = 140
        self._h = 70
       
        # Cone offset stored relative to box centre (like _MarkerItem._spike_offset
        # relative to circle centre). Default: cone tip points to bottom-right,
        # placed just outside the box at (w*0.9, h*1.4) from centre.
        self._cone_rel = QPointF(self._w * 0.9, self._h * 1.4)
        self._drag_cone = False
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                      QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                      QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)

    # ------------------------------------------------------------------
    # Helpers — cone tip in local (item) coordinates
    # ------------------------------------------------------------------
    def _cone_tip_local(self) -> QPointF:
        """Cone tip in local coords: centre + relative offset."""
        return QPointF(self._w / 2 + self._cone_rel.x(),
                       self._h / 2 + self._cone_rel.y())

    # ------------------------------------------------------------------
    # rect / setRect — for resize machinery compatibility
    # ------------------------------------------------------------------
    def rect(self) -> QRectF:
        return QRectF(0, 0, self._w, self._h)

    def setRect(self, r: QRectF):
        """Resize box. Cone offset is relative to centre so it scales
        automatically with the box — no manual adjustment needed."""
        self.prepareGeometryChange()
        self._w = max(self.MIN_SIZE, r.width())
        self._h = max(self.MIN_SIZE, r.height())
        self._auto_grow()
        self.update()

    def _auto_grow(self):
        """Expand the box height only if text cannot fit at the minimum font
        size — so we never shrink a manually-resized box."""
        if not self._text:
            return
        pad = self.PADDING * 2
        from PySide6.QtGui import QFontMetrics
        fm = QFontMetrics(QFont("Arial", self.MIN_SIZE // 5 or 8))
        text_w = max(1, int(self._w) - pad)
        needed_h = fm.boundingRect(
            0, 0, text_w, 0,
            int(Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap),
            self._text
        ).height() + pad
        if needed_h > self._h:
            self.prepareGeometryChange()
            self._h = needed_h

    def boundingRect(self) -> QRectF:
        tip = self._cone_tip_local()
        hr  = self.HANDLE_R + 5
        left   = min(0.0, tip.x()) - hr
        top    = min(0.0, tip.y()) - hr - 50   # room for rotate handle above
        right  = max(self._w, tip.x()) + hr
        bottom = max(self._h, tip.y()) + hr
        return QRectF(left, top, right - left, bottom - top)

    # ------------------------------------------------------------------
    # Cone geometry — mirrors _MarkerItem._spike_path() logic
    # ------------------------------------------------------------------
    def _cone_path(self) -> QPainterPath:
        tip = self._cone_tip_local()
        cx, cy = self._w / 2, self._h / 2
        dx, dy = tip.x() - cx, tip.y() - cy
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        # Base half-width scales with box size (like _MarkerItem hw = r*0.45)
        hw = min(self._w, self._h) * 0.12
        b1 = QPointF(cx + nx * hw, cy + ny * hw)
        b2 = QPointF(cx - nx * hw, cy - ny * hw)
        path = QPainterPath()
        path.moveTo(b1)
        path.quadTo(QPointF(tip.x() * 0.6 + cx * 0.4 + nx * hw * 0.3,
                            tip.y() * 0.6 + cy * 0.4 + ny * hw * 0.3), tip)
        path.quadTo(QPointF(tip.x() * 0.6 + cx * 0.4 - nx * hw * 0.3,
                            tip.y() * 0.6 + cy * 0.4 - ny * hw * 0.3), b2)
        path.lineTo(b1)
        return path

    def _over_cone_handle(self, local_pos: QPointF) -> bool:
        tip = self._cone_tip_local()
        return math.hypot(local_pos.x() - tip.x(),
                          local_pos.y() - tip.y()) <= self.HANDLE_R + 6

    # ------------------------------------------------------------------
    def paint(self, painter, option, widget=None):
        from PySide6.QtWidgets import QStyle
        from PySide6.QtGui import QFontMetrics
        option.state &= ~QStyle.StateFlag.State_Selected
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        bg = QColor(self._bg_color)
        bg.setAlpha(255)  # force fully opaque background

        # Cone (behind box) — draw first so box covers the base
        painter.setBrush(QBrush(bg))
        painter.setPen(Qt.PenStyle.NoPen)  # No border on cone
        painter.drawPath(self._cone_path())

        # Box — opaque fill covers the cone base cleanly
        box = QRectF(0, 0, self._w, self._h)
        painter.setBrush(QBrush(bg))
        painter.setPen(Qt.PenStyle.NoPen)  # No border on box
        painter.drawRoundedRect(box, 6, 6)

        # Text — binary-search the largest font that fits the box both in
        # width and height, then draw centred so it fills the box visually.
        MIN_FONT = 8
        MAX_FONT = 200
        text_box = box.adjusted(self.PADDING, self.PADDING, -self.PADDING, -self.PADDING)
        tw = int(text_box.width())
        th = int(text_box.height())
        if tw > 0 and th > 0 and self._text:
            lo, hi = MIN_FONT, MAX_FONT
            while lo < hi - 1:
                mid = (lo + hi) // 2
                fm = QFontMetrics(QFont("Arial", mid))
                needed = fm.boundingRect(
                    0, 0, tw, 0,
                    int(Qt.AlignmentFlag.AlignHCenter | Qt.TextFlag.TextWordWrap),
                    self._text)
                if needed.width() <= tw and needed.height() <= th:
                    lo = mid
                else:
                    hi = mid
            font_size = max(MIN_FONT, lo)
        else:
            font_size = MIN_FONT
        painter.setPen(QPen(self._fg_color))
        painter.setFont(QFont("Arial", font_size))
        # AlignVCenter + AlignHCenter: text block is centred inside the box,
        # filling it proportionally from top to bottom as seen in the reference.
        painter.drawText(text_box.toRect(),
                         int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignHCenter |
                             Qt.TextFlag.TextWordWrap),
                         self._text)

        if self.isSelected():
            # Dashed selection rect around the box
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.GlobalColor.transparent)
            painter.drawRect(box)
            # Cone handle — same visual style as _MarkerItem spike handle
            tip = self._cone_tip_local()
            painter.setBrush(QBrush(QColor(255, 255, 255, 200)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(tip, self.HANDLE_R, self.HANDLE_R)
            # Resize handle — bottom-right corner (BR)
            br = QPointF(box.right(), box.bottom())
            painter.setBrush(QBrush(QColor(255, 255, 255, 200)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawRect(QRectF(br.x() - self.HANDLE_R, br.y() - self.HANDLE_R,
                                    self.HANDLE_R * 2, self.HANDLE_R * 2))

    # ------------------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._over_cone_handle(event.pos()):
                self._drag_cone = True
                event.accept()
                return
        self._drag_cone = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_cone:
            self.prepareGeometryChange()
            # Store offset relative to box centre (so it survives resize)
            tip = event.pos()
            self._cone_rel = QPointF(tip.x() - self._w / 2,
                                     tip.y() - self._h / 2)
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_cone = False
        super().mouseReleaseEvent(event)

    def _over_resize_handle_br(self, local_pos: QPointF) -> bool:
        """Check if pos is over the bottom-right resize handle."""
        br = QPointF(self._w, self._h)
        return (abs(local_pos.x() - br.x()) <= self.HANDLE_R + 4 and
                abs(local_pos.y() - br.y()) <= self.HANDLE_R + 4)

    def hoverMoveEvent(self, event):
        if self.isSelected() and self._over_cone_handle(event.pos()):
            self.setCursor(Qt.CursorShape.SizeAllCursor)
        elif self.isSelected() and self._over_resize_handle_br(event.pos()):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverMoveEvent(event)

    def mouseDoubleClickEvent(self, event):
        # Trigger edit via the scene/overlay's handler
        event.accept()

# ─── Dialogs for new items ────────────────────────────────────────────────────

class _MarkerItem(QGraphicsItem):
    """Numbered circular marker with:
    - a draggable spike handle (visible when selected, drag to reposition tip)
    - a scale handle on the left edge (visible when selected, drag to resize)
    Scaling is always uniform (equal W/H).
    """
    RADIUS = 21          # default marker radius in px (was 14; 1.5x larger)
    HANDLE_RADIUS = 6

    def __init__(self, pos: QPointF, number: int):
        super().__init__()
        self.setPos(pos)
        self.number = number
        self._scale = 1.0           # uniform scale factor
        self._spike_offset = QPointF(0, 0)  # hidden inside circle by default
        self._dragging_spike = False
        self._dragging_scale = False
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                      QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                      QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)

    # ------------------------------------------------------------------
    # rect / setRect — kept for compatibility with resize machinery
    # ------------------------------------------------------------------
    def rect(self) -> QRectF:
        r = self.RADIUS * self._scale
        return QRectF(-r, -r, r * 2, r * 2)

    def setRect(self, new_rect: QRectF):
        self.prepareGeometryChange()
        half = (new_rect.width() + new_rect.height()) / 4.0
        self._scale = max(0.2, half / self.RADIUS)
        self.update()

    # ------------------------------------------------------------------
    # Scale handle position — left edge of circle, in local coords
    # ------------------------------------------------------------------
    def _scale_handle_pos(self) -> QPointF:
        r = self.RADIUS * self._scale
        return QPointF(-r, 0)

    def _over_scale_handle(self, local_pos: QPointF) -> bool:
        hp = self._scale_handle_pos()
        return math.hypot(local_pos.x() - hp.x(),
                          local_pos.y() - hp.y()) <= self.HANDLE_RADIUS + 4

    # ------------------------------------------------------------------
    def boundingRect(self):
        r = self.RADIUS * self._scale + 4
        sx, sy = self._spike_offset.x(), self._spike_offset.y()
        hr = self.HANDLE_RADIUS + 2
        # also cover the scale handle on the left
        left  = min(-r, sx - hr, self._scale_handle_pos().x() - hr) - 2
        top   = min(-r, sy - hr) - 2
        right  = max(r, abs(sx) + hr) + 2
        bottom = max(r, abs(sy) + hr) + 2
        return QRectF(left, top, right - left, bottom - top)

    def _spike_path(self):
        """Build the teardrop spike from circle edge to tip."""
        r = self.RADIUS * self._scale
        tip = self._spike_offset
        dx, dy = tip.x(), tip.y()
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length, dx / length
        hw = r * 0.45
        p1 = QPointF(nx * hw, ny * hw)
        p2 = QPointF(-nx * hw, -ny * hw)
        path = QPainterPath()
        path.moveTo(p1)
        path.quadTo(QPointF(tip.x() * 0.6 + nx * hw * 0.3,
                            tip.y() * 0.6 + ny * hw * 0.3), tip)
        path.quadTo(QPointF(tip.x() * 0.6 - nx * hw * 0.3,
                            tip.y() * 0.6 - ny * hw * 0.3), p2)
        path.lineTo(p1)
        return path

    def paint(self, painter, option, widget=None):
        r = self.RADIUS * self._scale
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = getattr(self, '_bg_color', QColor(220, 50, 50))

        # Spike (behind circle)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(self._spike_path())

        # Circle
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(0, 0), r, r)

        # Number
        text_col = getattr(self, '_text_color', QColor(Qt.GlobalColor.white))
        painter.setPen(QPen(text_col, 1))
        painter.setFont(QFont("Arial", max(8, int(r - 2)), QFont.Weight.Bold))
        painter.drawText(QRectF(-r, -r, r * 2, r * 2),
                         Qt.AlignmentFlag.AlignCenter, str(self.number))

        if self.isSelected():
            hr = self.HANDLE_RADIUS

            # Spike handle
            tip = self._spike_offset
            painter.setBrush(QBrush(QColor(255, 255, 255, 200)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(tip, hr, hr)

            # Scale handle (left edge, white with arrows hint)
            sp = self._scale_handle_pos()
            painter.setBrush(QBrush(QColor(255, 220, 50, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(sp, hr, hr)
            # small arrows inside scale handle to hint resize
            painter.setPen(QPen(QColor(60, 60, 60), 1.2))
            painter.drawLine(QPointF(sp.x() - hr + 2, sp.y()),
                             QPointF(sp.x() + hr - 2, sp.y()))

            # Dashed bounding rect
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.GlobalColor.transparent)
            painter.drawRect(QRectF(-r, -r, r * 2, r * 2))

    def _over_spike_handle(self, local_pos: QPointF) -> bool:
        tip = self._spike_offset
        return math.hypot(local_pos.x() - tip.x(),
                          local_pos.y() - tip.y()) <= self.HANDLE_RADIUS + 4

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.isSelected():
            if self._over_scale_handle(event.pos()):
                self._dragging_scale = True
                event.accept()
                return
            if self._over_spike_handle(event.pos()):
                self._dragging_spike = True
                event.accept()
                return
        self._dragging_spike = False
        self._dragging_scale = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging_scale:
            # Distance from centre → new radius → new scale
            dist = math.hypot(event.pos().x(), event.pos().y())
            dist = max(dist, self.RADIUS * 0.2)
            self.prepareGeometryChange()
            self._scale = dist / self.RADIUS
            self.update()
            _hp = _host_prefs(self)
            if _hp is not None:
                _hp.set('marker', 'scale', self._scale)
            event.accept()
            return
        if self._dragging_spike:
            self.prepareGeometryChange()
            self._spike_offset = event.pos()
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._dragging_spike = False
        self._dragging_scale = False
        super().mouseReleaseEvent(event)

    def hoverMoveEvent(self, event):
        if self.isSelected():
            if self._over_scale_handle(event.pos()):
                self.setCursor(Qt.CursorShape.SizeHorCursor)
                super().hoverMoveEvent(event)
                return
            if self._over_spike_handle(event.pos()):
                self.setCursor(Qt.CursorShape.SizeAllCursor)
                super().hoverMoveEvent(event)
                return
        self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverMoveEvent(event)

class CropOverlayItem(QGraphicsRectItem):
    """
    Specjalny element reprezentujący obszar kadrowania.
    Rysuje przyciemnienie poza obszarem cięcia oraz białą ramkę.
    """
    def __init__(self, full_rect):
        super().__init__(full_rect)
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setZValue(1000)  # Zawsze na samej górze
        self.setPen(QPen(Qt.GlobalColor.transparent))
        self.setBrush(Qt.GlobalColor.transparent)
        # Wywoływane po każdej zmianie prostokąta (uchwyty, Shift-move, spinboxy),
        # dzięki temu pasek narzędzi może na bieżąco pokazywać rozmiar zaznaczenia.
        self.rect_changed_cb = None

    def setRect(self, *args):
        super().setRect(*args)
        cb = getattr(self, 'rect_changed_cb', None)
        if cb is not None:
            cb()

    def paint(self, painter, option, widget=None):
        # Maska musi pokrywać też powiększony obszar (poza oryginalną sceną)
        scene_rect = self.scene().sceneRect().united(self.rect()) if self.scene() else self.rect()
        scene_rect = scene_rect.adjusted(-5000, -5000, 5000, 5000) # Ogromny margines, by pokryć wszystko przy oddaleniu
        crop_rect = self.rect()

        # 1. Rysowanie przyciemnionego tła poza wyciętym obszarem (maska)
        path = QPainterPath()
        path.addRect(scene_rect)
        path.addRect(crop_rect)
        painter.setBrush(QColor(0, 0, 0, 140))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(path)  # Metoda nieparzysto-parzysta domyślnie zostawi środek pusty

        # 2. Rysowanie wyraźnej białej ramki kadrowania
        painter.setBrush(Qt.GlobalColor.transparent)
        pen = QPen(Qt.GlobalColor.white, 2, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.drawRect(crop_rect)

# ─────────────────────────────────────────────────────────────────────────────
#  IMPROVED IMAGE EDITOR COMPONENTS
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
#  IMAGE EDITOR COMPONENTS (FIXED)
# ─────────────────────────────────────────────────────────────────────────────

class EmptyCanvasDialog(QDialog):
    """Dialog for creating a blank canvas with a chosen or custom size."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Empty Canvas")
        self.setFixedWidth(480)
        self._aspect_locked = False
        self._updating = False

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(16, 16, 16, 16)

        TEMPLATES = ["1920x1080 px", "1280x720 px", "1024x1024 px"]

        # ── Template section: radio on its own row, combobox below ────────────
        self._rb_template = QRadioButton("Select Template")
        self._rb_template.setChecked(True)
        layout.addWidget(self._rb_template)

        self._cb_template = QComboBox()
        self._cb_template.addItems(TEMPLATES)
        self._cb_template.setEnabled(False)
        self._cb_template.setFixedHeight(32)
        cb_row = QHBoxLayout()
        cb_row.setContentsMargins(28, 0, 0, 0)
        cb_row.addWidget(self._cb_template)
        layout.addLayout(cb_row)

        layout.addSpacing(6)

        # ── Custom section: radio on its own row, inputs below ────────────────
        self._rb_custom = QRadioButton("Custom Size:")
        layout.addWidget(self._rb_custom)

        self._sp_w = QSpinBox()
        self._sp_w.setRange(1, 16000)
        self._sp_w.setValue(800)
        self._sp_w.setSuffix(" px")
        self._sp_w.setFixedHeight(32)
        self._sp_w.setKeyboardTracking(True)
        self._sp_w.lineEdit().setReadOnly(False)

        self._btn_chain = QPushButton("🔗")
        self._btn_chain.setCheckable(True)
        self._btn_chain.setFixedSize(32, 32)
        self._btn_chain.setToolTip("Lock aspect ratio")
        self._btn_chain.setStyleSheet(
            "QPushButton { border: 1px solid #555; border-radius: 6px; font-size: 18px; padding: 0px; }"
            "QPushButton:checked { background: #4a9eff; border-color: #4a9eff; }"
        )

        self._sp_h = QSpinBox()
        self._sp_h.setRange(1, 16000)
        self._sp_h.setValue(600)
        self._sp_h.setSuffix(" px")
        self._sp_h.setFixedHeight(32)
        self._sp_h.setKeyboardTracking(True)
        self._sp_h.lineEdit().setReadOnly(False)

        inputs_row = QHBoxLayout()
        inputs_row.setContentsMargins(28, 0, 0, 0)
        inputs_row.addWidget(QLabel("W:"))
        inputs_row.addWidget(self._sp_w, 1)
        inputs_row.addWidget(self._btn_chain)
        inputs_row.addWidget(QLabel("H:"))
        inputs_row.addWidget(self._sp_h, 1)
        layout.addLayout(inputs_row)

        layout.addSpacing(8)

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_box = QHBoxLayout()
        btn_ok = QPushButton("Create")
        btn_ok.setFixedHeight(32)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setFixedHeight(32)
        btn_ok.setDefault(True)
        btn_box.addStretch()
        btn_box.addWidget(btn_ok)
        btn_box.addWidget(btn_cancel)
        layout.addLayout(btn_box)

        # ── Signals ───────────────────────────────────────────────────────────
        self._rb_template.toggled.connect(self._on_mode_changed)
        self._rb_custom.toggled.connect(self._on_mode_changed)
        self._btn_chain.toggled.connect(self._on_chain_toggled)
        self._sp_w.valueChanged.connect(self._on_w_changed)
        self._sp_h.valueChanged.connect(self._on_h_changed)
        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)

        # Sync field states with the default-checked radio button
        # (setChecked above was called before the toggled signals were connected).
        self._on_mode_changed()

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _on_mode_changed(self):
        template = self._rb_template.isChecked()
        self._cb_template.setEnabled(template)
        self._sp_w.setEnabled(not template)
        self._sp_h.setEnabled(not template)
        self._btn_chain.setEnabled(not template)

    def _on_chain_toggled(self, locked):
        self._aspect_locked = locked

    def _on_w_changed(self, val):
        if self._aspect_locked and not self._updating:
            self._updating = True
            self._sp_h.setValue(val)
            self._updating = False

    def _on_h_changed(self, val):
        if self._aspect_locked and not self._updating:
            self._updating = True
            self._sp_w.setValue(val)
            self._updating = False

    def canvas_size(self):
        """Return (width, height) based on current selection."""
        if self._rb_template.isChecked():
            text = self._cb_template.currentText()          # e.g. "1920x1080 px"
            w, h = text.split(" ")[0].split("x")
            return int(w), int(h)
        return self._sp_w.value(), self._sp_h.value()


class ImageEditorStartDialog(QDialog):
    def __init__(self, parent=None, default_dir=""):
        super().__init__(parent)
        self.setWindowTitle("Image Editor - Select Source")
        self.setFixedSize(320, 220)
        self.result_image = None
        self.default_dir = default_dir

        layout = QVBoxLayout(self)
        btn_file      = QPushButton("📂 Open screenshot file")
        btn_clipboard = QPushButton("📋 Open screenshot from clipboard")
        btn_web       = QPushButton("🌐 Open image from web")
        btn_empty     = QPushButton(" Empty Canvas")
        btn_empty.setIcon(_svg_icon(_SVG_EMPTY_CANVAS, 24))
        btn_empty.setIconSize(QSize(20, 20))

        btn_file.clicked.connect(self.open_file)
        btn_clipboard.clicked.connect(self.open_clipboard)
        btn_web.clicked.connect(self.open_web)
        btn_empty.clicked.connect(self.open_empty_canvas)

        layout.addWidget(btn_file)
        layout.addWidget(btn_clipboard)
        layout.addWidget(btn_web)
        layout.addWidget(btn_empty)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Image", self.default_dir, "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self.result_image = QPixmap(path)
            self.accept()

    def open_clipboard(self):
        pixmap = QApplication.clipboard().pixmap()
        if not pixmap.isNull():
            self.result_image = pixmap
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "No image in clipboard!")

    def open_web(self):
        url, ok = QInputDialog.getText(self, "Web Image", "Enter Image URL:")
        if ok and url:
            try:
                data = urllib.request.urlopen(url).read()
                pixmap = QPixmap()
                pixmap.loadFromData(data)
                if not pixmap.isNull():
                    self.result_image = pixmap
                    self.accept()
                else:
                    raise Exception("Invalid image")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed: {e}")

    def open_empty_canvas(self):
        dlg = EmptyCanvasDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            w, h = dlg.canvas_size()
            img = QImage(w, h, QImage.Format.Format_ARGB32)
            img.fill(Qt.GlobalColor.transparent)
            self.result_image = QPixmap.fromImage(img)
            self.accept()

# ─────────────────────────────────────────────────────────────────────────────
#  ADVANCED IMAGE EDITOR COMPONENTS (WITH ZOOM, PAN, RESIZE & LIVE UPDATES)
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
#  ADVANCED IMAGE EDITOR (FIXED POSITIONING, SCALING & ALPHA CHANNEL)
# ─────────────────────────────────────────────────────────────────────────────


# ─────────────────────────────────────────────────────────────────────────────
#  FINAL IMAGE EDITOR (FIXED SCALING, DELETE, SAVE AS & CTRL PROPORTIONS)
# ─────────────────────────────────────────────────────────────────────────────

class FreehandItem(QGraphicsPathItem):
    def __init__(self, path, canvas=None):
        super().__init__(path)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )
        self._rect = path.boundingRect()
        self._base_path = path

    def rect(self):
        return self._rect

    def setRect(self, rect):
        self.prepareGeometryChange()
        self._rect = rect
        base_rect = self._base_path.boundingRect()
        if base_rect.width() == 0 or base_rect.height() == 0:
            return
        sx = rect.width() / base_rect.width()
        sy = rect.height() / base_rect.height()
        
        from PySide6.QtGui import QTransform
        transform = QTransform()
        transform.translate(rect.x(), rect.y())
        transform.scale(sx, sy)
        transform.translate(-base_rect.x(), -base_rect.y())
        self.setPath(transform.map(self._base_path))

    def update_base_path(self):
        # Usunięto prepareGeometryChange(), ponieważ natywne setPath() 
        # wywołane chwilę wcześniej w locie już zaktualizowało drzewo sceny Qt.
        self._base_path = self.path()
        self._rect = self._base_path.boundingRect()

    def _open_edit_dialog(self, screen_pos=None):
        """Open the shared options window through whichever window owns this
        item (Capture Region overlay or Image Editor)."""
        host = _find_options_host(self)
        if host is not None:
            host._edit_item(self)
            return
        dlg = FreehandEditDialog(self.pen().width(), self.pen().color(), target_item=self)
        _set_dialog_on_top(dlg)                       # standalone fallback
        if screen_pos:
            dlg.move(screen_pos)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            dlg.restore_original()
            new_width, new_color = dlg.result_data()
            pen = self.pen()
            pen.setWidth(new_width)
            pen.setColor(new_color)
            self.setPen(pen)
            self.update()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._open_edit_dialog(event.screenPos().toPoint())
        else:
            super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu()
        edit_act = menu.addAction("✏️ Edit")
        del_act  = menu.addAction("🗑️ Delete")
        action = menu.exec(event.screenPos())
        if action == edit_act:
            self._open_edit_dialog(event.screenPos().toPoint())
        elif action == del_act:
            if self.scene():
                self.scene().removeItem(self)
        event.accept()

    def boundingRect(self):
        return self._rect.adjusted(-5, -50, 5, 5)

    def paint(self, painter, option, widget=None):
        from PySide6.QtWidgets import QStyle
        option.state &= ~QStyle.StateFlag.State_Selected
        painter.setPen(self.pen())
        painter.drawPath(self.path())

        if self.isSelected():
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            # Dashed bounding box
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.GlobalColor.transparent)
            painter.drawRect(self._rect)
            # Corner & edge resize handles (identical to ResizableRectItem)
            r = self._rect
            for hp in [
                r.topLeft(), r.topRight(), r.bottomLeft(), r.bottomRight(),
                QPointF(r.center().x(), r.top()),
                QPointF(r.center().x(), r.bottom()),
                QPointF(r.left(),  r.center().y()),
                QPointF(r.right(), r.center().y()),
            ]:
                painter.setBrush(QBrush(Qt.GlobalColor.white))
                painter.setPen(QPen(QColor(60, 120, 255), 1.5))
                painter.drawEllipse(hp, 5, 5)
            # Rotation handle above top edge (identical to ResizableRectItem)
            rot_pt = QPointF(r.center().x(), r.top() - 30)
            painter.setBrush(QBrush(QColor(180, 255, 180, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(rot_pt, 6, 6)
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DotLine))
            painter.drawLine(QPointF(r.center().x(), r.top()), rot_pt)
            painter.restore()


class LineItem(QGraphicsLineItem):
    def __init__(self, line, canvas):
        super().__init__(line)
        self.canvas = canvas
     
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                      QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                      QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.active_handle = None

    def boundingRect(self):
        # Powiększony obszar zapobiega smużeniu przy przemieszczaniu grubego pędzla
        extra = (self.pen().width() + 30) / (self.canvas.transform().m11() if self.canvas else 1)
        return super().boundingRect().adjusted(-extra, -extra, extra, extra)

    def paint(self, painter, option, widget=None):
        # Rysujemy samą linię
        painter.setPen(self.pen())
        painter.drawLine(self.line())
        
        # Draw handles only when selected
        if self.isSelected():
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            # Handle size: 16px screen-space, scale-independent
            s = 16 / (self.canvas.transform().m11() if self.canvas else 1)
            r = s / 2
            # p1 endpoint handle — white fill, blue border
            painter.setBrush(QBrush(Qt.GlobalColor.white))
            painter.setPen(QPen(Qt.GlobalColor.blue, 2.0))
            painter.drawEllipse(self.line().p1(), r, r)
            # p2 endpoint handle — white fill, blue border
            painter.drawEllipse(self.line().p2(), r, r)
            # Width handle at midpoint — yellow fill, dark border
            mid = QPointF((self.line().p1().x() + self.line().p2().x()) / 2,
                          (self.line().p1().y() + self.line().p2().y()) / 2)
            painter.setBrush(QBrush(QColor(255, 220, 50, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 2.0))
            painter.drawEllipse(mid, r, r)

    def _handle_hit_radius(self):
        """Hit-test radius for endpoint/width handles, in item-local coords.
        Fixed at 18px screen-space so handles are easy to grab regardless of zoom."""
        return 18 / (self.canvas.transform().m11() if getattr(self, 'canvas', None) else 1)

    def shape(self):
        """Override shape() so Qt's scene hit-testing covers the full handle surfaces,
        not just the thin line geometry. Includes a fat stroke along the line body
        plus circular regions at p1, p2, and the midpoint (width handle)."""
        r = self._handle_hit_radius()
        line = self.line()
        p1, p2 = line.p1(), line.p2()
        mid = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)

        # Fat stroke along the line body
        body = QPainterPath()
        body.moveTo(p1)
        body.lineTo(p2)
        stroker = QPainterPathStroker()
        stroker.setWidth(max(self.pen().width() + 4, r * 2))
        result = stroker.createStroke(body)

        # Add circular hit zones for each handle
        for pt in (p1, p2, mid):
            circle = QPainterPath()
            circle.addEllipse(pt, r, r)
            result = result.united(circle)

        return result

    def mousePressEvent(self, event):
        p = event.pos()
        p1, p2 = self.line().p1(), self.line().p2()
        # Use true Euclidean distance (not manhattanLength) for accurate circular hit zones
        r = self._handle_hit_radius()

        if math.hypot(p.x() - p1.x(), p.y() - p1.y()) <= r:
            self.active_handle = 'p1'
            event.accept()
        elif math.hypot(p.x() - p2.x(), p.y() - p2.y()) <= r:
            self.active_handle = 'p2'
            event.accept()
        else:
            mid = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
            if math.hypot(p.x() - mid.x(), p.y() - mid.y()) <= r:
                self.active_handle = 'width'
                self._width_drag_start_pos = p
                self._width_drag_start_w = self.pen().width()
                event.accept()
            else:
                self.active_handle = None
                super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if getattr(self, 'active_handle', None) in ('p1', 'p2'):
            # Shift held: move the whole line (as if dragging it with the mouse)
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                d = event.scenePos() - event.lastScenePos()
                self.setPos(self.pos() + d)
                event.accept()
                return
            self.prepareGeometryChange()
            line = self.line()
            new_pos = event.pos()

            # 45-degree angle snapping constraint
            alt = bool(event.modifiers() & Qt.KeyboardModifier.AltModifier)
            mid = QPointF((line.p1().x() + line.p2().x()) / 2,
                          (line.p1().y() + line.p2().y()) / 2)
            if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                # Alt: the midpoint is the anchor (line is resized from its center)
                anchor = mid if alt else (line.p2() if self.active_handle == 'p1' else line.p1())
                dx, dy = new_pos.x() - anchor.x(), new_pos.y() - anchor.y()
                snapped_angle = round(math.degrees(math.atan2(dy, dx)) / 45) * 45
                d = math.hypot(dx, dy)
                new_pos = QPointF(anchor.x() + d * math.cos(math.radians(snapped_angle)),
                                  anchor.y() + d * math.sin(math.radians(snapped_angle)))

            mirrored = QPointF(2 * mid.x() - new_pos.x(), 2 * mid.y() - new_pos.y())
            if self.active_handle == 'p1':
                line.setP1(new_pos)
                if alt:
                    line.setP2(mirrored)
            else:
                line.setP2(new_pos)
                if alt:
                    line.setP1(mirrored)

            self.setLine(line)
            event.accept()

        elif getattr(self, 'active_handle', None) == 'width':
            line = self.line()
            if line.length() > 0:
                start_pos = getattr(self, '_width_drag_start_pos', event.pos())
                start_w = getattr(self, '_width_drag_start_w', self.pen().width())
                dy = event.pos().y() - start_pos.y()
                new_w = max(1, int(start_w + dy * 0.3))

                pen = self.pen()
                pen.setWidth(new_w)
                self.setPen(pen)
                self.prepareGeometryChange()
                self.update()

                if hasattr(self, 'canvas') and self.canvas:
                    win = self.canvas.window() if hasattr(self.canvas, 'window') else None
                    if win and hasattr(win, 'spin'):
                        win.spin.blockSignals(True)
                        win.spin.setValue(new_w)
                        win.spin.blockSignals(False)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        # Always fully release the state flag on mouse up
        if getattr(self, 'active_handle', None):
            self.active_handle = None
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class HighlightTextItem(QGraphicsTextItem):

    def boundingRect(self):
        pad = getattr(self, 'highlight_padding', 0)
        ol_extra = getattr(self, 'outline_width', 2) if getattr(self, 'outline_enabled', False) else 0
        extra = pad + ol_extra
        return super().boundingRect().adjusted(-extra, -extra, extra, extra)

    def paint(self, painter, option, widget=None):
        from PySide6.QtCore import QRectF
        doc_size = self.document().size()
        pad = getattr(self, 'highlight_padding', 0)

        # Draw highlight background before text
        if getattr(self, 'highlight_enabled', True):
            hl = getattr(self, 'highlight_color', None)
            if hl and hl.alpha() > 0:
                painter.save()
                painter.setBrush(QBrush(hl))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRect(QRectF(-pad, -pad,
                                        doc_size.width() + pad * 2,
                                        doc_size.height() + pad * 2))
                painter.restore()

        # Draw outline stroked onto each glyph (rendered before text so text sits on top)
        if getattr(self, 'outline_enabled', False):
            ol_color = getattr(self, 'outline_color', QColor(0, 0, 0))
            ol_width = getattr(self, 'outline_width', 2)
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            doc = self.document()
            block = doc.begin()
            while block.isValid():
                layout = block.layout()
                if layout:
                    lay_pos = layout.position()
                    for li in range(layout.lineCount()):
                        line = layout.lineAt(li)
                        line_x = lay_pos.x() + line.position().x()
                        line_y = lay_pos.y() + line.position().y()
                        it = block.begin()
                        x_cursor = line_x
                        while not it.atEnd():
                            frag = it.fragment()
                            if frag.isValid():
                                fmt = frag.charFormat()
                                fnt = fmt.font()
                                if not fnt.family():
                                    fnt = self.font()
                                fm = QFontMetricsF(fnt)
                                frag_text = frag.text()
                                path = QPainterPath()
                                path.addText(x_cursor, line_y + fm.ascent(), fnt, frag_text)
                                x_cursor += fm.horizontalAdvance(frag_text)
                                stroker = QPainterPathStroker()
                                stroker.setWidth(ol_width * 2)
                                stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
                                stroker.setCapStyle(Qt.PenCapStyle.RoundCap)
                                outline_path = stroker.createStroke(path)
                                painter.setPen(Qt.PenStyle.NoPen)
                                painter.setBrush(QBrush(ol_color))
                                painter.drawPath(outline_path)
                            it += 1
                block = block.next()
            painter.restore()

        super().paint(painter, option, widget)

class ResizableRectItem(QGraphicsRectItem):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._dragging_width = False
        # Corner rounding in item units (px). Painting clamps it to half of
        # the shorter side, so it can never produce a malformed shape.
        self.corner_radius = 0.0
        self._radius_drag_off = None   # grab offset while the green handle is dragged

    def boundingRect(self):
        return super().boundingRect().adjusted(-8, -50, 5, 20)

    def _width_handle_pos(self) -> QPointF:
        r = self.rect()
        return QPointF(r.center().x(), r.bottom() + 12)

    def _max_radius(self) -> float:
        r = self.rect()
        return max(0.0, min(r.width(), r.height()) / 2.0)

    def _effective_radius(self) -> float:
        return max(0.0, min(float(self.corner_radius), self._max_radius()))

    def _radius_handle_pos(self) -> QPointF:
        """Purple corner-radius handle: sits just above the top-left corner
        and slides right along the top edge as the rounding grows."""
        r = self.rect()
        return QPointF(r.left() + self._effective_radius(), r.top() - 18)

    def paint(self, painter, option, widget=None):
        from PySide6.QtWidgets import QStyle
        option.state &= ~QStyle.StateFlag.State_Selected
        rad = self._effective_radius()
        if rad > 0:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(self.pen())
            painter.setBrush(self.brush())
            painter.drawRoundedRect(self.rect(), rad, rad)
        else:
            super().paint(painter, option, widget)
        if self.isSelected():
            pen = QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine)
            painter.setPen(pen)
            painter.setBrush(Qt.GlobalColor.transparent)
            painter.drawRect(self.rect())
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            # Corner & edge resize handles
            r = self.rect()
            handles = [r.topLeft(), r.topRight(), r.bottomLeft(), r.bottomRight(),
                       QPointF(r.center().x(), r.top()), QPointF(r.center().x(), r.bottom()),
                       QPointF(r.left(), r.center().y()), QPointF(r.right(), r.center().y())]
            for hp in handles:
                painter.setBrush(QBrush(Qt.GlobalColor.white))
                painter.setPen(QPen(QColor(60, 120, 255), 1.5))
                painter.drawEllipse(hp, 5, 5)
            # Rotation handle above top edge
            rot_pt = QPointF(r.center().x(), r.top() - 30)
            painter.setBrush(QBrush(QColor(180, 255, 180, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(rot_pt, 6, 6)
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DotLine))
            painter.drawLine(QPointF(r.center().x(), r.top()), rot_pt)
            # Width handle below bottom edge
            wp = self._width_handle_pos()
            painter.setBrush(QBrush(QColor(255, 220, 50, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(wp, 8, 8)
            # Corner-radius handle: purple dot with black outline at the top-left corner
            rp = self._radius_handle_pos()
            painter.setBrush(QBrush(QColor(168, 85, 247)))
            painter.setPen(QPen(QColor(0, 0, 0), 1.5))
            painter.drawEllipse(rp, 6, 6)


    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            wp = self._width_handle_pos()
            p  = event.pos()
            if math.hypot(p.x() - wp.x(), p.y() - wp.y()) <= 14:
                self._dragging_width = True
                self._drag_start_pos = p
                self._drag_start_w   = self.pen().width()
                event.accept()
                return
        self._dragging_width = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging_width:
            rect   = self.rect()
            centre = rect.center()
            wp     = self._width_handle_pos()
            ref_dx = wp.x() - centre.x()
            ref_dy = wp.y() - centre.y()
            ref_len = math.hypot(ref_dx, ref_dy) or 1.0
            dp = event.pos() - self._drag_start_pos
            projection = (dp.x() * ref_dx + dp.y() * ref_dy) / ref_len
            new_w = max(1, int(self._drag_start_w + projection * 0.15))
            pen = self.pen()
            pen.setWidth(new_w)
            self.setPen(pen)
            self.prepareGeometryChange()
            self.update()
            # Live-update the Size spinner in the toolbar
            win = self.scene().views()[0].window() if self.scene() and self.scene().views() else None
            if win and hasattr(win, 'spin'):
                win.spin.blockSignals(True)
                win.spin.setValue(new_w)
                win.spin.blockSignals(False)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._dragging_width = False
        super().mouseReleaseEvent(event)

    def hoverMoveEvent(self, event):
        if self.isSelected():
            wp = self._width_handle_pos()
            p  = event.pos()
            if math.hypot(p.x() - wp.x(), p.y() - wp.y()) <= 14:
                self.setCursor(Qt.CursorShape.SizeVerCursor)
                return
        self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverMoveEvent(event)

class ResizableEllipseItem(QGraphicsEllipseItem):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._dragging_width = False

    def boundingRect(self):
        return super().boundingRect().adjusted(-5, -50, 5, 20)

    def _width_handle_pos(self) -> QPointF:
        r = self.rect()
        return QPointF(r.center().x(), r.bottom() + 12)

    def paint(self, painter, option, widget=None):
        from PySide6.QtWidgets import QStyle
        option.state &= ~QStyle.StateFlag.State_Selected
        super().paint(painter, option, widget)
        if self.isSelected():
            pen = QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine)
            painter.setPen(pen)
            painter.setBrush(Qt.GlobalColor.transparent)
            painter.drawRect(self.rect())
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            r = self.rect()
            handles = [r.topLeft(), r.topRight(), r.bottomLeft(), r.bottomRight(),
                       QPointF(r.center().x(), r.top()), QPointF(r.center().x(), r.bottom()),
                       QPointF(r.left(), r.center().y()), QPointF(r.right(), r.center().y())]
            for hp in handles:
                painter.setBrush(QBrush(Qt.GlobalColor.white))
                painter.setPen(QPen(QColor(60, 120, 255), 1.5))
                painter.drawEllipse(hp, 5, 5)
            rot_pt = QPointF(r.center().x(), r.top() - 30)
            painter.setBrush(QBrush(QColor(180, 255, 180, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(rot_pt, 6, 6)
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DotLine))
            painter.drawLine(QPointF(r.center().x(), r.top()), rot_pt)
            wp = self._width_handle_pos()
            painter.setBrush(QBrush(QColor(255, 220, 50, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(wp, 8, 8)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            wp = self._width_handle_pos()
            p  = event.pos()
            if math.hypot(p.x() - wp.x(), p.y() - wp.y()) <= 14:
                self._dragging_width = True
                self._drag_start_pos = p
                self._drag_start_w   = self.pen().width()
                event.accept()
                return
        self._dragging_width = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging_width:
            rect   = self.rect()
            centre = rect.center()
            wp     = self._width_handle_pos()
            ref_dx = wp.x() - centre.x()
            ref_dy = wp.y() - centre.y()
            ref_len = math.hypot(ref_dx, ref_dy) or 1.0
            dp = event.pos() - self._drag_start_pos
            projection = (dp.x() * ref_dx + dp.y() * ref_dy) / ref_len
            new_w = max(1, int(self._drag_start_w + projection * 0.15))
            pen = self.pen()
            pen.setWidth(new_w)
            self.setPen(pen)
            self.prepareGeometryChange()
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._dragging_width = False
        super().mouseReleaseEvent(event)

    def hoverMoveEvent(self, event):
        if self.isSelected():
            wp = self._width_handle_pos()
            p  = event.pos()
            if math.hypot(p.x() - wp.x(), p.y() - wp.y()) <= 14:
                self.setCursor(Qt.CursorShape.SizeVerCursor)
                return
        self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverMoveEvent(event)

def _pixmap_item_ratio(item):
    """Native width/height ratio of an image item, or None for other items."""
    if isinstance(item, ResizablePixmapItem):
        pm = item.pixmap
        if pm.height() > 0 and pm.width() > 0:
            return pm.width() / pm.height()
    return None


def _aspect_locked_rect(new_rect: QRectF, handle: str, ratio: float) -> QRectF:
    """Ctrl-resize for images: keep the image's own proportions.
    Corner handles follow the dominant drag direction; edge handles follow the
    dragged axis and grow/shrink symmetrically on the other one."""
    has_h = 'L' in handle or 'R' in handle
    has_v = 'T' in handle or 'B' in handle
    if has_h and has_v:
        w = max(new_rect.width(), new_rect.height() * ratio)
    elif has_v:
        w = new_rect.height() * ratio
    else:
        w = new_rect.width()
    w = max(w, 1.0)
    h = w / ratio
    c = new_rect.center()
    left = new_rect.right() - w if 'L' in handle else (new_rect.left() if 'R' in handle else c.x() - w / 2)
    top = new_rect.bottom() - h if 'T' in handle else (new_rect.top() if 'B' in handle else c.y() - h / 2)
    return QRectF(left, top, w, h)


class ResizablePixmapItem(QGraphicsRectItem):
    """
    Niestandardowy element obrazka oparty na Rectangle, by zapewnić
    kompatybilność z istniejącą mechaniką skalowania obiektów (uchwyty, setRect).
    """
    def __init__(self, pixmap, parent=None):
        super().__init__(parent)
        self.pixmap = pixmap
        # Ustaw początkowy rozmiar prostokąta taki jak rozmiar obrazka
        self.setRect(QRectF(pixmap.rect()))
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable | QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)

    def paint(self, painter, option, widget=None):
        # Rysowanie obrazka przeskalowanego dynamicznie do wymiarów rect()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.drawPixmap(self.rect().toRect(), self.pixmap)
        
        # Jeśli obrazek jest zaznaczony, możemy narysować przerywaną ramkę
        if self.isSelected():
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            pen = QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine)
            painter.setPen(pen)
            painter.setBrush(Qt.GlobalColor.transparent)
            painter.drawRect(self.rect())
            r = self.rect()
            handles = [r.topLeft(), r.topRight(), r.bottomLeft(), r.bottomRight(),
                       QPointF(r.center().x(), r.top()), QPointF(r.center().x(), r.bottom()),
                       QPointF(r.left(), r.center().y()), QPointF(r.right(), r.center().y())]
            for hp in handles:
                painter.setBrush(QBrush(Qt.GlobalColor.white))
                painter.setPen(QPen(QColor(60, 120, 255), 1.5))
                painter.drawEllipse(hp, 5, 5)
            rot_pt = QPointF(r.center().x(), r.top() - 30)
            painter.setBrush(QBrush(QColor(180, 255, 180, 230)))
            painter.setPen(QPen(QColor(60, 60, 60), 1.5))
            painter.drawEllipse(rot_pt, 6, 6)
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DotLine))
            painter.drawLine(QPointF(r.center().x(), r.top()), rot_pt)

    def boundingRect(self):
        return super().boundingRect().adjusted(-5, -50, 5, 5)

class ImageEditorTextDialog(QDialog):
    def __init__(self, text="", font_size=40, parent=None):
        super().__init__(parent, Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("Edit Text")
        lay = QVBoxLayout(self)
        
        lay.addWidget(QLabel("Text:"))
        self.edit = QTextEdit()
        self.edit.setPlainText(text)
        self.edit.setMinimumHeight(100)
        lay.addWidget(self.edit)
        
        row = QHBoxLayout()
        row.addWidget(QLabel("Font size:"))
        self.spin_size = QSpinBox()
        self.spin_size.setRange(1, 200)
        self.spin_size.setValue(font_size)
        row.addWidget(self.spin_size)
        lay.addLayout(row)
        
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

class EditorCanvas(QGraphicsView):
    def __init__(self, pixmap, parent=None):
        super().__init__(parent)
        self.rotate_icon_pixmap = QPixmap("🔄")
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        
        # Enable keyboard focus for Delete key
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # Allow dropping image files / dragged web images straight onto the canvas
        self.setAcceptDrops(True)

        self.bg_item = self.scene.addPixmap(pixmap)
        self.bg_item.setZValue(-100)
        self.bg_pixmap = pixmap
        
        # SmoothPixmapTransform = bilinear filtering when the view zooms/fits the
        # image. Without it Qt uses nearest-neighbour -> blocky, "pixelated" look.
        self.setRenderHints(QPainter.RenderHint.Antialiasing
                            | QPainter.RenderHint.SmoothPixmapTransform
                            | QPainter.RenderHint.TextAntialiasing)
        self.bg_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        
        # State
        self.current_tool = "Select"
        self.start_point = None
        self.current_item = None
        self.is_dirty = False
        self.resizing_item = None
        self.resize_handle = None # 'T', 'B', 'L', 'R', 'TL', 'TR', 'BL', 'BR'
        self.crop_item = None     # Referencja do aktywnej ramki kadrowania
        self._rubber_band_active = False  # True while dragging an empty-space
                                           # selection rectangle (Select tool)

        # Rubber-band (marquee) multi-select: click+drag on empty canvas space
        # with the Select tool selects every item the rectangle touches —
        # same end result as Ctrl+clicking each one individually. Clicking
        # directly on an item still just drags/selects it as before; Qt only
        # starts the rubber band when the press lands on empty space.
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)

        # ── Snapping (magnet) — enabled by default ──────────────────────────
        self.snap_enabled = True
        self.snap_options = {
            'half':    True,   # snap to canvas half (horizontal/vertical)
            'images':  True,   # snap to edges/center of other images
            'corners': True,   # snap to canvas corners
            'scaling': True,   # snapping also applies while resizing objects
        }
        
        # Drawing props: every tool keeps its OWN settings (colour, width, …)
        self.prefs = _ToolPrefs(width=5, font_size=40)
        self._pan_start = None
        
        # Massive sceneRect allows infinite panning regardless of zoom
        bg_rect = QRectF(pixmap.rect())
        self.scene.setSceneRect(bg_rect.center().x() - 50000, bg_rect.center().y() - 50000, 100000, 100000)

        # Pre-bake checkerboard tile into a QPixmap once — reused every paint call
        self._checker_tile = self._make_checker_tile(10, QColor(65, 65, 65), QColor(96, 96, 96))
        self._checker_cache: QPixmap | None = None   # full-size cache, rebuilt on image resize
        self._checker_cache_size: tuple[int, int] = (-1, -1)

        # Undo / Redo history (see push_undo/undo/redo below)
        self._undo_stack = []
        self._redo_stack = []
        self._undo_limit = 40
        self._erase_stroke_active = False  # avoid one snapshot per erased pixel

    def keyPressEvent(self, event):
        """Handle Delete key to remove selected items, Ctrl+D to duplicate."""
        if event.key() == Qt.Key.Key_Delete:
            to_remove = [i for i in self.scene.selectedItems()
                         if i != self.bg_item and i != self.crop_item]
            if to_remove:
                self.push_undo()
            for item in to_remove:
                self.scene.removeItem(item)
                self.is_dirty = True
        elif (event.key() == Qt.Key.Key_D and
              event.modifiers() & Qt.KeyboardModifier.ControlModifier):
            self._duplicate_selected_at_cursor()
        super().keyPressEvent(event)

    def _duplicate_selected_at_cursor(self):
        """Duplicate selected items and place copies centred exactly at the cursor position."""
        selected = [i for i in self.scene.selectedItems()
                    if i not in (self.bg_item, self.crop_item)
                    and not isinstance(i, _MarkerItem)]
        if not selected:
            return
        self.push_undo()
        cursor_scene = self.mapToScene(self.mapFromGlobal(QCursor.pos()))
        new_items = []
        for item in selected:
            dup = self._clone_item(item)
            if dup is None:
                continue
            # Use the visual rect centre (not boundingRect which has large margins)
            # to position the duplicate exactly under the cursor.
            try:
                item_center_scene = item.mapToScene(item.rect().center())
            except AttributeError:
                # LineItem / ArrowItem use line(), not rect()
                try:
                    ln = item.line()
                    item_center_scene = item.mapToScene(
                        QPointF((ln.x1() + ln.x2()) / 2, (ln.y1() + ln.y2()) / 2))
                except AttributeError:
                    item_center_scene = item.scenePos()
            offset = item_center_scene - item.scenePos()
            dup.setPos(cursor_scene - offset)
            self.scene.addItem(dup)
            new_items.append(dup)
        for item in self.scene.selectedItems():
            item.setSelected(False)
        for item in new_items:
            item.setSelected(True)
        if new_items:
            self.is_dirty = True

    def _clone_item(self, item):
        """Return a copy of a supported annotation item."""
        if isinstance(item, PixelateBlurItem):
            return _clone_pixblur(item)
        if isinstance(item, (ResizableRectItem, ResizableEllipseItem)):
            cls = type(item)
            dup = cls()
            dup.setRect(QRectF(item.rect()))
            dup.setPen(QPen(item.pen()))
            dup.setBrush(QBrush(item.brush()))
            if isinstance(item, ResizableRectItem):
                dup.corner_radius = float(getattr(item, 'corner_radius', 0.0))
            dup.setRotation(item.rotation())
            dup.setTransformOriginPoint(item.transformOriginPoint())
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, HighlightRectItem):
            dup = HighlightRectItem()
            dup.setRect(QRectF(item.rect()))
            dup._color = QColor(item._color)
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, FreehandItem):
            dup = FreehandItem(QPainterPath(item.path()))
            dup.setPen(QPen(item.pen()))
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, LineItem):
            dup = LineItem(QLineF(item.line()), self)
            dup.setPen(QPen(item.pen()))
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, ArrowItem):
            dup = ArrowItem(QLineF(item.line()), self)
            dup.setPen(QPen(item.pen()))
            dup.head_style = getattr(item, 'head_style', ArrowItem.HEAD_SINGLE)
            dup._bend = QPointF(getattr(item, '_bend', QPointF(0.0, 0.0)))
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, TextBubbleItem):
            dup = TextBubbleItem(item._text, QColor(item._fg_color), QColor(item._bg_color))
            dup._w = item._w
            dup._h = item._h
            dup._cone_rel = QPointF(item._cone_rel)
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, (HighlightTextItem, QGraphicsTextItem)):
            dup = HighlightTextItem(item.toPlainText())
            dup.setFont(QFont(item.font()))
            dup.setDefaultTextColor(QColor(item.defaultTextColor()))
            dup.highlight_color   = QColor(getattr(item, 'highlight_color', QColor(0, 0, 0, 0)))
            dup.highlight_enabled = getattr(item, 'highlight_enabled', True)
            dup.highlight_padding = getattr(item, 'highlight_padding', 0)
            dup.outline_enabled   = getattr(item, 'outline_enabled', False)
            dup.outline_width     = getattr(item, 'outline_width', 2)
            dup.outline_color     = QColor(getattr(item, 'outline_color', QColor(0, 0, 0)))
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, ResizablePixmapItem):
            dup = ResizablePixmapItem(QPixmap(item.pixmap))
            dup.setRect(QRectF(item.rect()))
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        if isinstance(item, _MarkerItem):
            dup = _MarkerItem(QPointF(0, 0), item.number)
            dup._scale = item._scale
            dup._spike_offset = QPointF(item._spike_offset)
            dup._bg_color = QColor(getattr(item, '_bg_color', QColor(220, 50, 50)))
            dup._text_color = QColor(getattr(item, '_text_color', QColor(Qt.GlobalColor.white)))
            dup.setFlags(item.flags())
            dup.setPos(item.pos())
            return dup
        return None

    # ── Undo / Redo ───────────────────────────────────────────────────────
    # Snapshot-based history: instead of tracking every possible mutation as
    # a separate "command" (there are dozens of tools/dialogs that can touch
    # the scene), push_undo() captures a full, detached copy of the current
    # state right before a mutating action runs. Undo/redo simply swap the
    # live scene for a stored snapshot. Simpler to reason about and far less
    # error-prone than a per-action command stack, at the cost of a bit more
    # memory — acceptable for a screenshot annotation tool.
    def _snapshot(self):
        """Capture the background pixmap/position plus a standalone
        (detached) clone of every real item on the canvas. The crop overlay
        is transient UI state, never real content, so it's excluded."""
        items = [it for it in self.scene.items() if it not in (self.bg_item, self.crop_item)]
        items.reverse()  # scene.items() is topmost-first; keep paint order
        clones = []
        for it in items:
            clone = self._clone_item(it)
            if clone is not None:
                clone.setZValue(it.zValue())
                clones.append(clone)
        return {
            'bg_pixmap': self.bg_pixmap,
            'bg_pos': QPointF(self.bg_item.pos()),
            'items': clones,
        }

    def push_undo(self):
        """Call this right BEFORE a mutating action so it can be undone.
        Any fresh action invalidates the redo stack."""
        self._undo_stack.append(self._snapshot())
        if len(self._undo_stack) > self._undo_limit:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._notify_history_changed()

    def _restore_snapshot(self, snapshot):
        # Leaving Crop mode avoids a dangling overlay that no longer
        # matches the restored image bounds.
        win = self.window()
        if self.crop_item is not None and hasattr(win, 'select_tool'):
            win.select_tool("Select")

        self.scene.clearSelection()
        for it in list(self.scene.items()):
            if it is not self.bg_item:
                self.scene.removeItem(it)

        self.bg_pixmap = snapshot['bg_pixmap']
        self.bg_item.setPixmap(self.bg_pixmap)
        self.bg_item.setPos(snapshot['bg_pos'])

        bg_rect = self.bg_item.sceneBoundingRect()
        self.scene.setSceneRect(
            bg_rect.center().x() - 50000, bg_rect.center().y() - 50000, 100000, 100000)

        for stored in snapshot['items']:
            # Clone again on the way back in — the objects held in the
            # snapshot must stay pristine so they can be restored again
            # later (e.g. redo after undo after redo...).
            fresh = self._clone_item(stored)
            if fresh is None:
                continue
            fresh.setZValue(stored.zValue())
            self.scene.addItem(fresh)

        self.is_dirty = True
        self._notify_history_changed()

    def undo(self):
        if not self._undo_stack:
            return
        self._redo_stack.append(self._snapshot())
        snapshot = self._undo_stack.pop()
        self._restore_snapshot(snapshot)

    def redo(self):
        if not self._redo_stack:
            return
        self._undo_stack.append(self._snapshot())
        snapshot = self._redo_stack.pop()
        self._restore_snapshot(snapshot)

    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def _notify_history_changed(self):
        win = self.window()
        if hasattr(win, '_update_undo_redo_buttons'):
            win._update_undo_redo_buttons()

    def wheelEvent(self, event):
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            factor = 1.25 if event.angleDelta().y() > 0 else 0.8
            self.scale(factor, factor)
        else:
            super().wheelEvent(event)

    # ── Drag & drop images onto the canvas ──────────────────────────────────
    @staticmethod
    def _is_image_path(path: str) -> bool:
        return os.path.splitext(path)[1].lower() in (
            '.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp', '.tif', '.tiff', '.ico')

    def _drag_has_image(self, event) -> bool:
        md = event.mimeData()
        if md.hasImage():
            return True
        if md.hasUrls():
            for url in md.urls():
                if url.isLocalFile():
                    if self._is_image_path(url.toLocalFile()):
                        return True
                else:
                    # Remote URL (e.g. an image dragged out of a web browser) —
                    # accept it here and validate/download on drop.
                    return True
        return False

    def dragEnterEvent(self, event):
        if self._drag_has_image(event):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if self._drag_has_image(event):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        md = event.mimeData()
        drop_scene_pos = self.mapToScene(event.position().toPoint())
        pixmaps = []

        if md.hasUrls():
            for url in md.urls():
                pm = None
                if url.isLocalFile():
                    path = url.toLocalFile()
                    if self._is_image_path(path):
                        pm = QPixmap(path)
                else:
                    # Dragged straight from a web page (no local file) — download it.
                    try:
                        req = urllib.request.Request(
                            url.toString(), headers={"User-Agent": "Mozilla/5.0"})
                        data = urllib.request.urlopen(req, timeout=6).read()
                        pm = QPixmap()
                        pm.loadFromData(data)
                    except Exception as e:
                        print(f"[ImageEditor] drag&drop: failed to fetch {url.toString()}: {e}")
                        pm = None
                if pm is not None and not pm.isNull():
                    pixmaps.append(pm)
        elif md.hasImage():
            img = md.imageData()
            pm = QPixmap.fromImage(img) if img is not None else None
            if pm is not None and not pm.isNull():
                pixmaps.append(pm)

        if not pixmaps:
            event.ignore()
            return

        self.push_undo()

        # Fan multiple dropped images out a little so they don't land exactly
        # on top of one another.
        offset = QPointF(0, 0)
        for pm in pixmaps:
            self._add_dropped_pixmap(pm, drop_scene_pos + offset)
            offset += QPointF(24, 24)

        event.acceptProposedAction()

    def _add_dropped_pixmap(self, pixmap, center_scene_pos):
        """Add a dropped/dragged-in image to the canvas as a movable,
        resizable layer, centred on the drop position. Images bigger than
        the canvas are scaled down (keeping aspect ratio) so a full-size
        photo doesn't land mostly off-screen."""
        bg_rect = self.bg_item.sceneBoundingRect()
        max_w = max(bg_rect.width(), 200)
        max_h = max(bg_rect.height(), 200)
        if pixmap.width() > max_w or pixmap.height() > max_h:
            pixmap = pixmap.scaled(
                int(max_w), int(max_h),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)

        item = ResizablePixmapItem(pixmap)
        item.setPos(center_scene_pos.x() - pixmap.width() / 2,
                    center_scene_pos.y() - pixmap.height() / 2)
        self.scene.addItem(item)
        self.scene.clearSelection()
        item.setSelected(True)
        self.is_dirty = True

    def _alt_line_start(self, end_pos, event):
        """Line/arrow start point: the press point, or (Alt held) its mirror
        across the press point so the press point becomes the line's center."""
        s = self.start_point
        if event.modifiers() & Qt.KeyboardModifier.AltModifier:
            return QPointF(2 * s.x() - end_pos.x(), 2 * s.y() - end_pos.y())
        return s

    def _translate_item(self, item, delta: QPointF):
        """Move *item* by *delta* (scene units) — Shift-to-move modifier."""
        if isinstance(item, CropOverlayItem):
            # Crop frame is defined purely by its rect (pos stays at 0,0)
            item.prepareGeometryChange()
            item.setRect(item.rect().translated(delta))
        else:
            item.setPos(item.pos() + delta)
        item.update()

    def mousePressEvent(self, event):
        self.setFocus() # Ensure canvas has focus for keyboard events
        scene_pos = self.mapToScene(event.position().toPoint())
        self._last_move_scene = scene_pos

        if event.button() == Qt.MouseButton.MiddleButton:
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self._pan_start = event.position().toPoint()
            return

        if self.current_tool == "Eraser":
            if not self._erase_stroke_active:
                self.push_undo()
                self._erase_stroke_active = True
            self.erase_at(scene_pos)
            return

        if self.current_tool == "Crop":
            # W trybie Crop pozwalamy TYLKO na zmianę rozmiaru ramki kadrującej
            self.resizing_item, self.resize_handle = self.get_handle_at(scene_pos)
            if self.resizing_item and self.resizing_item == self.crop_item:
                self.start_point = scene_pos
                return
            return # Całkowicie blokujemy przesuwanie i rysowanie w trybie Crop

        if self.current_tool == "Select":
            # Detect which handle was clicked
            self.resizing_item, self.resize_handle = self.get_handle_at(scene_pos)
            if self.resizing_item:
                self.push_undo()
                self.start_point = scene_pos
                return # Block regular selection/drawing
            # If the press lands on empty canvas (or the background), Qt's
            # RubberBandDrag will start a marquee-selection rectangle instead
            # of moving anything — track that so mouseMoveEvent doesn't try
            # to apply move-snapping to whatever happens to be selected.
            clicked_item = self.itemAt(event.position().toPoint())
            self._rubber_band_active = clicked_item is None or clicked_item is self.bg_item
            if clicked_item is not None and clicked_item is not self.bg_item:
                # About to potentially drag-move this item — snapshot first.
                # (If the click turns out to be a no-op, e.g. just a select
                # with no drag, this leaves a harmless undo step that
                # restores an identical state.)
                self.push_undo()
            super().mousePressEvent(event)
            return

        # Drawing Mode
        self.is_dirty = True
        self.start_point = scene_pos
        self.push_undo()
        if self.current_tool == "Rectangle": 
            self.current_item = ResizableRectItem()
            self.current_item.corner_radius = float(self.prefs.get('rect', 'radius'))
        elif self.current_tool == "Circle": 
            self.current_item = ResizableEllipseItem()
        elif self.current_tool == "Line":
            self.current_item = LineItem(QLineF(self.start_point, self.start_point), self)
        elif self.current_tool == "Freehand":
            self._freehand_path = QPainterPath()
            self._freehand_path.moveTo(self.start_point)
            self.current_item = FreehandItem(self._freehand_path)
        elif self.current_tool == "Arrow":
            self.current_item = ArrowItem(
                QLineF(self.start_point, self.start_point), self)
            self.current_item.head_style = self.prefs.get('arrow', 'head')
        elif self.current_tool == "Highlight":
            self._hl_item = HighlightRectItem()
            self._hl_item.setRect(QRectF(self.start_point, self.start_point))
            self._hl_item._color = self.prefs.get('highlight', 'color')
            self._hl_item.setFlags(
                QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
            self.scene.addItem(self._hl_item)
            self.current_item = self._hl_item
            # keep drawing — mouseRelease will finalize
            self.start_point = scene_pos
            return
        elif self.current_tool == "Smart Eraser":
            fx = SmartEraserItem()
            fx.setRect(QRectF(self.start_point, self.start_point))
            fx.fill_color = _smart_eraser_sample(self.scene, self.start_point)
            fx.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                        QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                        QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
            self.scene.addItem(fx)
            self._fx_item = fx
            self.current_item = fx
        elif self.current_tool == "Spotlight":
            fx = SpotlightItem()
            fx.setRect(QRectF(self.start_point, self.start_point))
            fx.blur_radius = int(self.prefs.get('spotlight', 'blur'))
            fx.outline_enabled = bool(self.prefs.get('spotlight', 'ol_on'))
            fx.outline_width = int(self.prefs.get('spotlight', 'ol_w'))
            fx.outline_color = QColor(self.prefs.get('spotlight', 'ol'))
            fx.defer_draw = bool(self.prefs.get('spotlight', 'defer'))
            fx.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                        QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                        QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
            self.scene.addItem(fx)
            self._fx_item = fx
            self.current_item = fx
        elif self.current_tool == "Pixelate/Blur":
            fx = PixelateBlurItem()
            fx.setRect(QRectF(self.start_point, self.start_point))
            fx.mode = self.prefs.get('pixelate_blur', 'mode')
            fx.pixel_size = int(self.prefs.get('pixelate_blur', 'pixel'))
            fx.blur_radius = int(self.prefs.get('pixelate_blur', 'blur'))
            fx.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                        QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                        QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
            self.scene.addItem(fx)
            self._fx_item = fx
            self.current_item = fx
            self.start_point = scene_pos
            return   # keep dragging — mouseRelease finalizes
        elif self.current_tool == "Bubble":
            # Bubble is completed on mouseRelease — nothing to create yet
            pass
        elif self.current_tool == "Marker":
            # Number after the highest existing marker so switching tools
            # and coming back continues the sequence correctly.
            existing = [it for it in self.scene.items() if isinstance(it, _MarkerItem)]
            number = max((it.number for it in existing), default=0) + 1
            # Inherit scale from the most recently placed marker (highest number),
            # falling back to 1.0 if no markers remain on the canvas.
            last_scale = next(
                (it._scale for it in sorted(existing, key=lambda m: m.number, reverse=True)),
                1.0)
            marker = _MarkerItem(self.start_point, number)
            marker._scale = float(self.prefs.get('marker', 'scale'))
            marker._bg_color = self.prefs.get('marker', 'bg')
            marker._text_color = self.prefs.get('marker', 'fg')
            marker.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
            self.scene.addItem(marker)
            self.is_dirty = True
            self.start_point = None
            return  # marker is complete on press — no drag needed

        # Właściwości i dodanie do sceny wykonujemy tylko raz dla wszystkich narzędzi
        if self.current_item:
            self.apply_props(self.current_item)
            self.scene.addItem(self.current_item)

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.MiddleButton and getattr(self, '_pan_start', None) is not None:
            delta = event.position().toPoint() - self._pan_start
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            self._pan_start = event.position().toPoint()
            return

        scene_pos = self.mapToScene(event.position().toPoint())
        
        if self.current_tool in ["Select", "Crop"] and not self.resizing_item:
            _, handle = self.get_handle_at(scene_pos)
            self.update_cursor_by_handle(handle)

        if self.resizing_item and (event.buttons() & Qt.MouseButton.LeftButton):
            # Shift held: move the item/crop frame instead of resizing/rotating it
            last = getattr(self, '_last_move_scene', None)
            self._last_move_scene = scene_pos
            if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) and last is not None:
                self._translate_item(self.resizing_item, scene_pos - last)
            else:
                self.handle_resize_logic(scene_pos, event.modifiers() & Qt.KeyboardModifier.ControlModifier,
                                         bool(event.modifiers() & Qt.KeyboardModifier.AltModifier))
            self.is_dirty = True
            return

        if self.current_tool == "Eraser" and event.buttons() & Qt.MouseButton.LeftButton:
            self.erase_at(scene_pos)
            return

        if not self.current_item:
            super().mouseMoveEvent(event)
            if (self.current_tool == "Select" and not self.resizing_item
                    and not self._rubber_band_active
                    and event.buttons() & Qt.MouseButton.LeftButton):
                self._apply_move_snap()
            return

        # Shift held: drag the whole shape (start point follows the mouse)
        last = getattr(self, '_last_move_scene', None)
        self._last_move_scene = scene_pos
        if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier and last is not None
                and self.start_point is not None
                and self.current_tool in ("Rectangle", "Circle", "Highlight", "Pixelate/Blur", "Spotlight", "Smart Eraser",
                                          "Line", "Arrow")):
            self.start_point = self.start_point + (scene_pos - last)

        # Regular Drawing
        rect = QRectF(self.start_point, scene_pos).normalized()
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            # Proportional drawing (Square/Circle)
            side = max(rect.width(), rect.height())
            rect = QRectF(self.start_point.x(), self.start_point.y(), 
                          side if scene_pos.x() > self.start_point.x() else -side,
                          side if scene_pos.y() > self.start_point.y() else -side).normalized()

        # Alt held: the start point is the CENTER of the shape (works with Ctrl too)
        if (event.modifiers() & Qt.KeyboardModifier.AltModifier
                and self.current_tool in ("Rectangle", "Circle", "Highlight", "Pixelate/Blur", "Spotlight", "Smart Eraser")):
            c = self.start_point
            rect = QRectF(c.x() - rect.width(), c.y() - rect.height(),
                          rect.width() * 2, rect.height() * 2)

        if self.current_tool in ["Rectangle", "Circle"]: self.current_item.setRect(rect)
        elif self.current_tool == "Highlight":
            if getattr(self, '_hl_item', None):
                self._hl_item.setRect(rect)
        elif self.current_tool in ("Pixelate/Blur", "Spotlight", "Smart Eraser"):
            if getattr(self, '_fx_item', None):
                self._fx_item.setRect(rect)
        elif self.current_tool == "Line":
            end_pos = scene_pos
            if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                dx = end_pos.x() - self.start_point.x()
                dy = end_pos.y() - self.start_point.y()
                dist = math.hypot(dx, dy)
                snapped_angle = round(math.degrees(math.atan2(dy, dx)) / 45) * 45
                end_pos = QPointF(
                    self.start_point.x() + dist * math.cos(math.radians(snapped_angle)),
                    self.start_point.y() + dist * math.sin(math.radians(snapped_angle)))
            self.current_item.setLine(QLineF(self._alt_line_start(end_pos, event), end_pos))
        elif self.current_tool == "Freehand":
            if self.current_item and getattr(self, '_freehand_path', None) is not None:
                new_pos = scene_pos
                if self._freehand_path.currentPosition() != new_pos:
                    self._freehand_path.lineTo(new_pos)
                    self.current_item.setPath(self._freehand_path)
                    if hasattr(self.current_item, 'update_base_path'):
                        self.current_item.update_base_path()
        elif self.current_tool == "Arrow":
            if self.current_item:
                end_pos = scene_pos
                if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                    dx = end_pos.x() - self.start_point.x()
                    dy = end_pos.y() - self.start_point.y()
                    dist = math.hypot(dx, dy)
                    snapped_angle = round(math.degrees(math.atan2(dy, dx)) / 45) * 45
                    end_pos = QPointF(
                        self.start_point.x() + dist * math.cos(math.radians(snapped_angle)),
                        self.start_point.y() + dist * math.sin(math.radians(snapped_angle)))
                self.current_item.setLine(QLineF(self._alt_line_start(end_pos, event), end_pos))

    def mouseReleaseEvent(self, event):
        self._rubber_band_active = False
        self._erase_stroke_active = False
        if event.button() == Qt.MouseButton.MiddleButton:
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.update_cursor_by_handle(None)
            self._pan_start = None
            return
        # Reset WIDTH / RADIUS drag state on release
        if self.resizing_item and hasattr(self.resizing_item, '_width_drag_active'):
            self.resizing_item._width_drag_active = False
        if self.resizing_item and hasattr(self.resizing_item, '_radius_drag_off'):
            self.resizing_item._radius_drag_off = None
        
        if self.current_tool == "Text" and self.start_point:
            _pos = QPointF(self.start_point)
            _tp = self.prefs.all('text')

            def _do_text_dialog():
                dlg = _TextInputDialog(_tp['color'], self.window(), state=_tp)
                _set_dialog_on_top(dlg)
                if dlg.exec() == QDialog.DialogCode.Accepted:
                    _store_dialog_in_prefs('text', dlg, self.prefs)
                    if hasattr(self.window(), '_refresh_tool_ui'):
                        self.window()._refresh_tool_ui()
                    txt, new_fsz, col, hl, hl_on, hl_pad, ol_on, ol_w, ol_col = dlg.result_data()
                    if txt.strip():
                        item = HighlightTextItem(txt)
                        item.setPlainText(txt)
                        item.highlight_color   = hl
                        item.highlight_enabled = hl_on
                        item.highlight_padding = hl_pad
                        item.outline_enabled   = ol_on
                        item.outline_width     = ol_w
                        item.outline_color     = ol_col
                        item.setDefaultTextColor(col)
                        item.setFont(QFont("Arial", new_fsz))
                        item.setFlags(
                            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
                        item.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
                        item.setPos(_pos)
                        self.scene.addItem(item)
                        self.is_dirty = True

            QTimer.singleShot(0, _do_text_dialog)
        elif self.current_tool == "Bubble" and self.start_point:
            dlg = _BubbleInputDialog(self.prefs.get('bubble', 'fg'), self,
                                     self.prefs.get('bubble', 'bg'))
            _set_dialog_on_top(dlg)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                txt, fg_col, bg_col = dlg.result_data()
                self.prefs.update('bubble', fg=fg_col, bg=bg_col)
                if hasattr(self.window(), '_refresh_tool_ui'):
                    self.window()._refresh_tool_ui()
                if txt.strip():
                    item = TextBubbleItem(txt, fg_col, bg_col)
                    item.setPos(self.start_point)
                    item.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                                  QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
                                  QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
                    self.scene.addItem(item)
                    self.is_dirty = True
        # Highlight: finalize — remove if too small (prevents zero-rect crash)
        elif self.current_tool == "Highlight":
            hl = getattr(self, '_hl_item', None)
            if hl:
                r = hl.rect()
                if r.width() < 3 or r.height() < 3:
                    self.scene.removeItem(hl)
                else:
                    self.is_dirty = True
            self._hl_item = None
        # Pixelate/Blur: finalize — drop accidental click-sized rectangles
        elif self.current_tool in ("Pixelate/Blur", "Spotlight", "Smart Eraser"):
            fx = getattr(self, '_fx_item', None)
            if fx:
                r = fx.rect()
                if r.width() < 3 or r.height() < 3:
                    self.scene.removeItem(fx)
                else:
                    self.is_dirty = True
            self._fx_item = None
        # Arrow: apply pen props after drawing
        elif self.current_tool == "Arrow" and self.current_item:
            pen = QPen(self.prefs.get('arrow', 'color'), self.prefs.get('arrow', 'width'))
            self.current_item.setPen(pen)
            self.is_dirty = True
        # Marker is fully handled in mousePressEvent — nothing to do on release
        elif self.current_tool == "Marker":
            self.start_point = None
            return

        self.current_item = None
        self.resizing_item = None
        self._freehand_path = None
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        scene_pos = self.mapToScene(event.position().toPoint())
        item = self.scene.itemAt(scene_pos, self.transform())
        win = self.window()
        key = _prefs_key_for_item(item) if item is not None else None
        # Same options window as the toolbar ⚙ button. Shapes/lines/arrows only
        # open it with the Select tool (so double-clicking while drawing is harmless).
        if (key is not None and hasattr(win, '_edit_item')
                and (key in ('text', 'freehand', 'highlight', 'bubble', 'marker', 'pixelate_blur', 'spotlight')
                     or self.current_tool == "Select")):
            win._edit_item(item)
            return
        super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event):
        scene_pos = self.mapToScene(event.pos())  # QContextMenuEvent uses .pos(), not .position()
        item = self.scene.itemAt(scene_pos, self.transform())
        if item in (self.bg_item, self.crop_item) or item is None:
            super().contextMenuEvent(event)
            return
        key = _prefs_key_for_item(item)
        win = self.window()
        menu = QMenu(self)
        edit_act = None
        pix_act = blur_act = None
        if isinstance(item, PixelateBlurItem) and not isinstance(item, (SpotlightItem, SmartEraserItem)):
            pix_act, blur_act = _pixblur_add_mode_actions(menu, item)
        if key is not None and hasattr(win, '_edit_item'):
            edit_act = menu.addAction({'text': "✏️ Edit Text", 'highlight': "✏️ Edit Highlight",
                                       'bubble': "✏️ Edit Bubble", 'marker': "✏️ Edit Marker",
                                       'arrow': "✏️ Edit Arrow"}.get(key, "✏️ Edit"))
        straighten_act = None
        if isinstance(item, ArrowItem):
            straighten_act = menu.addAction("📏 Straighten Arrow")
            straighten_act.setEnabled(getattr(item, '_bend', QPointF(0.0, 0.0)) != QPointF(0.0, 0.0))
        dup_act = None if isinstance(item, _MarkerItem) else menu.addAction("⧉ Duplicate")
        del_act = (menu.addAction("🗑️ Delete")
                   if isinstance(item, (HighlightRectItem, TextBubbleItem, _MarkerItem,
                                        FreehandItem, ArrowItem, PixelateBlurItem)) else None)
        action = menu.exec(event.globalPos())
        if action is None:
            return
        if pix_act is not None and action in (pix_act, blur_act):
            self.push_undo()
            _pixblur_set_mode(item, PixelateBlurItem.MODE_PIXELATE if action == pix_act
                              else PixelateBlurItem.MODE_BLUR, self.prefs)
            self.is_dirty = True
            if hasattr(win, '_refresh_tool_ui'):
                win._refresh_tool_ui()
            return
        if action == edit_act:
            win._edit_item(item)
        elif action == straighten_act:
            self.push_undo()
            # Reset the bend/break point so the arrow is drawn as a
            # perfectly straight line from p1 to p2 again.
            item.prepareGeometryChange()
            item._bend = QPointF(0.0, 0.0)
            item.update()
            self.is_dirty = True
        elif action == dup_act:
            self.push_undo()
            dup = self._clone_item(item)
            if dup:
                dup.setPos(item.pos() + QPointF(20, 20))
                if dup.scene() is None:
                    self.scene.addItem(dup)
                self.is_dirty = True
        elif action == del_act:
            self.push_undo()
            self.scene.removeItem(item)
            self.is_dirty = True

    def get_handle_at(self, pos):
        """Returns (item, handle_name) if mouse is over a resize handle of a selected item."""
        selected = self.scene.selectedItems()

        # With more than one item selected (e.g. several separate Freehand
        # strokes making up a drawing, picked with the rubber-band or
        # Ctrl+click), each one still draws its own full set of resize
        # handles — those overlap into a cluster covering most of the
        # group, so a plain click meant to select/move the group would
        # often land on some other item's resize handle by accident and
        # start resizing it instead. With a multi-selection, dragging
        # should just move the whole group, so don't offer any resize
        # handles at all until only one item is selected.
        if len(selected) > 1:
            return None, None

        for item in selected:

            # TextBubbleItem has its own BR resize handle and cone handle
            if isinstance(item, TextBubbleItem):
                local_pos = item.mapFromScene(pos)
                # Cone (spike) handle
                if item._over_cone_handle(local_pos):
                    return item, 'CONE'
                # Bottom-right resize handle
                if item._over_resize_handle_br(local_pos):
                    return item, 'BR'
                continue

            if isinstance(item, (QGraphicsRectItem, QGraphicsEllipseItem, CropOverlayItem, ResizablePixmapItem, FreehandItem)):
                # Używamy lokalnych współrzędnych, żeby obrót nie psuł wykrywania krawędzi
                local_pos = item.mapFromScene(pos)
                rect = item.rect()
                m = 10 / self.transform().m11() # Scale-aware margin

                # Corner-radius handle (purple dot, top-left corner) — Rectangle only
                if isinstance(item, ResizableRectItem):
                    rp = item._radius_handle_pos()
                    r_hit = 12 / self.transform().m11()
                    if math.hypot(local_pos.x() - rp.x(), local_pos.y() - rp.y()) <= r_hit:
                        return item, 'RADIUS'

                # Width handle (yellow dot below bottom edge) for Rect and Ellipse — check FIRST
                if isinstance(item, (ResizableRectItem, ResizableEllipseItem)):
                    wp = item._width_handle_pos()
                    hit_radius = 14 / self.transform().m11()
                    if math.hypot(local_pos.x() - wp.x(), local_pos.y() - wp.y()) <= hit_radius:
                        return item, 'WIDTH'
                
                # Rotation handle — disabled for markers (they scale uniformly instead)
                if not isinstance(item, (CropOverlayItem, _MarkerItem, PixelateBlurItem)):
                    rot_pt = QPointF(rect.center().x(), rect.top() - 30)
                    if abs(local_pos.x() - rot_pt.x()) < m * 1.5 and abs(local_pos.y() - rot_pt.y()) < m * 1.5:
                        return item, 'ROTATE'

                L, R = abs(local_pos.x() - rect.left()) < m, abs(local_pos.x() - rect.right()) < m
                T, B = abs(local_pos.y() - rect.top()) < m, abs(local_pos.y() - rect.bottom()) < m
                
                if L and T: return item, 'TL'
                if R and T: return item, 'TR'
                if L and B: return item, 'BL'
                if R and B: return item, 'BR'
                if L: return item, 'L'
                if R: return item, 'R'
                if T: return item, 'T'
                if B: return item, 'B'
        return None, None

    def update_cursor_by_handle(self, handle):
        if not handle: self.setCursor(Qt.CursorShape.ArrowCursor)
        elif handle == 'ROTATE': self.setCursor(Qt.CursorShape.PointingHandCursor)
        elif handle == 'WIDTH': self.setCursor(Qt.CursorShape.SizeVerCursor)
        elif handle == 'RADIUS': self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif handle in ['TL', 'BR']: self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif handle in ['TR', 'BL']: self.setCursor(Qt.CursorShape.SizeBDiagCursor)
        elif handle in ['L', 'R']: self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif handle in ['T', 'B']: self.setCursor(Qt.CursorShape.SizeVerCursor)

    def handle_resize_logic(self, pos, proportional, from_center=False):
        import math
        item = self.resizing_item

        # --- TextBubbleItem: cone drag or BR resize ---
        if isinstance(item, TextBubbleItem):
            local_pos = item.mapFromScene(pos)
            if self.resize_handle == 'CONE':
                item.prepareGeometryChange()
                item._cone_rel = QPointF(local_pos.x() - item._w / 2,
                                         local_pos.y() - item._h / 2)
                item.update()
            elif self.resize_handle == 'BR':
                new_w = max(item.MIN_SIZE, local_pos.x())
                new_h = max(item.MIN_SIZE, local_pos.y())
                item.prepareGeometryChange()
                item._w = new_w
                item._h = new_h
                item._auto_grow()
                item.update()
            return

        # --- _MarkerItem: uniform scale only (always equal W/H) ---
        if isinstance(item, _MarkerItem):
            local_pos = item.mapFromScene(pos)
            dist = math.hypot(local_pos.x(), local_pos.y())
            dist = max(dist, item.RADIUS * 0.2)  # minimum size guard
            item.prepareGeometryChange()
            item._scale = dist / item.RADIUS
            item.update()
            self.scene.update()
            return

        # --- 0. Corner-radius handle (purple dot): right = rounder, left = sharper ---
        if self.resize_handle == 'RADIUS' and isinstance(item, ResizableRectItem):
            local_pos = item.mapFromScene(pos)
            r = item.rect()
            if item._radius_drag_off is None:
                item._radius_drag_off = local_pos.x() - (r.left() + item._effective_radius())
            new_r = max(0.0, min(local_pos.x() - item._radius_drag_off - r.left(),
                                 item._max_radius()))
            item.prepareGeometryChange()
            item.corner_radius = new_r
            item.update()
            self.prefs.set('rect', 'radius', new_r)    # new rectangles inherit the last value
            self.is_dirty = True
            return

        # --- 1. OBSŁUGA OBROTU ---
        if self.resize_handle == 'ROTATE':
            import math
            # Odśwież widok przed zmianą kąta
            item.update() 
            
            center_scene = item.mapToScene(item.rect().center())
            diff = pos - center_scene
            
            angle = math.degrees(math.atan2(diff.y(), diff.x())) + 90
            
            if QApplication.keyboardModifiers() & Qt.KeyboardModifier.ControlModifier:
                angle = round(angle / 45) * 45
            
            item.setTransformOriginPoint(item.rect().center())
            item.setRotation(angle)
            
            # Odśwież widok po zmianie kąta oraz wymuś odświeżenie całej sceny w tym rejonie
            item.update()
            self.scene.update()
            return

        # --- 2. OBSŁUGA SKALOWANIA Z ZACHOWANIEM OBROTU ---
        old_rect = item.rect()
        if self.resize_handle != 'WIDTH':
            pos = self._snap_resize_point(item, pos)
        local_pos = item.mapFromScene(pos)
        
        # Określamy punkt stały (przeciwległy do łapanego uchwytu), żeby figura nie "odfrunęła"
        fixed_local = QPointF()
        if 'L' in self.resize_handle: fixed_local.setX(old_rect.right())
        elif 'R' in self.resize_handle: fixed_local.setX(old_rect.left())
        else: fixed_local.setX(old_rect.center().x())

        if 'T' in self.resize_handle: fixed_local.setY(old_rect.bottom())
        elif 'B' in self.resize_handle: fixed_local.setY(old_rect.top())
        else: fixed_local.setY(old_rect.center().y())
        
        if from_center:
            fixed_local = old_rect.center()
        old_scene_fixed = item.mapToScene(fixed_local)

        # Obliczamy nowe wymiary (rect)
        left, top, right, bottom = old_rect.left(), old_rect.top(), old_rect.right(), old_rect.bottom()
        
        if 'L' in self.resize_handle: left = local_pos.x()
        if 'R' in self.resize_handle: right = local_pos.x()
        if 'T' in self.resize_handle: top = local_pos.y()
        if 'B' in self.resize_handle: bottom = local_pos.y()
        
        new_rect = QRectF(QPointF(left, top), QPointF(right, bottom)).normalized()
        
        if proportional:
            ratio = _pixmap_item_ratio(item)
            if ratio:
                # Images: Ctrl keeps the image's own proportions (not a square)
                new_rect = _aspect_locked_rect(new_rect, self.resize_handle, ratio)
            else:
                side = max(new_rect.width(), new_rect.height())
                if 'L' in self.resize_handle: left = right - side
                else: right = left + side
                
                if 'T' in self.resize_handle: top = bottom - side
                else: bottom = top + side
                
                new_rect = QRectF(QPointF(left, top), QPointF(right, bottom)).normalized()

        if from_center:
            # Alt: grow/shrink symmetrically around the rect's center
            c = old_rect.center()
            hw = abs(local_pos.x() - c.x()) if ('L' in self.resize_handle or 'R' in self.resize_handle) else old_rect.width() / 2
            hh = abs(local_pos.y() - c.y()) if ('T' in self.resize_handle or 'B' in self.resize_handle) else old_rect.height() / 2
            if proportional:
                ratio = _pixmap_item_ratio(item)
                if ratio:
                    h_ax = 'L' in self.resize_handle or 'R' in self.resize_handle
                    v_ax = 'T' in self.resize_handle or 'B' in self.resize_handle
                    if h_ax and v_ax:
                        hw = max(hw, hh * ratio)
                    elif v_ax:
                        hw = hh * ratio
                    hw = max(hw, 0.5)
                    hh = hw / ratio
                else:
                    hw = hh = max(hw, hh)
            new_rect = QRectF(c.x() - hw, c.y() - hh, hw * 2, hh * 2)

        # Usunięto ograniczenie intersected(), aby pozwolić na przeciąganie 
        # narzędzia Crop poza krawędzie w celu powiększenia płótna
        # if isinstance(item, CropOverlayItem):
        #     new_rect = new_rect.intersected(self.scene.sceneRect())
            
        # Width handle drag — change pen width vertically
        if self.resize_handle == 'WIDTH' and isinstance(item, (ResizableRectItem, ResizableEllipseItem)):
            local_pos = item.mapFromScene(pos)
            if not getattr(item, '_width_drag_active', False):
                item._width_drag_active = True
                item._width_drag_start_pos = local_pos
                item._width_drag_start_w = item.pen().width()
            dy = local_pos.y() - item._width_drag_start_pos.y()
            new_w = max(1, int(item._width_drag_start_w + dy * 0.3))
            pen = item.pen()
            pen.setWidth(new_w)
            item.setPen(pen)
            item.prepareGeometryChange()
            item.update()
            # Live-update the Size spinner in the toolbar
            win = self.window()
            if hasattr(win, 'spin'):
                win.spin.blockSignals(True)
                win.spin.setValue(new_w)
                win.spin.blockSignals(False)
            return

        # Zastosowanie wymiarów i NAPRAWA przesunięcia po obrocie
        item.setRect(new_rect)
        item.setTransformOriginPoint(new_rect.center())
        
        new_scene_fixed = item.mapToScene(fixed_local)
        delta = old_scene_fixed - new_scene_fixed
        item.setPos(item.pos() + delta)

    # ── Snapping (magnet) ──────────────────────────────────────────────────
    def _snap_threshold(self):
        """Snap threshold in screen pixels, converted to scene units."""
        return 10 / max(self.transform().m11(), 0.0001)

    @staticmethod
    def _visual_scene_rect(item):
        """Scene-space rect of an item's actual visible content.

        Several annotation items (ResizablePixmapItem, ResizableRectItem,
        ResizableEllipseItem, HighlightRectItem...) override boundingRect()
        with extra padding — up to -50px on top — so their selection
        handles and the rotate-handle icon above the shape don't get
        clipped. That padded rect is correct for painting/hit-testing, but
        using sceneBoundingRect() for snapping meant every snap comparison
        was silently offset by that same padding: top-edge/corner snapping
        was off by ~50 scene px (very noticeable), left/right/bottom by a
        few px. Snapping must use the item's real geometry (rect()) instead.
        """
        if hasattr(item, 'rect'):
            try:
                return item.mapRectToScene(item.rect())
            except Exception:
                pass
        return item.sceneBoundingRect()

    def _collect_snap_targets(self, exclude_item=None):
        """Returns (x_list, y_list) of scene coordinates to snap to,
        based on the currently checked snap options."""
        vt, ht = [], []
        if not self.snap_enabled:
            return vt, ht
        bg = self.bg_item.sceneBoundingRect()
        if self.snap_options.get('half'):
            vt.append(bg.center().x())
            ht.append(bg.center().y())
        if self.snap_options.get('corners'):
            vt += [bg.left(), bg.right()]
            ht += [bg.top(), bg.bottom()]
        if self.snap_options.get('images'):
            for it in self.scene.items():
                if isinstance(it, ResizablePixmapItem) and it is not exclude_item:
                    r = self._visual_scene_rect(it)
                    vt += [r.left(), r.center().x(), r.right()]
                    ht += [r.top(), r.center().y(), r.bottom()]
        return vt, ht

    def _snap_move_delta(self, item):
        """Computes a (dx, dy) correction so the moved item's edge/center
        snaps to the nearest snap target."""
        if not self.snap_enabled:
            return 0.0, 0.0
        vt, ht = self._collect_snap_targets(exclude_item=item)
        threshold = self._snap_threshold()
        r = self._visual_scene_rect(item)

        best_dx, best_dx_abs = 0.0, threshold
        for cand in (r.left(), r.center().x(), r.right()):
            for t in vt:
                d = t - cand
                if abs(d) < best_dx_abs:
                    best_dx_abs, best_dx = abs(d), d

        best_dy, best_dy_abs = 0.0, threshold
        for cand in (r.top(), r.center().y(), r.bottom()):
            for t in ht:
                d = t - cand
                if abs(d) < best_dy_abs:
                    best_dy_abs, best_dy = abs(d), d

        return best_dx, best_dy

    def _apply_move_snap(self):
        """Called while dragging selected items with the Select tool."""
        if not self.snap_enabled:
            return
        for it in self.scene.selectedItems():
            if it in (self.bg_item, self.crop_item):
                continue
            # Snapping only applies to unrotated items — for rotated ones
            # the edges aren't axis-aligned in scene space.
            if getattr(it, 'rotation', lambda: 0)() != 0:
                continue
            dx, dy = self._snap_move_delta(it)
            if dx or dy:
                it.setPos(it.pos() + QPointF(dx, dy))

    def _snap_resize_point(self, item, pos):
        """Snaps the mouse point (in scene coordinates) used for resizing
        to the nearest snap targets, based on the active handle."""
        if not (self.snap_enabled and self.snap_options.get('scaling')):
            return pos
        if getattr(item, 'rotation', lambda: 0)() != 0:
            return pos
        handle = self.resize_handle or ''
        vt, ht = self._collect_snap_targets(exclude_item=item)
        threshold = self._snap_threshold()
        x, y = pos.x(), pos.y()

        if ('L' in handle or 'R' in handle) and vt:
            best = min(vt, key=lambda t: abs(t - x))
            if abs(best - x) < threshold:
                x = best
        if ('T' in handle or 'B' in handle) and ht:
            best = min(ht, key=lambda t: abs(t - y))
            if abs(best - y) < threshold:
                y = best

        return QPointF(x, y)

    def erase_at(self, pos):
        for item in self.scene.items(pos):
            if item != self.bg_item:
                self.scene.removeItem(item)
                self.is_dirty = True

    @staticmethod
    def _make_checker_tile(tile: int, dark: QColor, light: QColor) -> QPixmap:
        """Build a 2×2-tile QPixmap used as a brush — created once, never changed."""
        pm = QPixmap(tile * 2, tile * 2)
        pm.fill(dark)
        p = QPainter(pm)
        p.fillRect(0,    0,    tile, tile, light)
        p.fillRect(tile, tile, tile, tile, light)
        p.end()
        return pm

    def _get_checker_cache(self, w: int, h: int) -> QPixmap:
        """Return a full-image-size checkerboard pixmap, rebuilt only when size changes."""
        if (w, h) == self._checker_cache_size and self._checker_cache is not None:
            return self._checker_cache
        pm = QPixmap(w, h)
        p = QPainter(pm)
        p.drawTiledPixmap(0, 0, w, h, self._checker_tile)
        p.end()
        self._checker_cache = pm
        self._checker_cache_size = (w, h)
        return pm

    def drawBackground(self, painter, rect):
        super().drawBackground(painter, rect)
        # Base visual boundaries on the image, not the massive sceneRect
        bg_rect = self.bg_item.sceneBoundingRect() if hasattr(self, 'bg_item') and self.bg_item else self.scene.sceneRect()

        # ── Checkerboard (transparent background indicator) ───────────────────
        # drawTiledPixmap is a single GPU blit — zero per-tile Python overhead
        w, h = int(bg_rect.width()), int(bg_rect.height())
        if w > 0 and h > 0:
            checker = self._get_checker_cache(w, h)
            painter.drawPixmap(bg_rect.topLeft(), checker)
        # ─────────────────────────────────────────────────────────────────────
        # NOTE: the "outside canvas" dark mask + border used to be drawn here,
        # but drawBackground() always paints BEFORE scene items, so any
        # floating image/annotation extending past the canvas edge was drawn
        # on top of it and stayed fully visible — this is what made Crop look
        # like it "left a piece uncropped" whenever several images were on
        # the canvas (the exported file was actually fine; only the on-canvas
        # preview was misleading). That mask now lives in drawForeground()
        # below, where it is guaranteed to paint on top of every item.

    def paint_effect_clear(self, painter, rect):
        """Called by Pixelate/Blur/Spotlight items before they draw their effect on screen:
        re-paint the canvas background (checkerboard) so the effect replaces the original
        content instead of being laid over it. `painter` is in scene coords, clipped."""
        bg_rect = self.bg_item.sceneBoundingRect()
        w, h = int(bg_rect.width()), int(bg_rect.height())
        if w > 0 and h > 0:
            painter.drawPixmap(bg_rect.topLeft(), self._get_checker_cache(w, h))

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        # Włączamy wysoką jakość rysowania, aby uniknąć rozmazania
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # ── Mask out everything outside the canvas bounds ──────────────────
        # Drawn here (after all items) so floating images/annotations that
        # extend past the current canvas edge — e.g. right after a crop, or
        # while a pasted image hasn't been trimmed yet — are actually hidden
        # from view instead of appearing as an "uncropped leftover".
        #
        # While the Crop tool overlay is active it already draws its own
        # dark mask + border around the (possibly larger, expand-canvas)
        # crop rectangle, so we skip this generic one to avoid re-darkening
        # the region the user is previewing.
        if not (getattr(self, 'crop_item', None) and self.crop_item.isVisible()):
            bg_rect = self.bg_item.sceneBoundingRect() if hasattr(self, 'bg_item') and self.bg_item else self.scene.sceneRect()

            # Dark overlay outside the image
            mask_path = QPainterPath()
            mask_path.setFillRule(Qt.FillRule.OddEvenFill)
            mask_path.addRect(QRectF(-500000, -500000, 1000000, 1000000))
            mask_path.addRect(bg_rect)
            painter.fillPath(mask_path, QColor(0, 0, 0, 120))

            # Blue dashed border around the image
            pen = QPen(QColor(137, 180, 250), 2, Qt.PenStyle.DashLine)
            painter.setPen(pen)
            painter.setBrush(Qt.GlobalColor.transparent)
            painter.drawRect(bg_rect)
        # ─────────────────────────────────────────────────────────────────────

        for item in self.scene.selectedItems():
            # Pixelate/Blur, Spotlight and Smart Eraser are axis-aligned only: they have no rotation
            # handle (see get_handle_at). Drawing one here put a guide line + green dot 30px above
            # the item — outside its boundingRect, so Qt never repainted it and every move/resize
            # left stale dotted trails on the canvas.
            if (isinstance(item, (QGraphicsRectItem, QGraphicsEllipseItem, ResizablePixmapItem, FreehandItem))
                    and not isinstance(item, (CropOverlayItem, PixelateBlurItem))):
                r = item.rect()
                # Punkty w układzie lokalnym
                top_center_local = QPointF(r.center().x(), r.top())
                handle_local = QPointF(r.center().x(), r.top() - 30)
                
                # Mapujemy na scenę, aby znać pozycję po obrocie
                p1 = item.mapToScene(top_center_local)
                p2 = item.mapToScene(handle_local)
                
                # Rysowanie linii pomocniczej
                painter.setPen(QPen(QColor(255, 255, 255, 200), 1.5, Qt.PenStyle.DashLine))
                painter.drawLine(p1, p2)
                
                # Rysowanie ikony rotate handle.png
                pix = QPixmap("rotate handle.png")
                if not pix.isNull():
                    # Obliczamy rozmiar ikony zależny od zoomu, by zawsze była czytelna
                    s = 22 / self.transform().m11()
                    target_rect = QRectF(p2.x() - s/2, p2.y() - s/2, s, s)
                    painter.drawPixmap(target_rect, pix, QRectF(pix.rect()))
                else:
                    # Fallback (kółko) jeśli plik nie istnieje
                    painter.setBrush(QColor(0, 255, 0))
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.drawEllipse(p2, 5/self.transform().m11(), 5/self.transform().m11())

    def apply_props(self, item):
        """Give a freshly drawn item the settings of ITS tool (never another's)."""
        item.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
                      QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        key = _prefs_key_for_item(item)
        if key in ('rect', 'circle', 'line', 'arrow', 'freehand'):
            c = self.prefs.get(key, 'color')
            if hasattr(item, "setPen"):
                item.setPen(QPen(c, self.prefs.get(key, 'width')))
            if hasattr(item, "setBrush"):
                filled = key in ('rect', 'circle') and self.prefs.get(key, 'fill')
                if filled:
                    item._fill_color = _prefs_fill_color(self.prefs, key)
                    item.setBrush(QBrush(item._fill_color))
                else:
                    item.setBrush(QBrush(Qt.GlobalColor.transparent))
        elif isinstance(item, QGraphicsTextItem):
            item.setDefaultTextColor(self.prefs.get('text', 'color'))
            item.setFont(QFont("Arial", int(self.prefs.get('text', 'size'))))

_EDITOR_TOOL_KEYS = {
    "Rectangle": 'rect', "Circle": 'circle', "Line": 'line', "Arrow": 'arrow',
    "Highlight": 'highlight', "Pixelate/Blur": 'pixelate_blur', "Spotlight": 'spotlight',
    "Freehand": 'freehand', "Bubble": 'bubble',
    "Text": 'text', "Marker": 'marker',
}

_SPIN_ARROW_CACHE = {}

def _ensure_arrow_pngs():
    """Paint two tiny ▲/▼ PNGs once into the temp folder (Qt stylesheets
    can't draw arrows by themselves, they need an image for url())."""
    if not _SPIN_ARROW_CACHE:
        from PySide6.QtGui import QPolygonF
        for name, up in (("up", True), ("down", False)):
            pm = QPixmap(10, 6)
            pm.fill(Qt.GlobalColor.transparent)
            pt = QPainter(pm)
            pt.setRenderHint(QPainter.RenderHint.Antialiasing)
            pt.setPen(Qt.PenStyle.NoPen)
            pt.setBrush(QColor("#cdd6f4"))
            if up:
                pts = [QPointF(1, 5), QPointF(5, 1), QPointF(9, 5)]
            else:
                pts = [QPointF(1, 1), QPointF(5, 5), QPointF(9, 1)]
            pt.drawPolygon(QPolygonF(pts))
            pt.end()
            path = os.path.join(tempfile.gettempdir(), f"imageeditor_spin_{name}.png")
            pm.save(path, "PNG")
            _SPIN_ARROW_CACHE[name] = path.replace("\\", "/")
    return _SPIN_ARROW_CACHE["up"], _SPIN_ARROW_CACHE["down"]

def _visible_combo_style():
    """Brings back the drop-down arrow of a QComboBox (the global app
    stylesheet strips the ::drop-down border and with it the arrow)."""
    _up, down_png = _ensure_arrow_pngs()
    return (
        "QComboBox { padding-right:26px; }"
        "QComboBox::drop-down { subcontrol-origin:padding; subcontrol-position:center right;"
        " width:22px; border:none; border-left:1px solid #45475a; }"
        f"QComboBox::down-arrow {{ image:url({down_png}); width:10px; height:6px; }}"
    )

def _visible_spin_style():
    """Stylesheet that brings back the ▲/▼ buttons of a QSpinBox.

    The global app stylesheet hides every QSpinBox button (width: 0), which
    makes spinboxes look like plain text inputs."""
    up_png, down_png = _ensure_arrow_pngs()
    return (
        "QSpinBox { padding:3px 24px 3px 8px; }"
        "QSpinBox::up-button { subcontrol-origin:border; subcontrol-position:top right;"
        " width:20px; border-left:1px solid #45475a; border-bottom:1px solid #45475a;"
        " border-top-right-radius:6px; background:#313244; }"
        "QSpinBox::down-button { subcontrol-origin:border; subcontrol-position:bottom right;"
        " width:20px; border-left:1px solid #45475a;"
        " border-bottom-right-radius:6px; background:#313244; }"
        "QSpinBox::up-button:hover, QSpinBox::down-button:hover { background:#45475a; }"
        "QSpinBox::up-button:pressed, QSpinBox::down-button:pressed { background:#585b70; }"
        f"QSpinBox::up-arrow {{ image:url({up_png}); width:10px; height:6px; }}"
        f"QSpinBox::down-arrow {{ image:url({down_png}); width:10px; height:6px; }}"
    )

class ImageEditorWindow(QMainWindow):
    def __init__(self, pixmap, save_callback, default_dir="", parent=None,
                 annotation_mode=False):
        super().__init__(parent)
        self.setWindowTitle("Image Editor – Annotation" if annotation_mode
                            else "Image Editor")
        self.setWindowIcon(load_app_icon())
        self.save_callback = save_callback
        self.default_dir = default_dir
        self.saved = False
        self._annotation_mode = annotation_mode   # True = opened from "Capture Region"
        self._full_pixmap = pixmap                # keep for region-capture compositing
        self._last_draw_key = 'rect'              # last tool that has options (⚙ with Select active)

        central = QWidget(); self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Canvas jest tworzona tutaj (przed toolbarem), żeby przyciski toolbara
        # (np. magnes) mogły od razu odwoływać się do self.canvas.
        self.canvas = EditorCanvas(pixmap)

        # Row 1: Tools
        tbar = QHBoxLayout()
        self.btns = {}

        # ── Capture Region button (annotation mode only) ──────────────────────
        if annotation_mode:
            self.btn_capture_region = QPushButton("📷 Capture Region")
            self.btn_capture_region.setToolTip(
                "Draw a selection rectangle on the canvas, then click this button "
                "to save that region with all annotations")
            self.btn_capture_region.setStyleSheet(
                "background:#e74c3c; color:white; font-weight:bold; padding:5px 12px;")
            self.btn_capture_region.clicked.connect(self._capture_annotated_region)
            tbar.addWidget(self.btn_capture_region)
            tbar.addSpacing(8)

        for n, i in [("Select", None), ("Crop", None), ("Rectangle", None), ("Circle", "⭕"),
                     ("Line", "📏"), ("Arrow", None), ("Highlight", "🟨"), ("Pixelate/Blur", None), ("Spotlight", None), ("Smart Eraser", None),
                     ("Freehand", "✏️"),
                     ("Bubble", "💬"), ("Text", "T"), ("Marker", "📍"), ("Eraser", None)]:
            b = QPushButton(); b.setCheckable(True)
            b.setFixedSize(40, 40)
            b.setStyleSheet("""
                QPushButton {
                    font-size: 20px;
                    padding: 0px;
                    margin: 0px;
                    border: 1px solid #ccc;
                    border-radius: 4px;
                }
                QPushButton:checked {
                    background-color: #3498db;
                    color: white;
                }
            """)
            if n == "Select":
                b.setIcon(_svg_icon(_SVG_SELECT, 32))
                b.setIconSize(QSize(32, 32))
            elif n == "Crop":
                b.setIcon(_svg_icon(_SVG_CROP, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Crop")
            elif n == "Rectangle":
                b.setIcon(_svg_icon(_SVG_RECT_TOOL, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Rectangle (Ctrl = square, Alt = from center, Shift = move)")
            elif n == "Circle":
                b.setIcon(_svg_icon(_SVG_CIRCLE_TOOL, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Circle (Ctrl = circle, Alt = from center, Shift = move)")
            elif n == "Line":
                b.setIcon(_svg_icon(_SVG_LINE_TOOL, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Line (Ctrl = snap 45°, Alt = from center, Shift = move)")
            elif n == "Arrow":
                b.setIcon(_svg_icon(_SVG_ARROW_TOOL, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Arrow (Ctrl = snap 45°, Alt = from center, Shift = move)")
            elif n == "Pixelate/Blur":
                b.setIcon(_svg_icon(_SVG_PIXELATE_TOOL, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Pixelate / Blur an area (mode + intensity: ⚙ options or right-click) (Ctrl = square, Alt = from center, Shift = move)")
            elif n == "Smart Eraser":
                b.setIcon(_svg_icon(_SVG_SMART_ERASER_TOOL, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Smart Eraser — click picks the colour under the cursor, drag fills a rectangle with exactly that colour (Ctrl = square, Alt = from center, Shift = move)")
            elif n == "Spotlight":
                b.setIcon(_svg_icon(_SVG_SPOTLIGHT_TOOL, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Spotlight — blur everything OUTSIDE the selected area (intensity: ⚙ options) (Ctrl = square, Alt = from center, Shift = move)")
            elif n == "Eraser":
                b.setIcon(_svg_icon(_SVG_ERASER, 32))
                b.setIconSize(QSize(32, 32))
                b.setToolTip("Eraser")
            else:
                b.setText(i)
            b.clicked.connect(lambda ch, name=n: self.select_tool(name))
            tbar.addWidget(b); self.btns[n] = b

        tbar.addSpacing(8)
        self._build_magnet_button(tbar)

        tbar.addSpacing(8)
        self.btn_undo = QPushButton("↩️")
        self.btn_undo.setFixedSize(40, 40)
        self.btn_undo.setToolTip("Undo (Ctrl+Z)")
        self.btn_undo.setStyleSheet("font-size: 18px; padding: 0px;")
        self.btn_undo.clicked.connect(self.canvas_undo)
        tbar.addWidget(self.btn_undo)

        self.btn_redo = QPushButton("↪️")
        self.btn_redo.setFixedSize(40, 40)
        self.btn_redo.setToolTip("Redo (Ctrl+Y)")
        self.btn_redo.setStyleSheet("font-size: 18px; padding: 0px;")
        self.btn_redo.clicked.connect(self.canvas_redo)
        tbar.addWidget(self.btn_redo)

        tbar.addStretch()
        
        # Rozmiar płótna w trybie Crop: dwa spinboxy (W/H) + punkt odniesienia.
        # Widoczne tylko przy aktywnym narzędziu Crop.
        self.crop_size_box = QWidget()
        _csl = QHBoxLayout(self.crop_size_box)
        _csl.setContentsMargins(0, 0, 0, 0)
        _csl.setSpacing(4)
        _csl.addWidget(QLabel("W:"))
        self.crop_w_spin = QSpinBox()
        self.crop_w_spin.setRange(1, 30000)
        self.crop_w_spin.setSuffix(" px")
        self.crop_w_spin.setKeyboardTracking(False)   # wpisana wartość działa po Enter / utracie fokusu
        self.crop_w_spin.setToolTip("Canvas width (Crop)")
        self.crop_w_spin.setStyleSheet(_visible_spin_style())
        _csl.addWidget(self.crop_w_spin)
        _csl.addWidget(QLabel("H:"))
        self.crop_h_spin = QSpinBox()
        self.crop_h_spin.setRange(1, 30000)
        self.crop_h_spin.setSuffix(" px")
        self.crop_h_spin.setKeyboardTracking(False)
        self.crop_h_spin.setToolTip("Canvas height (Crop)")
        self.crop_h_spin.setStyleSheet(_visible_spin_style())
        _csl.addWidget(self.crop_h_spin)
        self.crop_anchor_combo = QComboBox()
        for _lbl in ("Top-left corner", "Top-right corner", "Bottom-left corner",
                     "Bottom-right corner", "Center"):
            self.crop_anchor_combo.addItem(_lbl)
        self.crop_anchor_combo.setCurrentIndex(0)
        self.crop_anchor_combo.setToolTip(
            "Anchor point on the image — the selection of the chosen W×H is placed there")
        self.crop_anchor_combo.setStyleSheet(_visible_combo_style())
        _csl.addWidget(self.crop_anchor_combo)
        self.crop_w_spin.valueChanged.connect(self._crop_apply_spins)
        self.crop_h_spin.valueChanged.connect(self._crop_apply_spins)
        self.crop_anchor_combo.currentIndexChanged.connect(self._crop_apply_spins)
        self._crop_spin_updating = False
        self.crop_size_box.hide()

        # Dedykowany przycisk zatwierdzenia przycięcia (widoczny tylko w trybie Crop)
        self.btn_apply_crop = QPushButton("✂️ Apply Crop")
        self.btn_apply_crop.setStyleSheet("background: #e74c3c; color: white; font-weight: bold; padding: 5px 10px; font-size: 14px;")
        self.btn_apply_crop.clicked.connect(self.apply_crop_action)
        self.btn_apply_crop.hide()
        tbar.addWidget(self.btn_apply_crop)

        # Save Buttons
        # Dodatkowe narzędzia (Import)
        self.btn_import = QPushButton("🖼️ Import")
        self.btn_import.setStyleSheet("background: #8e44ad; color: white; font-weight: bold; padding: 5px 10px;")
        self.btn_import.clicked.connect(self.import_image)
        tbar.addWidget(self.btn_import)

        # Import obrazka bezpośrednio ze schowka systemowego na canvas
        self.btn_import_clipboard = QPushButton("🖼️ Import from📋")
        self.btn_import_clipboard.setToolTip("Import image from clipboard onto the canvas")
        self.btn_import_clipboard.setStyleSheet("background: #8e44ad; color: white; font-weight: bold; padding: 5px 10px;")
        self.btn_import_clipboard.clicked.connect(self.import_from_clipboard)
        tbar.addWidget(self.btn_import_clipboard)

        # Save Buttons
        btn_save = QPushButton("💾 Save")
        btn_save.clicked.connect(self.save_default)
        btn_save_as = QPushButton("💾 Save As..."); 
        btn_save_as.clicked.connect(self.save_as)
        
        self.btn_copy = QPushButton("🖼️ to clipboard")
        self.btn_copy.clicked.connect(self.copy_to_clipboard)
        tbar.addWidget(self.btn_copy)
        
        btn_save.setStyleSheet("background: #27ae60; color: white; font-weight: bold; padding: 5px 10px;")
        btn_save_as.setStyleSheet("background: #2980b9; color: white; font-weight: bold; padding: 5px 10px;")
        tbar.addWidget(btn_save)
        tbar.addWidget(btn_save_as)
        layout.addLayout(tbar)
        
        # Row 2: Props
        pbar = QHBoxLayout()
        # Tool options button — same palette + wrench icon as the Capture Region
        # toolbar; opens the options window of the selected object / active tool.
        self.btn_c = QPushButton()
        self.btn_c.setObjectName("colorPickerBtn")
        self.btn_c.setIcon(_svg_icon(_SVG_COLOR_TOOLS, 104, 48))
        self.btn_c.setIconSize(QSize(46, 22))
        self.btn_c.setFixedSize(64, 36)
        self.btn_c.setToolTip("Tool options — colours, width, … "
                              "(edits the selected object, or the active tool's defaults)")
        self.btn_c.clicked.connect(self.pick_color)
        pbar.addWidget(self.btn_c)

        # Swatch mirroring the colour(s) that window edits
        self.color_swatch = _ColorSwatch()
        pbar.addWidget(self.color_swatch)
        
        self.btn_hc = QPushButton("Text Highlight")
        self.btn_hc.clicked.connect(self.pick_highlight_color)
        self.btn_hc.hide()
        pbar.addWidget(self.btn_hc)
        
        self.size_label = QLabel("Size:")
        pbar.addWidget(self.size_label)

        self.spin = QSpinBox(); self.spin.setRange(1, 200); self.spin.setValue(5)
        self.spin.setToolTip("Font size for text tools / Stroke width for shape tools")
        self.spin.valueChanged.connect(self._on_size_spin_changed)
        pbar.addWidget(self.spin)

        self.fill = QCheckBox("Fill Shape"); self.fill.toggled.connect(self.update_live_props)
        pbar.addWidget(self.fill)
        pbar.addSpacing(12)
        pbar.addWidget(self.crop_size_box)   # panel rozmiaru Crop (drugi rząd)
        pbar.addStretch()
        layout.addLayout(pbar)

        layout.addWidget(self.canvas)
        self.canvas.scene.selectionChanged.connect(self._sync_spin_from_selection)
        self.showMaximized()

        # Fit image to fill the canvas view on startup (after window is fully rendered)
        def _fit_on_open():
            bg = self.canvas.bg_item.sceneBoundingRect()
            self.canvas.fitInView(bg, Qt.AspectRatioMode.KeepAspectRatio)
            self.canvas.centerOn(self.canvas.bg_item)

        QTimer.singleShot(0, _fit_on_open)
        
        self.select_tool("Select")

        # Register keyboard shortcuts explicitly for PySide6 compatibility.
        # In PySide6 QShortcut the third constructor argument is NOT a callback —
        # use .activated.connect() instead.
        def _sc(key, fn):
            s = QShortcut(QKeySequence(key), self)
            s.activated.connect(fn)
            return s
        _sc("Ctrl+Z",       self.canvas_undo)
        _sc("Ctrl+Y",       self.canvas_redo)
        _sc("Ctrl+Shift+Z", self.canvas_redo)
        _sc("Ctrl+S",       self.save_default)
        _sc("Delete",       self._delete_selected)
        _sc("Ctrl+D",       self._duplicate_selected)
        _sc("Ctrl+A",       self._select_all)

        self._update_undo_redo_buttons()

    def _build_magnet_button(self, tbar):
        """Magnet button + a checklist popup that appears on HOVER.

        The popup has a master checkbox ("Magnet enabled") and one checkbox
        per snap option. Clicking the button still toggles the magnet too;
        the button and the master checkbox always stay in sync. Snapping is
        enabled by default."""
        class _HoverButton(QPushButton):
            hovered = Signal()
            def enterEvent(self, e):
                self.hovered.emit()
                super().enterEvent(e)

        self.btn_magnet = _HoverButton("🧲")
        self.btn_magnet.setCheckable(True)
        self.btn_magnet.setChecked(self.canvas.snap_enabled)
        self.btn_magnet.setFixedSize(40, 40)
        self.btn_magnet.setToolTip("Snapping - hover for options, click to toggle on/off")
        self.btn_magnet.setStyleSheet("""
            QPushButton {
                font-size: 20px;
                padding: 0px;
                margin: 0px;
                border: 1px solid #ccc;
                border-radius: 4px;
            }
            QPushButton:checked {
                background-color: #3498db;
                color: white;
            }
        """)
        tbar.addWidget(self.btn_magnet)

        # ── Hover popup (plain tool window: no mouse grab, so enter/leave
        #    tracking works; closed by a cursor-position poll below) ──────────
        self.snap_popup = QFrame(self, Qt.WindowType.Tool |
                                       Qt.WindowType.FramelessWindowHint |
                                       Qt.WindowType.WindowStaysOnTopHint)
        self.snap_popup.setObjectName("snapPopup")
        self.snap_popup.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.snap_popup.setStyleSheet(
            "#snapPopup { background: palette(window); border: 1px solid palette(mid);"
            " border-radius: 6px; }")
        vbox = QVBoxLayout(self.snap_popup)
        vbox.setContentsMargins(10, 8, 10, 8)
        vbox.setSpacing(5)

        self._snap_master = QCheckBox("Magnet enabled")
        f = self._snap_master.font(); f.setBold(True); self._snap_master.setFont(f)
        self._snap_master.setChecked(self.canvas.snap_enabled)
        self._snap_master.toggled.connect(self._set_snap_enabled)
        vbox.addWidget(self._snap_master)

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        vbox.addWidget(sep)

        self._snap_checks = {}
        options = [
            ('half',    "Snap to canvas half (horizontal & vertical)"),
            ('images',  "Snap to other images"),
            ('corners', "Snap to corners"),
            ('scaling', "Snap while resizing objects"),
        ]
        for key, label in options:
            cb = QCheckBox(label)
            cb.setChecked(self.canvas.snap_options.get(key, True))
            cb.setEnabled(self.canvas.snap_enabled)
            cb.toggled.connect(
                lambda state, k=key: self.canvas.snap_options.__setitem__(k, bool(state)))
            vbox.addWidget(cb)
            self._snap_checks[key] = cb

        self._snap_leave_ticks = 0
        self._snap_poll = QTimer(self)
        self._snap_poll.setInterval(60)
        self._snap_poll.timeout.connect(self._snap_hover_check)

        self.btn_magnet.hovered.connect(self._show_snap_popup)
        self.btn_magnet.clicked.connect(self._set_snap_enabled)

    def _set_snap_enabled(self, on):
        """Single place that switches the magnet; keeps button, master
        checkbox, option checkboxes and the canvas in sync."""
        on = bool(on)
        self.canvas.snap_enabled = on
        if self.btn_magnet.isChecked() != on:
            self.btn_magnet.setChecked(on)
        if self._snap_master.isChecked() != on:
            self._snap_master.blockSignals(True)
            self._snap_master.setChecked(on)
            self._snap_master.blockSignals(False)
        for cb in self._snap_checks.values():
            cb.setEnabled(on)

    def _show_snap_popup(self):
        if self.snap_popup.isVisible():
            return
        self.snap_popup.adjustSize()
        pos = self.btn_magnet.mapToGlobal(QPoint(0, self.btn_magnet.height() - 1))
        scr = self.btn_magnet.screen()
        if scr is not None:
            sg = scr.availableGeometry()
            pos.setX(max(sg.left(), min(pos.x(), sg.right() - self.snap_popup.width())))
            pos.setY(min(pos.y(), sg.bottom() - self.snap_popup.height()))
        self.snap_popup.move(pos)
        self.snap_popup.show()
        self.snap_popup.raise_()
        self._snap_leave_ticks = 0
        self._snap_poll.start()

    def _snap_hover_check(self):
        """Hide the popup once the cursor has left both the button and the
        popup (small grace area + 2 ticks, so crossing the gap doesn't close it)."""
        if not self.snap_popup.isVisible():
            self._snap_poll.stop()
            return
        cur = QCursor.pos()
        btn_rect = QRect(self.btn_magnet.mapToGlobal(QPoint(0, 0)), self.btn_magnet.size())
        # Sprawdzamy OSOBNO przycisk i okienko (+ 2 px luzu). Wcześniejsze
        # united() tworzyło prostokąt obejmujący oba naraz, więc obszar obok
        # przycisku (reszta paska narzędzi nad okienkiem) też liczył się jako
        # "wewnątrz" i okienko nie znikało.
        inside = (btn_rect.adjusted(-2, -2, 2, 2).contains(cur) or
                  self.snap_popup.geometry().adjusted(-2, -2, 2, 2).contains(cur))
        if inside:
            self._snap_leave_ticks = 0
            return
        self._snap_leave_ticks += 1
        if self._snap_leave_ticks >= 2:      # ~120 ms zwłoki
            self.snap_popup.hide()
            self._snap_poll.stop()

    def select_tool(self, name):
        self.canvas.current_tool = name
        for n, b in self.btns.items(): b.setChecked(n == name)

        # Rubber-band marquee selection only makes sense for the Select tool —
        # everything else (drawing, crop, eraser...) handles its own dragging.
        self.canvas.setDragMode(
            QGraphicsView.DragMode.RubberBandDrag if name == "Select"
            else QGraphicsView.DragMode.NoDrag)

        # Text Highlight button removed — highlight is managed via the unified text dialog
        self.btn_hc.hide()

        # Size spinner, Fill checkbox and colour swatch all follow the newly
        # selected tool's OWN settings (nothing leaks over from the previous tool).
        _k = _EDITOR_TOOL_KEYS.get(name)
        if _k:
            self._last_draw_key = _k
        self._refresh_tool_ui()

        # Zarządzanie widocznością i cyklem życia nakładki Crop
        if name == "Crop":
            self.btn_apply_crop.show()
            self.canvas.scene.clearSelection()

            bg_rect = QRectF(self.canvas.bg_pixmap.rect())

            # NOTE: sceneRect used to be hard-locked to bg_rect here ("Ustaw
            # rozmiar sceny na twardo, aby odpowiadał wymiarom tła"). That
            # shrinks the scrollable area down to exactly the image size, so
            # QGraphicsView has nothing left to pan to — this is what made
            # middle-mouse-button panning stop working while the Crop tool
            # was active. The visual canvas-bounds mask is drawn
            # independently in drawBackground/drawForeground and doesn't
            # depend on sceneRect at all, so keep the same large free-pan
            # rect used by every other tool instead.
            self.canvas.scene.setSceneRect(
                bg_rect.center().x() - 50000, bg_rect.center().y() - 50000, 100000, 100000)

            # Utwórz ramkę kadrującą na pełnym obszarze obrazu
            if not self.canvas.crop_item:
                self.canvas.crop_item = CropOverlayItem(bg_rect)
                self.canvas.scene.addItem(self.canvas.crop_item)
            self.canvas.crop_item.setSelected(True)
            self.canvas.crop_item.show()
            self.canvas.crop_item.rect_changed_cb = self._crop_sync_spins
            self.crop_size_box.show()
            self._crop_sync_spins()
        else:
            self.btn_apply_crop.hide()
            self.crop_size_box.hide()
            if self.canvas.crop_item:
                self.canvas.crop_item.rect_changed_cb = None
                self.canvas.scene.removeItem(self.canvas.crop_item)
                self.canvas.crop_item = None
            
            # Restore massive sceneRect for free panning
            bg_rect = QRectF(self.canvas.bg_pixmap.rect())
            self.canvas.scene.setSceneRect(bg_rect.center().x() - 50000, bg_rect.center().y() - 50000, 100000, 100000)

    def _crop_sync_spins(self):
        """Zaznaczenie Crop -> spinboxy (wywoływane przy każdej zmianie ramki)."""
        item = getattr(self.canvas, 'crop_item', None)
        if item is None or self._crop_spin_updating:
            return
        r = item.rect().normalized()
        w = max(1, int(round(r.right())) - int(round(r.left())))
        h = max(1, int(round(r.bottom())) - int(round(r.top())))
        self._crop_spin_updating = True
        try:
            for spin, val in ((self.crop_w_spin, w), (self.crop_h_spin, h)):
                if spin.value() != val:
                    spin.blockSignals(True)
                    spin.setValue(val)
                    spin.blockSignals(False)
        finally:
            self._crop_spin_updating = False

    def _crop_apply_spins(self, *_):
        """Spinboxes / anchor -> Crop selection.

        The anchor is a point of the IMAGE (like Photoshop's Canvas Size):
        the W×H selection is placed so that the same point of the selection
        sits on that point of the image (top-left corners together, centres
        together, ...). Larger than the image = canvas gets expanded from
        that anchor, smaller = cropped towards it."""
        item = getattr(self.canvas, 'crop_item', None)
        if item is None or self._crop_spin_updating:
            return
        bg = self.canvas.bg_item.sceneBoundingRect()
        bl, bt = int(round(bg.left())), int(round(bg.top()))
        br, bb = int(round(bg.right())), int(round(bg.bottom()))
        w, h = self.crop_w_spin.value(), self.crop_h_spin.value()
        a = self.crop_anchor_combo.currentIndex()
        if a == 0:      # top-left
            x, y = bl, bt
        elif a == 1:    # top-right
            x, y = br - w, bt
        elif a == 2:    # bottom-left
            x, y = bl, bb - h
        elif a == 3:    # bottom-right
            x, y = br - w, bb - h
        else:           # center
            x = int(round((bl + br) / 2.0 - w / 2.0))
            y = int(round((bt + bb) / 2.0 - h / 2.0))
        self._crop_spin_updating = True
        try:
            item.prepareGeometryChange()
            item.setRect(QRectF(x, y, w, h))
        finally:
            self._crop_spin_updating = False
        item.update()
        self.canvas.viewport().update()

    def apply_crop_action(self):
        if not self.canvas.crop_item:
            return

        crop_rect = self.canvas.crop_item.rect()

        # Snap to whole pixels. The overlay rect comes from free-form mouse
        # dragging and can end up with fractional (sub-pixel) coordinates.
        # Rounding left/top/right/bottom independently (instead of e.g.
        # rounding width separately from position) keeps both edges pixel-
        # aligned with the source pixmap and with bg_item's future position,
        # so this can't drift into a 1px uncropped sliver on later crops.
        _l = round(crop_rect.left())
        _t = round(crop_rect.top())
        _r = round(crop_rect.right())
        _b = round(crop_rect.bottom())
        crop_rect = QRectF(_l, _t, _r - _l, _b - _t)

        # ── Annotation mode: save the crop region with annotations, don't crop the canvas ──
        if self._annotation_mode:
            self.canvas.crop_item.rect_changed_cb = None
            self.canvas.scene.removeItem(self.canvas.crop_item)
            self.canvas.crop_item = None
            self.btn_apply_crop.hide()
            self.crop_size_box.hide()
            self._finish_annotated_capture(crop_rect)
            return

        # ── Normal editor mode: the dashed selection IS the new image
        # boundary — always, exactly. Whether it's smaller than the current
        # image on a side (crop), larger (expand), or smaller on one side
        # and larger on another *at the same time*, the result must match
        # the drawn rectangle precisely — no union/approximation.
        #
        # This replaces the old two-branch logic, which detected "expand"
        # via bg_rect.contains(crop_rect) and then took
        # bg_rect.united(crop_rect) as the new bounds. united() keeps
        # whichever of the two rects is bigger on each side — so a
        # selection that shrank the left edge while growing the right edge
        # never actually cropped the left side at all (union keeps the
        # old, larger extent), producing exactly the "still not properly
        # cropped" behaviour that was reported.
        #
        # Instead: build a new canvas that is exactly crop_rect's size, and
        # paint the old image into it at the correct offset. QPainter clips
        # anything drawn outside the target pixmap automatically (= crop),
        # and any area not covered by the old image is left transparent
        # (= expand) — one code path, exact result, both directions at once.
        bg_rect = self.canvas.bg_item.sceneBoundingRect()
        new_rect = crop_rect

        new_w = int(round(new_rect.width()))
        new_h = int(round(new_rect.height()))
        if new_w < 1 or new_h < 1:
            return  # degenerate selection — nothing to apply

        self.canvas.push_undo()

        # Offset: where the old image's top-left lands inside the new canvas
        dx = bg_rect.x() - new_rect.x()
        dy = bg_rect.y() - new_rect.y()

        new_pixmap = QPixmap(new_w, new_h)
        new_pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(new_pixmap)
        painter.drawPixmap(round(dx), round(dy), self.canvas.bg_pixmap)
        painter.end()

        self.canvas.bg_pixmap = new_pixmap
        self.canvas.bg_item.setPixmap(new_pixmap)
        self.canvas.bg_item.setPos(new_rect.topLeft())

        # Shift all annotations / floating layers to match the new origin
        for item in self.canvas.scene.items():
            if item != self.canvas.bg_item and item != self.canvas.crop_item:
                item.setPos(item.pos().x() + dx, item.pos().y() + dy)

        # Remove the crop overlay
        self.canvas.crop_item.rect_changed_cb = None
        self.canvas.scene.removeItem(self.canvas.crop_item)
        self.canvas.crop_item = None
        self.btn_apply_crop.hide()
        self.crop_size_box.hide()

        # Mark as dirty and return to Select tool
        self.canvas.is_dirty = True
        self.select_tool("Select")

    # ── Tool options ─────────────────────────────────────────────────────────
    # One options window for every tool (colour tabs + embedded colour panel).
    # Opened by the ⚙ button, by double-click and by the context menu; always
    # edits either the selected object or — with nothing selected — the
    # remembered defaults of the active tool.
    _STROKE_KEYS = ('rect', 'circle', 'line', 'arrow', 'freehand')

    def _tool_key(self):
        return _EDITOR_TOOL_KEYS.get(self.canvas.current_tool)

    def _active_key(self):
        """Tool whose options apply when nothing is selected."""
        return self._tool_key() or self._last_draw_key

    def _selected_editable_item(self):
        for it in self.canvas.scene.selectedItems():
            if _prefs_key_for_item(it):
                return it
        return None

    def _refresh_tool_ui(self):
        """Single place that keeps the Size spinner, Fill checkbox and colour
        swatch in sync with what is being edited: the selected object if
        there is one, otherwise the active tool's own remembered settings."""
        cv = self.canvas
        item = self._selected_editable_item()
        key = _prefs_key_for_item(item) if item is not None else self._active_key()

        colors = (_item_swatch_colors(key, item) if item is not None
                  else _prefs_swatch_colors(key, cv.prefs))
        self.color_swatch.set_colors(colors or [QColor(128, 128, 128)])

        # Size: font size for Text, line width for stroke tools, else n/a
        value = None
        if key == 'text':
            value = item.font().pointSize() if item is not None else cv.prefs.get('text', 'size')
        elif key in self._STROKE_KEYS:
            value = item.pen().width() if item is not None else cv.prefs.get(key, 'width')
        self.spin.blockSignals(True)
        if value is not None and value > 0:
            self.spin.setValue(int(value))
        self.spin.setEnabled(value is not None)
        self.spin.blockSignals(False)
        # Size is only shown when the active tool / selected object uses it
        _show_size = value is not None and (item is not None or self._tool_key() is not None)
        self.spin.setVisible(_show_size)
        self.size_label.setVisible(_show_size)

        # Fill: only for rectangles / ellipses (selected, or their own tool active)
        show_fill = key in ('rect', 'circle') and (
            item is not None or self._tool_key() in ('rect', 'circle'))
        if show_fill:
            filled = _item_is_filled(item) if item is not None else bool(cv.prefs.get(key, 'fill'))
            self.fill.blockSignals(True)
            self.fill.setChecked(filled)
            self.fill.blockSignals(False)
            self.fill.show()
        else:
            self.fill.hide()

    def pick_color(self):
        """⚙ button."""
        item = self._selected_editable_item()
        if item is not None:
            self._edit_item(item)
        else:
            self._open_defaults_dialog(self._active_key())

    @staticmethod
    def _run_options_dialog(dlg):
        dlg.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
        return dlg.exec()

    def _open_defaults_dialog(self, key):
        dlg = _build_options_dialog(key, self, self.canvas.prefs, allow_fill=True)
        if dlg is None:
            return
        if self._run_options_dialog(dlg) == QDialog.DialogCode.Accepted:
            _store_dialog_in_prefs(key, dlg, self.canvas.prefs, allow_fill=True)
        self._refresh_tool_ui()

    def _edit_item(self, item) -> bool:
        """Options window for *item* with live preview. On OK the values are
        applied (one undo step) and remembered as that tool's defaults.
        Returns True if a dialog was shown."""
        key = _prefs_key_for_item(item)
        if key is None:
            return False
        cv = self.canvas
        dlg = _build_options_dialog(key, self, cv.prefs, item=item, allow_fill=True)
        if dlg is None:
            return False
        if self._run_options_dialog(dlg) == QDialog.DialogCode.Accepted:
            dlg.restore_original()          # undo snapshot = state before the edit
            if key in ('bubble', 'text') and not dlg.edit.toPlainText().strip():
                if key == 'text':           # emptied text annotation = delete it
                    cv.push_undo()
                    cv.scene.removeItem(item)
                    cv.is_dirty = True
            else:
                cv.push_undo()
                _commit_item_dialog(key, dlg, item, allow_fill=True)
                _store_dialog_in_prefs(key, dlg, cv.prefs, allow_fill=True)
                cv.is_dirty = True
        self._refresh_tool_ui()
        return True

    def _edit_text_item(self, item):
        """Kept for callers that still use the old name."""
        self._edit_item(item)

    def update_live_props(self, *_):
        """'Fill Shape' checkbox: fills/unfills selected rectangles & ellipses
        and remembers the choice for the tool(s) concerned."""
        cv = self.canvas
        on = self.fill.isChecked()
        touched = False
        for it in cv.scene.selectedItems():
            k = _prefs_key_for_item(it)
            if k in ('rect', 'circle'):
                fc = _item_fill_color(it)            # remember before changing
                it._fill_color = fc
                it.setBrush(QBrush(fc) if on else QBrush(Qt.GlobalColor.transparent))
                it.update()
                cv.prefs.set(k, 'fill', on)
                cv.is_dirty = True
                touched = True
        if not touched:
            k = self._tool_key()
            if k in ('rect', 'circle'):
                cv.prefs.set(k, 'fill', on)

    def _on_size_spin_changed(self, value):
        """Size spinner: live-updates the selected objects (width / font size)
        and remembers the value for each of those tools — or, with nothing
        selected, for the active tool."""
        cv = self.canvas
        value = max(1, int(value))
        items = [i for i in cv.scene.selectedItems() if _prefs_key_for_item(i)]
        for it in items:
            k = _prefs_key_for_item(it)
            if k == 'text':
                f = it.font(); f.setPointSize(value); it.setFont(f)
                cv.prefs.set('text', 'size', value)
            elif k in self._STROKE_KEYS:
                pen = it.pen(); pen.setWidth(value); it.setPen(pen)
                if hasattr(it, 'prepareGeometryChange'):
                    it.prepareGeometryChange()
                it.update()
                cv.prefs.set(k, 'width', value)
            else:
                continue
            cv.is_dirty = True
        if not items:
            k = self._active_key()
            if k == 'text':
                cv.prefs.set('text', 'size', value)
            elif k in self._STROKE_KEYS:
                cv.prefs.set(k, 'width', value)

    def _sync_spin_from_selection(self):
        """Selection changed → Size / Fill / swatch show the selected object."""
        self._refresh_tool_ui()

    def pick_highlight_color(self):
        """Legacy (button is hidden): highlight colour of the Text tool."""
        init_col = self.canvas.prefs.get('text', 'hl')
        if init_col.alpha() == 0:
            init_col.setAlpha(180)
        c = _show_color_dialog(init_col, self, alpha=True)
        if c is not None and c.isValid():
            self.canvas.prefs.set('text', 'hl', c)
            for item in self.canvas.scene.selectedItems():
                if isinstance(item, HighlightTextItem):
                    item.highlight_color = c
                    item.update()
            self.canvas.is_dirty = True
            self._refresh_tool_ui()

    def import_image(self):
        from PySide6.QtWidgets import QFileDialog
        from PySide6.QtGui import QPixmap
        
        # Używa wbudowanej zmiennej z folderem Screenshotów jako ścieżki startowej
        path, _ = QFileDialog.getOpenFileName(self, "Import Image", self.default_dir, "Images (*.png *.jpg *.jpeg *.bmp *.webp)")
        if path:
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                # Używamy nowej, skalowalnej klasy opartej o QGraphicsRectItem
                item = ResizablePixmapItem(pixmap)
                
                # Wyśrodkowanie na środku aktualnego widoku ekranu
                view_center = self.canvas.mapToScene(self.canvas.viewport().rect().center())
                item.setPos(view_center - item.boundingRect().center())
                
                self.canvas.push_undo()
                self.canvas.scene.addItem(item)
                self.canvas.is_dirty = True
                self.select_tool("Select")

    def import_from_clipboard(self):
        """Import an image currently held in the system clipboard onto the canvas
        as a new floating, resizable layer (mirrors import_image, but reads
        from QApplication.clipboard() instead of a file dialog)."""
        cb = QApplication.clipboard()

        # QClipboard exposes images two ways depending on platform/source
        # (screenshot tools usually populate .image(), some apps only set
        # .pixmap()) — try both before giving up.
        img = cb.image()
        if not img.isNull():
            pixmap = QPixmap.fromImage(img)
        else:
            pixmap = cb.pixmap()

        if pixmap is None or pixmap.isNull():
            QMessageBox.warning(self, "Clipboard Empty", "No image found in clipboard!")
            return

        item = ResizablePixmapItem(pixmap)

        # Wyśrodkowanie na środku aktualnego widoku ekranu (jak w import_image)
        view_center = self.canvas.mapToScene(self.canvas.viewport().rect().center())
        item.setPos(view_center - item.boundingRect().center())

        self.canvas.push_undo()
        self.canvas.scene.addItem(item)
        self.canvas.is_dirty = True
        self.select_tool("Select")

    def _delete_selected(self):
        """Delete selected items (keyboard shortcut helper)."""
        to_remove = [item for item in self.canvas.scene.selectedItems()
                     if item not in (self.canvas.bg_item, getattr(self.canvas, 'crop_item', None))]
        if to_remove:
            self.canvas.push_undo()
        for item in to_remove:
            self.canvas.scene.removeItem(item)
            self.canvas.is_dirty = True

    def _duplicate_selected(self):
        """Duplicate selected items (keyboard shortcut helper)."""
        if hasattr(self.canvas, '_duplicate_selected_at_cursor'):
            self.canvas._duplicate_selected_at_cursor()

    def _select_all(self):
        """Select all non-background items (keyboard shortcut helper)."""
        for item in self.canvas.scene.items():
            if item not in (self.canvas.bg_item, getattr(self.canvas, 'crop_item', None)):
                item.setSelected(True)

    def canvas_undo(self):
        """Undo last action (keyboard shortcut helper)."""
        if hasattr(self.canvas, 'undo'):
            self.canvas.undo()

    def canvas_redo(self):
        """Redo last undone action (keyboard shortcut helper)."""
        if hasattr(self.canvas, 'redo'):
            self.canvas.redo()

    def _update_undo_redo_buttons(self):
        """Enable/disable the toolbar Undo/Redo buttons to match the
        canvas's history. Called by EditorCanvas whenever its undo/redo
        stacks change (push, undo, redo)."""
        if hasattr(self, 'btn_undo'):
            self.btn_undo.setEnabled(self.canvas.can_undo())
        if hasattr(self, 'btn_redo'):
            self.btn_redo.setEnabled(self.canvas.can_redo())

    def save_default(self):
        img = self.render_scene()
        self.save_callback(img)
        self.saved = True
        self.close()
    
    def copy_to_clipboard(self):
        try:
            # Re-use your existing render_scene() logic which safely bounds
            # the rendering to the actual image, ignoring the infinite canvas.
            img = self.render_scene()
            pixmap = QPixmap.fromImage(img)
            QApplication.clipboard().setPixmap(pixmap)
            QMessageBox.information(self, "Success", "Image copied to clipboard!")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to copy image: {e}")


    
    def save_as(self):
        import os
        from datetime import datetime
        default_path = os.path.join(self.default_dir, f"edited_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.png")
        path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_path, "PNG (*.png);;JPG (*.jpg)")
        if path:
            img = self.render_scene()
            img.save(path)
            self.saved = True
            self.close()

    def _capture_annotated_region(self):
        """
        In annotation mode: let the user draw a Crop rectangle, then
        composite the visible annotations over that region of the original
        full-screen grab and save it.
        """
        # Switch to Crop tool so the user can draw the selection rectangle
        self.select_tool("Crop")
        QMessageBox.information(
            self, "Capture Region",
            "Draw a crop rectangle on the canvas to mark the region you want to capture.\n"
            "Then click  ✂️ Apply Crop  — the region will be saved with annotations.")

    def _finish_annotated_capture(self, crop_rect_scene: QRectF):
        """
        Called after the user confirms the crop rectangle.
        Renders the annotated area and saves it via save_callback.
        """
        self.canvas.scene.clearSelection()
        img = QImage(crop_rect_scene.size().toSize(), QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.canvas.scene.render(p,
                                 target=QRectF(img.rect()),
                                 source=crop_rect_scene,
                                 aspectRatioMode=Qt.AspectRatioMode.IgnoreAspectRatio)
        p.end()
        self.save_callback(img)
        self.saved = True
        self.close()

    def render_scene(self):
        """Render the scene cropped exactly to the background image bounds."""
        self.canvas.scene.clearSelection()
        bg_rect = self.canvas.bg_item.sceneBoundingRect()
        img = QImage(bg_rect.size().toSize(), QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.canvas.scene.render(p,
                                 target=QRectF(img.rect()),
                                 source=bg_rect,
                                 aspectRatioMode=Qt.AspectRatioMode.IgnoreAspectRatio)
        p.end()
        return img

    def closeEvent(self, event):
        if self.canvas.is_dirty and not self.saved:
            res = QMessageBox.warning(self, "Unsaved Changes", "Quit without saving?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if res == QMessageBox.StandardButton.Yes: event.accept()
            else: event.ignore()
        else: event.accept()



# ─────────────────────────────────────────────
#  OCR / QR TOOLBOX DIALOG
# ─────────────────────────────────────────────




# ─────────────────────────────────────────────
#  STYLESHEET (motyw z PyshareX)
# ─────────────────────────────────────────────

def _css_with_menubar_font(css: str, font=None) -> str:
    """Pin the menu-bar font size in every item state.

    Once ``QMenuBar::item:selected`` is styled, Qt draws the hovered item with the
    stylesheet font (13px from the QWidget rule) while the other items keep the platform's
    menu-bar font, so the hovered title shrinks. Giving all states the platform menu-bar
    size (read from the style, not hard-coded) keeps the text identical on hover."""
    f = font if font is not None else QApplication.font("QMenuBar")
    if f.pointSizeF() > 0:
        size = f"{f.pointSizeF():g}pt"
    elif f.pixelSize() > 0:
        size = f"{f.pixelSize()}px"
    else:
        size = "9pt"
    return css.replace("__MBFONT__", size)


CSS = """
QWidget { background:#1e1e2e; color:#cdd6f4;
    font-family:'Segoe UI','Ubuntu',sans-serif; font-size:13px; }
QMainWindow { background:#1e1e2e; }
QMenuBar { background:#181825; color:#cdd6f4; border-bottom:1px solid #313244; padding:2px;
    font-size:__MBFONT__; }
QMenuBar::item { font-size:__MBFONT__; }
QMenuBar::item:selected { background:#313244; border-radius:4px; font-size:__MBFONT__; }
QMenu { background:#181825; color:#cdd6f4; border:1px solid #313244; padding:4px; }
QMenu::item { padding:6px 24px 6px 12px; border-radius:4px; }
QMenu::item:selected { background:#313244; }
QMenu::separator { height:1px; background:#313244; margin:4px 8px; }
QPushButton { background:#313244; color:#cdd6f4; border:1px solid #45475a;
    border-radius:6px; padding:5px 14px; min-height:28px; }
QPushButton:hover  { background:#45475a; border-color:#585b70; }
QPushButton:pressed { background:#585b70; }
QPushButton#cap_btn { background:#89b4fa; color:#1e1e2e; font-weight:bold; border:none; }
QPushButton#cap_btn:hover { background:#b4befe; }
QPushButton#rec_btn { background:#f38ba8; color:#1e1e2e; font-weight:bold; border:none; }
QPushButton#rec_btn:hover { background:#eba0ac; }
QPushButton#rec_btn[rec="1"] { background:#a6e3a1; color:#1e1e2e; }
QTableWidget { background:#181825; gridline-color:#313244; border:none;
    selection-background-color:#313244; border-radius:8px; }
QTableWidget::item { padding:6px 10px; border-bottom:1px solid #2a2a3e; }
QTableWidget::item:selected { background:#313244; color:#89b4fa; }
QHeaderView::section { background:#181825; color:#7f849c; border:none;
    border-bottom:2px solid #313244; padding:8px 10px;
    font-weight:bold; font-size:11px; text-transform:uppercase; }
QGroupBox { border:1px solid #313244; border-radius:8px; margin-top:8px;
    padding-top:8px; font-weight:bold; color:#89b4fa; }
QGroupBox::title { subcontrol-origin:margin; left:10px; padding:0 4px; }
QLineEdit, QKeySequenceEdit { background:#181825; border:1px solid #45475a;
    border-radius:6px; padding:6px 10px; color:#cdd6f4; }
QLineEdit:focus, QKeySequenceEdit:focus { border-color:#89b4fa; }
QComboBox { background:#181825; border:1px solid #45475a; border-radius:6px;
    padding:5px 10px; color:#cdd6f4; min-width:80px; }
QComboBox::drop-down { border:none; }
QComboBox QAbstractItemView { background:#181825; border:1px solid #45475a;
    selection-background-color:#313244; }

QCheckBox::indicator { width:16px; height:16px; border-radius:4px;
    border:1px solid #45475a; background:#181825; }
QCheckBox::indicator:checked { background:#89b4fa; border-color:#89b4fa; }
QTabWidget::pane { border:1px solid #313244; border-radius:8px; background:#181825; }
QTabBar::tab { background:#181825; color:#7f849c; border:none;
    padding:8px 18px; border-radius:6px; margin-right:2px; }
QTabBar::tab:selected { background:#313244; color:#cdd6f4; }
QTabBar::tab:hover:!selected { background:#252535; }
QListWidget { background:#181825; border:none; border-radius:8px; outline:none; }
QListWidget::item { padding:5px 8px; border-radius:4px; }
QListWidget::item:selected { background:#313244; color:#89b4fa; }
QListWidget::item:hover { background:#252535; }
QDialog { background:#1e1e2e; }
QTextEdit { background:#181825; border:1px solid #45475a; border-radius:6px;
    color:#cdd6f4; padding:8px; }
QScrollArea { border:none; }
/* ── Scrollbars ─────────────────── */
QScrollBar:vertical { background:#181825; width:8px; border-radius:4px; margin:0; }
QScrollBar::handle:vertical { background:#45475a; border-radius:4px; min-height:20px; }
QScrollBar::handle:vertical:hover { background:#585b70; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QScrollBar::add-page:vertical,  QScrollBar::sub-page:vertical  { background:none; }
QScrollBar:horizontal { background:#181825; height:8px; border-radius:4px; margin:0; }
QScrollBar::handle:horizontal { background:#45475a; border-radius:4px; min-width:20px; }
QScrollBar::handle:horizontal:hover { background:#585b70; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width:0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background:none; }
QRadioButton {
    spacing: 8px;
    color: #eeeeee;
    background: transparent;
  width: 18px;
    height: 18px;
}

QRadioButton::indicator {
    width: 15px;
    height: 15px;
    border-radius: 9px;
    border: 2px solid #555555;
    background-color: #1a1a1a;
}

QRadioButton::indicator:hover {
    border-color: #00a2ed;
    border-radius: 9px;
}

/* Styl dla zaznaczonego przycisku - większa i wyraźniejsza kropka */
QRadioButton::indicator:checked {
    background-color: #00a2ed; /* Żywy niebieski ShareX */
    border: 2px solid #1f1f1f; /* Ramka w kolorze tła tworzy efekt "wycięcia" */
    image: none;
    width: 14px;
    height: 14px;
    border-radius: 8px;
}

/* Dodatkowa obwódka dla zaznaczonego, żeby bardziej "świecił" */
QRadioButton::indicator:checked:hover {
    border-color: #1f1f1f;
    border-radius: 9px;
    background-color: #33bfff;
  width: 18px;
    height: 18px;
}



/* Gray out disabled SpinBoxes */
QSpinBox:disabled {
    background-color: #2b2b2b;
    color: #555555;
    border: 1px solid #444444;
}

QSpinBox::up-button {
    width: 0px;
} 

QSpinBox::down-button 
{
    width: 0px;
}

QSpinBox { background:#181825; border:1px solid #45475a; border-radius:6px;
    padding:5px 8px; color:#cdd6f4; }

/* Gray out disabled Checkboxes and Labels */
QCheckBox:disabled, QLabel:disabled {
    color: #555555;
}

/* Gray out disabled Sliders */
QSlider::handle:horizontal:disabled {
    background: #444444;
}

/* Gray out disabled Checkboxes and Labels */
QCheckBox:disabled, QLabel:disabled {
    color: #555555;
}

/* Gray out disabled Sliders */
QSlider::handle:horizontal:disabled {
    background: #444444;
}
"""


# ─────────────────────────────────────────────────────────────────────────────
#  STANDALONE APP
# ─────────────────────────────────────────────────────────────────────────────

def _default_save_dir() -> str:
    pics = Path.home() / "Pictures"
    d = (pics if pics.exists() else Path.home()) / "Image Editor"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:
        d = Path.home()
    return str(d)


class ImageEditorApp(QObject):
    """Okno startowe → edytor → (po zamknięciu) znowu okno startowe.
    Anulowanie okna startowego kończy program."""

    def __init__(self, initial_path: str | None = None):
        super().__init__()
        self.save_dir = _default_save_dir()
        self.window = None
        self._initial_path = initial_path

    def start(self):
        if self._initial_path:
            pm = QPixmap(self._initial_path)
            path, self._initial_path = self._initial_path, None
            if not pm.isNull():
                self._open_editor(pm, os.path.dirname(os.path.abspath(path)))
                return
            QMessageBox.warning(None, "Image Editor", f"Nie można otworzyć pliku:\n{path}")
        self._show_start_dialog()

    def _show_start_dialog(self):
        dlg = ImageEditorStartDialog(None, self.save_dir)
        dlg.setWindowIcon(load_app_icon())
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.result_image is not None \
                and not dlg.result_image.isNull():
            self._open_editor(dlg.result_image, self.save_dir)
        else:
            QApplication.quit()

    def _open_editor(self, pixmap: QPixmap, default_dir: str):
        self.window = ImageEditorWindow(pixmap, self._save_image, default_dir)
        self.window.destroyed.connect(self._on_editor_closed)
        self.window.show()

    def _save_image(self, img: QImage):
        """Callback dla przycisku 💾 Save (okno zamyka się zaraz po nim)."""
        name = f"edited_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.png"
        path = os.path.join(self.save_dir, name)
        if img.save(path):
            QMessageBox.information(self.window, "Image Editor", f"Zapisano:\n{path}")
        else:
            QMessageBox.critical(self.window, "Image Editor", f"Nie udało się zapisać:\n{path}")

    def _on_editor_closed(self, *_):
        self.window = None
        QTimer.singleShot(0, self._show_start_dialog)


def main():
    if IS_WINDOWS:
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setApplicationName("Image Editor")
    app.setWindowIcon(load_app_icon())
    app.setQuitOnLastWindowClosed(False)
    # Ten sam motyw co w PyshareX (tam dziedziczony z MainWindow) - tu na całą aplikację,
    # żeby obejmował też okno startowe, edytor i wszystkie dialogi opcji.
    app.setStyleSheet(_css_with_menubar_font(CSS))

    initial = None
    for a in sys.argv[1:]:
        if os.path.isfile(a):
            initial = a
            break

    controller = ImageEditorApp(initial)
    QTimer.singleShot(0, controller.start)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
