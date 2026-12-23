import sys
import json
import os
import uuid
from datetime import datetime

from PySide6.QtCore import Qt, QDate, QTime
from PySide6.QtGui import QColor, QBrush
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QTableWidget,
    QTableWidgetItem, QComboBox, QLabel, QPushButton, QTextEdit, QDateEdit, QTimeEdit,
    QHeaderView, QMessageBox, QAbstractItemView,
)

# Verileri EXE'nin (veya .py dosyasının) yanındaki dosyada sakla
BASE_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "gorevler.json")

GREEN = QColor("#2e7d32")      # koyu yeşil zemin
DONE_TEXT = QColor("#e8f5e9")  # açık yazı
RED_TEXT = QColor("#ff6b6b")   # gecikmiş görev (koyu temada okunur)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("İş Takip Programı")
        self.resize(350, 400)
        self.tasks = self.load_tasks()

        self.tabs = QTabWidget()
        self.tabs.addTab(self.build_list_tab(), "Görevler")
        self.tabs.addTab(self.build_add_tab(), "Yeni Görev")

        layout = QVBoxLayout(self)
        layout.addWidget(self.tabs)
        self.refresh_table()

    # ---------- Veri ----------
    def load_tasks(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_tasks(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    # ---------- 1. Sekme: Liste ----------
    def build_list_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)

        top = QHBoxLayout()
        top.addWidget(QLabel("Süzgeç:"))
        self.filter_box = QComboBox()
        self.filter_box.addItems(["Tümü", "Aktif", "Pasif (Tamamlanan)"])
        self.filter_box.currentIndexChanged.connect(self.refresh_table)
        top.addWidget(self.filter_box)
        top.addStretch()
        self.count_label = QLabel()
        top.addWidget(self.count_label)
        v.addLayout(top)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Bitti", "Görev", "Tarih / Saat"])
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setWordWrap(True)
        self.table.itemChanged.connect(self.on_item_changed)
        v.addWidget(self.table)

        del_btn = QPushButton("Seçili Görevi Sil")
        del_btn.clicked.connect(self.delete_selected)
        v.addWidget(del_btn)
        return w

    def refresh_table(self):
        mode = self.filter_box.currentIndex()  # 0 tümü, 1 aktif, 2 pasif
        shown = []
        for t in self.tasks:
            if mode == 1 and t["done"]:
                continue
            if mode == 2 and not t["done"]:
                continue
            shown.append(t)
        # tarihe göre sırala
        shown.sort(key=lambda t: (t["done"], t["date"], t.get("time", "23:59")))

        self.table.blockSignals(True)
        self.table.setRowCount(len(shown))
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        for r, t in enumerate(shown):
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            chk.setCheckState(Qt.Checked if t["done"] else Qt.Unchecked)
            chk.setData(Qt.UserRole, t["id"])

            txt = QTableWidgetItem(t["text"])
            d = QDate.fromString(t["date"], "yyyy-MM-dd").toString("dd.MM.yyyy")
            if t.get("time"):
                d += "  " + t["time"]
            dt = QTableWidgetItem(d)
            due = t["date"] + " " + t.get("time", "23:59")

            for it in (chk, txt, dt):
                if t["done"]:
                    # it.setBackground(QBrush(GREEN))
                    it.setForeground(QBrush(DONE_TEXT))
                    f = it.font()
                    f.setStrikeOut(True)
                    it.setFont(f)
                elif due < now:
                    it.setForeground(QBrush(RED_TEXT))  # gecikmiş aktif görev
            self.table.setItem(r, 0, chk)
            self.table.setItem(r, 1, txt)
            self.table.setItem(r, 2, dt)
        self.table.resizeRowsToContents()
        self.table.blockSignals(False)

        aktif = sum(1 for t in self.tasks if not t["done"])
        self.count_label.setText(f"Aktif: {aktif}  |  Toplam: {len(self.tasks)}")

    def on_item_changed(self, item):
        if item.column() != 0:
            return
        tid = item.data(Qt.UserRole)
        for t in self.tasks:
            if t["id"] == tid:
                t["done"] = item.checkState() == Qt.Checked
                break
        self.save_tasks()
        self.refresh_table()

    def delete_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return
        tid = self.table.item(row, 0).data(Qt.UserRole)
        if QMessageBox.question(self, "Sil", "Seçili görev silinsin mi?") == QMessageBox.Yes:
            self.tasks = [t for t in self.tasks if t["id"] != tid]
            self.save_tasks()
            self.refresh_table()

    # ---------- 2. Sekme: Yeni görev ----------
    def build_add_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)

        v.addWidget(QLabel("Görev metni:"))
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("Yapılacak işi buraya yazın...")
        v.addWidget(self.text_edit)

        row = QHBoxLayout()
        row.addWidget(QLabel("Ne zaman yapılacak:"))
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd.MM.yyyy")
        row.addWidget(self.date_edit)
        row.addWidget(QLabel("Saat:"))
        self.time_edit = QTimeEdit(QTime.currentTime())
        self.time_edit.setDisplayFormat("HH:mm")
        row.addWidget(self.time_edit)
        row.addStretch()
        v.addLayout(row)

        btn = QPushButton("Görevi Ekle")
        btn.clicked.connect(self.add_task)
        v.addWidget(btn)
        return w

    def add_task(self):
        text = self.text_edit.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "Uyarı", "Görev metni boş olamaz.")
            return
        self.tasks.append({
            "id": uuid.uuid4().hex,
            "text": text,
            "date": self.date_edit.date().toString("yyyy-MM-dd"),
            "time": self.time_edit.time().toString("HH:mm"),
            "done": False,
        })
        self.save_tasks()
        self.text_edit.clear()
        self.refresh_table()
        self.tabs.setCurrentIndex(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())