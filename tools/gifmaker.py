import sys
import os
import json
import math
import random
import numpy as np
import imageio.v2 as imageio

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QComboBox, 
                             QMessageBox, QFrame, QDialog, QFormLayout, 
                             QSpinBox, QColorDialog, QFileDialog, QCheckBox)
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import (QPainter, QPixmap, QColor, QLinearGradient, QImage)

# --- CONSTANTS ---
COL_BG_APP = "#1e1e1e"
COL_BG_SEC = "#252525"
COL_TEXT_MAIN = "#dcdcdc"
COL_ACCENT = "#c3b986"
COL_BORDER = "#333333"
COL_DK_TILE_TOP = "#1e1e1e"
COL_DK_TILE_BOTTOM = "#44412f"

# --- CONFIG MANAGER ---
class TabConfigManager:
    DEFAULTS = {
        "youtube": {
            "title_text": "YouTube Converter", "tile_size": 22, "texture_quality": 64,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC2.png"
        },
        "tiktok": {
            "title_text": "TikTok Downloader", "tile_size": 22, "texture_quality": 64,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC3.png"
        },
        "instagram": {
            "title_text": "Instagram Reels", "tile_size": 22, "texture_quality": 64,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC4.png"
        },
        "pinterest": {
            "title_text": "Pinterest Extractor", "tile_size": 22, "texture_quality": 64,
            "bg_mode": "solid", "bg_color": "#89825e", "grad_start": "#1e1e1e", "grad_end": "#89825e",
            "icon_file": "DC.png"
        }
    }

    @staticmethod
    def load_external_config():
        filename = "tabs_config.json"
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for profile, settings in data.items():
                        if profile in TabConfigManager.DEFAULTS:
                            TabConfigManager.DEFAULTS[profile].update(settings)
                        else:
                            TabConfigManager.DEFAULTS[profile] = settings
                print("Config loaded from tabs_config.json")
            except Exception as e:
                print(f"Error loading config: {e}")

    @staticmethod
    def get_config(profile_name):
        return TabConfigManager.DEFAULTS.get(profile_name, TabConfigManager.DEFAULTS.get("youtube", {})).copy()

# --- CUSTOMIZE DIALOG ---
class CustomizeDialog(QDialog):
    def __init__(self, current_settings, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Customize Visuals")
        self.resize(350, 500)
        self.settings = current_settings
        self.setStyleSheet(f"background-color: {COL_BG_APP}; color: {COL_TEXT_MAIN};")
        
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.sb_size = QSpinBox(); self.sb_size.setRange(10, 200); self.sb_size.setValue(self.settings.get("tile_size", 22))
        form.addRow("Tile Size:", self.sb_size)

        self.btn_bg = QPushButton(self.settings.get("bg_color")); self.btn_bg.clicked.connect(lambda: self.pick_color(self.btn_bg))
        form.addRow("BG Color:", self.btn_bg)
        
        self.btn_grad_s = QPushButton(self.settings.get("grad_start")); self.btn_grad_s.clicked.connect(lambda: self.pick_color(self.btn_grad_s))
        form.addRow("Grad Start:", self.btn_grad_s)

        self.btn_grad_e = QPushButton(self.settings.get("grad_end")); self.btn_grad_e.clicked.connect(lambda: self.pick_color(self.btn_grad_e))
        form.addRow("Grad End:", self.btn_grad_e)

        self.combo_mode = QComboBox(); self.combo_mode.addItems(["solid", "gradient"])
        self.combo_mode.setCurrentText(self.settings.get("bg_mode", "solid"))
        form.addRow("Mode:", self.combo_mode)

        self.lbl_icon = QLabel(self.settings.get("icon_file", "DC.png"))
        btn_icon = QPushButton("Select Icon"); btn_icon.clicked.connect(self.select_icon)
        form.addRow(self.lbl_icon, btn_icon)

        layout.addLayout(form)
        
        btn_apply = QPushButton("Apply"); btn_apply.setStyleSheet(f"background: {COL_ACCENT}; color: #000; font-weight: bold; padding: 10px;")
        btn_apply.clicked.connect(self.accept)
        layout.addWidget(btn_apply)

    def pick_color(self, btn):
        c = QColorDialog.getColor(QColor(btn.text()), self)
        if c.isValid(): btn.setText(c.name()); btn.setStyleSheet(f"background-color: {c.name()}")

    def select_icon(self):
        f, _ = QFileDialog.getOpenFileName(self, "Select Icon", "", "Images (*.png *.jpg)")
        if f: self.lbl_icon.setText(os.path.basename(f))

    def get_data(self):
        data = self.settings.copy()
        data.update({
            "tile_size": self.sb_size.value(),
            "bg_color": self.btn_bg.text(),
            "grad_start": self.btn_grad_s.text(),
            "grad_end": self.btn_grad_e.text(),
            "bg_mode": self.combo_mode.currentText(),
            "icon_file": self.lbl_icon.text()
        })
        return data

# --- CORE VISUAL WIDGET ---
class DynamicBackgroundWidget(QWidget):
    def __init__(self, profile_name="youtube", parent=None):
        super().__init__(parent)
        self.settings = TabConfigManager.get_config(profile_name)
        
        self.cols_top = 0; self.rows_top = 0; self.grid_state_top = None
        self.cols_bottom = 0; self.rows_bottom = 0; self.grid_state_bottom = None
        self.sprites_top = []; self.sprites_bottom = []
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.step_animation)
        self.timer.start(41) 
        
        self.apply_settings()

    def update_profile(self, profile_name):
        self.settings = TabConfigManager.get_config(profile_name)
        self.apply_settings()

    def update_custom_settings(self, new_settings):
        self.settings = new_settings
        self.apply_settings()

    def apply_settings(self):
        self.v_size_top = self.settings.get("tile_size", 22)
        self.v_size_bottom = max(1, self.v_size_top // 2)
        self.bg_mode = self.settings.get("bg_mode", "solid")
        self.bg_color = QColor(self.settings.get("bg_color", "#89825e"))
        self.grad_start = QColor(self.settings.get("grad_start", "#1e1e1e"))
        self.grad_end = QColor(self.settings.get("grad_end", "#89825e"))
        
        icon_file = self.settings.get("icon_file", "DC.png")
        pix = QPixmap()
        
        paths = [icon_file, os.path.join("icon_lib", icon_file), os.path.basename(icon_file)]
        loaded = False
        for p in paths:
            if os.path.exists(p): 
                pix.load(p)
                loaded = True
                break
        
        if not loaded:
            print(f"Warning: Icon {icon_file} not found. Using fallback.")

        qual = self.settings.get("texture_quality", 64)
        self.sprites_bottom = self.bake_sprites(pix, qual, COL_DK_TILE_BOTTOM)
        self.sprites_top = self.bake_sprites(pix, qual, COL_DK_TILE_TOP)
        
        self.resizeEvent(None)
        self.update()

    def bake_sprites(self, source_pixmap, quality_size, color_hex):
        sprites = []
        base_tile = QPixmap(quality_size, quality_size)
        base_tile.fill(Qt.GlobalColor.transparent)
        painter = QPainter(base_tile)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        
        if not source_pixmap.isNull():
            scaled = source_pixmap.scaled(quality_size, quality_size, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(0, 0, scaled)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
            painter.fillRect(base_tile.rect(), QColor(color_hex))
        else:
            painter.setBrush(QColor(color_hex))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(2, 2, quality_size-4, quality_size-4)
            
        painter.end()
        
        center = QPointF(quality_size/2, quality_size/2)
        for angle in [0, 90, 180, 270]:
            if angle == 0: sprites.append(base_tile)
            else:
                rotated = QPixmap(quality_size, quality_size); rotated.fill(Qt.GlobalColor.transparent)
                p = QPainter(rotated); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
                p.translate(center); p.rotate(angle); p.translate(-center); p.drawPixmap(0, 0, base_tile); p.end()
                sprites.append(rotated)
        return sprites

    def resizeEvent(self, event):
        if self.width() <= 0: return
        self.cols_top = math.ceil(self.width() / self.v_size_top) + 1
        self.rows_top = math.ceil(self.height() / self.v_size_top) + 1
        self.grid_state_top = np.random.randint(0, 4, size=(self.rows_top, self.cols_top))
        
        self.cols_bottom = math.ceil(self.width() / self.v_size_bottom) + 1
        self.rows_bottom = math.ceil(self.height() / self.v_size_bottom) + 1
        self.grid_state_bottom = np.random.randint(0, 4, size=(self.rows_bottom, self.cols_bottom))

    def step_animation(self):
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
        
        if self.bg_mode == "gradient":
            grad = QLinearGradient(0, 0, 0, self.height())
            grad.setColorAt(0, self.grad_start); grad.setColorAt(1, self.grad_end)
            painter.fillRect(self.rect(), grad)
        else: painter.fillRect(self.rect(), self.bg_color)

        if self.grid_state_top is None: return

        # Draw Layers
        for (v_size, sprites, grid, rows, cols) in [
            (self.v_size_bottom, self.sprites_bottom, self.grid_state_bottom, self.rows_bottom, self.cols_bottom),
            (self.v_size_top, self.sprites_top, self.grid_state_top, self.rows_top, self.cols_top)
        ]:
            if not sprites: continue
            for r in range(rows):
                for c in range(cols):
                    if r >= grid.shape[0] or c >= grid.shape[1]: continue
                    idx = grid[r][c]
                    painter.drawPixmap(QRectF(c*v_size, r*v_size, v_size, v_size), sprites[idx], QRectF(sprites[idx].rect()))

# --- MAIN WINDOW ---
class PresentationWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Veil Dynamic Background - Presentation Mode")
        self.resize(1000, 600)
        self.setStyleSheet(f"background-color: {COL_BG_APP}; color: {COL_TEXT_MAIN};")

        TabConfigManager.load_external_config()

        central = QWidget(); self.setCentralWidget(central)
        layout = QVBoxLayout(central); layout.setContentsMargins(0,0,0,0)

        self.bg_widget = DynamicBackgroundWidget()
        layout.addWidget(self.bg_widget, stretch=1)

        # CONTROL PANEL
        controls = QFrame()
        controls.setStyleSheet(f"background-color: {COL_BG_SEC}; border-top: 1px solid {COL_BORDER};")
        controls.setFixedHeight(120) # Увеличили высоту для настроек сжатия
        
        # Используем Grid для плотной компоновки
        c_grid = QVBoxLayout(controls)
        
        # Row 1: Profile & Res & Format
        row1 = QHBoxLayout()
        
        row1.addWidget(QLabel("Profile:"))
        self.combo_profiles = QComboBox()
        self.combo_profiles.addItems(list(TabConfigManager.DEFAULTS.keys()))
        self.combo_profiles.currentTextChanged.connect(self.bg_widget.update_profile)
        self.combo_profiles.setStyleSheet(f"background: {COL_BG_APP}; padding: 3px; color: {COL_TEXT_MAIN}; border: 1px solid {COL_BORDER};")
        row1.addWidget(self.combo_profiles)

        row1.addWidget(QLabel("Res:"))
        self.combo_res = QComboBox()
        self.combo_res.addItems(["Window Size", "720x720", "1080x1080", "1440x1440"])
        self.combo_res.setCurrentText("1440x1440")
        self.combo_res.setStyleSheet(f"background: {COL_BG_APP}; padding: 3px; color: {COL_TEXT_MAIN}; border: 1px solid {COL_BORDER};")
        row1.addWidget(self.combo_res)
        
        # Format selector
        row1.addWidget(QLabel("Fmt:"))
        self.combo_fmt = QComboBox()
        self.combo_fmt.addItems(["GIF", "MP4"])
        self.combo_fmt.setStyleSheet(f"background: {COL_BG_APP}; padding: 3px; color: {COL_TEXT_MAIN}; border: 1px solid {COL_BORDER};")
        row1.addWidget(self.combo_fmt)
        
        btn_cust = QPushButton("Customize")
        btn_cust.clicked.connect(self.open_customize)
        btn_cust.setStyleSheet(f"background: {COL_BG_APP}; padding: 3px 10px; border: 1px solid {COL_ACCENT}; color: {COL_ACCENT}; border-radius: 4px;")
        row1.addWidget(btn_cust)
        
        row1.addStretch()
        c_grid.addLayout(row1)

        # Row 2: Compression Settings
        row2 = QHBoxLayout()
        
        self.chk_optimize = QCheckBox("Optimize (Slow)")
        self.chk_optimize.setChecked(True)
        self.chk_optimize.setStyleSheet(f"color: {COL_TEXT_MAIN};")
        row2.addWidget(self.chk_optimize)
        
        row2.addWidget(QLabel("Colors (GIF):"))
        self.spin_colors = QSpinBox()
        self.spin_colors.setRange(2, 256)
        self.spin_colors.setValue(256) # 256 is max standard for GIF
        self.spin_colors.setStyleSheet(f"background: {COL_BG_APP}; color: {COL_TEXT_MAIN};")
        self.spin_colors.setToolTip("Lower values = Smaller file, but banding occurs")
        row2.addWidget(self.spin_colors)
        
        row2.addStretch()

        self.btn_render = QPushButton("RENDER")
        self.btn_render.clicked.connect(self.render)
        self.btn_render.setStyleSheet(f"background: {COL_ACCENT}; color: #1e1e1e; font-weight: bold; padding: 6px 20px; border-radius: 4px;")
        row2.addWidget(self.btn_render)
        
        c_grid.addLayout(row2)

        layout.addWidget(controls)

    def open_customize(self):
        dlg = CustomizeDialog(self.bg_widget.settings, self)
        if dlg.exec():
            new_set = dlg.get_data()
            self.bg_widget.update_custom_settings(new_set)

    def get_unique_filename(self, base_name):
        if not os.path.exists(base_name):
            return base_name
        
        filename, extension = os.path.splitext(base_name)
        counter = 1
        while True:
            new_name = f"{filename}_{counter}{extension}"
            if not os.path.exists(new_name):
                return new_name
            counter += 1

    def render(self):
        FPS = 24
        SECONDS = 5
        TOTAL_FRAMES = FPS * SECONDS
        
        fmt = self.combo_fmt.currentText().lower() # gif or mp4
        ext = f".{fmt}"
        OUTPUT_FILE = self.get_unique_filename(f"render{ext}")

        self.btn_render.setEnabled(False)
        self.btn_render.setText("Preparing...")
        QApplication.processEvents()

        self.bg_widget.timer.stop()

        # --- RESIZE LOGIC ---
        res_text = self.combo_res.currentText()
        original_policy = self.bg_widget.sizePolicy()
        original_min = self.bg_widget.minimumSize()
        original_max = self.bg_widget.maximumSize()
        original_size = self.bg_widget.size()

        is_resized = False
        target_w, target_h = 0, 0

        if "x" in res_text:
            try:
                target_w, target_h = map(int, res_text.split("x"))
                self.bg_widget.setFixedSize(target_w, target_h)
                is_resized = True
                QApplication.processEvents()
            except:
                print("Error parsing resolution, using window size")
        
        frames = []
        print(f"Starting Render: {TOTAL_FRAMES} frames. Output: {OUTPUT_FILE}")

        try:
            # Capture Frames
            for i in range(TOTAL_FRAMES):
                self.bg_widget.step_animation()
                
                pixmap = self.bg_widget.grab()
                qimage = pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888)
                
                width = qimage.width()
                height = qimage.height()
                
                ptr = qimage.constBits()
                ptr.setsize(qimage.sizeInBytes())
                
                arr = np.array(ptr).reshape(height, width, 4)
                arr = arr.copy()
                
                # Format specific color handling
                if fmt == "gif":
                    arr_rgb = arr[:, :, :3] # GIF usually RGB
                else:
                    arr_rgb = arr[:, :, :3] # MP4 also RGB usually
                
                frames.append(arr_rgb)
                
                if i % 10 == 0:
                    self.btn_render.setText(f"Capturing {int((i/TOTAL_FRAMES)*100)}%...")
                    QApplication.processEvents()

            # SAVE
            self.btn_render.setText("Saving/Encoding...")
            QApplication.processEvents()
            
            if fmt == "gif":
                # GIF OPTIMIZATION
                opt = self.chk_optimize.isChecked()
                colors = self.spin_colors.value()
                
                # imageio mimsave params for GIF
                # duration = seconds per frame
                imageio.mimsave(OUTPUT_FILE, frames, fps=FPS, loop=0, 
                                optimize=opt, 
                                palettesize=colors)
                                
            elif fmt == "mp4":
                # MP4 SAVING (Much smaller!)
                # quality=5-9 (9 is high)
                imageio.mimsave(OUTPUT_FILE, frames, fps=FPS, quality=8, macro_block_size=None)

            QMessageBox.information(self, "Success", f"Saved to:\n{os.path.abspath(OUTPUT_FILE)}\nSize: {os.path.getsize(OUTPUT_FILE)/1024/1024:.2f} MB")

        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Render failed: {str(e)}\n(Check console for details)")
        
        finally:
            # --- RESTORE ---
            if is_resized:
                self.bg_widget.setMinimumSize(original_min)
                self.bg_widget.setMaximumSize(original_max)
                self.bg_widget.setSizePolicy(original_policy)
                self.bg_widget.resize(original_size)
            
            self.btn_render.setText("RENDER")
            self.btn_render.setEnabled(True)
            self.bg_widget.timer.start(41)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = PresentationWindow()
    win.show()
    sys.exit(app.exec())