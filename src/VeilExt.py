import sys
import os
import re
import time
import json
import traceback
import math
import random
import shutil
import ctypes
import numpy as np
from urllib.parse import urlparse
from pathlib import Path

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLineEdit, QPushButton, QTableWidget, 
                             QTableWidgetItem, QLabel, QTextBrowser, QTextEdit,
                             QHeaderView, QSplitter, QToolBar, QMenu, QStackedWidget, 
                             QSizePolicy, QTabWidget, QFileDialog, QMessageBox, QFrame,
                             QGraphicsDropShadowEffect, QButtonGroup, QRadioButton,
                             QDialog, QFormLayout, QSpinBox, QCheckBox, QComboBox, QColorDialog,
                             QGraphicsOpacityEffect, QSlider, QFontComboBox)
from PyQt6.QtCore import Qt, QUrl, QSettings, pyqtSignal, QThread, QSize, QTimer, QPointF, QRectF, QPropertyAnimation, QEasingCurve, QEvent, QStandardPaths
from PyQt6.QtGui import (QDesktopServices, QFont, QAction, QPixmap, QColor, QCursor, 
                         QPainter, QPainterPath, QLinearGradient, QPen, QBrush, QImage, 
                         QFontDatabase, QIcon)

# --- IMPORTS ---
try: from curl_cffi import requests as cffi_requests
except ImportError: pass
from bs4 import BeautifulSoup
import requests as std_requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from yt_dlp import YoutubeDL
import librosa

# Check for Instaloader
try:
    import instaloader
    HAS_INSTALOADER = True
except ImportError:
    HAS_INSTALOADER = False

# --- CONSTANTS ---
ENCODING = 'cp1251' 
BASE_URL = 'https://rutracker.org/forum/'
LOGIN_URL = BASE_URL + 'login.php'
SEARCH_URL = BASE_URL + 'tracker.php'

# Palette
COL_BG_APP = "#1e1e1e"
COL_BG_SEC = "#252525"
COL_BG_HOVER = "#333333"
COL_TEXT_MAIN = "#dcdcdc"
COL_TEXT_DIM = "#888888"
COL_ACCENT = "#c3b986"
COL_BTN_TEXT = "#1e1e1e"
COL_LINK = "#c3b986"
COL_SPOILER_HEAD = "#2a2a2a" 
COL_SPOILER_BODY = "#222222" 
COL_BORDER = "#333333"       
COL_DANGER = "#5f2734"       
COL_BTN_CLOSE_TEXT = "#666666" 

# DK Constants
COL_DK_BG           = "#89825e"
COL_DK_TILE_TOP     = "#1e1e1e"
COL_DK_TILE_BOTTOM  = "#44412f"

# --- RESOURCE HELPER ---
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Global Stylesheet
GLOBAL_STYLESHEET_TEMPLATE = """
    QWidget {{
        background-color: {bg_app};
        color: {text_main};
        font-family: 'Segoe UI', sans-serif;
        font-size: 10pt;
    }}
    QLineEdit, QTextEdit, QSpinBox, QComboBox, QFontComboBox {{
        background-color: {bg_sec}; border: 1px solid {border};
        color: {text_main}; padding: 6px; border-radius: 4px;
    }}
    QLineEdit:focus, QFontComboBox:focus {{ border: 1px solid {accent}; }}
    
    /* Buttons */
    QPushButton.primary {{
        background-color: {accent}; border: none; color: {btn_text};
        padding: 8px 20px; border-radius: 4px; font-weight: bold;
    }}
    QPushButton.primary:hover {{ background-color: #e0d8a0; }}
    
    QPushButton.secondary {{
        background-color: {bg_sec}; border: 1px solid {border};
        color: {text_main}; padding: 6px 15px; border-radius: 4px; font-weight: bold;
    }}
    QPushButton.secondary:hover {{ border: 1px solid {accent}; color: {accent}; }}
    
    /* Nav Tabs (Base) */
    QPushButton.nav-tab {{
        background: transparent; border: none; color: {text_dim};
        font-family: 'Segoe UI'; font-size: 13px; padding: 6px 20px;
        border-bottom: 2px solid transparent; 
        margin-bottom: 1px;
    }}
    QPushButton.nav-tab:hover {{ color: {text_main}; background: {bg_hover}; }}
    
    /* Radio Buttons */
    QRadioButton {{ 
        color: {text_dim}; 
        spacing: 8px;           
        padding: 4px;           
        min-height: 22px;       
    }}
    QRadioButton::indicator {{ 
        width: 14px; 
        height: 14px; 
        border-radius: 7px;     
        border: 1px solid {border}; 
        background: {bg_sec}; 
    }}
    QRadioButton::indicator:checked {{ 
        background: {accent}; 
        border: 1px solid {accent}; 
    }}
    QRadioButton:checked {{ 
        color: {accent}; 
        font-weight: bold; 
    }}
    
    /* Scrollbars & Tables */
    QScrollBar:vertical {{ border: none; background: {bg_app}; width: 10px; margin: 0px; }}
    QScrollBar::handle:vertical {{ background: {accent}; min-height: 20px; border-radius: 5px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }}
    
    QTableWidget {{ background-color: {bg_app}; gridline-color: {border}; border: none; outline: 0; }}
    QTableWidget::item {{ padding: 4px 5px; border-bottom: 1px solid {bg_sec}; }}
    QTableWidget::item:selected {{ background-color: {bg_hover}; color: {accent}; }}
    QHeaderView::section {{
        background-color: {bg_sec}; color: {text_dim}; padding: 4px;
        border: none; border-right: 1px solid {bg_app}; border-bottom: 1px solid {accent};
        font-weight: bold; font-size: 11px;
    }}
    
    /* Sliders */
    QSlider::groove:horizontal {{ border: 1px solid {bg_sec}; height: 4px; background: {bg_sec}; margin: 2px 0; border-radius: 2px; }}
    QSlider::handle:horizontal {{ background: {accent}; border: 1px solid {accent}; width: 14px; height: 14px; margin: -6px 0; border-radius: 7px; }}
"""

# =================================================================================
# 1. HELPERS & CONFIG
# =================================================================================

def _msgbox(parent, title, text, icon=QMessageBox.Icon.Information,
            buttons=QMessageBox.StandardButton.Ok):
    """QMessageBox с флагом Tool — не перехватывается тайлинг-менеджерами (Komorebi и др.)."""
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(text)
    msg.setIcon(icon)
    msg.setStandardButtons(buttons)
    msg.setWindowFlags(msg.windowFlags() | Qt.WindowType.Tool)
    return msg.exec()

class NumericItem(QTableWidgetItem):
    def __lt__(self, other):
        try: return (self.data(Qt.ItemDataRole.UserRole) or 0) < (other.data(Qt.ItemDataRole.UserRole) or 0)
        except: return super().__lt__(other)

class CloseButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("x", parent)
        self.setFixedSize(26, 26)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(f"""
            QPushButton {{ 
                background: transparent; color: {COL_BTN_CLOSE_TEXT}; border: none; 
                font-family: 'Konexy Personal Use', 'Segoe UI', sans-serif; font-size: 18px; 
                padding: 0px; margin: 0px; border-radius: 4px;
            }}
            QPushButton:hover {{ background-color: {COL_DANGER}; color: {COL_TEXT_MAIN}; }}
        """)

class SectionHeader(QWidget):
    def __init__(self, text, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 15, 0, 5)
        lbl = QLabel(text)
        lbl.setStyleSheet(f"color: {COL_ACCENT}; font-weight: bold; font-size: 11px; text-transform: uppercase; letter-spacing: 1px;")
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine); line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet(f"border: none; background-color: {COL_BORDER}; max-height: 1px;")
        layout.addWidget(lbl); layout.addWidget(line)

class TabConfigManager:
    # --- [FACTORY DEFAULTS] ---
    DEFAULTS = {
        "youtube": {
            "title_text": "YouTube Converter", "font_family": "Konexy Personal Use", "font_size": 26,
            "tile_size": 22, "texture_quality": 64, "smooth_scaling": True,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC2.png", "glow_color": COL_ACCENT, "glow_opacity": 40
        },
        "tiktok": {
            "title_text": "TikTok Downloader", "font_family": "Konexy Personal Use", "font_size": 26,
            "tile_size": 22, "texture_quality": 64, "smooth_scaling": True,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC3.png", "glow_color": COL_ACCENT, "glow_opacity": 40
        },
        "instagram": {
            "title_text": "Instagram Reels", "font_family": "Konexy Personal Use", "font_size": 26,
            "tile_size": 22, "texture_quality": 64, "smooth_scaling": True,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC4.png", "glow_color": COL_ACCENT, "glow_opacity": 40
        },
        "pinterest": {
            "title_text": "Pinterest Extractor", "font_family": "Konexy Personal Use", "font_size": 26,
            "tile_size": 22, "texture_quality": 64, "smooth_scaling": True,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC.png", "glow_color": COL_ACCENT, "glow_opacity": 40
        }
    }

    @staticmethod
    def get_config_file():
        # Если запущено как EXE - берем папку EXE-файла
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        # Если запущено как скрипт - берем папку скрипта
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
            
        return os.path.join(base_path, "tabs_config.json")

    @classmethod
    def load(cls):
        path = cls.get_config_file()
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f: return json.load(f)
            except: pass
        return {}

    @classmethod
    def save(cls, data):
        try:
            with open(cls.get_config_file(), 'w', encoding='utf-8') as f: json.dump(data, f, indent=4)
        except Exception as e: print(f"Save error: {e}")

    @classmethod
    def get_tab_config(cls, tab_id):
        user_data = cls.load()
        if tab_id in user_data:
            config = cls.DEFAULTS.get(tab_id, {}).copy()
            config.update(user_data[tab_id])
            return config
        return cls.DEFAULTS.get(tab_id, {}).copy()

    @classmethod
    def update_tab(cls, tab_id, new_settings):
        data = cls.load()
        data[tab_id] = new_settings
        cls.save(data)

    @classmethod
    def reset_tab(cls, tab_id):
        data = cls.load()
        if tab_id in data:
            del data[tab_id]
            cls.save(data)
        return cls.DEFAULTS.get(tab_id, {}).copy()

class CustomizeTabDialog(QDialog):
    def __init__(self, tab_id, current_settings, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Customize: {tab_id.upper()}")
        self.setFixedSize(400, 700)
        self.settings = current_settings
        self.tab_id = tab_id
        
        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        
        layout.addWidget(SectionHeader("Header Settings"))
        form_head = QFormLayout()
        self.inp_title = QLineEdit(self.settings.get("title_text", "Title"))
        form_head.addRow("Title Text:", self.inp_title)
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(QFont(self.settings.get("font_family", "Segoe UI")))
        form_head.addRow("Font:", self.font_combo)
        self.sb_font_size = QSpinBox(); self.sb_font_size.setRange(8, 72)
        self.sb_font_size.setValue(self.settings.get("font_size", 26))
        form_head.addRow("Size:", self.sb_font_size)
        layout.addLayout(form_head)
        
        layout.addWidget(SectionHeader("Dynamic Graphics"))
        form_gfx = QFormLayout()
        self.sb_size = QSpinBox(); self.sb_size.setRange(5, 200); self.sb_size.setValue(self.settings.get("tile_size", 22))
        form_gfx.addRow("Tile Size:", self.sb_size)
        self.sb_quality = QSpinBox(); self.sb_quality.setRange(16, 1024); self.sb_quality.setValue(self.settings.get("texture_quality", 64))
        form_gfx.addRow("Quality:", self.sb_quality)
        self.cb_smooth = QCheckBox("Smooth Scaling"); self.cb_smooth.setChecked(self.settings.get("smooth_scaling", True))
        form_gfx.addRow("", self.cb_smooth)
        layout.addLayout(form_gfx)
        
        layout.addWidget(SectionHeader("Icon Sprite"))
        h_icon = QHBoxLayout()
        self.lbl_icon = QLabel(self.settings.get("icon_file", "DC.png"))
        self.lbl_icon.setStyleSheet(f"color: {COL_TEXT_DIM}; font-style: italic;")
        btn_icon = QPushButton("Select File"); btn_icon.setProperty("class", "secondary"); btn_icon.clicked.connect(self.select_icon)
        h_icon.addWidget(self.lbl_icon); h_icon.addWidget(btn_icon)
        layout.addLayout(h_icon)
        
        layout.addWidget(SectionHeader("Background Mode"))
        self.combo_bg = QComboBox(); self.combo_bg.addItems(["Solid Color", "Gradient (Linear)"])
        self.combo_bg.setCurrentIndex(0 if self.settings.get("bg_mode", "solid") == "solid" else 1)
        self.combo_bg.currentIndexChanged.connect(self.toggle_bg_inputs)
        layout.addWidget(self.combo_bg)
        
        self.bg_controls_layout = QFormLayout()
        self.btn_bg_col = self.create_color_btn(self.settings.get("bg_color", "#89825e"))
        self.btn_grad_start = self.create_color_btn(self.settings.get("grad_start", "#1e1e1e"))
        self.btn_grad_end = self.create_color_btn(self.settings.get("grad_end", "#89825e"))
        self.lbl_solid = QLabel("Solid Color:"); self.lbl_grad_s = QLabel("Grad Start:"); self.lbl_grad_e = QLabel("Grad End:")
        self.bg_controls_layout.addRow(self.lbl_solid, self.btn_bg_col)
        self.bg_controls_layout.addRow(self.lbl_grad_s, self.btn_grad_start)
        self.bg_controls_layout.addRow(self.lbl_grad_e, self.btn_grad_end)
        layout.addLayout(self.bg_controls_layout)
        
        layout.addWidget(SectionHeader("Tab Appearance"))
        form_app = QFormLayout()
        self.btn_glow = self.create_color_btn(self.settings.get("glow_color", COL_ACCENT))
        form_app.addRow("Glow Color:", self.btn_glow)
        self.slider_glow = QSlider(Qt.Orientation.Horizontal); self.slider_glow.setRange(0, 100); self.slider_glow.setValue(self.settings.get("glow_opacity", 40))
        form_app.addRow("Glow Opacity:", self.slider_glow)
        layout.addLayout(form_app)
        
        layout.addStretch()
        h_actions = QHBoxLayout()
        btn_copy = QPushButton("Copy Config for Code"); btn_copy.setToolTip("Copy settings to paste into DEFAULTS"); btn_copy.clicked.connect(self.copy_to_clipboard)
        btn_reset = QPushButton("Reset to Default"); btn_reset.setStyleSheet(f"color: {COL_DANGER}; border: 1px solid {COL_DANGER};"); btn_reset.clicked.connect(self.reset_defaults)
        h_actions.addWidget(btn_copy); h_actions.addWidget(btn_reset)
        layout.addLayout(h_actions)
        h_btns = QHBoxLayout()
        btn_save = QPushButton("Save & Apply"); btn_save.setProperty("class", "primary"); btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("Cancel"); btn_cancel.setProperty("class", "secondary"); btn_cancel.clicked.connect(self.reject)
        h_btns.addWidget(btn_save); h_btns.addWidget(btn_cancel)
        layout.addLayout(h_btns)
        self.toggle_bg_inputs() 

    def toggle_bg_inputs(self):
        is_gradient = self.combo_bg.currentIndex() == 1
        self.lbl_solid.setVisible(not is_gradient); self.btn_bg_col.setVisible(not is_gradient)
        self.lbl_grad_s.setVisible(is_gradient); self.btn_grad_start.setVisible(is_gradient)
        self.lbl_grad_e.setVisible(is_gradient); self.btn_grad_end.setVisible(is_gradient)

    def create_color_btn(self, initial_col):
        btn = QPushButton(initial_col)
        btn.setStyleSheet(f"background-color: {initial_col}; color: #fff; border: 1px solid {COL_BORDER}; padding: 4px;")
        btn.clicked.connect(lambda: self.pick_color(btn))
        return btn

    def pick_color(self, btn):
        c = QColorDialog.getColor(QColor(btn.text()), self)
        if c.isValid():
            btn.setText(c.name()); btn.setStyleSheet(f"background-color: {c.name()}; color: #fff; border: 1px solid #fff;")

    def select_icon(self):
        lib_path = resource_path("icon_lib")
        if not os.path.exists(lib_path): 
            lib_path = os.path.join(os.getcwd(), "icon_lib")
            if not os.path.exists(lib_path): os.makedirs(lib_path)
            
        f, _ = QFileDialog.getOpenFileName(self, "Select Icon", lib_path, "Images (*.png *.jpg)")
        if f:
            fname = os.path.basename(f)
            local_lib = os.path.join(os.getcwd(), "icon_lib")
            if not os.path.exists(local_lib): os.makedirs(local_lib)
            if os.path.dirname(f) != local_lib:
                try: 
                    shutil.copy(f, os.path.join(local_lib, fname))
                    self.lbl_icon.setText(fname)
                except: 
                    self.lbl_icon.setText(f)
            else:
                self.lbl_icon.setText(fname)
    
    def reset_defaults(self):
        if _msgbox(self, "Reset", "Reset this tab to factory defaults?", QMessageBox.Icon.Question, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes: self.done(2)

    def copy_to_clipboard(self):
        s = json.dumps(self.get_data(), indent=4)
        QApplication.clipboard().setText(f"'{self.tab_id}': {s},")
        _msgbox(self, "Copied", f"Config for '{self.tab_id}' copied!\nPaste it into TabConfigManager.DEFAULTS in the code.")

    def get_data(self):
        return {
            "title_text": self.inp_title.text(), "font_family": self.font_combo.currentFont().family(), "font_size": self.sb_font_size.value(),
            "tile_size": self.sb_size.value(), "texture_quality": self.sb_quality.value(), "smooth_scaling": self.cb_smooth.isChecked(),
            "bg_mode": "solid" if self.combo_bg.currentIndex() == 0 else "gradient",
            "bg_color": self.btn_bg_col.text(), "grad_start": self.btn_grad_start.text(), "grad_end": self.btn_grad_end.text(),
            "icon_file": self.lbl_icon.text(), "glow_color": self.btn_glow.text(), "glow_opacity": self.slider_glow.value()
        }

# =================================================================================
# 2. CORE WIDGETS
# =================================================================================

class DynamicBackgroundWidget(QWidget):
    settingsChanged = pyqtSignal(str, dict)

    def __init__(self, tab_id, parent=None):
        super().__init__(parent)
        self.tab_id = tab_id
        self.settings = TabConfigManager.get_tab_config(tab_id)
        self.setMouseTracking(True)
        self.timer = QTimer(self); self.timer.timeout.connect(self.update_animation); self.timer.start(50)
        
        self.cols_top = 0; self.rows_top = 0; self.grid_state_top = None
        self.cols_bottom = 0; self.rows_bottom = 0; self.grid_state_bottom = None
        self.sprites_top = []; self.sprites_bottom = []
        
        self.btn_customize = QPushButton("Customize", self)
        self.btn_customize.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_customize.setStyleSheet(f"background-color: rgba(30,30,30,0.8); color: {COL_ACCENT}; border: 1px solid {COL_ACCENT}; border-radius: 15px; padding: 5px 15px;")
        self.btn_customize.clicked.connect(self.open_customization)
        self.btn_customize.hide()
        
        self.cust_opacity = QGraphicsOpacityEffect(self.btn_customize)
        self.btn_customize.setGraphicsEffect(self.cust_opacity)
        self.cust_opacity.setOpacity(0)
        self.anim_fade = QPropertyAnimation(self.cust_opacity, b"opacity")
        self.anim_fade.setDuration(300)
        self.is_button_visible = False
        self.apply_settings()

    def apply_settings(self):
        self.v_size_top = self.settings.get("tile_size", 22)
        self.v_size_bottom = max(1, self.v_size_top // 2)
        self.smooth = self.settings.get("smooth_scaling", True)
        self.quality = self.settings.get("texture_quality", 64)
        self.bg_mode = self.settings.get("bg_mode", "solid")
        self.bg_color = QColor(self.settings.get("bg_color", "#89825e"))
        self.grad_start = QColor(self.settings.get("grad_start", "#1e1e1e"))
        self.grad_end = QColor(self.settings.get("grad_end", "#89825e"))
        
        icon_file = self.settings.get("icon_file", "DC.png")
        
        possible_paths = [
            resource_path(icon_file),
            resource_path(os.path.join("icon_lib", icon_file)),
            os.path.join(os.getcwd(), "icon_lib", icon_file),
            os.path.join(os.getcwd(), icon_file)
        ]
        
        base_pixmap = None
        for p in possible_paths:
            if os.path.exists(p):
                base_pixmap = QPixmap(p)
                break
        
        self.sprites_bottom = self.bake_sprites(base_pixmap, self.quality, COL_DK_TILE_BOTTOM)
        self.sprites_top = self.bake_sprites(base_pixmap, self.quality, COL_DK_TILE_TOP)
        self.resizeEvent(None); self.update()

    def open_customization(self):
        dlg = CustomizeTabDialog(self.tab_id, self.settings, self)
        res = dlg.exec()
        if res == 1: 
            new_data = dlg.get_data()
            self.settings = new_data
            TabConfigManager.update_tab(self.tab_id, new_data)
            self.apply_settings()
            self.settingsChanged.emit(self.tab_id, new_data)
        elif res == 2:
            self.settings = TabConfigManager.reset_tab(self.tab_id)
            self.apply_settings()
            self.settingsChanged.emit(self.tab_id, self.settings)

    def mouseMoveEvent(self, event):
        w, h = self.width(), self.height()
        pos = event.pos()
        in_zone = (pos.x() > w - 200) and (pos.y() > h - 150)
        if in_zone and not self.is_button_visible:
            self.is_button_visible = True
            self.btn_customize.show(); self.btn_customize.raise_(); self.btn_customize.move(self.width()-130, self.height()-50)
            self.anim_fade.stop(); self.anim_fade.setStartValue(self.cust_opacity.opacity()); self.anim_fade.setEndValue(1); self.anim_fade.start()
        elif not in_zone and self.is_button_visible:
            self.is_button_visible = False
            self.anim_fade.stop(); self.anim_fade.setStartValue(self.cust_opacity.opacity()); self.anim_fade.setEndValue(0); self.anim_fade.start()
        super().mouseMoveEvent(event)

    def bake_sprites(self, source_pixmap, quality_size, color_hex):
        sprites = []
        base_tile = QPixmap(quality_size, quality_size)
        base_tile.fill(Qt.GlobalColor.transparent)
        painter = QPainter(base_tile)
        render_hint = QPainter.RenderHint.SmoothPixmapTransform if self.smooth else QPainter.RenderHint.Antialiasing
        painter.setRenderHint(render_hint, True)
        
        if source_pixmap and not source_pixmap.isNull():
            mode = Qt.TransformationMode.SmoothTransformation if self.smooth else Qt.TransformationMode.FastTransformation
            scaled = source_pixmap.scaled(quality_size, quality_size, Qt.AspectRatioMode.IgnoreAspectRatio, mode)
            painter.drawPixmap(0, 0, scaled)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
            painter.fillRect(base_tile.rect(), QColor(color_hex))
        else:
            path = QPainterPath(); path.moveTo(0, 0); path.lineTo(quality_size, 0); path.lineTo(0, quality_size); path.closeSubpath()
            painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor(color_hex)); painter.drawPath(path)
        painter.end()
        
        center = QPointF(quality_size/2, quality_size/2)
        for angle in [0, 90, 180, 270]:
            if angle == 0: sprites.append(base_tile)
            else:
                rotated = QPixmap(quality_size, quality_size); rotated.fill(Qt.GlobalColor.transparent)
                p = QPainter(rotated); p.setRenderHint(render_hint, True)
                p.translate(center); p.rotate(angle); p.translate(-center); p.drawPixmap(0, 0, base_tile); p.end()
                sprites.append(rotated)
        return sprites

    def resizeEvent(self, event):
        if self.width() <= 0 or self.height() <= 0: return
        self.cols_top = math.ceil(self.width() / self.v_size_top) + 1
        self.rows_top = math.ceil(self.height() / self.v_size_top) + 1
        self.grid_state_top = np.random.randint(0, 4, size=(self.rows_top, self.cols_top))
        self.cols_bottom = math.ceil(self.width() / self.v_size_bottom) + 1
        self.rows_bottom = math.ceil(self.height() / self.v_size_bottom) + 1
        self.grid_state_bottom = np.random.randint(0, 4, size=(self.rows_bottom, self.cols_bottom))
        if self.btn_customize.isVisible(): self.btn_customize.move(self.width()-130, self.height()-50)
        if event: super().resizeEvent(event)

    def update_animation(self):
        if self.grid_state_top is None: return
        for _ in range(25):
            r = random.randint(0, self.rows_top-1); c = random.randint(0, self.cols_top-1)
            self.grid_state_top[r][c] = (self.grid_state_top[r][c] + 1) % 4
        for _ in range(60):
            r = random.randint(0, self.rows_bottom-1); c = random.randint(0, self.cols_bottom-1)
            self.grid_state_bottom[r][c] = (self.grid_state_bottom[r][c] + 1) % 4
        self.update() 

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, self.smooth)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False) 
        
        if self.bg_mode == "gradient":
            grad = QLinearGradient(0, 0, 0, self.height())
            grad.setColorAt(0, self.grad_start); grad.setColorAt(1, self.grad_end)
            painter.fillRect(self.rect(), grad)
        else: painter.fillRect(self.rect(), self.bg_color)

        if self.grid_state_top is None: return

        v_size_b = self.v_size_bottom; sprites_b = self.sprites_bottom
        for r in range(self.rows_bottom):
            for c in range(self.cols_bottom):
                idx = self.grid_state_bottom[r][c]
                painter.drawPixmap(QRectF(c*v_size_b, r*v_size_b, v_size_b, v_size_b), sprites_b[idx], QRectF(sprites_b[idx].rect()))

        v_size_t = self.v_size_top; sprites_t = self.sprites_top
        for r in range(self.rows_top):
            for c in range(self.cols_top):
                idx = self.grid_state_top[r][c]
                painter.drawPixmap(QRectF(c*v_size_t, r*v_size_t, v_size_t, v_size_t), sprites_t[idx], QRectF(sprites_t[idx].rect()))
        
        painter.fillRect(0, 0, self.width(), 10, QColor(COL_BG_APP))

# =================================================================================
# 3. WORKERS & CLIENTS
# =================================================================================

class AudioAnalyzer:
    @staticmethod
    def get_bpm_and_key(file_path):
        try:
            y, sr = librosa.load(file_path, duration=60)
            onset_env = librosa.onset.onset_strength(y=y, sr=sr)
            tempo, _ = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr)
            bpm = round(float(tempo) if np.ndim(tempo) == 0 else tempo[0])
            chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
            maj = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
            min = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
            notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            chroma_vals = np.sum(chroma, axis=1)
            max_corr = -1; key_name = "Unknown"
            for i in range(12):
                if np.corrcoef(np.roll(maj, i), chroma_vals)[0,1] > max_corr: max_corr = np.corrcoef(np.roll(maj, i), chroma_vals)[0,1]; key_name = f"{notes[i]} Maj"
                if np.corrcoef(np.roll(min, i), chroma_vals)[0,1] > max_corr: max_corr = np.corrcoef(np.roll(min, i), chroma_vals)[0,1]; key_name = f"{notes[i]} Min"
            return bpm, key_name
        except: return 0, "Error"

class MediaDownloaderWorker(QThread):
    log_msg = pyqtSignal(str)
    status_msg = pyqtSignal(str)
    finished_signal = pyqtSignal(str, str, str)
    error_signal = pyqtSignal(str)

    def __init__(self, url, folder, mode="video", audio_fmt="mp3"):
        super().__init__()
        self.url = url
        self.folder = folder
        self.mode = mode
        self.audio_fmt = audio_fmt

    # Функция очистки мусора (цветовых кодов консоли)
    def strip_ansi(self, text):
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub('', text)

    def run(self):
        try:
            self.status_msg.emit("Initializing...")
            # Ищем ffmpeg рядом со скриптом/exe, потом в PATH
            ffmpeg_path = resource_path("ffmpeg.exe")
            if not os.path.exists(ffmpeg_path):
                ffmpeg_path = None  # yt-dlp сам поищет в PATH
            ydl_opts = {
                'outtmpl': f'{self.folder}/%(title)s.%(ext)s',
                'noplaylist': True,
                'quiet': True,
                'no_warnings': True,
                'no_color': True,
            }
            if ffmpeg_path:
                ydl_opts['ffmpeg_location'] = os.path.dirname(ffmpeg_path)
            
            # Логика для Инстаграма и Пинтереста (если ссылка попала сюда)
            if "instagram.com" in self.url and HAS_INSTALOADER:
                self.download_instagram_via_instaloader()
                return

            if "pinterest" in self.url:
                 ydl_opts.update({'format': 'best'})
            elif self.mode == 'audio':
                ydl_opts.update({'format': 'bestaudio/best', 'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': self.audio_fmt,'preferredquality': '192'}]})
            else:
                ydl_opts.update({'format': 'bestvideo+bestaudio/best', 'merge_output_format': 'mp4'})
            
            # Хук для обновления статуса
            def hook(d):
                if d['status'] == 'downloading':
                    # Очищаем проценты от лишних символов перед отправкой в GUI
                    clean_percent = self.strip_ansi(d.get('_percent_str', '0%'))
                    self.status_msg.emit(f"Downloading: {clean_percent}")
                elif d['status'] == 'finished':
                    self.status_msg.emit("Processing...")
            
            ydl_opts['progress_hooks'] = [hook]
            
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                title = info.get('title', 'media')
            
            bpm, key = "-", "-"
            if self.mode == 'audio':
                fp = ydl.prepare_filename(info)
                # yt-dlp может изменить расширение, проверяем
                base, _ = os.path.splitext(fp)
                fp = base + '.' + self.audio_fmt
                
                if os.path.exists(fp):
                    self.status_msg.emit("Analyzing Audio...")
                    bpm_val, key_val = AudioAnalyzer.get_bpm_and_key(fp)
                    bpm, key = str(bpm_val), str(key_val)
            
            self.status_msg.emit("Done!")
            self.finished_signal.emit(title, bpm, key)
            
        except Exception as e:
            self.log_msg.emit(f"Error: {e}")
            self.status_msg.emit("Error occurred")
            self.error_signal.emit(str(e))

    def download_instagram_via_instaloader(self):
        try:
            L = instaloader.Instaloader()
            shortcode = self.url.split("/p/")[-1].strip("/")
            if "/reel/" in self.url: shortcode = self.url.split("/reel/")[-1].strip("/")
            shortcode = shortcode.split("/")[0]
            
            post = instaloader.Post.from_shortcode(L.context, shortcode)
            target_file = os.path.join(self.folder, f"{shortcode}")
            
            if post.typename == 'GraphSidecar': 
                i = 1
                for node in post.get_sidecar_nodes():
                    url = node.display_url
                    if node.is_video: url = node.video_url
                    self.download_direct(url, f"{target_file}_{i}")
                    i+=1
                self.finished_signal.emit(f"Carousel {shortcode}", "-", "-")
            elif post.is_video:
                 self.download_direct(post.video_url, target_file + ".mp4")
                 self.finished_signal.emit(f"Reel {shortcode}", "-", "-")
            else:
                 self.download_direct(post.url, target_file + ".jpg")
                 self.finished_signal.emit(f"Photo {shortcode}", "-", "-")
                 
            self.status_msg.emit("Done!")
        except Exception as e:
            self.log_msg.emit(f"Instaloader Error: {e}")
            self.status_msg.emit("Failed")
            self.error_signal.emit(str(e))

    def download_direct(self, url, filepath):
        r = std_requests.get(url, stream=True, headers={'User-Agent': 'Mozilla/5.0'})
        if not filepath.endswith(('.jpg','.mp4','.png')): 
            if 'mp4' in url: filepath += '.mp4'
            else: filepath += '.jpg'
        with open(filepath, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024): 
                if chunk: f.write(chunk)
                
class RutrackerClient:
    def __init__(self):
        self.session = cffi_requests.Session(impersonate="chrome120")
        self.session.headers.update({'Origin': 'https://rutracker.org', 'Referer': 'https://rutracker.org/forum/index.php'})
    def login(self, username, password, cap_sid=None, cap_code=None, cap_field_name=None):
        data = {'login_username': username, 'login_password': password, 'login': 'Вход'}
        if cap_sid: data['cap_sid'] = cap_sid; data[cap_field_name] = cap_code
        try:
            r = self.session.post(LOGIN_URL, data=data)
            if 'id="logged-in-username"' in r.content.decode(ENCODING, errors='ignore') or 'bb_data' in self.session.cookies.get_dict(): return {'status': 'success'}
            soup = BeautifulSoup(r.content.decode(ENCODING, errors='ignore'), 'html.parser')
            if soup.find('img', src=re.compile(r'rutracker\.cc/captcha')): return {'status': 'fail', 'msg': 'Captcha required'}
            return {'status': 'fail'}
        except Exception as e: return {'status': 'error', 'msg': str(e)}
    def search(self, query):
        try:
            r = self.session.get(SEARCH_URL, params={'nm': query})
            return self._parse_search(r.content.decode(ENCODING, errors='ignore'))
        except: return []
    def _parse_search(self, html):
        soup = BeautifulSoup(html, 'html.parser'); results = []
        for row in soup.select('#tor-tbl tr.hl-tr'):
            try:
                t = row.find('a', class_='tLink'); c = row.find('td', class_='f-name-col').find('a')
                s = row.find('td', class_='tor-size'); sd = row.find('b', class_='seedmed'); l = row.find('td', title='Личи')
                results.append({'id': t['data-topic_id'], 'category': c.text.strip(), 'title': t.text.strip(), 'size_str': s.text.strip(), 'size_bytes': int(s.get('data-ts_text', 0)), 'seeds': int(sd.text.strip()), 'leeches': int(l.text.strip())})
            except: continue
        return results
    def get_topic(self, topic_id):
        try:
            r = self.session.get(BASE_URL + f'viewtopic.php?t={topic_id}')
            return self._parse_topic(r.content.decode(ENCODING, errors='ignore'), r.url)
        except Exception as e: return {'error': str(e)}
    def _parse_topic(self, html, url):
        soup = BeautifulSoup(html, 'html.parser')
        for tag in soup.find_all(['script', 'iframe', 'style', 'link', 'meta']): tag.decompose()
        magnet = soup.find('a', class_='magnet-link'); magnet_link = magnet['href'] if magnet else ""
        posts = [str(p) for p in soup.find_all('div', class_='post_body')[:10]]
        if not posts: return {'error': 'Content not found'}
        return {'magnet': magnet_link, 'posts': posts, 'url': url}

class PinterestWorker(QThread):
    log_msg = pyqtSignal(str)
    status_msg = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, url, folder):
        super().__init__()
        self.url = url
        self.folder = folder
        self.running = True

    def get_chrome(self):
        opts = webdriver.ChromeOptions()
        opts.add_argument("--start-maximized")
        opts.add_argument("--log-level=3")
        user = os.environ['USERPROFILE'] if os.name == 'nt' else os.path.expanduser('~')
        # Используем отдельную папку профиля, чтобы не конфликтовать с основным браузером
        opts.add_argument(f"user-data-dir={os.path.join(user, 'Pinterest_Bot_Data')}")
        opts.add_experimental_option("excludeSwitches", ["enable-automation"])
        opts.add_argument("--disable-blink-features=AutomationControlled")
        return opts

    def run(self):
        driver = None
        try:
            self.status_msg.emit("Initializing Driver...")
            driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=self.get_chrome())
            driver.get(self.url)
            
            # 1. Даем странице прогрузиться в самом начале (как вы просили)
            self.status_msg.emit("Waiting for page load...")
            time.sleep(5)

            ordered_urls = []
            seen_urls = set()
            
            # Логика из save2.py: делаем несколько проходов, чтобы точно собрать всё
            max_passes = 3
            scroll_step = 150  # Медленный скролл (как вы просили)
            
            for pass_num in range(1, max_passes + 1):
                if not self.running: break
                
                self.status_msg.emit(f"Scanning Pass {pass_num}/{max_passes}...")
                last_len = len(ordered_urls)
                
                # Цикл скроллинга
                while self.running:
                    # Сбор картинок
                    try:
                        images = driver.find_elements(By.TAG_NAME, "img")
                        for img in images:
                            src = img.get_attribute("src")
                            if src and "75x75" not in src and src not in seen_urls:
                                seen_urls.add(src)
                                ordered_urls.append(src)
                    except: pass
                    
                    self.status_msg.emit(f"Found: {len(ordered_urls)}")
                    
                    # Скролл вниз
                    driver.execute_script(f"window.scrollBy(0, {scroll_step});")
                    time.sleep(0.1) # Короткая пауза для плавности
                    
                    # Проверка конца страницы (логика из save2.py)
                    total_h = driver.execute_script("return document.body.scrollHeight")
                    curr_pos = driver.execute_script("return window.pageYOffset + window.innerHeight")
                    
                    # Если мы почти у дна (с запасом 100px)
                    if curr_pos >= (total_h - 100):
                        self.status_msg.emit("Reached bottom, checking for new content...")
                        time.sleep(2.0) # Ждем подгрузки
                        new_total = driver.execute_script("return document.body.scrollHeight")
                        
                        # Если высота не изменилась — значит конец ленты
                        if new_total == total_h:
                            break 
                        # Иначе продолжаем цикл (total_h обновится на след итерации)

                # Если за весь проход количество не изменилось — выходим совсем
                if len(ordered_urls) == last_len:
                    break
            
            # 2. Закрываем браузер ПЕРЕД скачиванием
            self.status_msg.emit("Closing browser...")
            driver.quit()
            driver = None
            
            if not ordered_urls:
                self.log_msg.emit("No images found.")
            else:
                self.status_msg.emit(f"Starting download of {len(ordered_urls)} images...")
                self.download(ordered_urls)
            
        except Exception as e:
            self.log_msg.emit(f"CRITICAL ERROR: {str(e)}")
            # traceback.print_exc() # Можно включить для отладки в консоли
        finally:
            if driver: driver.quit()
            self.finished.emit()

    def download(self, urls):
        # Определяем имя папки по URL доски
        board_name = "pinterest_dl"
        try:
            path_parts = urlparse(self.url).path.strip("/").split("/")
            if len(path_parts) >= 2:
                board_name = f"{path_parts[-2]}_{path_parts[-1]}"
            elif len(path_parts) == 1:
                board_name = path_parts[0]
        except: pass

        folder = os.path.join(self.folder, board_name)
        if not os.path.exists(folder):
            os.makedirs(folder)
        
        session = std_requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.pinterest.com/'
        })
        
        total = len(urls)
        count = 0
        pad = len(str(total))
        
        self.status_msg.emit(f"Saving to: {folder}")
        
        for i, link in enumerate(urls):
            if not self.running: break
            
            # --- ОБНОВЛЕНИЕ СТАТУСА (Прогресс бар текстом) ---
            self.status_msg.emit(f"Downloading {i + 1}/{total}")
            
            try:
                # Формируем имя файла 001_name.jpg
                base_name = link.split("/")[-1].split("?")[0]
                if not base_name.endswith(('.jpg', '.png', '.webp', '.gif')): 
                    base_name += ".jpg"
                fname = f"{str(i+1).zfill(pad)}_{base_name}"
                fpath = os.path.join(folder, fname)
                
                # Если файл уже есть - пропускаем
                if os.path.exists(fpath):
                    count += 1
                    continue

                # Пытаемся найти максимальное качество
                candidates = []
                if "/originals/" not in link:
                    for p in ["/236x/", "/474x/", "/564x/", "/736x/"]:
                        if p in link: candidates.append(link.replace(p, "/originals/"))
                candidates.append(link) # Добавляем оригинал как запасной вариант
                
                success = False
                for url in candidates:
                    try:
                        r = session.get(url, timeout=10)
                        if r.status_code == 200:
                            with open(fpath, 'wb') as f:
                                f.write(r.content)
                            success = True
                            break
                    except: pass
                
                if success:
                    count += 1
                else:
                    self.log_msg.emit(f"Failed to download: {link}")
                
            except Exception as e:
                self.log_msg.emit(f"Error saving {link}: {e}")
        
        self.status_msg.emit(f"Finished! Downloaded: {count}/{total}")

# =================================================================================
# 4. TAB WIDGETS
# =================================================================================

class BaseDownloaderWidget(DynamicBackgroundWidget):
    def __init__(self, tab_id, title, parent=None):
        super().__init__(tab_id, parent)
        self.lbl_head = QLabel(title)
        self.apply_custom_header() # Now safe to call
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter); self.main_layout.setContentsMargins(0, 10, 0, 0)
        # Top space
        self.main_layout.addStretch()
        
        self.content_frame = QFrame(); self.content_frame.setFixedWidth(450)
        self.content_frame.setStyleSheet(f"QFrame {{ background-color: {COL_BG_APP}; border: 1px solid {COL_ACCENT}; border-radius: 8px; }}")
        shadow = QGraphicsDropShadowEffect(); shadow.setBlurRadius(25); shadow.setColor(QColor(0,0,0,180)); shadow.setOffset(0,5); self.content_frame.setGraphicsEffect(shadow)
        self.frame_layout = QVBoxLayout(self.content_frame); self.frame_layout.setSpacing(12); self.frame_layout.setContentsMargins(25, 20, 25, 20)
        self.frame_layout.addWidget(self.lbl_head)
        
        # Center the frame
        self.main_layout.addWidget(self.content_frame, 0, Qt.AlignmentFlag.AlignHCenter)
        
        # Bottom space
        self.main_layout.addStretch()
        self.setup_ui()
    
    def apply_settings(self):
        super().apply_settings()
        if hasattr(self, 'lbl_head'): self.apply_custom_header()
        
    def apply_custom_header(self):
        title_text = self.settings.get("title_text", "Downloader")
        font_family = self.settings.get("font_family", "Konexy Personal Use")
        font_size = self.settings.get("font_size", 26)
        self.lbl_head.setText(title_text)
        self.lbl_head.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_head.setStyleSheet(f"color: {COL_ACCENT}; font-family: '{font_family}'; font-size: {font_size}px; border: none; background: transparent;")

    def setup_ui(self): pass

class YoutubeWidget(BaseDownloaderWidget):
    def __init__(self, parent=None): super().__init__("youtube", "YouTube Converter", parent)
    def setup_ui(self):
        self.frame_layout.addWidget(QLabel("Video URL:", styleSheet="font-weight: bold; border:none;"))
        self.inp_url = QLineEdit(); self.frame_layout.addWidget(self.inp_url)
        
        # Audio/Video + Format Selection + BPM/Key Result
        h_mode = QHBoxLayout()
        self.rb_video = QRadioButton("Video"); self.rb_audio = QRadioButton("Audio"); self.rb_audio.setChecked(True)
        self.rb_audio.toggled.connect(self.toggle_format)
        h_mode.addWidget(self.rb_video); h_mode.addWidget(self.rb_audio)
        
        self.combo_fmt = QComboBox(); self.combo_fmt.addItems(["mp3", "wav"])
        self.combo_fmt.setFixedWidth(65)
        h_mode.addWidget(self.combo_fmt)
        
        # BPM Label inside HLayout (Compact) - HIDDEN initially
        self.lbl_bpm_key = QLabel("")
        self.lbl_bpm_key.setStyleSheet(f"background-color: {COL_DANGER}; color: #dcdcdc; border-radius: 4px; padding: 2px 8px; font-weight: bold; font-size: 11px;")
        self.lbl_bpm_key.hide() 
        h_mode.addStretch(); h_mode.addWidget(self.lbl_bpm_key)
        
        self.frame_layout.addLayout(h_mode)
        
        self.frame_layout.addWidget(QLabel("Save Folder:", styleSheet="font-weight: bold; border:none;"))
        h_dir = QHBoxLayout(); self.inp_dir = QLineEdit(); self.inp_dir.setText(os.path.join(os.path.expanduser("~"), "Downloads"))
        btn_browse = QPushButton("Browse"); btn_browse.setProperty("class", "secondary"); btn_browse.clicked.connect(self.browse_folder)
        h_dir.addWidget(self.inp_dir); h_dir.addWidget(btn_browse); self.frame_layout.addLayout(h_dir)
        self.btn_start = QPushButton("START PROCESS"); self.btn_start.setProperty("class", "primary"); self.btn_start.clicked.connect(self.start_download); self.frame_layout.addWidget(self.btn_start)
        self.lbl_status = QLabel("Ready."); self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter); self.lbl_status.setStyleSheet(f"color: {COL_ACCENT}; border: none;"); self.frame_layout.addWidget(self.lbl_status)
    
    def toggle_format(self):
        self.combo_fmt.setVisible(self.rb_audio.isChecked())

    def browse_folder(self): 
        d = QFileDialog.getExistingDirectory(self, "Dir", self.inp_dir.text()); 
        if d: self.inp_dir.setText(d)
    
    def start_download(self):
        if not self.inp_url.text(): return
        mode = "audio" if self.rb_audio.isChecked() else "video"
        fmt = self.combo_fmt.currentText()
        self.btn_start.setEnabled(False); self.lbl_bpm_key.hide()
        self.worker = MediaDownloaderWorker(self.inp_url.text(), self.inp_dir.text(), mode=mode, audio_fmt=fmt)
        self.worker.status_msg.connect(self.lbl_status.setText)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.error_signal.connect(self.on_error)
        self.worker.start()

    def on_finished(self, title, bpm, key):
        self.btn_start.setEnabled(True)
        if bpm != "-":
            self.lbl_bpm_key.setText(f"{bpm} BPM | {key}")
            self.lbl_bpm_key.show()
        _msgbox(self, "Done", f"Finished: {title}")

    def on_error(self, msg):
        self.btn_start.setEnabled(True)
        _msgbox(self, "Download Error", msg, QMessageBox.Icon.Critical)

class TikTokWidget(BaseDownloaderWidget):
    def __init__(self, parent=None): super().__init__("tiktok", "TikTok Downloader", parent)
    def setup_ui(self):
        self.frame_layout.addWidget(QLabel("Video URL:", styleSheet="font-weight: bold; border:none;"))
        self.inp_url = QLineEdit(); self.frame_layout.addWidget(self.inp_url)
        self.frame_layout.addWidget(QLabel("Save Folder:", styleSheet="font-weight: bold; border:none;"))
        h_dir = QHBoxLayout(); self.inp_dir = QLineEdit(); self.inp_dir.setText(os.path.join(os.path.expanduser("~"), "Downloads"))
        btn_browse = QPushButton("Browse"); btn_browse.setProperty("class", "secondary"); btn_browse.clicked.connect(self.browse_folder)
        h_dir.addWidget(self.inp_dir); h_dir.addWidget(btn_browse); self.frame_layout.addLayout(h_dir)
        self.btn_start = QPushButton("DOWNLOAD"); self.btn_start.setProperty("class", "primary"); self.btn_start.clicked.connect(self.start_download); self.frame_layout.addWidget(self.btn_start)
        self.lbl_status = QLabel("Ready."); self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter); self.lbl_status.setStyleSheet(f"color: {COL_ACCENT}; border: none;"); self.frame_layout.addWidget(self.lbl_status)
    def browse_folder(self): 
        d = QFileDialog.getExistingDirectory(self, "Dir", self.inp_dir.text()); 
        if d: self.inp_dir.setText(d)
    def start_download(self):
        if not self.inp_url.text(): return
        self.btn_start.setEnabled(False)
        self.worker = MediaDownloaderWorker(self.inp_url.text(), self.inp_dir.text(), mode="video")
        self.worker.status_msg.connect(self.lbl_status.setText)
        self.worker.finished_signal.connect(lambda t,b,k: (self.btn_start.setEnabled(True), _msgbox(self, "Done", f"Finished: {t}")))
        self.worker.error_signal.connect(lambda msg: (self.btn_start.setEnabled(True), _msgbox(self, "Download Error", msg, QMessageBox.Icon.Critical)))
        self.worker.start()

class InstagramWidget(BaseDownloaderWidget):
    def __init__(self, parent=None): super().__init__("instagram", "Instagram Reels", parent)
    def setup_ui(self):
        self.frame_layout.addWidget(QLabel("Post URL:", styleSheet="font-weight: bold; border:none;"))
        self.inp_url = QLineEdit(); self.frame_layout.addWidget(self.inp_url)
        self.frame_layout.addWidget(QLabel("Save Folder:", styleSheet="font-weight: bold; border:none;"))
        h_dir = QHBoxLayout(); self.inp_dir = QLineEdit(); self.inp_dir.setText(os.path.join(os.path.expanduser("~"), "Downloads"))
        btn_browse = QPushButton("Browse"); btn_browse.setProperty("class", "secondary"); btn_browse.clicked.connect(self.browse_folder)
        h_dir.addWidget(self.inp_dir); h_dir.addWidget(btn_browse); self.frame_layout.addLayout(h_dir)
        self.btn_start = QPushButton("DOWNLOAD"); self.btn_start.setProperty("class", "primary"); self.btn_start.clicked.connect(self.start_download); self.frame_layout.addWidget(self.btn_start)
        self.lbl_status = QLabel("Ready."); self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter); self.lbl_status.setStyleSheet(f"color: {COL_ACCENT}; border: none;"); self.frame_layout.addWidget(self.lbl_status)
        
        if not HAS_INSTALOADER:
            self.lbl_status.setText("Warning: 'instaloader' not found. Photo download may fail.")
            self.lbl_status.setStyleSheet(f"color: {COL_DANGER}; border: none;")

    def browse_folder(self): 
        d = QFileDialog.getExistingDirectory(self, "Dir", self.inp_dir.text()); 
        if d: self.inp_dir.setText(d)
    def start_download(self):
        if not self.inp_url.text(): return
        self.btn_start.setEnabled(False)
        self.worker = MediaDownloaderWorker(self.inp_url.text(), self.inp_dir.text(), mode="video")
        self.worker.status_msg.connect(self.lbl_status.setText)
        self.worker.finished_signal.connect(lambda t,b,k: (self.btn_start.setEnabled(True), _msgbox(self, "Done", f"Finished: {t}")))
        self.worker.error_signal.connect(lambda msg: (self.btn_start.setEnabled(True), _msgbox(self, "Download Error", msg, QMessageBox.Icon.Critical)))
        self.worker.start()

class PinterestWidget(BaseDownloaderWidget):
    def __init__(self, parent=None): super().__init__("pinterest", "Pinterest Extractor", parent)
    def setup_ui(self):
        self.frame_layout.addWidget(QLabel("Board URL:", styleSheet="font-weight: bold; border:none;"))
        self.inp_url = QLineEdit(); self.frame_layout.addWidget(self.inp_url)
        self.frame_layout.addWidget(QLabel("Save Folder:", styleSheet="font-weight: bold; border:none;"))
        h_dir = QHBoxLayout(); self.inp_dir = QLineEdit(); self.inp_dir.setText(os.path.join(os.path.expanduser("~"), "Downloads")); btn_browse = QPushButton("Browse"); btn_browse.setProperty("class", "secondary"); btn_browse.clicked.connect(self.browse_folder)
        h_dir.addWidget(self.inp_dir); h_dir.addWidget(btn_browse); self.frame_layout.addLayout(h_dir)
        h_btns = QHBoxLayout(); self.btn_login = QPushButton("LOGIN"); self.btn_login.setProperty("class", "primary"); self.btn_login.setStyleSheet(f"background-color: {COL_DANGER};"); self.btn_login.clicked.connect(self.start_login)
        self.btn_start = QPushButton("START"); self.btn_start.setProperty("class", "primary"); self.btn_start.clicked.connect(self.start_download)
        h_btns.addWidget(self.btn_login); h_btns.addWidget(self.btn_start); self.frame_layout.addLayout(h_btns)
        self.lbl_status = QLabel("Ready."); self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter); self.lbl_status.setStyleSheet(f"color: {COL_ACCENT}; border: none;"); self.frame_layout.addWidget(self.lbl_status)
        self.log_area = QTextEdit(); self.log_area.setPlaceholderText("Log..."); self.log_area.setReadOnly(True); self.log_area.setFixedHeight(80); self.frame_layout.addWidget(self.log_area)
    def browse_folder(self): 
        d = QFileDialog.getExistingDirectory(self, "Dir"); 
        if d: self.inp_dir.setText(d)
    def start_login(self):
        try:
            opts = webdriver.ChromeOptions(); opts.add_argument("--start-maximized"); opts.add_argument("--log-level=3")
            driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts); driver.get("https://www.pinterest.com/login/")
        except Exception as e: _msgbox(self, "Error", str(e), QMessageBox.Icon.Critical)
    def start_download(self):
        if not self.inp_url.text(): return
        self.btn_start.setEnabled(False); self.log_area.clear()
        self.worker = PinterestWorker(self.inp_url.text(), self.inp_dir.text())
        self.worker.log_msg.connect(lambda s: self.log_area.append(s)); self.worker.status_msg.connect(self.lbl_status.setText); self.worker.finished.connect(lambda: self.btn_start.setEnabled(True)); self.worker.start()

# --- RUTRACKER WIDGET ---

class TopicViewer(QWidget):
    closeRequested = pyqtSignal()
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 0, 0, 0); layout.setSpacing(0)
        self.header_frame = QWidget(); self.header_frame.setStyleSheet(f"background-color: {COL_BG_SEC}; border-bottom: 1px solid {COL_BORDER};")
        header_layout = QHBoxLayout(self.header_frame); header_layout.setContentsMargins(10, 8, 10, 8)
        self.magnet_btn = QPushButton("MAGNET"); self.magnet_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.magnet_btn.setStyleSheet(f"QPushButton {{ background-color: {COL_ACCENT}; color: {COL_BTN_TEXT}; font-weight: bold; border-radius: 3px; padding: 4px 10px; font-size: 11px; border: none; }} QPushButton:hover {{ background-color: #e0d8a0; }}")
        self.magnet_btn.clicked.connect(self.open_magnet)
        self.browser_btn = QPushButton("in browser ↗"); self.browser_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browser_btn.setStyleSheet(f"QPushButton {{ background: transparent; color: {COL_TEXT_DIM}; border: none; font-size: 10px; }} QPushButton:hover {{ color: {COL_ACCENT}; text-decoration: underline; border: none; }}")
        self.browser_btn.clicked.connect(self.open_browser)
        self.close_btn = CloseButton(); self.close_btn.clicked.connect(self.closeRequested.emit)
        header_layout.addWidget(self.magnet_btn); header_layout.addStretch(); header_layout.addWidget(self.browser_btn); header_layout.addWidget(self.close_btn)
        layout.addWidget(self.header_frame)
        self.browser = QTextBrowser(); self.browser.setOpenExternalLinks(False); self.browser.anchorClicked.connect(self.handle_link_click); self.browser.setStyleSheet(f"border: none; background-color: {COL_BG_APP};")
        layout.addWidget(self.browser)
        self.magnet_url = ""; self.topic_url = ""; self.raw_posts_html = []; self.expanded_spoilers = set(); self.spoiler_counter = 0
    def load_data(self, magnet, posts, url):
        self.magnet_url = magnet; self.topic_url = url; self.raw_posts_html = posts; self.expanded_spoilers.clear(); self.magnet_btn.setVisible(bool(magnet)); self.render_html()
    def handle_link_click(self, url):
        url_str = url.toString()
        if url_str.startswith("app:spoiler:"):
            idx = int(url_str.split(":")[-1])
            if idx in self.expanded_spoilers: self.expanded_spoilers.remove(idx)
            else: self.expanded_spoilers.add(idx)
            scroll_pos = self.browser.verticalScrollBar().value(); self.render_html(); self.browser.verticalScrollBar().setValue(scroll_pos)
        else: QDesktopServices.openUrl(url)
    def render_html(self):
        self.spoiler_counter = 0; final_html = []
        css = f"<style> * {{ color: {COL_TEXT_MAIN} !important; }} body {{ font-family: 'Segoe UI', sans-serif; font-size: 13px; padding: 10px; line-height: 1.4; background-color: {COL_BG_APP}; }} a {{ color: {COL_LINK} !important; text-decoration: none; font-weight: 600; }} b, i, strong, em, span, font {{ color: {COL_ACCENT} !important; }} .post-divider {{ margin: 20px 0; border-top: 1px solid {COL_BORDER}; }} .author {{ color: {COL_ACCENT} !important; font-weight: bold; font-size: 14px; margin-top: 15px; border-bottom: 1px solid {COL_BORDER}; padding-bottom: 4px; }} .spoiler-head-link {{ display: block; background-color: {COL_SPOILER_HEAD}; color: {COL_TEXT_MAIN} !important; padding: 5px 8px; border-radius: 3px; border: 1px solid {COL_BORDER}; text-decoration: none; font-weight: bold; font-size: 12px; margin-top: 4px; }} .spoiler-body {{ margin: 0 0 10px 5px; padding: 8px; border-left: 2px solid {COL_ACCENT}; background-color: {COL_SPOILER_BODY}; border-right: 1px solid {COL_BORDER}; border-bottom: 1px solid {COL_BORDER}; }} </style>"
        final_html.append(css)
        for i, post_html in enumerate(self.raw_posts_html):
            processed_html = self.process_post_html(post_html)
            if i == 0: final_html.append(f"<div class='author'>DESCRIPTION</div>")
            else: final_html.append(f"<div class='post-divider'></div><div class='author'>{post_html.split('User:')[0] if 'User:' in post_html else 'Comment'}</div>")
            final_html.append(f"<div class='post'>{processed_html}</div>")
        self.browser.setHtml("\n".join(final_html))
    def process_post_html(self, html_content):
        soup = BeautifulSoup(html_content, 'html.parser')
        while True:
            spoilers = soup.find_all('div', class_='sp-wrap'); 
            if not spoilers: break
            target = spoilers[0]; head = target.find('div', class_='sp-head'); body = target.find('div', class_='sp-body'); title = head.get_text(strip=True) if head else "Spoiler"
            sp_idx = self.spoiler_counter; self.spoiler_counter += 1; is_open = sp_idx in self.expanded_spoilers
            container = soup.new_tag("div"); link = soup.new_tag("a", href=f"app:spoiler:{sp_idx}"); link['class'] = 'spoiler-head-link'; link.string = f"{'▼' if is_open else '▶'} {title}"; container.append(link)
            if is_open and body:
                b_div = soup.new_tag("div"); b_div['class'] = 'spoiler-body'
                for item in list(body.contents): b_div.append(item)
                container.append(b_div)
            target.replace_with(container)
        return str(soup)
    def open_magnet(self):
        if self.magnet_url: QDesktopServices.openUrl(QUrl(self.magnet_url))
    def open_browser(self):
        if self.topic_url: QDesktopServices.openUrl(QUrl(self.topic_url))

class RutrackerWidget(QWidget):
    addToWatchlistSignal = pyqtSignal(dict) 
    def __init__(self, client, parent=None):
        super().__init__(parent)
        self.client = client
        self.layout = QVBoxLayout(self); self.layout.setContentsMargins(5, 10, 5, 5)
        h_search = QHBoxLayout()
        self.inp_search = QLineEdit(); self.inp_search.setPlaceholderText("Search torrents..."); self.inp_search.returnPressed.connect(self.search)
        btn_search = QPushButton("Find"); btn_search.setProperty("class", "primary"); btn_search.setCursor(Qt.CursorShape.PointingHandCursor); btn_search.clicked.connect(self.search)
        h_search.addWidget(self.inp_search); h_search.addWidget(btn_search)
        self.layout.addLayout(h_search)
        self.splitter = QSplitter(Qt.Orientation.Horizontal); self.splitter.setHandleWidth(1)
        self.table = QTableWidget(0, 6); self.table.setHorizontalHeaderLabels(["ID", "Cat", "Title", "Size", "S", "L"]); self.table.hideColumn(0); self.table.verticalHeader().hide(); self.table.verticalHeader().setDefaultSectionSize(22); self.table.setShowGrid(False); self.table.setAlternatingRowColors(True); self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        header = self.table.horizontalHeader(); header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive); header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch); header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setColumnWidth(1, 80); self.table.setColumnWidth(4, 45); self.table.setColumnWidth(5, 45)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu); self.table.customContextMenuRequested.connect(self.table_context_menu); self.table.cellDoubleClicked.connect(self.open_topic)
        self.splitter.addWidget(self.table)
        self.right_stack = QStackedWidget()
        lbl1 = QLabel("Select a torrent"); lbl1.setAlignment(Qt.AlignmentFlag.AlignCenter); lbl1.setStyleSheet(f"color: {COL_TEXT_DIM};"); self.right_stack.addWidget(lbl1)
        lbl2 = QLabel("Loading..."); lbl2.setAlignment(Qt.AlignmentFlag.AlignCenter); lbl2.setStyleSheet(f"color: {COL_ACCENT};"); self.right_stack.addWidget(lbl2)
        self.viewer = TopicViewer(); self.viewer.closeRequested.connect(self.hide_panel); self.right_stack.addWidget(self.viewer)
        self.splitter.addWidget(self.right_stack); self.splitter.setSizes([800, 0]); self.splitter.setCollapsible(1, True)
        self.layout.addWidget(self.splitter)
    def table_context_menu(self, pos):
        idx = self.table.indexAt(pos)
        if not idx.isValid(): return
        menu = QMenu(); act_add = QAction("Add to Save List", self); act_add.triggered.connect(lambda: self.trigger_add_watchlist(idx.row())); menu.addAction(act_add); menu.exec(self.table.viewport().mapToGlobal(pos))
    def trigger_add_watchlist(self, row):
        self.addToWatchlistSignal.emit({'id': self.table.item(row, 0).text(), 'category': self.table.item(row, 1).text(), 'title': self.table.item(row, 2).text()})
    def search(self):
        q = self.inp_search.text()
        if not q: return
        self.table.setRowCount(0); self.hide_panel(); QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor); res = self.client.search(q); QApplication.restoreOverrideCursor()
        self.table.setRowCount(len(res)); self.table.setSortingEnabled(False)
        for i, r in enumerate(res):
            self.table.setItem(i, 0, QTableWidgetItem(r['id'])); self.table.setItem(i, 1, QTableWidgetItem(r['category'])); self.table.setItem(i, 2, QTableWidgetItem(r['title']))
            it_size = NumericItem(r['size_str']); it_size.setData(Qt.ItemDataRole.UserRole, r['size_bytes']); self.table.setItem(i, 3, it_size)
            it_s = NumericItem(str(r['seeds'])); it_s.setData(Qt.ItemDataRole.UserRole, r['seeds']); it_s.setForeground(QColor(COL_ACCENT)); self.table.setItem(i, 4, it_s)
            it_l = NumericItem(str(r['leeches'])); it_l.setData(Qt.ItemDataRole.UserRole, r['leeches']); it_l.setForeground(QColor(COL_TEXT_DIM)); self.table.setItem(i, 5, it_l)
        self.table.setSortingEnabled(True)
    def open_topic(self, r, c): self.load_topic_by_id(self.table.item(r, 0).text())
    def load_topic_by_id(self, tid):
        self.right_stack.show(); self.right_stack.setCurrentIndex(1); 
        if self.splitter.sizes()[1] == 0: self.splitter.setSizes([600, 500])
        QApplication.processEvents(); data = self.client.get_topic(tid)
        if 'error' in data: self.right_stack.setCurrentIndex(0)
        else: self.viewer.load_data(data['magnet'], data['posts'], data.get('url')); self.right_stack.setCurrentIndex(2)
    def hide_panel(self): self.right_stack.hide(); self.splitter.setSizes([1000, 0])

class WatchListWindow(QWidget):
    openTopicRequested = pyqtSignal(str) 
    def __init__(self):
        super().__init__(); self.setWindowTitle("Save List"); self.resize(600, 400); self.setStyleSheet(GLOBAL_STYLESHEET_TEMPLATE.format(bg_app=COL_BG_APP, bg_sec=COL_BG_SEC, bg_hover=COL_BG_HOVER, text_main=COL_TEXT_MAIN, text_dim=COL_TEXT_DIM, accent=COL_ACCENT, border=COL_BORDER, btn_text=COL_BTN_TEXT))
        self.layout = QVBoxLayout(self); self.layout.setContentsMargins(0,0,0,0)
        self.table = QTableWidget(0, 4); self.table.setHorizontalHeaderLabels(["ID", "Cat", "Title", "Del"]); self.table.hideColumn(0); self.table.verticalHeader().hide(); self.table.setShowGrid(False); self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        header = self.table.horizontalHeader(); header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents); header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch); header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed); self.table.setColumnWidth(3, 40)
        self.table.cellDoubleClicked.connect(self.on_row_double_click); self.layout.addWidget(self.table)
        self.settings = QSettings("MyPetProject", "RutrackerApp"); self.load_list()
    def load_list(self):
        self.table.setRowCount(0); saved_data = self.settings.value("watchlist", [])
        if not isinstance(saved_data, list): saved_data = []
        self.table.setRowCount(len(saved_data))
        for i, item in enumerate(saved_data):
            self.table.setItem(i, 0, QTableWidgetItem(item['id'])); self.table.setItem(i, 1, QTableWidgetItem(item['category'])); self.table.setItem(i, 2, QTableWidgetItem(item['title']))
            del_btn = CloseButton(); del_btn.clicked.connect(lambda ch, r=i: self.delete_item(r)); self.table.setCellWidget(i, 3, del_btn)
    def delete_item(self, row):
        item_id = self.table.item(row, 0).text(); saved_data = self.settings.value("watchlist", [])
        new_data = [x for x in saved_data if x['id'] != item_id]; self.settings.setValue("watchlist", new_data); self.load_list()
    def add_item(self, item_dict):
        saved_data = self.settings.value("watchlist", []); 
        if not isinstance(saved_data, list): saved_data = []
        for x in saved_data: 
            if x['id'] == item_dict['id']: return 
        saved_data.append(item_dict); self.settings.setValue("watchlist", saved_data); self.load_list()
    def on_row_double_click(self, row, col):
        if col == 3: return 
        self.openTopicRequested.emit(self.table.item(row, 0).text())

# --- FIXED LOGIN WINDOW (ADDED skipSignal) ---
class LoginWindow(QWidget):
    loginSuccess = pyqtSignal()
    skipSignal = pyqtSignal()  # <--- THIS WAS MISSING

    def __init__(self, client):
        super().__init__()
        self.client = client
        self.settings = QSettings("MyPetProject", "RutrackerApp")
        self.setWindowTitle("Rutracker Login")
        self.setFixedSize(300, 180)
        
        layout = QVBoxLayout(self)
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Username")
        
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        
        layout.addWidget(self.user_input)
        layout.addWidget(self.pass_input)
        
        self.lbl_status = QLabel("")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_status)
        
        btn = QPushButton("Login")
        btn.setProperty("class", "primary")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self.do_login)
        layout.addWidget(btn)

        # Skip Button
        btn_skip = QPushButton("Skip login for now")
        btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_skip.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COL_TEXT_DIM};
                border: none;
                font-size: 11px;
            }}
            QPushButton:hover {{ color: {COL_ACCENT}; text-decoration: underline; }}
        """)
        btn_skip.clicked.connect(self.skipSignal.emit)
        layout.addWidget(btn_skip)

    def do_login(self):
        self.lbl_status.setText("Connecting...")
        QApplication.processEvents()
        u = self.user_input.text()
        p = self.pass_input.text()
        res = self.client.login(u, p)
        if res['status'] == 'success':
            self.settings.setValue("u", u)
            self.settings.setValue("p", p)
            self.loginSuccess.emit()
        else:
            self.lbl_status.setText("Login failed")

class MainWindow(QMainWindow):
    logoutSignal = pyqtSignal()
    def __init__(self, client):
        super().__init__()
        self.client = client
        self.setWindowTitle("AIVAN Veil Extractor")
        self.resize(1100, 750)
        
        central_container = QWidget(); self.setCentralWidget(central_container)
        main_layout = QVBoxLayout(central_container); main_layout.setContentsMargins(0, 0, 0, 0); main_layout.setSpacing(0)
        
        # Header
        header_frame = QFrame()
        header_frame.setStyleSheet(f"background-color: {COL_BG_SEC}; border: none;") 
        
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 0, 15, 0) 
        header_layout.setSpacing(15) 
        
        # Logo
        logo_label = QLabel()
        logo_path = resource_path("AIVAN_logo.png")

        if os.path.exists(logo_path):
            orig = QPixmap(logo_path)
            target_h = 20 # Compact height
            aspect = orig.width() / orig.height()
            target_w = int(target_h * aspect)
            
            # x3 quality render
            final_pix = orig.scaled(target_w * 3, target_h * 3, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(final_pix); logo_label.setScaledContents(True); logo_label.setFixedSize(target_w, target_h)
        else:
            logo_label.setText("AIVAN"); logo_label.setStyleSheet(f"font-weight: bold; color: {COL_ACCENT}; font-size: 18px; font-family: 'Konexy Personal Use';")
        
        header_layout.addWidget(logo_label, 0, Qt.AlignmentFlag.AlignVCenter)
        
        # Tab Buttons
        self.tab_group = QButtonGroup(self); self.tab_group.setExclusive(True); self.tab_group.buttonClicked.connect(self.on_tab_clicked)
        tabs_layout = QHBoxLayout(); tabs_layout.setSpacing(10); tabs_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        tab_names = ["rutracker", "pinterest", "youtube", "tiktok", "reels/posts"]
        self.tab_buttons = {}; self.tab_ids_map = {}
        for i, name in enumerate(tab_names):
            btn = QPushButton(name); btn.setCheckable(True); btn.setCursor(Qt.CursorShape.PointingHandCursor); btn.setProperty("class", "nav-tab")
            if i == 0: btn.setChecked(True)
            self.tab_group.addButton(btn, i); tabs_layout.addWidget(btn)
            cfg_id = "instagram" if name == "reels/posts" else name
            self.tab_buttons[cfg_id] = btn; self.tab_ids_map[i] = cfg_id
        header_layout.addLayout(tabs_layout); header_layout.addStretch() 
        
        # Right Buttons
        right_btns_layout = QHBoxLayout(); right_btns_layout.setSpacing(10)
        btn_save = QPushButton("Save List"); btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet(f"QPushButton {{ background: transparent; color: {COL_TEXT_DIM}; border: 1px solid {COL_BORDER}; padding: 4px 12px; border-radius: 3px; font-weight: bold; }} QPushButton:hover {{ border-color: {COL_ACCENT}; color: {COL_ACCENT}; }}")
        btn_save.clicked.connect(self.open_save_list)
        btn_logout = QPushButton("Logout"); btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_logout.setStyleSheet(f"QPushButton {{ background: {COL_BG_SEC}; color: {COL_DANGER}; border: 1px solid {COL_BORDER}; padding: 4px 12px; border-radius: 3px; font-weight: bold; }} QPushButton:hover {{ background: {COL_DANGER}; color: {COL_TEXT_MAIN}; }}")
        btn_logout.clicked.connect(self.logout)
        right_btns_layout.addWidget(btn_save); right_btns_layout.addWidget(btn_logout); header_layout.addLayout(right_btns_layout)
        
        main_layout.addWidget(header_frame)
        
        self.stack = QStackedWidget()
        self.rutracker_tab = RutrackerWidget(self.client); self.rutracker_tab.addToWatchlistSignal.connect(self.add_to_watchlist)
        self.w_pinterest = PinterestWidget(); self.w_youtube = YoutubeWidget(); self.w_tiktok = TikTokWidget(); self.w_insta = InstagramWidget()
        
        for w in [self.w_pinterest, self.w_youtube, self.w_tiktok, self.w_insta]: w.settingsChanged.connect(self.update_tab_style)
        
        self.stack.addWidget(self.rutracker_tab); self.stack.addWidget(self.w_pinterest); self.stack.addWidget(self.w_youtube); self.stack.addWidget(self.w_tiktok); self.stack.addWidget(self.w_insta)
        main_layout.addWidget(self.stack)
        
        self.watchlist_win = None; self.update_all_styles()

    def on_tab_clicked(self, btn):
        self.stack.setCurrentIndex(self.tab_group.id(btn))
    def update_tab_style(self, tab_id, settings_dict):
        if isinstance(settings_dict, dict):
             glow_color = settings_dict.get("glow_color", COL_ACCENT)
             opacity = settings_dict.get("glow_opacity", 40)
        else:
             glow_color = settings_dict
             opacity = 40
        c = QColor(glow_color); 
        rgba_str = f"rgba({c.red()},{c.green()},{c.blue()},{opacity/100:.2f})"
        btn = self.tab_buttons.get(tab_id)
        if btn:
            btn.setStyleSheet(f"""
                QPushButton:checked {{
                    color: {COL_TEXT_MAIN};
                    border-bottom: 2px solid {glow_color};
                    background: qlineargradient(x1:0, y1:1, x2:0, y2:0, stop:0 {rgba_str}, stop:1 transparent);
                }}
                QPushButton:hover {{ color: {COL_TEXT_MAIN}; }}
            """)
    def update_all_styles(self):
        for name in ["pinterest", "youtube", "tiktok", "instagram"]:
            cfg = TabConfigManager.get_tab_config(name)
            self.update_tab_style(name, cfg)
        self.update_tab_style("rutracker", {"glow_color": COL_ACCENT, "glow_opacity": 40})
    def open_save_list(self):
        if not self.watchlist_win: self.watchlist_win = WatchListWindow(); self.watchlist_win.openTopicRequested.connect(self.load_from_watchlist)
        self.watchlist_win.show()
    def add_to_watchlist(self, item_data):
        if not self.watchlist_win: self.watchlist_win = WatchListWindow(); self.watchlist_win.openTopicRequested.connect(self.load_from_watchlist)
        self.watchlist_win.add_item(item_data)
    def load_from_watchlist(self, topic_id):
        self.tab_group.button(0).setChecked(True); self.stack.setCurrentIndex(0); self.rutracker_tab.load_topic_by_id(topic_id)
    def logout(self):
        QSettings("MyPetProject", "RutrackerApp").clear(); self.logoutSignal.emit()

class App:
    def __init__(self):
        # --- LOAD FONTS FOR EXE ---
        fonts = ["Konexy Personal Use.ttf", "PlayfairDisplay-Regular.ttf"]
        for f in fonts:
            fp = resource_path(f)
            if os.path.exists(fp): QFontDatabase.addApplicationFont(fp)

        self.client = RutrackerClient()
        self.settings = QSettings("MyPetProject", "RutrackerApp")
        
        style = GLOBAL_STYLESHEET_TEMPLATE.format(
            bg_app=COL_BG_APP, bg_sec=COL_BG_SEC, bg_hover=COL_BG_HOVER, 
            text_main=COL_TEXT_MAIN, text_dim=COL_TEXT_DIM, 
            accent=COL_ACCENT, border=COL_BORDER, btn_text=COL_BTN_TEXT
        )
        QApplication.instance().setStyleSheet(style)
        
        if self.settings.value("u"):
            if self.client.login(self.settings.value("u"), self.settings.value("p"))['status'] == 'success':
                self.start_main()
            else: 
                self.start_login()
        else: 
            self.start_login()

    def start_login(self):
        self.win = LoginWindow(self.client)
        self.win.loginSuccess.connect(self.start_main)
        # Safe connect
        if hasattr(self.win, 'skipSignal'):
            self.win.skipSignal.connect(self.start_main)
            
        icon_path = resource_path("icon.ico")
        if os.path.exists(icon_path):
            self.win.setWindowIcon(QIcon(icon_path))
        self.win.show()

    def start_main(self):
        if hasattr(self, 'win'): self.win.close()
        self.win = MainWindow(self.client)
        self.win.logoutSignal.connect(self.logout)
        
        icon_path = resource_path("icon.ico")
        if os.path.exists(icon_path):
            self.win.setWindowIcon(QIcon(icon_path))
        self.win.show()

    def logout(self):
        if hasattr(self, 'win'): self.win.close()
        self.start_login()

if __name__ == "__main__":
    if os.name == 'nt':
        myappid = 'AIVAN.Veil.Ext.v1.0' 
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 9))
    
    icon_path = resource_path("icon.ico")
    if not os.path.exists(icon_path): icon_path = "icon.ico"

    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
        
    ex = App()
    sys.exit(app.exec())