import sys
import os
import json
import re
import subprocess
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QMessageBox, QLineEdit, QProgressBar,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QStackedWidget, QFrame, QGridLayout, QScrollArea, QCheckBox, QTextEdit, QMenu,
    QStyledItemDelegate, QFileIconProvider,
)
from updater import UpdateController
from PyQt5.QtCore import QTimer, QFileInfo, QLibraryInfo, QLocale, QRectF, QSettings, QSize, Qt, QThread, QTranslator, pyqtSignal
from PyQt5.QtGui import QColor, QCursor, QFont, QIcon, QPainter, QPixmap
from concept_b_icons import NavigationTab, line_icon
from cleanwin_translations import TRANSLATIONS
from desktop_apps import _AppxTask, _PowerShellTask

# Set up icons directory
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICONS_DIR = os.path.join(BASE_DIR, "icons")

# QSS stylesheet for consistent UI styling
STYLESHEET = """
QMainWindow, QDialog {
    background-color: #f8f9fa;
    color: #212529;
}
QLabel {
    color: #212529;
    padding: 6px;
    font-size: 14px;
}
QWidget#card {
    background-color: #ffffff;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    margin: 8px;
    padding: 10px;
}
QWidget#card:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4a90e2, stop:1 #17c4b5);
    color: #ffffff;
    border-radius: 6px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #357abd, stop:1 #0f9d8a);
}
QPushButton:pressed {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2a6099, stop:1 #0b7a6b);
}
QTextEdit {
    background-color: #ffffff;
    color: #212529;
    border: 1px solid #dee2e6;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
}
QLineEdit {
    background-color: #ffffff;
    color: #212529;
    border: 1px solid #dee2e6;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
}
QScrollArea {
    background-color: #f8f9fa;
    border: none;
}
QProgressBar {
    border: 1px solid #dee2e6;
    border-radius: 5px;
    text-align: center;
    font-size: 12px;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4a90e2, stop:1 #17c4b5);
    border-radius: 5px;
}
QCheckBox {
    color: #212529;
    padding: 8px;
    font-size: 13px;
}
QMenuBar {
    background-color: #f0f0f0;
    color: #212529;
}
QMenuBar::item:selected {
    background-color: #e6f0fa;
}
"""

# List of programs to remove with their metadata
PROGRAMS = [
    {"name": "OneDrive", "desc_en": "Microsoft cloud storage", "desc_fa": "ذخیره‌سازی ابری مایکروسافت", "powershell_name": "OneDrive", "icon": "onedrive.png"},
    {"name": "Cortana", "desc_en": "Microsoft assistant", "desc_fa": "دستیار مایکروسافت", "powershell_name": "Cortana", "icon": "cortana.png"},
    {"name": "Xbox", "desc_en": "Microsoft gaming app", "desc_fa": "برنامه بازی‌های مایکروسافت", "powershell_name": "Microsoft.Xbox.App", "icon": "xbox.png"},
    {"name": "Paint 3D", "desc_en": "3D modeling app", "desc_fa": "برنامه مدل‌سازی سه‌بعدی", "powershell_name": "Paint3D", "icon": "paint3d.png"},
    {"name": "Mixed Reality Portal", "desc_en": "VR/AR portal", "desc_fa": "درگاه واقعیت مجازی/افزوده", "powershell_name": "MixedRealityPortal", "icon": "mixedreality.png"},
    {"name": "Skype", "desc_en": "Microsoft chat app", "desc_fa": "برنامه چت مایکروسافت", "powershell_name": "Skype", "icon": "skype.png"},
    {"name": "Office 365 Trial", "desc_en": "Microsoft Office trial version", "desc_fa": "نسخه آزمایشی آفیس ۳۶۵", "powershell_name": "Office", "icon": "office.png"},
    {"name": "Your Phone", "desc_en": "Phone integration app", "desc_fa": "برنامه اتصال تلفن", "powershell_name": "YourPhone", "icon": "yourphone.png"},
    {"name": "Groove Music", "desc_en": "Music player app", "desc_fa": "پخش‌کننده موسیقی", "powershell_name": "ZuneMusic", "icon": "groovemusic.png"},
    {"name": "Movies & TV", "desc_en": "Media player app", "desc_fa": "پخش‌کننده ویدئو", "powershell_name": "ZuneVideo", "icon": "movies.png"},
    {"name": "3D Viewer", "desc_en": "3D model viewer", "desc_fa": "نمایشگر مدل سه‌بعدی", "powershell_name": "3DViewer", "icon": "3dviewer.png"},
    {"name": "Alarm and Clock", "desc_en": "Alarm and timer app", "desc_fa": "برنامه ساعت و هشدار", "powershell_name": "WindowsAlarms", "icon": "alarms.png"},
    {"name": "Weather", "desc_en": "Weather forecasting app", "desc_fa": "برنامه هواشناسی", "powershell_name": "BingWeather", "icon": "weather.png"},
    {"name": "Feedback Hub", "desc_en": "Windows feedback app", "desc_fa": "برنامه ارسال بازخورد ویندوز", "powershell_name": "WindowsFeedbackHub", "icon": "feedback.png"},
    {"name": "Snip & Sketch", "desc_en": "Screenshot and editing app", "desc_fa": "برنامه عکس‌برداری و ویرایش", "powershell_name": "ScreenSketch", "icon": "snip.png"},
    {"name": "Sticky Notes", "desc_en": "Note taking app", "desc_fa": "یادداشت چسبان", "powershell_name": "MicrosoftNotes", "icon": "stickynotes.png"},
    {"name": "Maps", "desc_en": "Map and navigation app", "desc_fa": "برنامه نقشه", "powershell_name": "WindowsMaps", "icon": "maps.png"},
    {"name": "Mail", "desc_en": "Email client app", "desc_fa": "برنامه ایمیل", "powershell_name": "WindowsCommunicationsApps", "icon": "mail.png"},
    {"name": "News", "desc_en": "News app", "desc_fa": "برنامه اخبار", "powershell_name": "BingNews", "icon": "news.png"},
    {"name": "Voice Recorder", "desc_en": "Audio recording app", "desc_fa": "برنامه ضبط صدا", "powershell_name": "WindowsSoundRecorder", "icon": "voicerecorder.png"},
    {"name": "People", "desc_en": "Contacts app", "desc_fa": "برنامه مخاطبین", "powershell_name": "People", "icon": "people.png"},
    {"name": "Xbox Game Bar", "desc_en": "Gaming overlay", "desc_fa": "نوار بازی ایکس‌باکس", "powershell_name": "XboxGameOverlay", "icon": "xboxgamebar.png"},
    {"name": "Photos", "desc_en": "Photo viewer and editor", "desc_fa": "نمایشگر و ویرایشگر عکس", "powershell_name": "Photos", "icon": "photos.png"},
    {"name": "Solitaire Collection", "desc_en": "Microsoft game collection", "desc_fa": "مجموعه بازی‌های مایکروسافت", "powershell_name": "MicrosoftSolitaireCollection", "icon": "solitaire.png"},
    {"name": "Get Help", "desc_en": "Windows support app", "desc_fa": "برنامه پشتیبانی ویندوز", "powershell_name": "ContactSupport", "icon": "gethelp.png"},
    {"name": "Microsoft Teams", "desc_en": "Collaboration platform", "desc_fa": "پلتفرم همکاری تیمی", "powershell_name": "Teams", "icon": "teams.png"},
    {"name": "Paint", "desc_en": "Classic Microsoft Paint app", "desc_fa": "برنامه نقاشی کلاسیک مایکروسافت", "powershell_name": "MicrosoftPaint", "icon": "paint.png"},
    {"name": "Camera", "desc_en": "Windows Camera app", "desc_fa": "برنامه دوربین ویندوز", "powershell_name": "WindowsCamera", "icon": "camera.png"}
]

class PowerShellWorker(QThread):
    """Run package discovery or removal without blocking the GUI thread."""

    result_ready = pyqtSignal(bool, object)

    def __init__(self, mode, names, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.names = names

    def _build_script(self):
        names_json = json.dumps(self.names, ensure_ascii=False)
        script = """$ErrorActionPreference = 'Stop'
$names = ConvertFrom-Json @'
__NAMES_JSON__
'@

function Test-CleanWinName {
    param([string]$Value, [string[]]$Names)
    foreach ($candidate in $Names) {
        if ($Value -ieq $candidate -or $Value.StartsWith($candidate + '_', [System.StringComparison]::OrdinalIgnoreCase)) {
            return $true
        }
    }
    return $false
}

try {
    $installed = @(Get-AppxPackage -AllUsers | Where-Object {
        (Test-CleanWinName -Value $_.Name -Names $names) -or
        (Test-CleanWinName -Value $_.PackageFullName -Names $names)
    } | Group-Object PackageFullName | ForEach-Object { $_.Group[0] } |
        Select-Object Name, PackageFullName, PackageUserInformation)

    $provisioned = @(Get-AppxProvisionedPackage -Online | Where-Object {
        (Test-CleanWinName -Value $_.DisplayName -Names $names) -or
        (Test-CleanWinName -Value $_.PackageName -Names $names)
    } | Group-Object PackageName | ForEach-Object { $_.Group[0] } |
        Select-Object DisplayName, PackageName)

    if ('__MODE__' -eq 'preview') {
        [pscustomobject]@{ installed = $installed; provisioned = $provisioned } |
            ConvertTo-Json -Compress -Depth 6
        exit 0
    }

    $results = [System.Collections.Generic.List[object]]::new()
    foreach ($package in $installed) {
        try {
            Remove-AppxPackage -Package $package.PackageFullName -AllUsers -ErrorAction Stop
            $results.Add([pscustomobject]@{
                scope = 'installed'; package = $package.PackageFullName
                success = $true; message = ''
            })
        }
        catch {
            $results.Add([pscustomobject]@{
                scope = 'installed'; package = $package.PackageFullName
                success = $false; message = $_.Exception.Message
            })
        }
    }

    foreach ($package in $provisioned) {
        try {
            $null = Remove-AppxProvisionedPackage -Online -PackageName $package.PackageName -ErrorAction Stop
            $results.Add([pscustomobject]@{
                scope = 'new users'; package = $package.PackageName
                success = $true; message = ''
            })
        }
        catch {
            $results.Add([pscustomobject]@{
                scope = 'new users'; package = $package.PackageName
                success = $false; message = $_.Exception.Message
            })
        }
    }

    ConvertTo-Json -InputObject @($results.ToArray()) -Compress -Depth 4
    exit 0
}
catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
"""
        return script.replace("__NAMES_JSON__", names_json).replace("__MODE__", self.mode)

    def run(self):
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", self._build_script()],
                check=False,
                capture_output=True,
                text=True,
                timeout=300,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
        except subprocess.TimeoutExpired:
            self.result_ready.emit(False, "PowerShell operation timed out.")
            return
        except OSError as error:
            self.result_ready.emit(False, str(error))
            return

        if result.returncode != 0:
            message = result.stderr.strip() or "PowerShell returned an error."
            self.result_ready.emit(False, message)
            return

        try:
            payload = json.loads(result.stdout.strip() or "null")
        except json.JSONDecodeError as error:
            self.result_ready.emit(False, f"Could not read PowerShell output: {error}")
            return

        self.result_ready.emit(True, payload)


class UnifiedMainWindow(QMainWindow):
    """Single-window inventory and removal UI for AppX and desktop applications."""

    def __init__(self, lang="en"):
        super().__init__()
        self.lang = lang
        self._apps = []
        self._active_tasks = []
        self._scan_pending = 0
        self._refresh_requested = False
        self._programs_by_package = {item["powershell_name"].casefold(): item for item in PROGRAMS}
        self.setWindowTitle("CleanWin 2.0.3")
        self.setMinimumSize(840, 580)
        self.setWindowIcon(QIcon(os.path.join(ICONS_DIR, "cleanwin.png")))
        self.setStyleSheet(STYLESHEET + """
            QMainWindow { background: #f5f6f8; }
            QLabel { color: #20242b; font-size: 13px; padding: 2px; }
            QLineEdit, QComboBox {
                background: #ffffff; color: #20242b; border: 1px solid #d5d9df;
                border-radius: 6px; padding: 7px 10px; min-height: 20px;
            }
            QPushButton {
                background: #2563eb; color: #ffffff; border: none; border-radius: 6px;
                padding: 8px 14px; font-size: 13px; font-weight: 600;
            }
            QPushButton:hover { background: #1d4ed8; }
            QPushButton:disabled { background: #cbd5e1; color: #f8fafc; }
            QTableWidget {
                background: #ffffff; alternate-background-color: #f8fafc;
                color: #20242b; border: 1px solid #e1e4e8; border-radius: 8px;
                gridline-color: #edf0f3; selection-background-color: #e7efff;
                selection-color: #111827;
            }
            QHeaderView::section {
                background: #f1f3f5; color: #56606b; border: none;
                border-bottom: 1px solid #e1e4e8; padding: 9px; font-weight: 600;
            }
            QProgressBar { border: none; background: transparent; max-height: 5px; }
            QProgressBar::chunk { background: #2563eb; border-radius: 2px; }
        """)
        self._build_ui()
        self._apply_language()
        self.refresh_inventory()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        self.main_layout = QVBoxLayout(central)
        self.main_layout.setContentsMargins(20, 16, 20, 14)
        self.main_layout.setSpacing(10)

        header = QHBoxLayout()
        icon = QLabel()
        icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "cleanwin.png")).scaled(
            34, 34, Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))
        header.addWidget(icon)
        title_stack = QVBoxLayout()
        self.title_label = QLabel("CleanWin 2.0.3")
        self.title_label.setStyleSheet("font-size: 19px; font-weight: 700;")
        self.subtitle_label = QLabel()
        self.subtitle_label.setStyleSheet("color: #6b7280;")
        title_stack.addWidget(self.title_label)
        title_stack.addWidget(self.subtitle_label)
        header.addLayout(title_stack)
        header.addStretch()
        self.language_combo = QComboBox()
        self.language_combo.addItem("English", "en")
        self.language_combo.addItem("فارسی", "fa")
        self.language_combo.setCurrentIndex(0 if self.lang == "en" else 1)
        self.language_combo.currentIndexChanged.connect(self._language_changed)
        header.addWidget(self.language_combo)
        self.main_layout.addLayout(header)

        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self._populate_table)
        toolbar.addWidget(self.search_input, 1)
        self.type_filter = QComboBox()
        self.type_filter.addItem("", "all")
        self.type_filter.addItem("", "appx")
        self.type_filter.addItem("", "desktop")
        self.type_filter.currentIndexChanged.connect(self._populate_table)
        toolbar.addWidget(self.type_filter)
        self.refresh_button = QPushButton()
        self.refresh_button.setCursor(QCursor(Qt.PointingHandCursor))
        self.refresh_button.clicked.connect(self.refresh_inventory)
        toolbar.addWidget(self.refresh_button)
        self.main_layout.addLayout(toolbar)

        self.scope_row = QHBoxLayout()
        self.scope_label = QLabel()
        self.scope_combo = QComboBox()
        self.scope_combo.addItem("", "current")
        self.scope_combo.addItem("", "all")
        self.scope_combo.currentIndexChanged.connect(self._update_action)
        self.scope_row.addWidget(self.scope_label)
        self.scope_row.addWidget(self.scope_combo)
        self.scope_row.addStretch()
        self.main_layout.addLayout(self.scope_row)
        self.scope_label.hide()
        self.scope_combo.hide()

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["", "", "", "", ""])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.Stretch)
        for column in range(1, 5):
            header_view.setSectionResizeMode(column, QHeaderView.ResizeToContents)
        self.table.itemSelectionChanged.connect(self._update_action)
        self.main_layout.addWidget(self.table, 1)

        footer = QHBoxLayout()
        self.status_label = QLabel()
        footer.addWidget(self.status_label, 1)
        self.remove_button = QPushButton()
        self.remove_button.setEnabled(False)
        self.remove_button.setCursor(QCursor(Qt.PointingHandCursor))
        self.remove_button.clicked.connect(self.remove_selected)
        footer.addWidget(self.remove_button)
        self.main_layout.addLayout(footer)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.hide()
        self.main_layout.addWidget(self.progress_bar)

    def _t(self, key):
        strings = {
            "subtitle": ("Manage Windows apps in one place", "مدیریت برنامه‌های ویندوز در یک صفحه"),
            "search": ("Search apps, publishers, or packages…", "جستجو در نام برنامه، ناشر یا بسته…"),
            "all": ("All apps", "همهٔ برنامه‌ها"),
            "appx": ("AppX / Store", "AppX / فروشگاه"),
            "desktop": ("Desktop apps", "برنامه‌های دسکتاپ"),
            "refresh": ("Refresh", "بازخوانی"),
            "scope": ("AppX removal scope:", "محدودهٔ حذف AppX:"),
            "current": ("This account only", "فقط این حساب"),
            "all_accounts": ("All accounts + new profiles", "همهٔ حساب‌ها و پروفایل‌های جدید"),
            "remove": ("Remove selected app", "حذف برنامهٔ انتخاب‌شده"),
            "uninstall": ("Uninstall selected app", "حذف برنامهٔ انتخاب‌شده"),
            "name": ("Application", "برنامه"),
            "type": ("Type", "نوع"),
            "version": ("Version", "نسخه"),
            "publisher": ("Publisher", "ناشر"),
            "installed_for": ("Installed for", "نصب‌شده برای"),
            "loading": ("Scanning installed apps…", "در حال بررسی برنامه‌های نصب‌شده…"),
            "found": ("{count} apps found", "{count} برنامه پیدا شد"),
            "empty": ("No apps match this filter.", "برنامه‌ای با این فیلتر پیدا نشد."),
            "appx_type": ("AppX / Store", "AppX / فروشگاه"),
            "desktop_type": ("Desktop", "دسکتاپ"),
            "this_user": ("This account", "این حساب"),
            "all_users": ("All users", "همهٔ کاربران"),
            "not_removable": ("Windows does not provide a registered uninstaller for this app. Use Windows Settings.", "برای این برنامه حذف‌کنندهٔ ثبت‌شده‌ای نیست؛ از تنظیمات ویندوز استفاده کنید."),
            "confirm_appx": ("Remove {name} from this Windows account?\n\nOther accounts and new user profiles will not be changed.", "برنامهٔ «{name}» از این حساب ویندوز حذف شود؟\n\nحساب‌های دیگر و پروفایل‌های جدید تغییری نمی‌کنند."),
            "confirm_desktop": ("Launch the registered uninstaller for {name}?\n\nThe uninstaller may ask for confirmation or administrator access.", "حذف‌کنندهٔ ثبت‌شدهٔ «{name}» اجرا شود؟\n\nممکن است حذف‌کننده تأیید یا دسترسی مدیر بخواهد."),
            "confirm_all": ("Review the exact package matches for {name}. Continue with removal from all accounts and the active Windows image?", "تطبیق دقیق بسته‌های «{name}» را بررسی کنید. حذف از همهٔ حساب‌ها و تصویر فعال ویندوز ادامه پیدا کند؟"),
            "admin": ("All-account AppX removal requires administrator access. Restart CleanWin as administrator.", "حذف AppX از همهٔ حساب‌ها به دسترسی مدیر نیاز دارد. CleanWin را با دسترسی مدیر اجرا کنید."),
            "nothing": ("No exact package matches were found. Nothing was removed.", "بستهٔ دقیقی پیدا نشد؛ چیزی حذف نشد."),
            "removed": ("Removal completed.", "حذف انجام شد."),
            "restart": ("Removal completed. Windows may need to restart.", "حذف انجام شد؛ ممکن است ویندوز به راه‌اندازی مجدد نیاز داشته باشد."),
            "failed": ("The app could not be removed.", "حذف برنامه ناموفق بود."),
            "cancelled": ("Removal cancelled.", "حذف لغو شد."),
            "operation": ("Wait for the current operation to finish before closing CleanWin.", "برای بستن CleanWin صبر کنید تا عملیات فعلی تمام شود."),
        }
        strings.update({
            "Installed for user accounts": ("Installed for user accounts", "نصب‌شده برای حساب‌های کاربری"),
            "Provisioned for new accounts": ("Provisioned for new accounts", "آمادهٔ نصب برای حساب‌های جدید"),
            "Removed": ("Removed", "حذف شد"),
            "FAILED": ("FAILED", "ناموفق"),
        })
        pair = strings[key]
        return pair[1] if self.lang == "fa" else pair[0]

    def _apply_language(self):
        self.setLayoutDirection(Qt.RightToLeft if self.lang == "fa" else Qt.LeftToRight)
        self.subtitle_label.setText(self._t("subtitle"))
        self.search_input.setPlaceholderText(self._t("search"))
        self.type_filter.setItemText(0, self._t("all"))
        self.type_filter.setItemText(1, self._t("appx"))
        self.type_filter.setItemText(2, self._t("desktop"))
        self.refresh_button.setText(self._t("refresh"))
        self.scope_label.setText(self._t("scope"))
        self.scope_combo.setItemText(0, self._t("current"))
        self.scope_combo.setItemText(1, self._t("all_accounts"))
        self.remove_button.setText(self._t("remove"))
        self.table.setHorizontalHeaderLabels([
            self._t("name"), self._t("type"), self._t("version"),
            self._t("publisher"), self._t("installed_for")
        ])
        self._populate_table()

    def _language_changed(self, index):
        self.lang = self.language_combo.itemData(index) or "en"
        self._apply_language()

    def _start_task(self, task, callback):
        self._active_tasks.append(task)
        signal = getattr(task, "result_ready", None) or getattr(task, "finished_result", None)
        signal.connect(callback)
        task.finished.connect(lambda finished_task=task: self._task_finished(finished_task))
        task.finished.connect(task.deleteLater)
        task.start()
        self._update_busy_state()

    def _task_finished(self, task):
        if task in self._active_tasks:
            self._active_tasks.remove(task)
        self._update_busy_state()
        if not self._active_tasks and self._refresh_requested:
            self._refresh_requested = False
            self.refresh_inventory()

    def _queue_inventory_refresh(self):
        self._refresh_requested = True
        if not self._active_tasks:
            self._refresh_requested = False
            self.refresh_inventory()

    def _update_busy_state(self):
        busy = any(task.isRunning() for task in self._active_tasks)
        self.refresh_button.setEnabled(not busy)
        self.search_input.setEnabled(not busy)
        self.type_filter.setEnabled(not busy)
        self.scope_combo.setEnabled(not busy)
        self.progress_bar.setVisible(busy)
        self._update_action()

    def refresh_inventory(self):
        if self._active_tasks:
            return
        self._apps = []
        self._scan_pending = 2
        self.status_label.setText(self._t("loading"))
        self._populate_table()
        self._start_task(_PowerShellTask("scan", parent=self), self._desktop_scan_done)
        self._start_task(_AppxTask("scan", parent=self), self._appx_scan_done)

    def _desktop_scan_done(self, success, payload):
        if success:
            for entry in payload if isinstance(payload, list) else ([payload] if payload else []):
                entry = dict(entry)
                entry.update({
                    "kind": "desktop",
                    "display_name": entry.get("name", ""),
                    "package_name": "",
                    "package_fullname": "",
                    "description": "",
                })
                self._apps.append(entry)
        self._scan_part_done()

    def _appx_scan_done(self, success, payload):
        if success:
            for entry in payload if isinstance(payload, list) else ([payload] if payload else []):
                entry = dict(entry)
                name = str(entry.get("Name", ""))
                catalog = self._programs_by_package.get(name.casefold())
                entry.update({
                    "kind": "appx",
                    "display_name": catalog["name"] if catalog else name,
                    "package_name": name,
                    "package_fullname": entry.get("PackageFullName", ""),
                    "version": str(entry.get("Version", "")),
                    "publisher": entry.get("PublisherName") or "",
                    "scope": "current user",
                    "removable": True,
                    "description": (catalog.get("desc_fa" if self.lang == "fa" else "desc_en", "") if catalog else ""),
                })
                self._apps.append(entry)
        self._scan_part_done()

    def _scan_part_done(self):
        self._scan_pending -= 1
        if self._scan_pending == 0:
            self._apps.sort(key=lambda item: item.get("display_name", "").casefold())
            self._populate_table()
            self.status_label.setText(self._t("found").format(count=len(self._apps)) if self._apps else self._t("empty"))

    def _populate_table(self):
        if not hasattr(self, "table"):
            return
        query = self.search_input.text().strip().casefold()
        type_filter = self.type_filter.currentData()
        rows = []
        for app in self._apps:
            if type_filter != "all" and app.get("kind") != type_filter:
                continue
            text = " ".join(str(app.get(key, "")) for key in
                ("display_name", "name", "version", "publisher", "package_name", "description"))
            if query and query not in text.casefold():
                continue
            rows.append(app)
        self.table.setRowCount(len(rows))
        for row, app in enumerate(rows):
            is_appx = app.get("kind") == "appx"
            scope = self._t("this_user") if is_appx else self._t("all_users" if app.get("scope") == "machine" else "this_user")
            values = (
                app.get("display_name", ""),
                self._t("appx_type") if is_appx else self._t("desktop_type"),
                app.get("version", ""),
                app.get("publisher", ""),
                scope,
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(Qt.UserRole, app)
                self.table.setItem(row, column, item)
            self.table.setRowHeight(row, 42)
            if not app.get("removable", True):
                self.table.item(row, 0).setToolTip(self._t("not_removable"))
        if self._scan_pending == 0:
            count = len(rows)
            self.status_label.setText(self._t("found").format(count=count) if count else self._t("empty"))
        self._update_action()

    def _selected_app(self):
        selected = self.table.selectedItems()
        return selected[0].data(Qt.UserRole) if selected else None

    def _update_action(self):
        if not hasattr(self, "table"):
            return
        app = self._selected_app()
        appx = bool(app and app.get("kind") == "appx")
        self.scope_label.setVisible(appx)
        self.scope_combo.setVisible(appx)
        self.remove_button.setEnabled(bool(app and app.get("removable", True) and not self._active_tasks))
        if appx:
            self.remove_button.setText(
                self._t("remove") if self.scope_combo.currentData() == "current" else
                ( "Remove from all accounts…" if self.lang == "en" else "حذف از همهٔ حساب‌ها…")
            )
        elif app:
            self.remove_button.setText(self._t("uninstall"))
        else:
            self.remove_button.setText(self._t("remove"))

    def remove_selected(self):
        app = self._selected_app()
        if not app:
            return
        if app.get("kind") == "appx":
            if self.scope_combo.currentData() == "all":
                self._remove_appx_all_users(app)
                return
            answer = QMessageBox.question(
                self, self._t("remove"),
                self._t("confirm_appx").format(name=app.get("display_name", "")),
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if answer == QMessageBox.Yes:
                self._start_task(
                    _AppxTask("uninstall", {"package": app.get("package_fullname", "")}, self),
                    self._current_appx_done
                )
            return

        if not app.get("removable"):
            QMessageBox.information(self, self._t("failed"), self._t("not_removable"))
            return
        answer = QMessageBox.question(
            self, self._t("uninstall"),
            self._t("confirm_desktop").format(name=app.get("display_name", "")),
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if answer == QMessageBox.Yes:
            self._start_task(_PowerShellTask("uninstall", app, self), self._desktop_uninstall_done)

    def _remove_appx_all_users(self, app):
        try:
            subprocess.check_call(
                ["net", "session"], stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, timeout=10
            )
        except (OSError, subprocess.SubprocessError):
            QMessageBox.warning(self, self._t("remove"), self._t("admin"))
            return
        self._pending_app = app
        self._start_task(
            PowerShellWorker("preview", [app.get("package_name", "")], self),
            self._all_users_preview_done
        )

    @staticmethod
    def _as_list(value):
        if value is None:
            return []
        return value if isinstance(value, list) else [value]

    def _all_users_preview_done(self, success, payload):
        app = getattr(self, "_pending_app", None)
        if not success:
            self._pending_app = None
            QMessageBox.critical(self, self._t("failed"), str(payload))
            return
        payload = payload or {}
        installed = self._as_list(payload.get("installed"))
        provisioned = self._as_list(payload.get("provisioned"))
        if not installed and not provisioned:
            self._pending_app = None
            QMessageBox.information(self, self._t("remove"), self._t("nothing"))
            self.refresh_inventory()
            return
        details = []
        details.extend(f"{self._t('Installed for user accounts')}: {item['PackageFullName']}" for item in installed)
        details.extend(f"{self._t('Provisioned for new accounts')}: {item['PackageName']}" for item in provisioned)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(self._t("remove"))
        box.setText(self._t("confirm_all").format(name=app.get("display_name", "")))
        box.setDetailedText("\n".join(details))
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)
        if box.exec() != QMessageBox.Yes:
            self._pending_app = None
            self.status_label.setText(self._t("cancelled"))
            return
        name = app.get("package_name", "")
        self._pending_app = None
        self._start_task(PowerShellWorker("remove", [name], self), self._all_users_remove_done)

    def _current_appx_done(self, success, payload):
        if success and payload and payload.get("success"):
            QMessageBox.information(self, self._t("remove"), self._t("removed"))
            self._queue_inventory_refresh()
        else:
            QMessageBox.critical(self, self._t("failed"), str(payload))
            self.status_label.setText(self._t("failed"))

    def _desktop_uninstall_done(self, success, payload):
        if not success:
            QMessageBox.critical(self, self._t("failed"), str(payload))
            self.status_label.setText(self._t("failed"))
            return
        code = int(payload.get("exit_code", -1))
        if code in (0, 3010, 1641):
            QMessageBox.information(self, self._t("remove"), self._t("restart") if code in (3010, 1641) else self._t("removed"))
            self._queue_inventory_refresh()
        else:
            QMessageBox.warning(self, self._t("failed"), f"{self._t('failed')} (exit code {code})")
            self.status_label.setText(self._t("failed"))

    def _all_users_remove_done(self, success, payload):
        if not success:
            QMessageBox.critical(self, self._t("failed"), str(payload))
            self.status_label.setText(self._t("failed"))
            return
        results = self._as_list(payload)
        failed = [item for item in results if not item.get("success")]
        if failed:
            QMessageBox.warning(self, self._t("failed"), "\n".join(
                f"{item.get('package', '')}: {item.get('message', '')}" for item in failed
            ))
        else:
            QMessageBox.information(self, self._t("remove"), self._t("removed"))
        self._queue_inventory_refresh()

    def closeEvent(self, event):
        if any(task.isRunning() for task in self._active_tasks):
            QMessageBox.warning(self, self.windowTitle(), self._t("operation"))
            event.ignore()
        else:
            event.accept()



class FullMainWindow(UnifiedMainWindow):
    """Complete single-window shell with a sidebar and functional sections."""

    def _build_ui(self):
        self.resize(1180, 760)
        self.setMinimumSize(980, 650)
        self.setWindowIcon(QIcon(os.path.join(ICONS_DIR, "cleanwin.png")))
        self.setStyleSheet(self.styleSheet() + """
            QMainWindow { background: #f3f5f8; }
            QFrame#sidebar { background: #eef1f5; border-right: 1px solid #dfe4eb; }
            QLabel#brand { color: #172033; font-size: 19px; font-weight: 700; }
            QLabel#brandSub { color: #737d8c; font-size: 11px; }
            QPushButton#navButton {
                text-align: left; background: transparent; color: #354052;
                border: 0; border-radius: 7px; padding: 11px 12px; font-size: 13px;
            }
            QPushButton#navButton:hover { background: #e4e9f1; color: #172033; }
            QPushButton#navButton:checked { background: #dce8f8; color: #1452a3; }
            QLabel#pageTitle { font-size: 23px; font-weight: 700; color: #111827; }
            QLabel#pageSub { color: #6b7280; }
            QFrame#surface { background: #ffffff; border: 1px solid #d3dbe6; border-radius: 10px; }
            QLabel#metricValue { font-size: 24px; font-weight: 700; color: #111827; }
            QLabel#metricTitle { color: #6b7280; font-size: 12px; }
            QTableWidget { font-size: 12px; }
        """)

        root = QWidget()
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.setCentralWidget(root)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(220)
        side = QVBoxLayout(self.sidebar)
        side.setContentsMargins(14, 22, 14, 16)
        side.setSpacing(6)
        brand = QLabel("CleanWin")
        brand.setObjectName("brand")
        brand_sub = QLabel("WINDOWS APP MANAGER")
        brand_sub.setObjectName("brandSub")
        side.addWidget(brand)
        side.addWidget(brand_sub)
        side.addSpacing(24)

        self.nav_buttons = {}
        for key in ("overview", "cleanup", "apps", "appx", "desktop", "startup", "storage", "tools"):
            button = QPushButton()
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, section=key: self._show_section(section))
            self.nav_buttons[key] = button
            side.addWidget(button)
        side.addStretch()
        for key in ("settings", "guide", "about"):
            button = QPushButton()
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, section=key: self._show_section(section))
            self.nav_buttons[key] = button
            side.addWidget(button)
        outer.addWidget(self.sidebar)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(14)
        self.page_title = QLabel()
        self.page_title.setObjectName("pageTitle")
        self.page_subtitle = QLabel()
        self.page_subtitle.setObjectName("pageSub")
        self.subtitle_label = self.page_subtitle
        layout.addWidget(self.page_title)
        layout.addWidget(self.page_subtitle)

        self.pages = QStackedWidget()
        layout.addWidget(self.pages, 1)
        outer.addWidget(content, 1)

        self._build_overview()

        self.catalog_page = QWidget()
        catalog_layout = QVBoxLayout(self.catalog_page)
        catalog_layout.setContentsMargins(0, 4, 0, 0)
        catalog_layout.setSpacing(10)
        catalog_toolbar = QHBoxLayout()
        self.catalog_search = QLineEdit()
        self.catalog_search.textChanged.connect(self._populate_catalog_cards)
        catalog_toolbar.addWidget(self.catalog_search, 1)
        self.catalog_select_all = QPushButton()
        self.catalog_select_all.clicked.connect(self._select_all_catalog)
        catalog_toolbar.addWidget(self.catalog_select_all)
        catalog_layout.addLayout(catalog_toolbar)

        self.catalog_scroll = QScrollArea()
        self.catalog_scroll.setWidgetResizable(True)
        self.catalog_contents = QWidget()
        self.catalog_grid = QGridLayout(self.catalog_contents)
        self.catalog_grid.setSpacing(10)
        self.catalog_scroll.setWidget(self.catalog_contents)
        catalog_layout.addWidget(self.catalog_scroll, 1)
        catalog_actions = QHBoxLayout()
        self.catalog_status = QLabel()
        catalog_actions.addWidget(self.catalog_status, 1)
        self.catalog_remove = QPushButton()
        self.catalog_remove.clicked.connect(self._remove_catalog_selection)
        catalog_actions.addWidget(self.catalog_remove)
        catalog_layout.addLayout(catalog_actions)
        self.catalog_progress = QProgressBar()
        self.catalog_progress.setRange(0, 0)
        self.catalog_progress.hide()
        catalog_layout.addWidget(self.catalog_progress)
        self.catalog_output = QTextEdit()
        self.catalog_output.setReadOnly(True)
        self.catalog_output.setFixedHeight(86)
        catalog_layout.addWidget(self.catalog_output)
        self.pages.addWidget(self.catalog_page)
        self._selected_programs = set()
        self._catalog_checks = []
        self._populate_catalog_cards()

        self.apps_page = QWidget()
        apps_layout = QVBoxLayout(self.apps_page)
        apps_layout.setContentsMargins(0, 4, 0, 0)
        apps_layout.setSpacing(10)
        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self._populate_table)
        toolbar.addWidget(self.search_input, 1)
        self.type_filter = QComboBox()
        for value in ("all", "appx", "desktop"):
            self.type_filter.addItem("", value)
        self.type_filter.currentIndexChanged.connect(self._populate_table)
        toolbar.addWidget(self.type_filter)
        self.refresh_button = QPushButton()
        self.refresh_button.setCursor(QCursor(Qt.PointingHandCursor))
        self.refresh_button.clicked.connect(self.refresh_inventory)
        toolbar.addWidget(self.refresh_button)
        apps_layout.addLayout(toolbar)

        self.scope_row = QHBoxLayout()
        self.scope_label = QLabel()
        self.scope_combo = QComboBox()
        self.scope_combo.addItem("", "current")
        self.scope_combo.addItem("", "all")
        self.scope_combo.currentIndexChanged.connect(self._update_action)
        self.scope_row.addWidget(self.scope_label)
        self.scope_row.addWidget(self.scope_combo)
        self.scope_row.addStretch()
        apps_layout.addLayout(self.scope_row)
        self.scope_label.hide()
        self.scope_combo.hide()

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["", "", "", "", ""])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.Stretch)
        for column, width in ((1, 120), (2, 130), (3, 250), (4, 140)):
            header_view.setSectionResizeMode(column, QHeaderView.Interactive)
            self.table.setColumnWidth(column, width)
        self.table.itemSelectionChanged.connect(self._update_action)
        apps_layout.addWidget(self.table, 1)
        footer = QHBoxLayout()
        self.status_label = QLabel()
        footer.addWidget(self.status_label, 1)
        self.remove_button = QPushButton()
        self.remove_button.setEnabled(False)
        self.remove_button.setCursor(QCursor(Qt.PointingHandCursor))
        self.remove_button.clicked.connect(self.remove_selected)
        footer.addWidget(self.remove_button)
        apps_layout.addLayout(footer)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.hide()
        apps_layout.addWidget(self.progress_bar)
        self.pages.addWidget(self.apps_page)

        self.startup_page = self._make_action_page([
            ("startup_action", "startup_description", "ms-settings:startupapps")
        ])
        self.pages.addWidget(self.startup_page)
        self.storage_page = self._make_action_page([
            ("storage_action", "storage_description", "ms-settings:storagesense"),
            ("disk_cleanup_action", "disk_cleanup_description", "cleanmgr.exe")
        ])
        self.pages.addWidget(self.storage_page)
        self.tools_page = self._make_action_page([
            ("task_manager_action", "task_manager_description", "taskmgr.exe"),
            ("apps_settings_action", "apps_settings_description", "ms-settings:appsfeatures"),
            ("update_action", "update_description", "ms-settings:windowsupdate")
        ])
        self.pages.addWidget(self.tools_page)

        self.settings_page = QWidget()
        settings = QVBoxLayout(self.settings_page)
        settings.setContentsMargins(0, 8, 0, 0)
        settings.setSpacing(12)
        language_card = QFrame()
        language_card.setObjectName("surface")
        language_layout = QVBoxLayout(language_card)
        language_layout.setContentsMargins(20, 18, 20, 18)
        self.language_title = QLabel()
        self.language_title.setStyleSheet("font-weight: 650;")
        self.language_combo = QComboBox()
        self.language_combo.addItem("English", "en")
        self.language_combo.addItem("فارسی", "fa")
        self.language_combo.setCurrentIndex(0 if self.lang == "en" else 1)
        self.language_combo.currentIndexChanged.connect(self._language_changed)
        language_layout.addWidget(self.language_title)
        language_layout.addWidget(self.language_combo, 0, Qt.AlignLeft)
        settings.addWidget(language_card)

        scope_card = QFrame()
        scope_card.setObjectName("surface")
        scope_layout = QVBoxLayout(scope_card)
        scope_layout.setContentsMargins(20, 18, 20, 18)
        self.settings_scope_title = QLabel()
        self.settings_scope_title.setStyleSheet("font-weight: 650;")
        self.settings_scope_note = QLabel()
        self.settings_scope_note.setWordWrap(True)
        self.settings_scope_note.setStyleSheet("color: #6b7280;")
        self.scope_setting_combo = QComboBox()
        self.scope_setting_combo.addItem("", "current")
        self.scope_setting_combo.addItem("", "all")
        self.scope_setting_combo.currentIndexChanged.connect(self._default_scope_changed)
        scope_layout.addWidget(self.settings_scope_title)
        scope_layout.addWidget(self.settings_scope_note)
        scope_layout.addWidget(self.scope_setting_combo, 0, Qt.AlignLeft)
        settings.addWidget(scope_card)
        settings.addStretch()
        self.pages.addWidget(self.settings_page)

        self.guide_page = QWidget()
        guide = QVBoxLayout(self.guide_page)
        guide.setContentsMargins(0, 8, 0, 0)
        guide_card = QFrame()
        guide_card.setObjectName("surface")
        guide_layout = QVBoxLayout(guide_card)
        guide_layout.setContentsMargins(22, 20, 22, 20)
        self.guide_content = QLabel()
        self.guide_content.setWordWrap(True)
        self.guide_content.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        guide_layout.addWidget(self.guide_content)
        guide.addWidget(guide_card)
        guide.addStretch()
        self.pages.addWidget(self.guide_page)

        self.about_page = QWidget()
        about = QVBoxLayout(self.about_page)
        about.setContentsMargins(0, 8, 0, 0)
        about_card = QFrame()
        about_card.setObjectName("surface")
        about_card_layout = QVBoxLayout(about_card)
        about_card_layout.setContentsMargins(22, 20, 22, 20)
        about_card_layout.setSpacing(10)
        self.about_name = QLabel("CleanWin 2.0.3")
        self.about_name.setStyleSheet("font-size: 21px; font-weight: 700;")
        self.about_description = QLabel()
        self.about_description.setWordWrap(True)
        self.about_description.setStyleSheet("color: #6b7280;")
        self.about_developer = QLabel()
        self.about_website = QLabel('<a href="https://hoomanmoezzi.ir">https://hoomanmoezzi.ir</a>')
        self.about_email = QLabel('<a href="mailto:moezzi.hooman@gmail.com">moezzi.hooman@gmail.com</a>')
        for link in (self.about_website, self.about_email):
            link.setOpenExternalLinks(True)
            link.setTextFormat(Qt.RichText)
        about_logo = QLabel()
        about_logo.setPixmap(QPixmap(os.path.join(ICONS_DIR, "cleanwin.png")).scaled(110, 110, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        about_card_layout.addWidget(about_logo)
        about_card_layout.addWidget(self.about_name)
        about_card_layout.addWidget(self.about_description)
        about_card_layout.addWidget(self.about_developer)
        about_card_layout.addWidget(self.about_website)
        about_card_layout.addWidget(self.about_email)
        about.addWidget(about_card)
        about.addStretch()
        self.pages.addWidget(self.about_page)

        self._show_section("overview")

    def _build_overview(self):
        self.dashboard_page = QScrollArea()
        self.dashboard_page.setWidgetResizable(True)
        self.dashboard_page.setFrameShape(QFrame.NoFrame)
        self.dashboard_content = QWidget()
        self.dashboard_content.setStyleSheet("background: white;")
        overview = QVBoxLayout(self.dashboard_content)
        overview.setContentsMargins(0, 3, 0, 12)
        overview.setSpacing(21)
        self.overview_headings = []
        self.overview_links = []

        summary = QFrame()
        summary.setObjectName("overviewSummary")
        summary.setStyleSheet("""
            QFrame#overviewSummary { background: #f7f9fc; border: 1px solid #e3eaf3; border-radius: 12px; }
            QLabel { background: transparent; padding: 0; }
        """)
        summary_layout = QVBoxLayout(summary)
        summary_layout.setContentsMargins(22, 16, 22, 18)
        summary_layout.setSpacing(14)
        title_row = QHBoxLayout()
        title_row.setSpacing(10)
        title = QLabel()
        title.setStyleSheet("font-size: 15px; font-weight: 700; color: #17243b;")
        self.overview_headings.append((title, "overview_inventory"))
        title_row.addWidget(title)
        title_row.addStretch()
        self.overview_primary = QPushButton()
        self.overview_primary.setIcon(line_icon("apps", "#ffffff", 17))
        self.overview_primary.setStyleSheet("""
            QPushButton { background: #0668e1; color: white; border: 1px solid #0668e1; border-radius: 6px; padding: 7px 12px; }
            QPushButton:hover { background: #0059c7; }
            QPushButton:focus { border-color: #11233f; }
        """)
        self.overview_primary.clicked.connect(lambda: self._show_section("apps"))
        title_row.addWidget(self.overview_primary)
        summary_layout.addLayout(title_row)

        stats = QHBoxLayout()
        stats.setSpacing(22)
        self.metric_values = {}
        colors = {"total": "#15213a", "appx_count": "#0d5ec6", "desktop_count": "#435c80"}
        for key, color in colors.items():
            metric = QVBoxLayout()
            metric.setSpacing(3)
            value = QLabel("—")
            value.setStyleSheet(f"font-size: 28px; font-weight: 700; color: {color};")
            label = QLabel()
            label.setWordWrap(True)
            label.setStyleSheet("font-size: 12px; color: #526179;")
            metric.addWidget(value)
            metric.addWidget(label)
            stats.addLayout(metric, 1)
            self.metric_values[key] = (value, label)
        summary_layout.addLayout(stats)

        self.overview_mix = QProgressBar()
        self.overview_mix.setTextVisible(False)
        self.overview_mix.setRange(0, 1000)
        self.overview_mix.setValue(0)
        self.overview_mix.setFixedHeight(7)
        self.overview_mix.setStyleSheet("""
            QProgressBar { background: #9eb4d2; border: 0; border-radius: 3px; }
            QProgressBar::chunk { background: #1372e7; border-radius: 3px; }
        """)
        summary_layout.addWidget(self.overview_mix)
        overview.addWidget(summary)

        sections = QHBoxLayout()
        sections.setSpacing(30)
        for heading_key, links in (
            ("manage_title", (("cleanup", "cleanup", "built_in_card"),
                              ("appx", "apps", "appx_menu"), ("desktop", "apps", "desktop_menu"))),
            ("overview_windows_tools", (("startup", "startup", "startup_menu"),
                                        ("storage", "storage", "storage_menu"),
                                        ("tools", "tools", "tools_menu"))),
        ):
            section = QVBoxLayout()
            section.setSpacing(0)
            heading = QLabel()
            heading.setStyleSheet("font-size: 15px; font-weight: 700; padding: 0 0 8px; color: #17243b;")
            self.overview_headings.append((heading, heading_key))
            section.addWidget(heading)
            for destination, icon, key in links:
                button = QPushButton()
                button.setIcon(line_icon(icon, "#465e7e", 18))
                button.setMinimumHeight(43)
                button.setStyleSheet("""
                    QPushButton {
                        background: white; color: #233149; border: 0; border-bottom: 1px solid #e7edf4;
                        border-radius: 0; padding: 6px 8px; text-align: left; font-weight: 500;
                    }
                    QPushButton:hover { background: #f1f6fc; }
                    QPushButton:focus { border-bottom-color: #0668e1; }
                """)
                button.clicked.connect(lambda checked=False, target=destination: self._show_section(target))
                section.addWidget(button)
                self.overview_links.append((button, key))
            sections.addLayout(section, 1)
        overview.addLayout(sections)
        overview.addStretch(1)
        self.dashboard_page.setWidget(self.dashboard_content)
        self.pages.addWidget(self.dashboard_page)

    def _full_t(self, key):
        values = {
            "overview_inventory": ("App inventory", "فهرست برنامه‌ها"),
            "overview_windows_tools": ("Windows tools", "ابزارهای ویندوز"),
            "overview": ("Overview", "نمای کلی"),
            "cleanup_menu": ("Built-in app cleanup", "پاک‌سازی برنامه‌های داخلی"),
            "cleanup_sub": ("Select Windows apps, review exact package matches, then confirm removal.", "برنامه‌های ویندوز را انتخاب کنید، بسته‌های دقیق را ببینید و حذف را تأیید کنید."),
            "cleanup_search": ("Search built-in apps…", "جستجو در برنامه‌های داخلی…"),
            "select_all": ("Select all", "انتخاب همه"),
            "selected_count": ("{count} selected", "{count} مورد انتخاب شده"),
            "catalog_remove": ("Remove selected apps", "حذف برنامه‌های انتخاب‌شده"),
            "guide_menu": ("Usage guide", "راهنمای استفاده"),
            "guide_sub": ("How to review and remove Windows apps safely.", "روش بررسی و حذف برنامه‌های ویندوز."),
            "guide_content": ("1. Open Built-in app cleanup and select the Windows apps you want to remove.\n\n2. Select all only after reviewing the list.\\n\\n3. Choose Remove selected apps. CleanWin previews the exact installed and provisioned package matches first.\\n\\n4. Review the package list and confirm. Removal requires administrator access and affects all Windows accounts. Provisioned packages will not be installed for new profiles.\\n\\n5. Use App manager to review all installed applications, or open Windows apps and Desktop apps for separate lists.", "۱. بخش پاک‌سازی برنامه‌های داخلی را باز و برنامه‌های موردنظر را انتخاب کنید.\\n\\n۲. انتخاب همه را فقط پس از بررسی فهرست انجام دهید.\\n\\n۳. حذف برنامه‌های انتخاب‌شده را بزنید؛ CleanWin ابتدا بسته‌های دقیق نصب‌شده و آماده‌سازی‌شده را پیش‌نمایش می‌کند.\\n\\n۴. فهرست را بررسی و تأیید کنید. حذف به دسترسی مدیر نیاز دارد و روی همهٔ حساب‌ها اثر می‌گذارد؛ بسته‌های آماده‌سازی‌شده برای پروفایل‌های جدید نصب نخواهند شد.\\n\\n۵. برای فهرست کامل از مدیریت برنامه‌ها و برای فهرست‌های جدا از برنامه‌های ویندوز و دسکتاپ استفاده کنید."),
            "apps_menu": ("App manager", "مدیریت برنامه‌ها"),
            "appx_menu": ("Windows apps", "برنامه‌های ویندوز"),
            "desktop_menu": ("Desktop apps", "برنامه‌های دسکتاپ"),
            "startup_menu": ("Startup", "برنامه‌های شروع ویندوز"),
            "storage_menu": ("Cleanup", "پاک‌سازی"),
            "tools_menu": ("Tools", "ابزارها"),
            "startup_action": ("Manage Startup Apps", "مدیریت برنامه‌های شروع"),
            "startup_description": ("Open Windows Startup Apps settings to review and control apps that start with Windows.", "تنظیمات برنامه‌های شروع ویندوز را برای بررسی و مدیریت برنامه‌های آغاز به کار باز کنید."),
            "storage_action": ("Open Storage settings", "باز کردن تنظیمات حافظه"),
            "storage_description": ("Review temporary files and storage categories using Windows Storage settings.", "فایل‌های موقت و دسته‌های اشغال‌کنندهٔ فضا را در تنظیمات حافظهٔ ویندوز بررسی کنید."),
            "disk_cleanup_action": ("Run Disk Cleanup", "اجرای پاک‌سازی دیسک"),
            "disk_cleanup_description": ("Launch the built-in Windows Disk Cleanup utility and review its choices before continuing.", "ابزار پاک‌سازی دیسک ویندوز را اجرا و پیش از ادامه گزینه‌ها را بررسی کنید."),
            "task_manager_action": ("Open Task Manager", "باز کردن مدیر وظایف"),
            "task_manager_description": ("Review running processes and system performance in Task Manager.", "فرایندهای در حال اجرا و کارایی سیستم را در مدیر وظایف بررسی کنید."),
            "apps_settings_action": ("Installed apps settings", "تنظیمات برنامه‌های نصب‌شده"),
            "apps_settings_description": ("Open Windows settings for installed apps and optional features.", "تنظیمات ویندوز برای برنامه‌های نصب‌شده و قابلیت‌های اختیاری را باز کنید."),
            "update_action": ("Windows Update", "به‌روزرسانی ویندوز"),
            "update_description": ("Open Windows Update settings to review updates and restart requirements.", "تنظیمات به‌روزرسانی ویندوز را برای بررسی به‌روزرسانی‌ها و نیاز به راه‌اندازی مجدد باز کنید."),
            "settings_menu": ("Settings", "تنظیمات"),
            "about_menu": ("About", "درباره"),
            "overview_sub": ("Your installed applications, organized in one place.", "برنامه‌های نصب‌شده را یک‌جا ببینید و مدیریت کنید."),
            "manage_title": ("Manage your apps", "مدیریت برنامه‌ها"),
            "system_cleanup_title": ("System & cleanup", "سیستم و پاک‌سازی"),
            "built_in_card": ("Built-in Apps", "برنامه‌های داخلی ویندوز"),
            "built_in_card_desc": ("Review the curated Windows app list and preview exact matches before removal.", "فهرست برنامه‌های منتخب ویندوز را بررسی و پیش از حذف تطبیق دقیق بسته‌ها را ببینید."),
            "installed_card": ("Installed Apps", "برنامه‌های نصب‌شده"),
            "installed_card_desc": ("Search and manage installed AppX and desktop applications in one list.", "برنامه‌های AppX و دسکتاپ را در یک فهرست جستجو و مدیریت کنید."),
            "startup_card": ("Startup", "برنامه‌های شروع ویندوز"),
            "startup_card_desc": ("Review apps that launch when Windows starts using Windows settings.", "برنامه‌های آغاز به کار را از تنظیمات ویندوز بررسی کنید."),
            "cleanup_card": ("Cleanup", "پاک‌سازی"),
            "cleanup_card_desc": ("Review storage categories and run Windows cleanup tools.", "دسته‌های فضای ذخیره‌سازی را بررسی و ابزار پاک‌سازی ویندوز را اجرا کنید."),
            "tools_card": ("Tools", "ابزارها"),
            "tools_card_desc": ("Open useful Windows utilities and maintenance settings.", "ابزارهای کاربردی ویندوز و تنظیمات نگهداری را باز کنید."),
            "settings_card": ("Settings", "تنظیمات"),
            "settings_card_desc": ("Choose language and default AppX removal scope.", "زبان و محدودهٔ پیش‌فرض حذف AppX را انتخاب کنید."),
            "open_section": ("Open section", "باز کردن بخش"),
            "about_card_title": ("About CleanWin", "دربارهٔ CleanWin"),
            "about_card_description": ("Developer: Hooman Moezzi Azimi", "توسعه‌دهنده: Hooman Moezzi Azimi"),
            "about_card_action": ("About and contact", "اطلاعات و راه‌های تماس"),
            "safe_card_title": ("Safe actions", "حذف ایمن"),
            "safe_card_description": ("Review exact package matches and confirm before removing apps. Windows cleanup tools let you review their own choices.", "پیش از حذف برنامه‌ها، تطبیق دقیق بسته‌ها را بررسی و تأیید کنید. ابزارهای پاک‌سازی ویندوز نیز گزینه‌های خود را پیش از اجرا نمایش می‌دهند."),
            "hero_title": ("Your Windows apps", "برنامه‌های ویندوز شما"),
            "hero_desc": ("Review installed Store and desktop apps. Choose a section to search, inspect, or uninstall an application.", "برنامه‌های فروشگاه و دسکتاپ را بررسی کنید. برای جستجو، مشاهده یا حذف یک برنامه، بخش مربوط را انتخاب کنید."),
            "total": ("All installed apps", "همهٔ برنامه‌های نصب‌شده"),
            "appx_count": ("Windows / Store apps", "برنامه‌های ویندوز و فروشگاه"),
            "desktop_count": ("Desktop apps", "برنامه‌های دسکتاپ"),
            "quick_title": ("Quick access", "دسترسی سریع"),
            "quick_appx": ("Windows apps", "برنامه‌های ویندوز"),
            "quick_desktop": ("Desktop apps", "برنامه‌های دسکتاپ"),
            "quick_all": ("All apps", "همهٔ برنامه‌ها"),
            "language_title": ("Language", "زبان"),
            "scope_setting_title": ("Default AppX removal scope", "محدودهٔ پیش‌فرض حذف AppX"),
            "scope_setting_note": ("Choose the default scope shown when managing a Windows app. All-account removal requires administrator access and previews exact package matches before removal.", "محدودهٔ پیش‌فرض هنگام مدیریت برنامه‌های ویندوز را انتخاب کنید. حذف از همهٔ حساب‌ها به دسترسی مدیر نیاز دارد و پیش از حذف، بسته‌های دقیق را نمایش می‌دهد."),
            "about_desc": ("CleanWin helps you review and remove built-in Windows apps and manage installed AppX and desktop applications.", "کلین‌وین برای بررسی و حذف برنامه‌های داخلی ویندوز و مدیریت برنامه‌های AppX و دسکتاپ استفاده می‌شود."),
            "developer_line": ("Developer: Hooman Moezzi Azimi", "توسعه‌دهنده: Hooman Moezzi Azimi"),
            "settings_sub": ("Choose how CleanWin looks and handles Windows app removal.", "زبان برنامه و محدودهٔ پیش‌فرض حذف برنامه‌های ویندوز را تنظیم کنید."),
            "about_sub": ("Version, purpose, and application details.", "نسخه و دربارهٔ برنامه."),
        }
        pair = values.get(key)
        return (pair[1] if self.lang == "fa" else pair[0]) if pair else None

    def _t(self, key):
        value = self._full_t(key)
        return value if value is not None else super()._t(key)

    def _show_section(self, section):
        self.current_section = section
        if section == "overview":
            page_index, title, subtitle = 0, self._t("overview"), self._t("overview_sub")
        elif section == "cleanup":
            page_index, title, subtitle = 1, self._t("cleanup_menu"), self._t("cleanup_sub")
        elif section in ("apps", "appx", "desktop"):
            page_index, title = 2, self._t({"apps": "apps_menu", "appx": "appx_menu", "desktop": "desktop_menu"}[section])
            subtitle = self._t("subtitle")
            self.type_filter.setCurrentIndex({"apps": 0, "appx": 1, "desktop": 2}[section])
            if section == "appx":
                self.scope_combo.setCurrentIndex(self.scope_setting_combo.currentIndex())
        elif section == "startup":
            page_index, title, subtitle = 3, self._t("startup_menu"), self._t("startup_description")
        elif section == "storage":
            page_index, title, subtitle = 4, self._t("storage_menu"), self._t("storage_description")
        elif section == "tools":
            page_index, title, subtitle = 5, self._t("tools_menu"), self._t("task_manager_description")
        elif section == "settings":
            page_index, title, subtitle = 6, self._t("settings_menu"), self._t("settings_sub")
        elif section == "guide":
            page_index, title, subtitle = 7, self._t("guide_menu"), self._t("guide_sub")
        else:
            page_index, title, subtitle = 8, self._t("about_menu"), self._t("about_sub")
        self.pages.setCurrentIndex(page_index)
        self.page_title.setText(title)
        self.page_subtitle.setText(subtitle)
        for key, button in self.nav_buttons.items():
            button.setChecked(key == section)

    def _populate_catalog_cards(self):
        if not hasattr(self, "catalog_grid"):
            return
        while self.catalog_grid.count():
            item = self.catalog_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._catalog_checks = []
        query = self.catalog_search.text().strip().casefold()
        visible = [p for p in PROGRAMS if not query or any(query in str(p[k]).casefold() for k in ("name", "desc_en", "desc_fa"))]
        for index, program in enumerate(visible):
            card = QFrame()
            card.setObjectName("surface")
            row = QHBoxLayout(card)
            row.setContentsMargins(10, 8, 10, 8)
            icon = QLabel()
            pixmap = QPixmap(os.path.join(ICONS_DIR, program["icon"]))
            if not pixmap.isNull():
                icon.setPixmap(pixmap.scaled(38, 38, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            row.addWidget(icon)
            texts = QVBoxLayout()
            name = QLabel(program["name"])
            name.setStyleSheet("font-weight: 650; color: #172033;")
            description_text = TRANSLATIONS.get(program["desc_en"], {}).get(self.lang)
            description = QLabel(description_text or program["desc_fa" if self.lang == "fa" else "desc_en"])
            description.setWordWrap(True)
            description.setStyleSheet("color: #6b7280; font-size: 11px;")
            texts.addWidget(name)
            texts.addWidget(description)
            row.addLayout(texts, 1)
            check = QCheckBox()
            check.setProperty("package_name", program["powershell_name"])
            check.setChecked(program["powershell_name"] in self._selected_programs)
            check.toggled.connect(lambda checked, package=program["powershell_name"]: self._catalog_selection_changed(package, checked))
            row.addWidget(check)
            self.catalog_grid.addWidget(card, index // 2, index % 2)
            self._catalog_checks.append(check)
        self.catalog_grid.setRowStretch((len(visible) + 1) // 2, 1)
        self.catalog_status.setText(self._t("selected_count").format(count=len(self._selected_programs)))

    def _catalog_selection_changed(self, package, checked):
        if checked:
            self._selected_programs.add(package)
        else:
            self._selected_programs.discard(package)
        self.catalog_status.setText(self._t("selected_count").format(count=len(self._selected_programs)))

    def _select_all_catalog(self):
        shown = {str(box.property("package_name")) for box in self._catalog_checks}
        already_selected = bool(shown) and shown.issubset(self._selected_programs)
        for box in self._catalog_checks:
            box.setChecked(not already_selected)

    def _update_busy_state(self):
        super()._update_busy_state()
        if hasattr(self, "catalog_remove"):
            self.catalog_remove.setEnabled(not self._active_tasks)
            self.catalog_select_all.setEnabled(not self._active_tasks)

    def _remove_catalog_selection(self):
        selected = sorted(self._selected_programs)
        if not selected:
            QMessageBox.warning(self, self._t("cleanup_menu"), self._t("empty"))
            return
        try:
            subprocess.check_call(["net", "session"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        except (OSError, subprocess.SubprocessError):
            QMessageBox.warning(self, self._t("cleanup_menu"), self._t("admin"))
            return
        self.catalog_remove.setEnabled(False)
        self.catalog_progress.show()
        self.catalog_output.setPlainText(self._t("loading"))
        self._start_task(PowerShellWorker("preview", selected, self), self._catalog_preview_done)

    def _catalog_preview_done(self, success, payload):
        self.catalog_progress.hide()
        self.catalog_remove.setEnabled(True)
        if not success:
            QMessageBox.critical(self, self._t("failed"), str(payload))
            self.catalog_output.setPlainText(str(payload))
            return
        payload = payload or {}
        installed = self._as_list(payload.get("installed"))
        provisioned = self._as_list(payload.get("provisioned"))
        if not installed and not provisioned:
            QMessageBox.information(self, self._t("cleanup_menu"), self._t("nothing"))
            self.catalog_output.setPlainText(self._t("nothing"))
            return
        details = []
        details.extend(f"{self._t('Installed for user accounts')}: {item['PackageFullName']}" for item in installed)
        details.extend(f"{self._t('Provisioned for new accounts')}: {item['PackageName']}" for item in provisioned)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(self._t("cleanup_menu"))
        box.setText(self._t("confirm_all").format(name=", ".join(self._selected_programs)))
        box.setDetailedText("\n".join(details))
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)
        if box.exec() != QMessageBox.Yes:
            self.catalog_output.setPlainText(self._t("cancelled"))
            return
        self.catalog_progress.show()
        self.catalog_output.setPlainText(self._t("loading"))
        self._start_task(PowerShellWorker("remove", sorted(self._selected_programs), self), self._catalog_remove_done)

    def _catalog_remove_done(self, success, payload):
        self.catalog_progress.hide()
        if not success:
            QMessageBox.critical(self, self._t("failed"), str(payload))
            self.catalog_output.setPlainText(str(payload))
            return
        results = self._as_list(payload)
        failures = [item for item in results if not item.get("success")]
        lines = []
        for item in results:
            state = self._t("Removed" if item.get("success") else "FAILED")
            lines.append(f"{state} [{item.get('scope', '')}]: {item.get('package', '')} {item.get('message', '')}")
        self.catalog_output.setPlainText("\n".join(lines))
        if failures:
            QMessageBox.warning(self, self._t("failed"), "\n".join(item.get("package", "") for item in failures))
        else:
            QMessageBox.information(self, self._t("cleanup_menu"), self._t("removed"))
            self._selected_programs.clear()
            self._populate_catalog_cards()
        self._queue_inventory_refresh()

    def _make_action_page(self, actions):
        page = QWidget()
        layout = QGridLayout(page)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setHorizontalSpacing(14)
        layout.setVerticalSpacing(14)
        if not hasattr(self, "action_controls"):
            self.action_controls = {}
        for index, (title_key, description_key, target) in enumerate(actions):
            card = QFrame()
            card.setObjectName("surface")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 16, 18, 16)
            title = QLabel()
            title.setStyleSheet("font-weight: 650; color: #172033;")
            description = QLabel()
            description.setWordWrap(True)
            description.setStyleSheet("color: #6b7280;")
            button = QPushButton()
            button.setCursor(QCursor(Qt.PointingHandCursor))
            button.clicked.connect(lambda checked=False, command=target: self._launch_windows_tool(command))
            card_layout.addWidget(title)
            card_layout.addWidget(description, 1)
            card_layout.addWidget(button, 0, Qt.AlignLeft)
            layout.addWidget(card, index // 2, index % 2)
            self.action_controls[title_key] = (title, description, button, description_key)
        layout.setRowStretch((len(actions) + 1) // 2, 1)
        return page

    def _launch_windows_tool(self, target):
        try:
            if target.startswith("ms-settings:"):
                os.startfile(target)
            else:
                subprocess.Popen([target], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.SubprocessError) as error:
            QMessageBox.warning(self, self.windowTitle(), str(error))

    def _default_scope_changed(self, index):
        self.scope_combo.setCurrentIndex(index)

    def _update_dashboard_stats(self):
        appx_count = sum(1 for app in self._apps if app.get("kind") == "appx")
        total = len(self._apps)
        desktop_count = total - appx_count
        for key, count in (("total", total), ("appx_count", appx_count), ("desktop_count", desktop_count)):
            self.metric_values[key][0].setText(str(count))
        self.overview_mix.setVisible(total > 0)
        self.overview_mix.setValue(round(appx_count * self.overview_mix.maximum() / total) if total else 0)
        self.overview_mix.setAccessibleName(
            f"{self._t('appx_count')}: {appx_count}. {self._t('desktop_count')}: {desktop_count}."
        )

    def _apply_language(self):
        super()._apply_language()
        if hasattr(self, 'update_action'):
            self.update_action.setText(self._b('Check for updates', 'بررسی به‌روزرسانی'))
            self.update_button.setText(self._b('Check for updates', 'بررسی به‌روزرسانی'))
            self.update_controller.language = self.lang
        nav = {
            "overview": self._t("overview"), "cleanup": self._t("cleanup_menu"), "apps": self._t("apps_menu"),
            "appx": self._t("appx_menu"), "desktop": self._t("desktop_menu"),
            "startup": self._t("startup_menu"), "storage": self._t("storage_menu"), "tools": self._t("tools_menu"),
            "settings": self._t("settings_menu"), "guide": self._t("guide_menu"), "about": self._t("about_menu"),
        }
        for key, button in self.nav_buttons.items():
            button.setText(nav[key])
        self.metric_values["total"][1].setText(self._t("total"))
        self.metric_values["appx_count"][1].setText(self._t("appx_count"))
        self.metric_values["desktop_count"][1].setText(self._t("desktop_count"))
        self.overview_primary.setText(self._t("installed_card"))
        for heading, key in self.overview_headings:
            heading.setText(self._t(key))
        for button, key in self.overview_links:
            button.setText(self._t(key))
            button.setStyleSheet(button.styleSheet().replace(
                "text-align: left;" if self.lang == "fa" else "text-align: right;",
                "text-align: right;" if self.lang == "fa" else "text-align: left;",
            ))
        self.language_title.setText(self._t("language_title"))
        self.settings_scope_title.setText(self._t("scope_setting_title"))
        self.settings_scope_note.setText(self._t("scope_setting_note"))
        self.scope_setting_combo.setItemText(0, self._t("current"))
        self.scope_setting_combo.setItemText(1, self._t("all_accounts"))
        self.about_description.setText(self._t("about_desc"))
        self.about_developer.setText(self._t("developer_line"))
        self.catalog_search.setPlaceholderText(self._t("cleanup_search"))
        self.catalog_select_all.setText(self._t("select_all"))
        self.catalog_remove.setText(self._t("catalog_remove"))
        self.guide_content.setText(self._t("guide_content"))
        for key, (title, description, action_button, description_key) in self.action_controls.items():
            title.setText(self._t(key))
            description.setText(self._t(description_key))
            action_button.setText(self._t(key))
        self._populate_catalog_cards()
        self._show_section(getattr(self, "current_section", "overview"))
        self._update_dashboard_stats()

    def _scan_part_done(self):
        super()._scan_part_done()
        if self._scan_pending == 0:
            self._update_dashboard_stats()



class InventoryStatusDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        background = index.data(Qt.BackgroundRole)
        if background is not None:
            painter.fillRect(option.rect, background)
        text = index.data()
        built_in = index.data(Qt.UserRole)
        width = option.fontMetrics.horizontalAdvance(text) + 18
        rect = QRectF(option.rect.x() + 8, option.rect.center().y() - 9, width, 19)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#deedff" if built_in else "#dff3df"))
        painter.drawRoundedRect(rect, 9.5, 9.5)
        painter.setPen(QColor("#155d9e" if built_in else "#24623b"))
        painter.drawText(rect, Qt.AlignCenter, text)
        painter.restore()


class InventoryNameDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        background = index.data(Qt.BackgroundRole)
        if background is not None:
            painter.fillRect(option.rect, background)
        name = index.data(Qt.DisplayRole)
        version = index.data(Qt.UserRole)
        icon = index.data(Qt.DecorationRole)
        rect = option.rect.adjusted(8, 2, -8, -2)
        rtl = option.direction == Qt.RightToLeft
        if icon is not None and not icon.isNull():
            icon_x = rect.right() - 22 if rtl else rect.left()
            icon.paint(painter, icon_x, rect.center().y() - 11, 22, 22)
            if rtl:
                rect.adjust(0, 0, -30, 0)
            else:
                rect.adjust(30, 0, 0, 0)
        alignment = Qt.AlignVCenter | (Qt.AlignRight if rtl else Qt.AlignLeft)
        painter.save()
        font = painter.font()
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#182230"))
        title = rect.adjusted(0, 0, 0, -17) if version else rect
        painter.drawText(title, alignment, painter.fontMetrics().elidedText(name, Qt.ElideRight, title.width()))
        if version:
            font.setBold(False)
            painter.setFont(font)
            painter.setPen(QColor("#566174"))
            detail = rect.adjusted(0, 19, 0, 0)
            painter.drawText(detail, alignment, painter.fontMetrics().elidedText(version, Qt.ElideRight, detail.width()))
        painter.restore()


class ConceptBWindow(FullMainWindow):
    """Top navigation and inventory workspace from the selected design."""

    def _build_ui(self):
        self._batch = []
        self._batch_results = []
        self._file_icons = QFileIconProvider()
        self._app_icons = {}
        self._qt_translator = QTranslator(self)
        super()._build_ui()
        self.current_section = "apps"
        self.resize(1240, 805)
        self.setWindowTitle("CleanWin")
        self.setStyleSheet(self.styleSheet() + """
            QMainWindow { background: #ffffff; }
            QFrame#topNav { background: #ffffff; border: 0; }
            QFrame#inventorySummary { background: #f5f8fc; border: 1px solid #dfe7f1; border-radius: 8px; }
            QLabel#inventoryTitle { font-size: 19px; font-weight: 700; }
            QLabel#inventoryValue { font-size: 18px; font-weight: 700; }
            QLabel#inventoryNote, QLabel#footerNote { color: #536176; font-size: 12px; }
            QLabel#summaryIcon { background: #e5f0ff; border-radius: 8px; }
            QPushButton#primary { background: #0069e7; color: white; }
            QPushButton#primary:hover { background: #0058c6; }
            QPushButton#primary:disabled { background: #e6edf6; color: #667487; }
            QPushButton#footerMenu { background: transparent; color: #425168; padding: 4px 8px; }
            QPushButton#outline {
                background: #ffffff; color: #0758b5; border: 1px solid #8bb9f4;
                border-radius: 6px; padding: 7px 12px;
            }
            QPushButton#outline:hover { background: #eaf3ff; }
            QPushButton#outline:disabled { color: #778498; border-color: #d3dce8; }
            QTableWidget { background: #ffffff; alternate-background-color: #ffffff; border: 0; }
            QHeaderView::section { background: #eaf2fc; color: #1c2a3c; }
        """)

        old_root = self.takeCentralWidget()
        content = self.pages.parentWidget()
        content.layout().setContentsMargins(22, 14, 22, 8)
        content.layout().setSpacing(9)
        self.page_title.setStyleSheet("font-size: 26px; font-weight: 700; color: #17243b;")
        self.page_subtitle.setStyleSheet("font-size: 13px; color: #526179;")
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        nav = QFrame()
        nav.setObjectName("topNav")
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(5, 4, 5, 0)
        nav_layout.setSpacing(4)
        self.top_tabs = ("overview", "cleanup", "apps", "startup", "storage", "tools", "settings", "about")
        for key in self.top_tabs:
            button = NavigationTab(key)
            button.clicked.connect(lambda checked=False, section=key: self._show_section(section))
            self.nav_buttons[key] = button
            nav_layout.addWidget(button, 1)
        nav_inset = QHBoxLayout()
        nav_inset.setContentsMargins(14, 5, 14, 0)
        nav_inset.addWidget(nav)
        more = QPushButton()
        more.setObjectName("footerMenu")
        self.more_button = more
        new_menu = QMenu(more)
        self.update_controller = UpdateController(self, self.lang)
        self.update_action = new_menu.addAction(self._b('Check for updates', 'بررسی به‌روزرسانی'), self.update_controller.check)
        self.update_button = QPushButton(self._b('Check for updates', 'بررسی به‌روزرسانی'))
        self.update_button.clicked.connect(self.update_controller.check)
        self.about_page.layout().itemAt(0).widget().layout().addWidget(self.update_button, 0, Qt.AlignLeft)
        QTimer.singleShot(2000, self.update_controller.check_automatically)
        more.setMenu(new_menu)
        self.extra_actions = {}
        for key in ("appx", "desktop", "guide"):
            self.nav_buttons[key].setParent(root)
            self.nav_buttons[key].hide()
            self.extra_actions[key] = new_menu.addAction(
                "", lambda checked=False, section=key: self._show_section(section)
            )
        masthead = QHBoxLayout()
        masthead.setContentsMargins(22, 8, 22, 0)
        logo = QLabel()
        logo.setPixmap(self.windowIcon().pixmap(24, 24))
        masthead.addWidget(logo)
        brand = QLabel("CleanWin")
        brand.setStyleSheet("font-size: 19px; font-weight: 700;")
        masthead.addWidget(brand)
        masthead.addStretch()
        self.ui_settings = QSettings('CleanWin', 'CleanWin')
        try:
            self.table_text_size = max(10, min(22, int(self.ui_settings.value('tableTextSize', 13))))
        except (ValueError, TypeError):
            self.table_text_size = 13
        for label, step in (('A−', -1), ('A+', 1)):
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, delta=step: self._change_table_text_size(delta))
            masthead.addWidget(button)
        self.top_language = QComboBox()
        self.top_language.setAccessibleName("Language")
        self.language_combo.blockSignals(True)
        self.language_combo.clear()
        for code, name in (("en", "English"), ("fa", "فارسی"), ("fr", "Français"), ("es", "Español")):
            self.top_language.addItem(name, code)
            self.language_combo.addItem(name, code)
        self.language_combo.setCurrentIndex(self.language_combo.findData(self.lang))
        self.language_combo.blockSignals(False)
        self.top_language.setCurrentIndex(self.top_language.findData(self.lang))
        self.top_language.currentIndexChanged.connect(self.language_combo.setCurrentIndex)
        masthead.addWidget(self.top_language)
        layout.addLayout(masthead)
        layout.addLayout(nav_inset)
        layout.addWidget(content, 1)
        footer = QHBoxLayout()
        footer.setContentsMargins(14, 1, 14, 5)
        credit = self.credit = QLabel()
        credit.setObjectName("footerNote")
        footer.addWidget(credit)
        footer.addWidget(more)
        footer.addStretch()
        if sys.platform == "win32":
            build = sys.getwindowsversion().build
            windows = QLabel(f"Windows {11 if build >= 22000 else 10}  (Build {build})")
            windows.setObjectName("footerNote")
            footer.addWidget(windows)
        layout.addLayout(footer)
        self.setCentralWidget(root)
        old_root.deleteLater()

        apps_layout = self.apps_page.layout()
        toolbar = apps_layout.itemAt(0).layout()
        footer_row = apps_layout.itemAt(3).layout()
        summary = QFrame()
        summary.setObjectName("inventorySummary")
        summary.setStyleSheet("QFrame#inventorySummary { background: white; border: 0; }")
        summary_row = QHBoxLayout(summary)
        summary_row.setContentsMargins(0, 7, 0, 7)
        summary_row.setSpacing(16)
        self.inventory_title = QLabel()
        self.inventory_title.setObjectName("inventoryTitle")
        self.inventory_title.setStyleSheet("font-size: 26px; font-weight: 700;")
        self.inventory_metrics = []
        for index, icon in enumerate(("cleanup", "database", "check")):
            if index:
                divider = QFrame()
                divider.setFixedSize(1, 23)
                divider.setStyleSheet("background: #e0e5eb;")
                summary_row.addWidget(divider, 0, Qt.AlignVCenter)
            metric = QHBoxLayout()
            metric.setSpacing(2)
            glyph = QLabel()
            glyph.setPixmap(line_icon(icon).pixmap(20, 20))
            value = QLabel("–", alignment=Qt.AlignCenter)
            value.setObjectName("inventoryValue")
            value.setStyleSheet("font-size: 15px; font-weight: 700;")
            value.setMinimumWidth(75 if index == 1 else 28)
            label = QLabel(alignment=Qt.AlignCenter)
            label.setObjectName("inventoryNote")
            metric.addWidget(glyph)
            metric.addWidget(value)
            metric.addWidget(label)
            summary_row.addLayout(metric)
            self.inventory_metrics.append((value, label))
        summary_row.addStretch()
        self.remove_button.setObjectName("primary")
        self.remove_button.setIcon(line_icon("storage", "#ffffff", 17))
        self.remove_button.setStyleSheet("""
                QPushButton { background: #0069e7; color: white; }
                QPushButton:hover { background: #0058c6; }
                QPushButton:disabled { background: #e6edf6; color: #667487; }
        """)
        apps_layout.insertWidget(0, self.inventory_title)
        apps_layout.insertWidget(1, summary)

        self.sort_combo = QComboBox()
        self.sort_combo.currentIndexChanged.connect(self._populate_table)
        self.sort_label = QLabel()
        toolbar.insertWidget(2, self.sort_label)
        toolbar.insertWidget(3, self.sort_combo)
        self.search_input.addAction(line_icon("search", "#45556a", 16), QLineEdit.LeadingPosition)
        self.refresh_button.setStyleSheet("""
            QPushButton { background: white; color: #233149; border: 1px solid #d5dce7; }
            QPushButton:hover { background: #f2f6fb; }
            QPushButton:disabled { color: #778498; }
        """)
        self.preview_button = self._outline_button(self._preview_selection)
        self.footer_preview = self._outline_button(self._preview_selection)
        for button in (self.preview_button, self.footer_preview):
            button.setIcon(line_icon("preview", "#0068ed", 17))
        self.safe_button, self.safe_actions = self._safe_select_button()
        self.safe_menu_buttons = (self.safe_button,)
        self.safe_menu_actions = (self.safe_actions,)
        toolbar.addWidget(self.preview_button)
        toolbar.addWidget(self.safe_button)
        footer_row.insertWidget(1, self.footer_preview)
        self.selection_status = QLabel()
        self.selection_status.setObjectName("footerNote")
        footer_row.insertWidget(0, self.selection_status, 1)

        self.table.setColumnCount(6)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setShowGrid(True)
        self.table.setStyleSheet("QTableWidget { gridline-color: #edf0f3; border: 0; }")
        self.table.setAlternatingRowColors(False)
        self.table.setIconSize(QSize(23, 23))
        self.table.setItemDelegateForColumn(1, InventoryNameDelegate(self.table))
        self.table.setItemDelegateForColumn(3, InventoryStatusDelegate(self.table))
        self.table.itemChanged.connect(self._update_action)
        self.table.cellClicked.connect(self._toggle_clicked_row)
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.setStyleSheet("""
            QHeaderView::section {
                background: #ffffff; color: #1c2a3c; padding: 8px;
                border: 0; border-bottom: 1px solid #dce5f0; font-weight: 600;
            }
        """)
        header.setSectionsClickable(True)
        header.sectionClicked.connect(self._header_clicked)
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        for col, width in ((0, 42), (2, 220), (3, 117), (4, 100), (5, 135)):
            self.table.setColumnWidth(col, width)

    def _apply_table_text_size(self):
        size = self.table_text_size
        font = self.table.font()
        font.setPixelSize(size)
        self.table.setFont(font)
        self.table.setStyleSheet(f"QTableWidget {{ font-size: {size}px; gridline-color: #edf0f3; border: 0; }}")
        for row in range(self.table.rowCount()):
            self.table.setRowHeight(row, max(36, size + 22))

    def _change_table_text_size(self, step):
        self.table_text_size = max(10, min(22, self.table_text_size + step))
        self.ui_settings.setValue('tableTextSize', self.table_text_size)
        self.ui_settings.sync()
        self._apply_table_text_size()

    def _toggle_clicked_row(self, row, column):
        if column == 0 or self._active_tasks or self._batch:
            return
        item = self.table.item(row, 0)
        if item is not None and item.flags() & Qt.ItemIsUserCheckable:
            item.setCheckState(Qt.Unchecked if item.checkState() == Qt.Checked else Qt.Checked)

    def _outline_button(self, callback=None):
        button = QPushButton()
        button.setObjectName("outline")
        button.setStyleSheet("""
            QPushButton { background: #ffffff; color: #0758b5; border: 1px solid #8bb9f4;
                          border-radius: 6px; padding: 7px 12px; }
            QPushButton::menu-indicator { subcontrol-position: right center; right: 3px; }
            QPushButton:hover { background: #eaf3ff; }
            QPushButton:disabled { color: #778498; border-color: #d3dce8; }
        """)
        if callback is not None:
            button.clicked.connect(callback)
        return button

    def _safe_select_button(self):
        button = self._outline_button()
        button.setIcon(line_icon("shield", "#0068ed", 17))
        menu = QMenu(button)
        actions = (
            menu.addAction("", lambda: self._set_checks("catalog")),
            menu.addAction("", lambda: self._set_checks("clear")),
        )
        button.setMenu(menu)
        return button, actions

    def _b(self, en, fa):
        return TRANSLATIONS.get(en, {}).get(self.lang, fa if self.lang == "fa" else en)

    def _t(self, key):
        if key == "batch_confirm" and self.lang in ("en", "fa"):
            return self._b(
                "Uninstall {count} selected apps? Store apps will be removed for the current account.",
                "{count} برنامه حذف شود؟ برنامه‌های فروشگاه فقط از حساب فعلی حذف می‌شوند.",
            )
        return TRANSLATIONS.get(key, {}).get(self.lang) or super()._t(key)

    def _language_changed(self, index):
        super()._language_changed(index)
        self.top_language.blockSignals(True)
        self.top_language.setCurrentIndex(index)
        self.top_language.blockSignals(False)
        QSettings("CleanWin", "CleanWin").setValue("language", self.lang)

    def _apply_language(self):
        app = QApplication.instance()
        app.removeTranslator(self._qt_translator)
        qt_catalog = {"fr": "qtbase_fr", "es": "qtbase_es", "fa": "qt_fa"}.get(self.lang)
        if qt_catalog and self._qt_translator.load(qt_catalog, QLibraryInfo.location(QLibraryInfo.TranslationsPath)):
            app.installTranslator(self._qt_translator)
        super()._apply_language()
        for key in self.top_tabs:
            button = self.nav_buttons[key]
            label = button.text()
            if self.lang == "en":
                label = {"cleanup": "Built-in Apps", "apps": "Installed Apps", "storage": "Cleanup"}.get(key, label)
            button.setText(label)
        self.more_button.setText(self._b("View", "نمایش"))
        self.top_language.setAccessibleName(self._t("language_title"))
        self.sort_label.setText(self._b("Sort by", "مرتب‌سازی"))
        for key, action in self.extra_actions.items():
            action.setText(self.nav_buttons[key].text())
        self.credit.setText("CleanWin 2.0.3  |  " + self._t("developer_line"))
        for (_, label), text in zip(self.inventory_metrics, (
            self._b("Total apps", "کل برنامه‌ها"), self._b("Reported size", "حجم ثبت‌شده"), self._b("Selected", "انتخاب‌شده")
        )):
            label.setText(text)
        self.inventory_metrics[1][1].setToolTip(self._b(
            "Sum of estimated sizes reported by desktop installers.", "مجموع حجم تخمینی ثبت‌شده توسط نصب‌کننده‌ها."
        ))
        self.sort_combo.blockSignals(True)
        sort_index = max(0, self.sort_combo.currentIndex())
        self.sort_combo.clear()
        self.sort_combo.addItems([self._b("Name (A–Z)", "نام صعودی"), self._b("Name (Z–A)", "نام نزولی"),
                                  self._b("Size (largest)", "بیشترین حجم"), self._b("Newest installed", "تازه‌ترین نصب")])
        self.sort_combo.setCurrentIndex(sort_index)
        self.sort_combo.blockSignals(False)
        for button in (self.preview_button, self.footer_preview):
            button.setText(self._b("Preview", "پیش‌نمایش"))
        for button, actions in zip(self.safe_menu_buttons, self.safe_menu_actions):
            button.setText(self._b("Safe Select", "انتخاب ایمن"))
            actions[0].setText(self._b("Select known built-in apps in this list", "انتخاب برنامه‌های داخلی شناخته‌شده در این فهرست"))
            actions[1].setText(self._b("Clear selection", "پاک‌کردن انتخاب"))
        self.table.setHorizontalHeaderLabels([
            "☐", self._b("App", "برنامه"), self._t("publisher"), self._b("Status", "وضعیت"),
            self._b("Size", "حجم"), self._b("Installed On", "تاریخ نصب"),
        ])
        self._update_action()

    def _show_section(self, section):
        super()._show_section(section)
        inventory = section in ("apps", "appx", "desktop")
        self.page_title.setVisible(not inventory)
        self.page_subtitle.setVisible(not inventory)
        if inventory:
            self.inventory_title.setText(
                self._b("Installed Apps", "برنامه‌های نصب‌شده") if section == "apps" else self.page_title.text()
            )
            self.nav_buttons["apps"].setChecked(True)

    @staticmethod
    def _size(kb):
        if not kb:
            return "—"
        return f"{kb / 1048576:.1f} GB" if kb >= 1048576 else f"{kb / 1024:.1f} MB"

    @staticmethod
    def _installed_date(value):
        try:
            return datetime.strptime(value, "%Y%m%d").date().isoformat()
        except ValueError:
            return "—"

    def _inventory_icon(self, app, catalog):
        if catalog:
            path = os.path.join(ICONS_DIR, catalog.get("icon", "default.png"))
            if os.path.isfile(path):
                return QIcon(path)
        path = re.sub(r",\s*-?\d+\s*$", "", app.get("display_icon", "")).strip().strip('"')
        path = os.path.expandvars(path)
        if re.match(r"^[A-Za-z]:[\\/]", path) and path.lower().endswith((".exe", ".ico", ".png")):
            if path not in self._app_icons:
                self._app_icons[path] = self._file_icons.icon(QFileInfo(path)) if os.path.isfile(path) else QIcon()
            icon = self._app_icons[path]
            if not icon.isNull():
                return icon
        pixmap = QPixmap(22, 22)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        colors = (("#e1edff", "#145ab4"), ("#def1e9", "#176449"),
                  ("#eee5fa", "#6435a0"), ("#fff0de", "#955017"))
        initial = (app.get("display_name", "") or "?")[0].upper()
        background, foreground = colors[ord(initial) % len(colors)]
        painter.setBrush(QColor(background))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(1, 1, 20, 20, 5, 5)
        painter.setPen(QColor(foreground))
        painter.setFont(QFont("Segoe UI", 9, QFont.DemiBold))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, initial)
        painter.end()
        return QIcon(pixmap)

    def _populate_table(self):
        if not hasattr(self, "inventory_metrics") or not hasattr(self, "sort_combo"):
            return
        current = {self._identity(app) for app in self._checked_apps()}
        query = self.search_input.text().strip().casefold()
        kind = self.type_filter.currentData()
        rows = [app for app in self._apps if (kind == "all" or app.get("kind") == kind)
                and query in " ".join(str(app.get(key, "")) for key in (
                    "display_name", "name", "publisher", "version", "package_name"
                )).casefold()]
        order = self.sort_combo.currentIndex()
        if order == 1:
            rows.reverse()
        elif order == 2:
            rows.sort(key=lambda app: app.get("estimated_kb", 0), reverse=True)
        elif order == 3:
            rows.sort(key=lambda app: app.get("install_date", ""), reverse=True)
        self.table.blockSignals(True)
        self.table.setRowCount(len(rows))
        for row, app in enumerate(rows):
            mark = QTableWidgetItem()
            mark.setData(Qt.UserRole, app)
            mark.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable if app.get("removable") else Qt.NoItemFlags)
            mark.setCheckState(Qt.Checked if self._identity(app) in current else Qt.Unchecked)
            self.table.setItem(row, 0, mark)
            catalog = self._programs_by_package.get(app.get("package_name", "").casefold())
            status = self._b("Built-in", "داخلی") if catalog else self._b("Installed", "نصب‌شده")
            values = (app.get("display_name", ""), app.get("publisher") or "—", status,
                      self._size(app.get("estimated_kb", 0)), self._installed_date(app.get("install_date", "")))
            for col, value in enumerate(values, 1):
                item = QTableWidgetItem(str(value))
                item.setFlags(Qt.ItemIsEnabled)
                if col == 1:
                    item.setIcon(self._inventory_icon(app, catalog))
                    item.setToolTip(app.get("package_fullname") or app.get("version", ""))
                    item.setData(Qt.UserRole, app.get("version", ""))
                if col == 2 and app.get("publisher"):
                    item.setToolTip(str(value))
                if col == 3:
                    item.setData(Qt.UserRole, bool(catalog))
                self.table.setItem(row, col, item)
            self.table.setRowHeight(row, max(36, self.table_text_size + 22))
        self.table.blockSignals(False)
        self.inventory_metrics[0][0].setText(str(len(self._apps)))
        self.inventory_metrics[1][0].setText(self._size(sum(app.get("estimated_kb", 0) for app in self._apps)))
        if not self._scan_pending:
            self.status_label.setText(self._t("found").format(count=len(rows)) if rows else self._t("empty"))
        self._update_action()

    @staticmethod
    def _identity(app):
        return app.get("package_fullname") or app.get("key")

    def _checked_apps(self):
        apps = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item is not None and item.checkState() == Qt.Checked:
                apps.append(item.data(Qt.UserRole))
        return apps

    def _selected_app(self):
        apps = self._checked_apps()
        return apps[0] if len(apps) == 1 else None

    def _header_clicked(self, column):
        if column == 0:
            self._set_checks("clear" if self._checked_apps() else "all")
        elif column == 1:
            self.sort_combo.setCurrentIndex(0 if self.sort_combo.currentIndex() == 1 else 1)
        elif column in (4, 5):
            self.sort_combo.setCurrentIndex(column - 2)

    def _set_checks(self, mode):
        if self._active_tasks or self._batch:
            return
        self.table.blockSignals(True)
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            app = item.data(Qt.UserRole)
            known = app.get("package_name", "").casefold() in self._programs_by_package
            checked = app.get("removable") and (mode == "all" or (mode == "catalog" and known))
            item.setCheckState(Qt.Checked if checked else Qt.Unchecked)
        self.table.blockSignals(False)
        self._update_action()

    def _update_action(self):
        if not hasattr(self, "selection_status"):
            return
        selected = self._checked_apps()
        highlight = QColor("#e6f0ff")
        normal = QColor("#ffffff")
        blocked = self.table.blockSignals(True)
        try:
            for row in range(self.table.rowCount()):
                marker = self.table.item(row, 0)
                if marker is None:
                    continue
                color = highlight if marker.checkState() == Qt.Checked else normal
                for col in range(self.table.columnCount()):
                    cell = self.table.item(row, col)
                    if cell is not None and (cell.background().style() == Qt.NoBrush or cell.background().color() != color):
                        cell.setBackground(color)
        finally:
            self.table.blockSignals(blocked)
        count = len(selected)
        idle = not self._active_tasks and not self._batch
        single_appx = count == 1 and selected[0].get("kind") == "appx"
        self.scope_label.setVisible(single_appx)
        self.scope_combo.setVisible(single_appx)
        self.inventory_metrics[2][0].setText(str(count))
        self.selection_status.setText(self._t("selected_count").format(count=count))
        title = self._b("Uninstall Selected", "حذف موارد انتخاب‌شده")
        self.remove_button.setText(title)
        self.remove_button.setEnabled(bool(count and idle))
        for button in (self.preview_button, self.footer_preview):
            button.setEnabled(bool(count and idle))
        for button in self.safe_menu_buttons:
            button.setEnabled(idle and bool(self.table.rowCount()))
        self.table.setEnabled(idle)

    def _selection_details(self, apps):
        lines = []
        for app in apps:
            name = app.get("display_name", "")
            identifier = app.get("package_fullname") or app.get("key")
            lines.append(f"{name}\n{identifier}" if identifier else name)
        return "\n\n".join(lines)

    def _preview_selection(self):
        apps = self._checked_apps()
        if apps:
            dialog = QMessageBox(QMessageBox.Information, self._b("Preview", "پیش‌نمایش"),
                                 self._t("selected_count").format(count=len(apps)), parent=self)
            dialog.setDetailedText(self._selection_details(apps))
            dialog.exec()

    def remove_selected(self):
        apps = self._checked_apps()
        if not apps or self._active_tasks or self._batch:
            return
        if len(apps) == 1:
            super().remove_selected()
            return
        dialog = QMessageBox(
            QMessageBox.Warning, self.remove_button.text(),
            self._t("batch_confirm").format(count=len(apps)),
            QMessageBox.Yes | QMessageBox.No, self,
        )
        dialog.setDetailedText(self._selection_details(apps))
        dialog.setDefaultButton(QMessageBox.No)
        if dialog.exec() == QMessageBox.Yes:
            self._batch = apps
            self._batch_results = []
            self._run_next_uninstall()

    def _run_next_uninstall(self):
        if not self._batch:
            result = "\n".join(self._batch_results)
            QMessageBox.information(self, self.remove_button.text(), result)
            self._queue_inventory_refresh()
            return
        app = self._batch.pop(0)
        appx = app.get("kind") == "appx"
        if appx:
            task = _AppxTask("uninstall", {"package": app["package_fullname"]}, self)
        else:
            task = _PowerShellTask("uninstall", app, self)
        def result_ready(success, payload):
            code = payload.get("exit_code") if isinstance(payload, dict) else None
            completed = bool(success and isinstance(payload, dict) and (
                payload.get("success") if appx else code in (0, 3010, 1641)
            ))
            message = self._t("removed") if completed else self._t("failed")
            if completed and code in (3010, 1641):
                message = self._t("restart")
            self._batch_results.append(f"{app.get('display_name', '')}: {message}")
            self._run_next_uninstall()
        self._start_task(task, result_ready)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    supported = {"en", "fa", "fr", "es"}
    locale = QLocale.system().name().split("_")[0].lower()
    language = QSettings("CleanWin", "CleanWin").value("language", locale)
    if language not in supported:
        language = "en"
    win = ConceptBWindow(language)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
