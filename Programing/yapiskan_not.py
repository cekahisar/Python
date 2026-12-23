import sys
import json
import os
import uuid
from datetime import datetime

from PySide6.QtCore import Qt, QDate, QTime, QTimer, QEvent, QSharedMemory
from PySide6.QtGui import QColor, QBrush, QFont, QAction, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QPushButton, QLineEdit, QDateEdit, QTimeEdit, QSizeGrip, QMenu,
    QSystemTrayIcon,
)

if sys.platform == "win32":
    import winreg

STARTUP_NAME = "YapiskanNotWidget"

BASE_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "gorevler.json")      # is_takip.py ile ortak dosya
SETTINGS_FILE = os.path.join(BASE_DIR, "not_ayar.json")  # konum, boyut, ayarlar

# (not zemini, başlık çubuğu, giriş kutusu, kenarlık)
THEMES = {
    "Sarı":    ("#fff59d", "#fdd835", "#fffde7", "#c9b800"),
    "Pembe":   ("#f8bbd0", "#f06292", "#fce4ec", "#c2185b"),
    "Mavi":    ("#bbdefb", "#64b5f6", "#e3f2fd", "#1976d2"),
    "Yeşil":   ("#c8e6c9", "#81c784", "#e8f5e9", "#388e3c"),
    "Turuncu": ("#ffe0b2", "#ffb74d", "#fff3e0", "#f57c00"),
    "Mor":     ("#e1bee7", "#ba68c8", "#f3e5f5", "#7b1fa2"),
}
TEXT = "#3e2723"
OVERDUE = "#b71c1c"
DONE_TEXT = "#6d6d4f"


def build_style(t):
    note, title, inp, border = t
    return f"""
QWidget#note {{ background: {note}; border: 1px solid {border}; }}
QWidget#bar {{ background: {title}; }}
QLabel {{ color: {TEXT}; }}
QPushButton {{ background: transparent; border: none; font-size: 15px; padding: 2px 7px; color: {TEXT}; }}
QPushButton:hover {{ background: rgba(0,0,0,40); }}
QPushButton:checked {{ background: rgba(0,0,0,60); }}
QPushButton#ekle {{ background: {title}; font-size: 13px; padding: 4px 10px; }}
QListWidget {{ background: transparent; border: none; color: {TEXT}; font-size: 13px; outline: 0; }}
QListWidget::item {{ padding: 4px 2px; border-bottom: 1px dashed rgba(0,0,0,40); }}
QListWidget::item:selected {{ background: rgba(0,0,0,25); color: {TEXT}; }}
QListWidget::indicator {{ width: 16px; height: 16px; border: 2px solid #4e342e; background: {inp}; border-radius: 3px; }}
QListWidget::indicator:checked {{ background: #2e7d32; border: 2px solid #1b5e20; }}
QLineEdit, QDateEdit, QTimeEdit {{ background: {inp}; color: {TEXT}; border: 1px solid {border}; padding: 3px; }}
"""


class Sticky(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("note")
        self.setWindowFlags(self.make_flags(False))
        self.settings = self.load_settings()
        self.theme_name = self.settings.get("renk", "Sarı")
        if self.theme_name not in THEMES:
            self.theme_name = "Sarı"
        self.setStyleSheet(build_style(THEMES[self.theme_name]))
        self.setMinimumSize(250, 260)

        self.settings = self.load_settings()
        self.tasks = []
        self.mtime = 0
        self.last_minute = ""

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Başlık çubuğu
        self.bar = QWidget()
        self.bar.setObjectName("bar")
        self.bar.setFixedHeight(34)
        bl = QHBoxLayout(self.bar)
        bl.setContentsMargins(8, 0, 4, 0)
        self.title = QLabel("Görevlerim")
        f = QFont()
        f.setBold(True)
        self.title.setFont(f)
        bl.addWidget(self.title)
        bl.addStretch()

        self.btn_add = QPushButton("+")
        self.btn_add.setCheckable(True)
        self.btn_add.setToolTip("Yeni görev")
        self.btn_add.toggled.connect(lambda on: self.add_panel.setVisible(on))
        self.btn_filter = QPushButton()
        self.btn_filter.setToolTip("Aktif / Tümü")
        self.btn_filter.clicked.connect(self.toggle_filter)
        self.btn_pin = QPushButton("📌")
        self.btn_pin.setCheckable(True)
        self.btn_pin.setToolTip("Hep üstte tut")
        self.btn_pin.toggled.connect(self.set_pin)
        self.btn_color = QPushButton("🎨")
        self.btn_color.setToolTip("Not rengi")
        self.btn_color.clicked.connect(self.choose_color)
        btn_close = QPushButton("–")
        btn_close.setToolTip("Gizle (sağ alttaki tepsiden tekrar açılır)")
        btn_close.clicked.connect(self.hide)
        for b in (self.btn_add, self.btn_filter, self.btn_color, self.btn_pin, btn_close):
            bl.addWidget(b)
        root.addWidget(self.bar)

        # Liste
        self.list = QListWidget()
        self.list.setWordWrap(True)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self.context_menu)
        self.list.itemChanged.connect(self.on_item_changed)
        root.addWidget(self.list, 1)

        # Ekleme paneli
        self.add_panel = QWidget()
        al = QVBoxLayout(self.add_panel)
        al.setContentsMargins(8, 4, 8, 4)
        self.input = QLineEdit()
        self.input.setPlaceholderText("Yeni görev yaz, Enter...")
        self.input.returnPressed.connect(self.add_task)
        al.addWidget(self.input)
        row = QHBoxLayout()
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd.MM.yyyy")
        self.time_edit = QTimeEdit(QTime.currentTime())
        self.time_edit.setDisplayFormat("HH:mm")
        ekle = QPushButton("Ekle")
        ekle.setObjectName("ekle")
        ekle.clicked.connect(self.add_task)
        row.addWidget(self.date_edit)
        row.addWidget(self.time_edit)
        row.addWidget(ekle)
        al.addLayout(row)
        self.add_panel.setVisible(False)
        root.addWidget(self.add_panel)

        # Boyutlandırma tutacağı
        grip_row = QHBoxLayout()
        grip_row.setContentsMargins(0, 0, 2, 2)
        grip_row.addStretch()
        grip_row.addWidget(QSizeGrip(self))
        root.addLayout(grip_row)

        # Ayarları uygula
        g = self.settings.get("geometry")
        if g:
            self.setGeometry(*g)
        else:
            self.resize(300, 380)
            self.move(60, 60)
        self.only_active = self.settings.get("only_active", True)
        self.update_filter_btn()
        if self.settings.get("pin", False):
            self.btn_pin.setChecked(True)

        self.reload_tasks()
        self.last_check = datetime.now()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(3000)
        self.setup_tray()

    # ---------- Ayar / veri ----------
    def load_settings(self):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_settings(self):
        r = self.geometry()
        self.settings.update({
            "geometry": [r.x(), r.y(), r.width(), r.height()],
            "pin": self.btn_pin.isChecked(),
            "only_active": self.only_active,
            "renk": self.theme_name,
        })
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=2)

    def reload_tasks(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
            self.mtime = os.path.getmtime(DATA_FILE)
        except (FileNotFoundError, json.JSONDecodeError):
            self.tasks = []
            self.mtime = 0
        self.refresh()

    def save_tasks(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        self.mtime = os.path.getmtime(DATA_FILE)

    # ---------- Renk ----------
    def make_icon(self):
        pm = QPixmap(32, 32)
        pm.fill(QColor(THEMES[self.theme_name][1]))
        return QIcon(pm)

    def choose_color(self):
        menu = QMenu(self)
        for name in THEMES:
            act = menu.addAction(name)
            act.triggered.connect(lambda _=False, n=name: self.apply_theme(n))
        menu.exec(self.btn_color.mapToGlobal(self.btn_color.rect().bottomLeft()))

    def apply_theme(self, name):
        self.theme_name = name
        self.setStyleSheet(build_style(THEMES[name]))
        if hasattr(self, "tray"):
            self.tray.setIcon(self.make_icon())
        self.save_settings()

    # ---------- Bildirim ----------
    def check_due(self):
        now = datetime.now()
        for t in self.tasks:
            if t["done"] or not t.get("time"):
                continue
            try:
                due = datetime.strptime(t["date"] + " " + t["time"], "%Y-%m-%d %H:%M")
            except ValueError:
                continue
            # son kontrolden bu yana saati gelen görevler
            if self.last_check < due <= now:
                self.notify(t, due)
        self.last_check = now

    def notify(self, task, due):
        QApplication.beep()
        if hasattr(self, "tray"):
            self.tray.showMessage("Görev zamanı", f'{task["text"]}\n{due:%d.%m.%Y %H:%M}',
                                  QSystemTrayIcon.Information, 15000)
        self.refresh()

    def tick(self):
        self.check_due()
        # Dosya başka yerden değiştiyse yeniden yükle; dakika değiştiyse gecikmeleri güncelle
        try:
            m = os.path.getmtime(DATA_FILE)
        except FileNotFoundError:
            m = 0
        if m != self.mtime:
            self.reload_tasks()
            return
        minute = datetime.now().strftime("%H:%M")
        if minute != self.last_minute:
            self.refresh()

    # ---------- Liste ----------
    def refresh(self):
        self.last_minute = datetime.now().strftime("%H:%M")
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        shown = [t for t in self.tasks if not (self.only_active and t["done"])]
        shown.sort(key=lambda t: (t["done"], t["date"], t.get("time", "23:59")))

        self.list.blockSignals(True)
        self.list.clear()
        for t in shown:
            d = QDate.fromString(t["date"], "yyyy-MM-dd").toString("dd.MM.yyyy")
            if t.get("time"):
                d += "  " + t["time"]
            it = QListWidgetItem(f'{t["text"]}\n{d}')
            it.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            it.setCheckState(Qt.Checked if t["done"] else Qt.Unchecked)
            it.setData(Qt.UserRole, t["id"])
            if t["done"]:
                f = it.font()
                f.setStrikeOut(True)
                it.setFont(f)
                it.setForeground(QBrush(QColor(DONE_TEXT)))
            elif t["date"] + " " + t.get("time", "23:59") < now:
                it.setForeground(QBrush(QColor(OVERDUE)))
            self.list.addItem(it)
        self.list.blockSignals(False)

        aktif = sum(1 for t in self.tasks if not t["done"])
        self.title.setText(f"Görevlerim ({aktif})")

    def on_item_changed(self, item):
        tid = item.data(Qt.UserRole)
        for t in self.tasks:
            if t["id"] == tid:
                t["done"] = item.checkState() == Qt.Checked
                break
        self.save_tasks()
        # tik atıldıktan hemen sonra değil, olay bittikten sonra yenile
        QTimer.singleShot(0, self.refresh)

    def context_menu(self, pos):
        item = self.list.itemAt(pos)
        if not item:
            return
        menu = QMenu(self)
        sil = menu.addAction("Sil")
        if menu.exec(self.list.mapToGlobal(pos)) == sil:
            tid = item.data(Qt.UserRole)
            self.tasks = [t for t in self.tasks if t["id"] != tid]
            self.save_tasks()
            self.refresh()

    # ---------- Ekleme ----------
    def add_task(self):
        text = self.input.text().strip()
        if not text:
            return
        self.tasks.append({
            "id": uuid.uuid4().hex,
            "text": text,
            "date": self.date_edit.date().toString("yyyy-MM-dd"),
            "time": self.time_edit.time().toString("HH:mm"),
            "done": False,
        })
        self.save_tasks()
        self.input.clear()
        self.date_edit.setDate(QDate.currentDate())
        self.time_edit.setTime(QTime.currentTime())
        self.refresh()

    # ---------- Düğmeler ----------
    def toggle_filter(self):
        self.only_active = not self.only_active
        self.update_filter_btn()
        self.refresh()

    def update_filter_btn(self):
        self.btn_filter.setText("●" if self.only_active else "○")
        self.btn_filter.setToolTip("Sadece aktifler gösteriliyor" if self.only_active
                                   else "Tüm görevler gösteriliyor")

    def set_pin(self, on):
        geo = self.geometry()
        self.setWindowFlags(self.make_flags(on))
        self.setGeometry(geo)
        self.show()
        if not on:
            QTimer.singleShot(100, self.send_to_bottom)
        if hasattr(self, "act_pin"):
            self.act_pin.blockSignals(True)
            self.act_pin.setChecked(on)
            self.act_pin.blockSignals(False)

    # ---------- Pencereyi sürükleme ----------
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and e.position().y() < self.bar.height():
            self.windowHandle().startSystemMove()

    # ---------- Widget davranışı ----------
    def make_flags(self, pin):
        # Tool: görev çubuğunda görünmez. Pin kapalıyken diğer pencerelerin arkasında kalır.
        flags = Qt.FramelessWindowHint | Qt.Tool
        flags |= Qt.WindowStaysOnTopHint if pin else Qt.WindowStaysOnBottomHint
        return flags

    def send_to_bottom(self):
        if sys.platform != "win32" or self.btn_pin.isChecked() or not self.isVisible():
            return
        import ctypes
        # HWND_BOTTOM=1, SWP_NOSIZE|SWP_NOMOVE|SWP_NOACTIVATE
        ctypes.windll.user32.SetWindowPos(
            ctypes.c_void_p(int(self.winId())), ctypes.c_void_p(1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)

    def event(self, e):
        # Başka bir pencereye tıklayınca not tekrar masaüstüne iner
        if e.type() == QEvent.WindowDeactivate:
            QTimer.singleShot(50, self.send_to_bottom)
        return super().event(e)

    def setup_tray(self):
        self.tray = QSystemTrayIcon(self.make_icon(), self)
        self.tray.messageClicked.connect(self.bring_front)
        self.tray.setToolTip("Yapışkan Not")
        menu = QMenu()
        act_show = QAction("Göster / Öne getir", self)
        act_show.triggered.connect(self.bring_front)
        self.act_pin = QAction("Hep üstte tut", self, checkable=True)
        self.act_pin.setChecked(self.btn_pin.isChecked())
        self.act_pin.toggled.connect(self.btn_pin.setChecked)
        self.act_start = QAction("Windows açılınca başlat", self, checkable=True)
        self.act_start.setChecked(self.is_startup())
        self.act_start.toggled.connect(self.set_startup)
        act_quit = QAction("Çıkış", self)
        act_quit.triggered.connect(self.quit_app)
        for a in (act_show, self.act_pin, self.act_start):
            menu.addAction(a)
        menu.addSeparator()
        menu.addAction(act_quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda reason: self.bring_front() if reason == QSystemTrayIcon.Trigger else None)
        self.tray.show()

    def bring_front(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def quit_app(self):
        self.save_settings()
        self.tray.hide()
        QApplication.quit()

    # ---------- Windows ile başlatma ----------
    def startup_command(self):
        if getattr(sys, "frozen", False):
            return f'"{sys.executable}"'
        pyw = sys.executable.replace("python.exe", "pythonw.exe")
        return f'"{pyw}" "{os.path.abspath(__file__)}"'

    def is_startup(self):
        if sys.platform != "win32":
            return False
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
                winreg.QueryValueEx(k, STARTUP_NAME)
                return True
        except OSError:
            return False

    def set_startup(self, on):
        if sys.platform != "win32":
            return
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Run",
                            0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, STARTUP_NAME, 0, winreg.REG_SZ, self.startup_command())
            else:
                try:
                    winreg.DeleteValue(k, STARTUP_NAME)
                except OSError:
                    pass


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # gizlenince program tepside çalışmaya devam eder

    # Tek kopya: ikinci kez açılırsa sessizce çık
    guard = QSharedMemory("YapiskanNotWidget")
    if not guard.create(1):
        sys.exit(0)

    w = Sticky()
    w.show()
    QTimer.singleShot(200, w.send_to_bottom)
    sys.exit(app.exec())
