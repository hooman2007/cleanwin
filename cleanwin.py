import sys
import os
import json
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QDialog, QAction, QMessageBox,
    QDialogButtonBox, QLineEdit, QCheckBox, QScrollArea, QProgressBar, QGridLayout,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QCursor, QIcon, QPixmap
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

class LanguageDialog(QDialog):
    """Dialog for selecting application language."""
    def __init__(self):
        super().__init__()
        self.lang = None
        self.setWindowTitle("Select Language / انتخاب زبان")
        self.setMinimumSize(350, 150)
        self.setWindowIcon(QIcon(os.path.join(ICONS_DIR, "default.png")))
        self.setStyleSheet(STYLESHEET)
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(10, 10, 10, 10)

        # Language selection label
        label = QLabel("Please select language / لطفاً زبان را انتخاب کنید:")
        label.setWordWrap(True)
        label.setFont(QFont("Segoe UI", 14))
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)

        # Language buttons
        btn_layout = QHBoxLayout()
        btn_en = QPushButton("English")
        btn_fa = QPushButton("فارسی")
        btn_en.clicked.connect(lambda: self.choose_lang("en"))
        btn_fa.clicked.connect(lambda: self.choose_lang("fa"))
        btn_en.setCursor(QCursor(Qt.PointingHandCursor))
        btn_fa.setCursor(QCursor(Qt.PointingHandCursor))
        btn_layout.addWidget(btn_en)
        btn_layout.addWidget(btn_fa)
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def choose_lang(self, lang):
        self.lang = lang
        self.accept()

class AboutDialog(QDialog):
    """Dialog displaying information about CleanWin."""
    def __init__(self, lang):
        super().__init__()
        self.lang = lang
        self.setWindowTitle("About CleanWin")
        self.setMinimumSize(550, 350)
        self.setWindowIcon(QIcon(os.path.join(ICONS_DIR, "default.png")))
        if lang == "fa":
            self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet(STYLESHEET)
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(15, 15, 15, 15)

        # Header
        header = QWidget()
        header.setFixedHeight(80)
        header.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4a90e2, stop:1 #17c4b5); border-radius: 8px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)
        title_icon = QLabel()
        title_icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "default.png")).scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        title_label = QLabel("<b>CleanWin v2.0.0</b>")
        title_label.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title_label.setStyleSheet("color: #ffffff; padding: 8px;")
        if lang == "fa":
            title_label.setAlignment(Qt.AlignRight)
        header_layout.addWidget(title_icon)
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        # Description
        desc_layout = QHBoxLayout()
        desc_layout.setSpacing(5)
        desc_icon = QLabel()
        desc_icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "about_icon.png")).scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        desc = QLabel(
            "CleanWin: A powerful tool to effortlessly remove unwanted Windows apps, designed for simplicity and efficiency." if lang == "en" else
            "کلین‌وین: ابزاری قدرتمند برای حذف آسان و سریع برنامه‌های ناخواسته ویندوز، طراحی‌شده با سادگی و کارایی."
        )
        desc.setWordWrap(True)
        desc.setFont(QFont("Segoe UI", 16))
        desc.setFixedWidth(400)
        if lang == "fa":
            desc.setAlignment(Qt.AlignRight)
        else:
            desc.setAlignment(Qt.AlignLeft)
        desc_layout.addWidget(desc_icon)
        desc_layout.addWidget(desc)
        desc_layout.addStretch()

        # Developer
        dev_layout = QHBoxLayout()
        dev_layout.setSpacing(5)
        dev_icon = QLabel()
        dev_icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "developer_icon.png")).scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        dev = QLabel("Developer: Hooman Moezzi Azimi")
        dev.setFont(QFont("Segoe UI", 14))
        dev.setFixedWidth(400)
        if lang == "fa":
            dev.setAlignment(Qt.AlignRight)
        else:
            dev.setAlignment(Qt.AlignLeft)
        dev_layout.addWidget(dev_icon)
        dev_layout.addWidget(dev)
        dev_layout.addStretch()

        # Website
        website_layout = QHBoxLayout()
        website_layout.setSpacing(5)
        website_icon = QLabel()
        website_icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "website_icon.png")).scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        website = QLabel('<a href="https://hoomanmoezzi.ir">https://hoomanmoezzi.ir</a>')
        website.setOpenExternalLinks(True)
        website.setFont(QFont("Segoe UI", 14))
        website.setTextFormat(Qt.RichText)
        website.setFixedWidth(400)
        if lang == "fa":
            website.setAlignment(Qt.AlignRight)
        else:
            website.setAlignment(Qt.AlignLeft)
        website_layout.addWidget(website_icon)
        website_layout.addWidget(website)
        website_layout.addStretch()

        # Email
        email_layout = QHBoxLayout()
        email_layout.setSpacing(5)
        email_icon = QLabel()
        email_icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "email_icon.png")).scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        email = QLabel('<a href="mailto:moezzi.hooman@gmail.com">moezzi.hooman@gmail.com</a>')
        email.setOpenExternalLinks(True)
        email.setFont(QFont("Segoe UI", 14))
        email.setTextFormat(Qt.RichText)
        email.setFixedWidth(400)
        if lang == "fa":
            email.setAlignment(Qt.AlignRight)
        else:
            email.setAlignment(Qt.AlignLeft)
        email_layout.addWidget(email_icon)
        email_layout.addWidget(email)
        email_layout.addStretch()

        layout.addWidget(header)
        layout.addLayout(desc_layout)
        layout.addLayout(dev_layout)
        layout.addLayout(website_layout)
        layout.addLayout(email_layout)
        layout.addStretch()

        # Close button
        btn_box = QDialogButtonBox(QDialogButtonBox.Close)
        btn_box.rejected.connect(self.reject)
        btn_box.button(QDialogButtonBox.Close).setText("Close" if lang == "en" else "بستن")
        layout.addWidget(btn_box)
        self.setLayout(layout)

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


class MainWindow(QMainWindow):
    """Main application window for CleanWin."""
    def __init__(self, lang):
        super().__init__()
        self.lang = lang
        self.selected_programs = set()
        self._pending_selection = None
        self._worker = None
        self._workers = []
        self.setWindowTitle("CleanWin v2.0.0")
        self.setMinimumSize(1200, 900)
        self.setWindowIcon(QIcon(os.path.join(ICONS_DIR, "default.png")))
        if lang == "fa":
            self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet(STYLESHEET)
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(15, 15, 15, 15)
        central.setLayout(main_layout)

        # Header
        header = QWidget()
        header.setFixedHeight(80)
        header.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4a90e2, stop:1 #17c4b5); border-radius: 8px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)
        title_icon = QLabel()
        title_icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "default.png")).scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        title_label = QLabel("CleanWin v2.0.0" if self.lang == "en" else "کلین‌وین نسخه ۲.۰.۰")
        title_label.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title_label.setStyleSheet("color: #ffffff; padding: 8px;")
        if self.lang == "fa":
            title_label.setAlignment(Qt.AlignRight)
        header_layout.addWidget(title_icon)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        main_layout.addWidget(header)

        # Search bar
        search_layout = QHBoxLayout()
        search_layout.setSpacing(8)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search apps..." if self.lang == "en" else "جستجوی برنامه‌ها...")
        self.search_input.textChanged.connect(self.filter_apps)
        if self.lang == "fa":
            self.search_input.setAlignment(Qt.AlignRight)
        search_layout.addWidget(self.search_input)

        select_all_btn = QPushButton("Select All" if self.lang == "en" else "انتخاب همه")
        select_all_btn.clicked.connect(self.select_all)
        select_all_btn.setCursor(QCursor(Qt.PointingHandCursor))
        search_layout.addWidget(select_all_btn)
        main_layout.addLayout(search_layout)

        # Apps label
        heading_row = QHBoxLayout()
        label_text = "Built-in Windows apps (AppX):" if self.lang == "en" else "برنامه‌های داخلی ویندوز (AppX):"
        label = QLabel(label_text)
        label.setFont(QFont("Segoe UI", 15, QFont.Bold))
        if self.lang == "fa":
            label.setAlignment(Qt.AlignRight)
        heading_row.addWidget(label)
        heading_row.addStretch()
        desktop_apps_button = QPushButton(
            "Manage desktop apps…" if self.lang == "en" else "مدیریت برنامه‌های دسکتاپ…"
        )
        desktop_apps_button.clicked.connect(self.show_desktop_apps)
        desktop_apps_button.setCursor(QCursor(Qt.PointingHandCursor))
        heading_row.addWidget(desktop_apps_button)
        appx_apps_button = QPushButton(
            "Manage all installed AppX…" if self.lang == "en" else "مدیریت همهٔ بسته‌های AppX…"
        )
        appx_apps_button.clicked.connect(self.show_appx_apps)
        appx_apps_button.setCursor(QCursor(Qt.PointingHandCursor))
        heading_row.addWidget(appx_apps_button)
        main_layout.addLayout(heading_row)

        # Scroll area for app cards
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(12)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        self.scroll_content.setLayout(self.grid_layout)
        self.scroll.setWidget(self.scroll_content)
        main_layout.addWidget(self.scroll)

        self.cards = []
        self.populate_cards()

        # Remove button
        self.remove_btn = QPushButton("Remove Selected Apps" if self.lang == "en" else "حذف برنامه‌های انتخاب شده")
        self.remove_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.remove_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.remove_btn.clicked.connect(self.remove_apps)
        main_layout.addWidget(self.remove_btn)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # Output console
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Segoe UI", 13))
        self.output.setFixedHeight(120)
        if self.lang == "fa":
            self.output.setAlignment(Qt.AlignRight)
        main_layout.addWidget(self.output)

        # Help menu
        menubar = self.menuBar()
        help_menu = menubar.addMenu("Help" if self.lang == "en" else "راهنما")
        about_action = QAction("About" if self.lang == "en" else "درباره", self)
        about_action.triggered.connect(self.show_about)
        guide_action = QAction("Usage Guide" if self.lang == "en" else "راهنمای استفاده", self)
        guide_action.triggered.connect(self.show_guide)
        help_menu.addAction(about_action)
        help_menu.addAction(guide_action)

    def populate_cards(self):
        """Populate the grid with app cards based on the current search filter."""
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self.cards.clear()

        search_text = self.search_input.text().strip().casefold()
        visible_programs = [
            program for program in PROGRAMS
            if not search_text or any(
                search_text in value.casefold()
                for value in (program["name"], program["desc_en"], program["desc_fa"])
            )
        ]

        for visible_index, program in enumerate(visible_programs):
            card = QWidget()
            card.setObjectName("card")
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)
            card_layout.setSpacing(8)

            icon = QLabel()
            icon_path = os.path.join(ICONS_DIR, program["icon"])
            icon.setPixmap(QPixmap(icon_path).scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            card_layout.addWidget(icon)

            text_layout = QVBoxLayout()
            name_label = QLabel(program["name"])
            name_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
            desc_label = QLabel(program["desc_en"] if self.lang == "en" else program["desc_fa"])
            desc_label.setFont(QFont("Segoe UI", 12))
            desc_label.setWordWrap(True)
            if self.lang == "fa":
                name_label.setAlignment(Qt.AlignRight)
                desc_label.setAlignment(Qt.AlignRight)
            text_layout.addWidget(name_label)
            text_layout.addWidget(desc_label)
            card_layout.addLayout(text_layout)

            checkbox = QCheckBox()
            app_name = program["powershell_name"]
            checkbox.setProperty("powershell_name", app_name)
            checkbox.setChecked(app_name in self.selected_programs)
            checkbox.toggled.connect(
                lambda checked, selected_name=app_name: self._set_program_selected(selected_name, checked)
            )
            checkbox.setCursor(QCursor(Qt.PointingHandCursor))
            card_layout.addWidget(checkbox, alignment=Qt.AlignRight)

            self.grid_layout.addWidget(card, visible_index // 3, visible_index % 3)
            self.cards.append(checkbox)

        self.grid_layout.setRowStretch((len(visible_programs) + 2) // 3, 1)

    def _set_program_selected(self, app_name, checked):
        if checked:
            self.selected_programs.add(app_name)
        else:
            self.selected_programs.discard(app_name)

    def filter_apps(self):
        """Filter app cards by English or Persian labels and descriptions."""
        self.populate_cards()

    def select_all(self):
        """Toggle selection for the currently visible app cards."""
        state = not all(checkbox.isChecked() for checkbox in self.cards)
        for checkbox in self.cards:
            checkbox.setChecked(state)

    @staticmethod
    def _as_list(value):
        if value is None:
            return []
        return value if isinstance(value, list) else [value]

    def _start_worker(self, mode, selected):
        self.remove_btn.setEnabled(False)
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setVisible(True)
        self.output.setPlainText(
            "Checking selected packages..." if mode == "preview" else "Removing selected packages..."
        )
        worker = PowerShellWorker(mode, selected, self)
        self._worker = worker
        self._workers.append(worker)
        worker.result_ready.connect(
            lambda success, payload, worker_mode=mode: self._handle_worker_result(worker_mode, success, payload)
        )
        worker.finished.connect(lambda finished_worker=worker: self._worker_finished(finished_worker))
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def remove_apps(self):
        """Preview exact package matches, then remove only after confirmation."""
        selected = sorted(self.selected_programs)
        if not selected:
            msg = "Please select at least one app." if self.lang == "en" else "لطفاً حداقل یک برنامه را انتخاب کنید."
            QMessageBox.warning(self, "Warning" if self.lang == "en" else "هشدار", msg)
            return

        try:
            subprocess.check_call(
                ["net", "session"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=10
            )
        except (OSError, subprocess.SubprocessError):
            msg = (
                "This action requires administrator privileges. Please run CleanWin as administrator."
                if self.lang == "en"
                else "این عملیات به دسترسی مدیر نیاز دارد. لطفاً CleanWin را با دسترسی مدیر اجرا کنید."
            )
            QMessageBox.critical(self, "Error" if self.lang == "en" else "خطا", msg)
            return

        self._pending_selection = selected.copy()
        self._start_worker("preview", selected)

    def _worker_finished(self, worker):
        if worker in self._workers:
            self._workers.remove(worker)
        if self._worker is worker:
            self._worker = None

    def closeEvent(self, event):
        if any(worker.isRunning() for worker in self._workers):
            QMessageBox.warning(
                self,
                "Operation in progress" if self.lang == "en" else "عملیات در حال اجراست",
                "Wait for package processing to finish before closing CleanWin."
                if self.lang == "en"
                else "تا پایان پردازش بسته‌ها صبر کنید و سپس کلین‌وین را ببندید."
            )
            event.ignore()
            return
        event.accept()

    def _handle_worker_result(self, mode, success, payload):
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 100)
        self.remove_btn.setEnabled(True)

        if not success:
            if mode == "preview":
                self._pending_selection = None
            self.output.setPlainText(str(payload))
            QMessageBox.critical(
                self,
                "Error" if self.lang == "en" else "خطا",
                str(payload)
            )
            return

        if mode == "preview":
            self._confirm_removal(payload)
        else:
            self._show_removal_results(payload)

    def _confirm_removal(self, payload):
        payload = payload or {}
        installed = self._as_list(payload.get("installed"))
        provisioned = self._as_list(payload.get("provisioned"))
        if not installed and not provisioned:
            self._pending_selection = None
            message = (
                "No exact package matches were found. Nothing was removed."
                if self.lang == "en"
                else "بسته‌ای با نام دقیق پیدا نشد؛ چیزی حذف نشد."
            )
            self.output.setPlainText(message)
            QMessageBox.information(self, "CleanWin" if self.lang == "en" else "کلین‌وین", message)
            return

        details = []
        details.extend(f"Installed for user accounts: {item['PackageFullName']}" for item in installed)
        details.extend(f"Provisioned for new accounts: {item['PackageName']}" for item in provisioned)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle("Confirm app removal" if self.lang == "en" else "تأیید حذف برنامه‌ها")
        box.setText(
            "The exact package matches below will be removed. This can affect all user accounts."
            if self.lang == "en"
            else "بسته‌های دقیق زیر حذف می‌شوند و این کار می‌تواند روی همهٔ حساب‌های کاربری اثر بگذارد."
        )
        box.setInformativeText(
            "Provisioned packages will no longer be installed for new user accounts. Continue?"
            if self.lang == "en"
            else "بسته‌های آماده‌سازی‌شده برای حساب‌های جدید نصب نخواهند شد. ادامه می‌دهید؟"
        )
        box.setDetailedText("\n".join(details))
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)
        if box.exec() != QMessageBox.Yes:
            self._pending_selection = None
            self.output.setPlainText(
                "Removal cancelled." if self.lang == "en" else "حذف لغو شد."
            )
            return

        selected = self._pending_selection or []
        self._pending_selection = None
        self._start_worker("remove", selected)

    def _show_removal_results(self, payload):
        results = self._as_list(payload)
        if not results:
            message = "No packages were removed." if self.lang == "en" else "بسته‌ای حذف نشد."
            self.output.setPlainText(message)
            return

        lines = []
        failed = 0
        for result in results:
            if result.get("success"):
                status = "Removed" if self.lang == "en" else "حذف شد"
            else:
                status = "FAILED" if self.lang == "en" else "خطا"
                failed += 1
            line = f"{status} [{result.get('scope', '')}]: {result.get('package', '')}"
            if result.get("message"):
                line += f" — {result['message']}"
            lines.append(line)
        self.output.setPlainText("\n".join(lines))
        if failed:
            QMessageBox.warning(
                self,
                "Some packages could not be removed" if self.lang == "en" else "حذف برخی بسته‌ها ناموفق بود",
                f"{failed} package(s) failed." if self.lang == "en" else f"حذف {failed} بسته ناموفق بود."
            )

    def show_appx_apps(self):
        """Open the current-account inventory of removable AppX packages."""
        dialog = AppxAppsDialog(self.lang, self)
        dialog.exec()

    def show_desktop_apps(self):
        """Open the inventory of traditional Windows desktop applications."""
        dialog = DesktopAppsDialog(self.lang, self)
        dialog.exec()

    def show_about(self):
        """Show the About dialog."""
        AboutDialog(self.lang).exec()

    def show_guide(self):
        """Show the usage guide dialog."""
        guide_text = (
            "1. Select apps to remove by checking the boxes.\n"
            "2. Click 'Remove Selected Apps' button.\n"
            "3. The app will be removed (requires admin privileges).\n"
            "4. Restart your PC after removal for changes to take effect."
        ) if self.lang == "en" else (
            "۱. برنامه‌های مورد نظر برای حذف را انتخاب کنید.\n"
            "۲. دکمه «حذف برنامه‌های انتخاب شده» را بزنید.\n"
            "۳. برنامه حذف خواهد شد (نیاز به دسترسی ادمین).\n"
            "۴. برای اعمال تغییرات، کامپیوتر را ری‌استارت کنید."
        )
        dlg = QDialog(self)
        dlg.setWindowTitle("Usage Guide" if self.lang == "en" else "راهنمای استفاده")
        dlg.setMinimumSize(450, 300)
        dlg.setWindowIcon(QIcon(os.path.join(ICONS_DIR, "default.png")))
        if self.lang == "fa":
            dlg.setLayoutDirection(Qt.RightToLeft)
        dlg.setStyleSheet(STYLESHEET)
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        label = QLabel(guide_text)
        label.setFont(QFont("Segoe UI", 14))
        label.setWordWrap(True)
        if self.lang == "fa":
            label.setAlignment(Qt.AlignRight)
        layout.addWidget(label)
        btn = QPushButton("Close" if self.lang == "en" else "بستن")
        btn.clicked.connect(dlg.reject)
        btn.setCursor(QCursor(Qt.PointingHandCursor))
        layout.addWidget(btn, alignment=Qt.AlignCenter)
        dlg.setLayout(layout)
        dlg.exec()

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
        self.setWindowTitle("CleanWin 2.0.1")
        self.setMinimumSize(840, 580)
        self.setWindowIcon(QIcon(os.path.join(ICONS_DIR, "default.png")))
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
        icon.setPixmap(QPixmap(os.path.join(ICONS_DIR, "default.png")).scaled(
            34, 34, Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))
        header.addWidget(icon)
        title_stack = QVBoxLayout()
        self.title_label = QLabel("CleanWin 2.0.1")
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
        pair = strings[key]
        return pair[0] if self.lang == "en" else pair[1]

    def _apply_language(self):
        self.setLayoutDirection(Qt.LeftToRight if self.lang == "en" else Qt.RightToLeft)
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
        self._update_busy_state()
        task.start()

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
                    "publisher": str(entry.get("PublisherId", "")),
                    "scope": "current user",
                    "removable": True,
                    "description": (catalog.get("desc_en" if self.lang == "en" else "desc_fa", "") if catalog else ""),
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
        details.extend(f"Installed for user accounts: {item['PackageFullName']}" for item in installed)
        details.extend(f"Provisioned for new accounts: {item['PackageName']}" for item in provisioned)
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


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    from PyQt5.QtCore import QLocale
    language = "fa" if QLocale.system().name().lower().startswith("fa") else "en"
    win = UnifiedMainWindow(language)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
