import json, random
from pathlib import Path
from typing import Dict, Optional
from PyQt5 import QtCore, QtGui, QtWidgets

# ────────── tweakable layout constants ──────────
TILE_SIZE        = 300
LABEL_HEIGHT     = 28
GRID_COLS        = 5
GRID_SPACING     = 14
PLUS_ICON_STROKE = 10
PLUS_ICON_MARGIN = 30
# 50 % bigger stats elements
STATS_THUMB_SIZE = 90          # was 60
BAR_MAX_WIDTH    = 450         # was 300
BAR_HEIGHT       = 45          # was 30
WINDOW_WIDTH     = 1000
WINDOW_HEIGHT    = 700
HEADER_HEIGHT    = 100         # was 80
# ────────────────────────────────────────────────

APP_DIR   = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "data.json"

DARK_BG   = "#151515"
PANEL_BG  = "#262626"
LOGO_BG   = "#303030"   # slightly lighter than header for badges
ACCENT    = "#d60000"
ACCENT_HL = "#ff2b2b"

# ────────── persistence ──────────
def load_data() -> Dict:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text("utf-8"))
    return {"cars": {}, "voters": []}

def save_data(data: Dict):
    DATA_FILE.write_text(json.dumps(data, indent=2), "utf-8")

def numeric_sort_key(val: str):
    return (0, int(val)) if val.isdigit() else (1, val.lower())

# ────────── widgets ──────────
class CarTile(QtWidgets.QFrame):
    clicked = QtCore.pyqtSignal(str)
    def __init__(self, car_num: str, is_add=False, parent=None):
        super().__init__(parent)
        self.car_num, self.is_add = car_num, is_add
        self.setFixedSize(TILE_SIZE, TILE_SIZE + LABEL_HEIGHT)
        self.setFrameShape(QtWidgets.QFrame.StyledPanel)
        self._build_ui(); self._default_style()

    def _build_ui(self):
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(2,2,2,2); lay.setSpacing(4)
        self.img = QtWidgets.QLabel(alignment=QtCore.Qt.AlignCenter); self.img.setFixedHeight(TILE_SIZE)
        self.txt = QtWidgets.QLabel(alignment=QtCore.Qt.AlignCenter)
        f = self.txt.font(); f.setBold(True); f.setPointSize(11); self.txt.setFont(f); self.txt.setStyleSheet("color:white")
        lay.addWidget(self.img); lay.addWidget(self.txt)
        if self.is_add: self._draw_plus(); self.txt.setText("")
        else: self._set_pixmap(); self.txt.setText(self.car_num)

    def _default_style(self):
        self.setStyleSheet(f"""
        QFrame         {{ background:{PANEL_BG}; border:none; }}
        QScrollArea    {{ background:{DARK_BG}; border:none; }}
        QPushButton    {{ background:{ACCENT}; color:white; border:none; border-radius:4px; }}
        QPushButton:hover {{ background:{ACCENT_HL}; }}
        """)

    def _draw_plus(self):
        pix = QtGui.QPixmap(TILE_SIZE, TILE_SIZE); pix.fill(QtGui.QColor(PANEL_BG))
        p = QtGui.QPainter(pix); p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setPen(QtGui.QPen(QtCore.Qt.gray, PLUS_ICON_STROKE))
        mid,m = TILE_SIZE//2, PLUS_ICON_MARGIN
        p.drawLine(mid, m, mid, TILE_SIZE-m); p.drawLine(m, mid, TILE_SIZE-m, mid); p.end()
        self.img.setPixmap(pix)

    def _set_pixmap(self):
        pth = APP_DIR / f"{self.car_num}.png"
        if pth.exists():
            pix = QtGui.QPixmap(str(pth)).scaled(TILE_SIZE,TILE_SIZE, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            self.img.setPixmap(pix)
        else:
            blank = QtGui.QPixmap(TILE_SIZE,TILE_SIZE); blank.fill(QtGui.QColor(PANEL_BG)); self.img.setPixmap(blank)

    def mousePressEvent(self, _): self.clicked.emit(self.car_num if not self.is_add else "+")

class StatsPage(QtWidgets.QScrollArea):
    def __init__(self, data: Dict, parent=None):
        super().__init__(parent); self.setWidgetResizable(True)
        self.setFrameShape(QtWidgets.QFrame.NoFrame)
        cont = QtWidgets.QWidget(); self.setWidget(cont)
        cont.setStyleSheet(f"background: {DARK_BG};")
        vbox = QtWidgets.QVBoxLayout(cont); vbox.setSpacing(18); vbox.setContentsMargins(10,10,10,10)
        cars = sorted(data["cars"].items(), key=lambda x: x[1]["votes"], reverse=True)
        max_votes = max((i["votes"] for _,i in cars), default=1)
        for car_num, info in cars:
            h = QtWidgets.QHBoxLayout()

            # thumbnail
            thumb = QtWidgets.QLabel()
            pix = QtGui.QPixmap(str(APP_DIR/f"{car_num}.png"))
            if pix.isNull(): pix = QtGui.QPixmap(TILE_SIZE,TILE_SIZE); pix.fill(QtGui.QColor(PANEL_BG))
            thumb.setPixmap(pix.scaled(STATS_THUMB_SIZE, STATS_THUMB_SIZE,
                                       QtCore.Qt.KeepAspectRatio,
                                       QtCore.Qt.SmoothTransformation))
            h.addWidget(thumb)

            # label
            lbl = QtWidgets.QLabel(f" Car {car_num}")
            lf = lbl.font(); lf.setPointSize(14); lf.setBold(True); lbl.setFont(lf)
            lbl.setStyleSheet("color:white")
            h.addWidget(lbl,0,QtCore.Qt.AlignVCenter)

            # vote bar
            ratio = info["votes"]/max_votes if max_votes else 0
            bar = QtWidgets.QWidget()
            bar.setFixedSize(max(int(ratio*BAR_MAX_WIDTH),2), BAR_HEIGHT)
            bar.setStyleSheet(f"background:{QtGui.QColor(*[random.randint(60,220) for _ in range(3)]).name()}; border-radius:4px;")
            h.addWidget(bar,0,QtCore.Qt.AlignVCenter)

            # votes count
            votes = QtWidgets.QLabel(str(info["votes"]))
            vf = votes.font(); vf.setPointSize(14); votes.setFont(vf)
            votes.setStyleSheet("color:white"); votes.setMinimumWidth(60)
            h.addWidget(votes,0,QtCore.Qt.AlignVCenter)

            h.addStretch(); vbox.addLayout(h)
        vbox.addStretch()

# ────────── Main window ──────────
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Car voting")
        self.data = load_data(); self.sel_car = self.sel_tile = None
        self._apply_dark_theme(); self._build_ui(); self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)

    # ----- THEME -----
    def _apply_dark_theme(self):
        pal = self.palette()
        pal.setColor(QtGui.QPalette.Window, QtGui.QColor(DARK_BG))
        pal.setColor(QtGui.QPalette.Base, QtGui.QColor(DARK_BG))
        pal.setColor(QtGui.QPalette.Text, QtCore.Qt.white)
        self.setPalette(pal)

        scroll_style = f"""
            QScrollArea {{
                background: {DARK_BG};
                border: none;
            }}
            QScrollArea::viewport {{
                background: {DARK_BG};
            }}
            QScrollBar:vertical {{
                background: {PANEL_BG};
                width: 12px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {ACCENT};
                min-height: 20px;
                border-radius: 6px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                background: none;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
            }}
            QScrollBar:horizontal {{
                background: {PANEL_BG};
                height: 12px;
                margin: 0px;
            }}
            QScrollBar::handle:horizontal {{
                background: {ACCENT};
                min-width: 20px;
                border-radius: 6px;
            }}
        """
        self.setStyleSheet(scroll_style)

    # ----- UI BUILD -----
    def _build_ui(self):
        central = QtWidgets.QWidget(); self.setCentralWidget(central)
        main_v = QtWidgets.QVBoxLayout(central)
        main_v.setContentsMargins(0, 0, 0, 10)
        main_v.setSpacing(8)

        # ---- Header ----
        head_wrap = QtWidgets.QWidget(); head_wrap.setFixedHeight(HEADER_HEIGHT)
        head_wrap.setStyleSheet(f"background:{PANEL_BG};")
        header = QtWidgets.QHBoxLayout(head_wrap); header.setSpacing(20)

        # sponsor logos block
        left_block = QtWidgets.QHBoxLayout(); left_block.setSpacing(8)
        for logo in ("sleeperzz.png", "commite.png"):
            badge = QtWidgets.QFrame()
            #badge.setStyleSheet(f"background:{LOGO_BG}; border:none; border-radius:6px;")
            badge_lay = QtWidgets.QHBoxLayout(badge); badge_lay.setContentsMargins(6,6,6,6)
            lbl = QtWidgets.QLabel()
            pth = APP_DIR / logo
            if pth.exists():
                lbl.setPixmap(QtGui.QPixmap(str(pth))
                              .scaled(200,120,
                                      QtCore.Qt.KeepAspectRatio,
                                      QtCore.Qt.SmoothTransformation))
            badge_lay.addWidget(lbl)
            left_block.addWidget(badge, 0, QtCore.Qt.AlignVCenter)

        # title
        title = QtWidgets.QLabel("CAR GALLERY           ")
        title.setStyleSheet("color:#f2eded")
        tf = title.font(); tf.setPointSize(37); tf.setBold(True); title.setFont(tf)

        center_wrap = QtWidgets.QWidget()
        center_lay  = QtWidgets.QHBoxLayout(center_wrap)
        center_lay.setContentsMargins(0,0,0,0)
        center_lay.addStretch()
        center_lay.addWidget(title)
        center_lay.addStretch()
        center_wrap.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)

        # stats button
        self.stats_btn = QtWidgets.QPushButton("Stats")
        sf = self.stats_btn.font(); sf.setPointSize(12); sf.setBold(True); self.stats_btn.setFont(sf)
        self.stats_btn.setStyleSheet(f"""
            QPushButton{{background:{ACCENT};color:white;border:none;padding:8px 22px;border-radius:4px;}}
            QPushButton:hover{{background:{ACCENT_HL};}}
        """); self.stats_btn.clicked.connect(self.toggle)

        header.addLayout(left_block)
        header.addWidget(center_wrap, 1)
        header.addWidget(self.stats_btn, 0)
        main_v.addWidget(head_wrap)

        # ---- Stack (gallery / stats) ----
        self.stack = QtWidgets.QStackedWidget(); main_v.addWidget(self.stack,1)

        gal_page = QtWidgets.QWidget(); gal_v = QtWidgets.QVBoxLayout(gal_page); gal_v.setContentsMargins(0,0,0,0)
        self.grid_container = QtWidgets.QWidget(); self.grid = QtWidgets.QGridLayout(self.grid_container)
        self.grid.setSpacing(GRID_SPACING); self.grid.setContentsMargins(0,0,0,0)
        self.grid_container.setStyleSheet(f"background: {DARK_BG};")
        scr = QtWidgets.QScrollArea(); scr.setWidgetResizable(True); scr.setWidget(self.grid_container); scr.setFrameShape(QtWidgets.QFrame.NoFrame)
        gal_v.addWidget(scr); self.stack.addWidget(gal_page)

        self.stats_page = QtWidgets.QWidget(); self.stack.addWidget(self.stats_page)

        # ---- Vote button ----
        self.vote_btn = QtWidgets.QPushButton("Vote"); self.vote_btn.setEnabled(False)
        vf = self.vote_btn.font(); vf.setPointSize(14); vf.setBold(True); self.vote_btn.setFont(vf)
        self.vote_btn.setFixedHeight(60)
        self.vote_btn.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self.vote_btn.setStyleSheet(f"""
            QPushButton{{background:{ACCENT};color:white;border:none;border-radius:4px;}}
            QPushButton:hover{{background:{ACCENT_HL};}}
        """)
        self.vote_btn.clicked.connect(self.vote)
        main_v.addWidget(self.vote_btn)

        self.refresh_gallery()

    # ---------- gallery helpers / logic ----------
    def refresh_gallery(self):
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w: w.deleteLater()
        cars = sorted(self.data["cars"].keys(), key=numeric_sort_key)
        for i,car in enumerate(cars):
            tile = CarTile(car); tile.clicked.connect(self.tile_clicked)
            r,c = divmod(i, GRID_COLS); self.grid.addWidget(tile,r,c)
        add = CarTile("+",is_add=True); add.clicked.connect(self.add_car)
        r,c = divmod(len(cars),GRID_COLS); self.grid.addWidget(add,r,c)

    def tile_clicked(self, car_num:str):
        sender:CarTile = self.sender()
        if self.sel_car == car_num:
            self.sel_car=None; self.vote_btn.setEnabled(False)
            if self.sel_tile: self.sel_tile._default_style(); self.sel_tile=None
            return
        self.sel_car=car_num; self.vote_btn.setEnabled(True)
        if self.sel_tile and self.sel_tile is not sender: self.sel_tile._default_style()
        sender.setStyleSheet(f"CarTile{{background:#4d0d0d;border:2px solid {ACCENT_HL};border-radius:6px;}}"); self.sel_tile=sender

    def add_car(self,_=None):
        num,ok = QtWidgets.QInputDialog.getText(self,"Add car","Car number:"); num=num.strip()
        if not ok or not num: return
        if num in self.data["cars"]:
            QtWidgets.QMessageBox.warning(self,"Exists",f"Car {num} already exists."); return
        self.data["cars"][num]={"votes":0}; save_data(self.data); self.refresh_gallery()

    def vote(self):
        if not self.sel_car: return
        email,ok = QtWidgets.QInputDialog.getText(self,"Vote","Your e-mail:"); email=email.strip().lower()
        if not ok or not email: return
        if email in self.data["voters"]:
            QtWidgets.QMessageBox.critical(self,"Duplicate","This e-mail has already voted!"); return
        self.data["cars"][self.sel_car]["votes"]+=1; self.data["voters"].append(email); save_data(self.data)
        QtWidgets.QMessageBox.information(self,"Thanks","Your vote has been recorded.")
        if self.sel_tile: self.sel_tile._default_style(); self.sel_tile=None
        self.sel_car=None; self.vote_btn.setEnabled(False); self.refresh_gallery()

    def toggle(self):
        if self.stack.currentIndex()==0:
            if self.stats_page: self.stack.removeWidget(self.stats_page); self.stats_page.deleteLater()
            self.stats_page = StatsPage(self.data); self.stack.insertWidget(1,self.stats_page)
            self.stack.setCurrentIndex(1); self.stats_btn.setText("Back"); self.vote_btn.hide()
        else:
            self.stack.setCurrentIndex(0); self.stats_btn.setText("Stats"); self.vote_btn.show()

# ────────── run ──────────
if __name__=="__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv); win = MainWindow(); win.show(); sys.exit(app.exec_())
