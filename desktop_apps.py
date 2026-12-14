"""Safe inventory and removal of traditional Windows desktop applications.

This module only invokes an application's registered uninstaller. It never
deletes application folders or registry keys directly.
"""
import base64
import ctypes
import json
import re
import subprocess
import sys

from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

_UTF8_OUTPUT = "[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)\n"
_PUBLISHER_GUID = re.compile(r"\{?[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\}?", re.IGNORECASE)


def _readable_publisher(value, publisher_id):
    value = str(value or "").strip()
    if (not value or value.casefold() == publisher_id.casefold()
            or _PUBLISHER_GUID.fullmatch(value)
            or value.casefold().startswith(("ms-resource:", "@{"))):
        return ""
    return value


def _resolve_publisher_resource(value, package):
    if sys.platform != "win32" or not package.get("PackageFullName"):
        return ""
    resource = value[len("ms-resource:"):]
    candidates = [value]
    if not resource.startswith("//"):
        namespace = f"ms-resource://{package.get('Name', '')}/"
        candidates.extend(namespace + suffix for suffix in (resource.lstrip("/"), "resources/" + resource.lstrip("/")))
    try:
        load_string = ctypes.WinDLL("shlwapi").SHLoadIndirectString
        load_string.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p]
        load_string.restype = ctypes.c_long
        result = ctypes.create_unicode_buffer(1024)
        for candidate in candidates:
            indirect = "@{" + package["PackageFullName"] + "?" + candidate + "}"
            if load_string(indirect, result, len(result), None) == 0:
                return result.value
    except (OSError, AttributeError):
        pass
    return ""


def _appx_publisher_name(package):
    publisher_id = str(package.get("PublisherId") or "")
    company = _readable_publisher(package.get("PublisherOrganization"), publisher_id)
    if company:
        return company
    display = str(package.get("PublisherDisplayName") or "").strip()
    if display.casefold().startswith("ms-resource:"):
        display = _resolve_publisher_resource(display, package)
    for candidate in (display, package.get("PublisherCommonName")):
        name = _readable_publisher(candidate, publisher_id)
        if name:
            return name
    return ""


class _PowerShellTask(QThread):
    finished_result = pyqtSignal(bool, object)

    def __init__(self, mode, entry=None, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.entry = entry or {}

    def _script(self):
        if self.mode == "scan":
            return r"""
$ErrorActionPreference = 'Stop'
$roots = @(
    @{ Path = 'Registry::HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'; Scope = 'machine' },
    @{ Path = 'Registry::HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*'; Scope = 'machine' },
    @{ Path = 'Registry::HKEY_CURRENT_USER\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'; Scope = 'current user' },
    @{ Path = 'Registry::HKEY_CURRENT_USER\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*'; Scope = 'current user' }
)
$items = [System.Collections.Generic.List[object]]::new()
foreach ($root in $roots) {
    foreach ($app in @(Get-ItemProperty -Path $root.Path -ErrorAction SilentlyContinue)) {
        if ([string]::IsNullOrWhiteSpace([string]$app.DisplayName)) { continue }
        if ($app.SystemComponent -eq 1 -or $app.NoDisplay -eq 1) { continue }
        if ([string]$app.ReleaseType -match 'Update|Hotfix') { continue }
        $keyPath = [string]$app.PSPath -replace '^Microsoft.PowerShell.Core\\Registry::', ''
        $uninstall = [string]$app.UninstallString
        $items.Add([pscustomobject]@{
            name = [string]$app.DisplayName
            version = [string]$app.DisplayVersion
            publisher = [string]$app.Publisher
            estimated_kb = [long]$app.EstimatedSize
            install_date = [string]$app.InstallDate
            display_icon = [string]$app.DisplayIcon
            scope = [string]$root.Scope
            key = $keyPath
            removable = -not [string]::IsNullOrWhiteSpace($uninstall)
        })
    }
}
ConvertTo-Json -InputObject @($items.ToArray()) -Compress -Depth 4
"""
        encoded = base64.b64encode(json.dumps(self.entry, ensure_ascii=False).encode("utf-8")).decode("ascii")
        return r"""
$ErrorActionPreference = 'Stop'
$entry = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__ENTRY__')) | ConvertFrom-Json
$keyPath = [string]$entry.key
if ($keyPath -notmatch '^HKEY_(LOCAL_MACHINE|CURRENT_USER)\\SOFTWARE\\(WOW6432Node\\)?Microsoft\\Windows\\CurrentVersion\\Uninstall\\[^\\]+$') {
    throw 'The selected uninstall registry entry is outside the supported Windows uninstall locations.'
}
$registryKey = 'Registry::' + $keyPath
$app = Get-ItemProperty -LiteralPath $registryKey -ErrorAction Stop
if ([string]$app.DisplayName -ne [string]$entry.name) {
    throw 'The application entry changed after the inventory was loaded. Refresh and try again.'
}
$command = ([Environment]::ExpandEnvironmentVariables([string]$app.UninstallString)).Trim()
if ([string]::IsNullOrWhiteSpace($command)) { throw 'This application has no registered uninstaller.' }

# MSI packages use Windows Installer. Use its normal progress UI, not silent mode.
$guidMatch = [regex]::Match($command, '\{[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}\}')
if ($command -match '(?i)msiexec(?:\.exe)?' -and $guidMatch.Success) {
    $filePath = Join-Path $env:SystemRoot 'System32\msiexec.exe'
    $arguments = "/x $($guidMatch.Value) /passive /norestart"
} else {
    # Accept a directly registered EXE only; do not invoke cmd.exe or script hosts.
    if ($command -match '^\s*"([^"]+\.exe)"\s*(.*)$') {
        $filePath = $matches[1]
        $arguments = $matches[2]
    } elseif ($command -match '^\s*(\S+\.exe)(?:\s+(.*))?$') {
        $filePath = $matches[1]
        $arguments = $matches[2]
    } else {
        throw 'This uninstaller command cannot be safely parsed. Use Windows Settings to remove this application.'
    }
    if ([IO.Path]::GetFileName($filePath) -match '^(?i:cmd|powershell|pwsh|wscript|cscript|mshta)\.exe$') {
        throw 'Script-based uninstall commands are not run by CleanWin. Use Windows Settings instead.'
    }
    if (-not (Test-Path -LiteralPath $filePath -PathType Leaf)) {
        throw "The registered uninstaller was not found: $filePath"
    }
}

$start = @{ FilePath = $filePath; Wait = $true; PassThru = $true }
if (-not [string]::IsNullOrWhiteSpace($arguments)) { $start.ArgumentList = $arguments }
if ([string]$entry.scope -eq 'machine') { $start.Verb = 'RunAs' }
$process = Start-Process @start
[pscustomobject]@{ exit_code = $process.ExitCode; name = [string]$entry.name } | ConvertTo-Json -Compress
""".replace("__ENTRY__", encoded)

    def run(self):
        try:
            completed = subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", _UTF8_OUTPUT + self._script()],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=900,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                check=False,
            )
        except subprocess.TimeoutExpired:
            self.finished_result.emit(False, "The operation timed out.")
            return
        except OSError as error:
            self.finished_result.emit(False, str(error))
            return
        if completed.returncode != 0:
            self.finished_result.emit(False, completed.stderr.strip() or "PowerShell returned an error.")
            return
        try:
            payload = json.loads(completed.stdout.strip() or "null")
        except json.JSONDecodeError as error:
            self.finished_result.emit(False, f"Could not read PowerShell output: {error}")
            return
        self.finished_result.emit(True, payload)


class DesktopAppsDialog(QDialog):
    """List desktop applications registered with Windows and run their uninstallers."""

    def __init__(self, lang="en", parent=None):
        super().__init__(parent)
        self.lang = lang
        self._task = None
        self._tasks = []
        self._apps = []
        self._labels = {
            "en": {
                "title": "Installed desktop apps",
                "intro": "These are traditional Windows apps registered with an uninstaller. Microsoft Store apps are managed in the main CleanWin window.",
                "search": "Search by name, publisher, or version…",
                "refresh": "Refresh",
                "uninstall": "Uninstall selected",
                "close": "Close",
                "name": "Application",
                "version": "Version",
                "publisher": "Publisher",
                "scope": "Installed for",
                "machine": "All users",
                "current user": "Current user",
                "loading": "Loading installed desktop apps…",
                "empty": "No matching desktop applications were found.",
                "not_removable": "This app has no registered uninstaller. Use Windows Settings.",
                "confirm": "CleanWin will launch the registered uninstaller for “{name}”. The uninstaller may ask for confirmation or administrator access. Continue?",
                "done": "The uninstaller finished with exit code {code}.",
                "reboot": "The uninstaller finished. Windows may need to restart to complete removal.",
                "error": "Could not uninstall the application.",
            },
            "fa": {
                "title": "برنامه‌های دسکتاپ نصب‌شده",
                "intro": "این فهرست برنامه‌های معمولی ویندوز را نشان می‌دهد که حذف‌کنندهٔ ثبت‌شده دارند. برنامه‌های Microsoft Store از پنجرهٔ اصلی CleanWin مدیریت می‌شوند.",
                "search": "جستجو بر اساس نام، ناشر یا نسخه…",
                "refresh": "بازخوانی",
                "uninstall": "حذف برنامهٔ انتخاب‌شده",
                "close": "بستن",
                "name": "برنامه",
                "version": "نسخه",
                "publisher": "ناشر",
                "scope": "نصب برای",
                "machine": "همهٔ کاربران",
                "current user": "کاربر فعلی",
                "loading": "در حال خواندن برنامه‌های دسکتاپ…",
                "empty": "برنامهٔ دسکتاپی مطابق جستجو پیدا نشد.",
                "not_removable": "برای این برنامه حذف‌کنندهٔ ثبت‌شده‌ای نیست؛ از تنظیمات ویندوز استفاده کنید.",
                "confirm": "CleanWin حذف‌کنندهٔ ثبت‌شدهٔ «{name}» را اجرا می‌کند. ممکن است حذف‌کننده تأیید یا دسترسی مدیر بخواهد. ادامه می‌دهید؟",
                "done": "حذف‌کننده با کد {code} پایان یافت.",
                "reboot": "حذف‌کننده پایان یافت؛ برای تکمیل حذف ممکن است ویندوز به راه‌اندازی مجدد نیاز داشته باشد.",
                "error": "حذف برنامه انجام نشد.",
            },
        }[lang]
        self.setWindowTitle(self._labels["title"])
        self.setMinimumSize(820, 540)
        if lang == "fa":
            self.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(self._labels["intro"]))
        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(self._labels["search"])
        self.search.textChanged.connect(self._populate)
        search_row.addWidget(self.search)
        self.refresh_button = QPushButton(self._labels["refresh"])
        self.refresh_button.clicked.connect(self.refresh)
        search_row.addWidget(self.refresh_button)
        layout.addLayout(search_row)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            self._labels["name"], self._labels["version"],
            self._labels["publisher"], self._labels["scope"]
        ])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(0, self.table.horizontalHeader().Stretch)
        self.table.itemSelectionChanged.connect(self._selection_changed)
        layout.addWidget(self.table)

        self.status = QLabel("")
        layout.addWidget(self.status)
        buttons = QHBoxLayout()
        self.uninstall_button = QPushButton(self._labels["uninstall"])
        self.uninstall_button.setEnabled(False)
        self.uninstall_button.clicked.connect(self.uninstall_selected)
        buttons.addWidget(self.uninstall_button)
        buttons.addStretch()
        close_button = QPushButton(self._labels["close"])
        close_button.clicked.connect(self.reject)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)
        self.refresh()

    def _set_busy(self, busy, message=""):
        self.refresh_button.setEnabled(not busy)
        self.search.setEnabled(not busy)
        self.status.setText(message)
        if busy:
            self.uninstall_button.setEnabled(False)
        else:
            self._selection_changed()

    def refresh(self):
        self._set_busy(True, self._labels["loading"])
        self.table.setRowCount(0)
        task = _PowerShellTask("scan", parent=self)
        self._start_task(task, self._scan_finished)

    def _start_task(self, task, callback):
        self._task = task
        self._tasks.append(task)
        task.finished_result.connect(callback)
        task.finished.connect(lambda finished_task=task: self._task_finished(finished_task))
        task.finished.connect(task.deleteLater)
        task.start()

    def _task_finished(self, task):
        if task in self._tasks:
            self._tasks.remove(task)
        if self._task is task:
            self._task = None

    def _scan_finished(self, success, payload):
        if not success:
            self._set_busy(False, str(payload))
            QMessageBox.critical(self, self._labels["title"], str(payload))
            return
        self._apps = payload if isinstance(payload, list) else ([payload] if payload else [])
        self._populate()
        count = len(self._apps)
        message = self._labels["empty"] if not count else (
            f"{count} desktop apps found" if self.lang == "en" else f"{count} برنامهٔ دسکتاپ پیدا شد"
        )
        self._set_busy(False, message)
    
    def _populate(self):
        query = self.search.text().strip().casefold()
        rows = [
            app for app in self._apps
            if not query or query in " ".join(
                str(app.get(key, "")) for key in ("name", "version", "publisher", "scope")
            ).casefold()
        ]
        self.table.setRowCount(len(rows))
        for row, app in enumerate(rows):
            values = (
                app.get("name", ""),
                app.get("version", ""),
                app.get("publisher", ""),
                self._labels.get(app.get("scope", ""), app.get("scope", "")),
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(Qt.UserRole, app)
                self.table.setItem(row, column, item)
            if not app.get("removable"):
                self.table.item(row, 0).setToolTip(self._labels["not_removable"])
                self.table.item(row, 0).setFlags(self.table.item(row, 0).flags() & ~Qt.ItemIsSelectable)
        self._selection_changed()

    def _selection_changed(self):
        items = self.table.selectedItems()
        app = items[0].data(Qt.UserRole) if items else None
        self.uninstall_button.setEnabled(bool(app and app.get("removable") and not (self._task and self._task.isRunning())))

    def uninstall_selected(self):
        items = self.table.selectedItems()
        if not items:
            return
        app = items[0].data(Qt.UserRole)
        if not app.get("removable"):
            QMessageBox.information(self, self._labels["title"], self._labels["not_removable"])
            return
        answer = QMessageBox.question(
            self,
            self._labels["uninstall"],
            self._labels["confirm"].format(name=app.get("name", "")),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        self._set_busy(True, self._labels["loading"])
        task = _PowerShellTask("uninstall", app, self)
        self._start_task(task, self._uninstall_finished)

    def _uninstall_finished(self, success, payload):
        self._set_busy(False)
        if not success:
            QMessageBox.critical(self, self._labels["error"], str(payload))
            return
        code = int(payload.get("exit_code", -1))
        if code in (0, 3010, 1641):
            message = self._labels["reboot"] if code in (3010, 1641) else self._labels["done"].format(code=code)
            QMessageBox.information(self, self._labels["title"], message)
            self.refresh()
        else:
            QMessageBox.warning(
                self,
                self._labels["error"],
                f"{self._labels['done'].format(code=code)}\n{self._labels['error']}",
            )

    def closeEvent(self, event):
        if any(task.isRunning() for task in self._tasks):
            QMessageBox.warning(
                self,
                self._labels["title"],
                "Wait for the current operation to finish." if self.lang == "en" else "تا پایان عملیات صبر کنید.",
            )
            event.ignore()
            return
        event.accept()


class _AppxTask(QThread):
    finished_result = pyqtSignal(bool, object)

    def __init__(self, mode, entry=None, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.entry = entry or {}

    def _script(self):
        protected_names = [
            "Microsoft.WindowsStore", "Microsoft.DesktopAppInstaller",
            "Microsoft.Windows.ShellExperienceHost", "Microsoft.Windows.StartMenuExperienceHost",
            "Microsoft.Windows.Search", "Microsoft.Windows.Cortana",
            "Microsoft.AAD.BrokerPlugin", "Microsoft.AccountsControl",
            "Microsoft.Windows.CloudExperienceHost", "Microsoft.Windows.LockApp",
            "Microsoft.Windows.SecHealthUI", "Microsoft.Windows.ContentDeliveryManager",
            "Microsoft.Windows.PrintDialog", "Microsoft.Windows.ParentalControls",
        ]
        if self.mode == "scan":
            protected_json = json.dumps(protected_names)
            return r"""
$ErrorActionPreference = 'Stop'
$protected = ConvertFrom-Json @'
__PROTECTED__
'@
$packages = Get-AppxPackage | Where-Object {
    -not $_.IsFramework -and
    -not $_.IsResourcePackage -and
    -not $_.NonRemovable -and
    $_.Name -notin $protected -and
    $_.Name -notmatch '^(Microsoft\.VCLibs|Microsoft\.NET\\.Native|Microsoft\.UI\\.Xaml|Microsoft\\.WindowsAppRuntime)'
}
$apps = @(foreach ($package in $packages) {
    $publisherDisplay = ''
    try {
        $manifest = Get-AppxPackageManifest -Package $package.PackageFullName -ErrorAction Stop
        $node = $manifest.SelectSingleNode('/*[local-name()="Package"]/*[local-name()="Properties"]/*[local-name()="PublisherDisplayName"]')
        if ($node) { $publisherDisplay = $node.InnerText }
    } catch {
        # A package with an inaccessible manifest still belongs in the inventory.
    }
    $identityFields = @{}
    if ($package.Publisher) {
        try {
            $subject = [Security.Cryptography.X509Certificates.X500DistinguishedName]::new([string]$package.Publisher)
            foreach ($line in ($subject.Decode('UseNewLines, DoNotUseQuotes') -split '\r?\n')) {
                if ($line -match '^\s*(O|CN)\s*=\s*(.+)$') { $identityFields[$matches[1]] = $matches[2].Trim() }
            }
        } catch {
            # Some packages do not provide a usable publisher identity.
        }
    }
    [pscustomobject]@{
        Name = $package.Name
        PackageFullName = $package.PackageFullName
        Version = $package.Version
        PublisherId = $package.PublisherId
        PublisherDisplayName = $publisherDisplay
        PublisherOrganization = $identityFields['O']
        PublisherCommonName = $identityFields['CN']
    }
})
ConvertTo-Json -InputObject @($apps) -Compress -Depth 4
""".replace("__PROTECTED__", protected_json)
        encoded = base64.b64encode(json.dumps(self.entry, ensure_ascii=False).encode("utf-8")).decode("ascii")
        protected_json = json.dumps(protected_names)
        return r"""
$ErrorActionPreference = 'Stop'
$entry = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__ENTRY__')) | ConvertFrom-Json
$protected = ConvertFrom-Json @'
__PROTECTED__
'@
$package = Get-AppxPackage | Where-Object { $_.PackageFullName -ceq [string]$entry.package } | Select-Object -First 1
if (-not $package) { throw 'The selected package is no longer installed for this account. Refresh and try again.' }
if ($package.IsFramework -or $package.IsResourcePackage -or $package.NonRemovable -or
    $package.Name -in $protected -or
    $package.Name -match '^(Microsoft\.VCLibs|Microsoft\.NET\\.Native|Microsoft\.UI\\.Xaml|Microsoft\\.WindowsAppRuntime)') {
    throw 'Windows marked this package as protected. CleanWin will not remove it.'
}
Remove-AppxPackage -Package $package.PackageFullName -ErrorAction Stop
[pscustomobject]@{ success = $true; package = $package.PackageFullName } | ConvertTo-Json -Compress
""".replace("__ENTRY__", encoded).replace("__PROTECTED__", protected_json)

    def run(self):
        try:
            completed = subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", _UTF8_OUTPUT + self._script()],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                timeout=600,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                check=False,
            )
        except subprocess.TimeoutExpired:
            self.finished_result.emit(False, "The operation timed out.")
            return
        except OSError as error:
            self.finished_result.emit(False, str(error))
            return
        if completed.returncode != 0:
            self.finished_result.emit(False, completed.stderr.strip() or "PowerShell returned an error.")
            return
        try:
            payload = json.loads(completed.stdout.strip() or "null")
        except json.JSONDecodeError as error:
            self.finished_result.emit(False, f"Could not read PowerShell output: {error}")
            return
        if self.mode == "scan":
            for package in payload or []:
                package["PublisherName"] = _appx_publisher_name(package)
        self.finished_result.emit(True, payload)


class AppxAppsDialog(QDialog):
    """Manage removable AppX packages for the current Windows account only."""

    def __init__(self, lang="en", parent=None):
        super().__init__(parent)
        self.lang = lang
        self._task = None
        self._tasks = []
        self._apps = []
        self._labels = {
            "en": {
                "title": "Installed Store and AppX apps",
                "intro": "This list shows removable AppX packages for the current Windows account only. It does not change other accounts or prevent installation for new accounts.",
                "search": "Search by package name, version, or publisher…",
                "refresh": "Refresh",
                "remove": "Remove from this account",
                "close": "Close",
                "name": "Package",
                "version": "Version",
                "publisher": "Publisher ID",
                "loading": "Loading AppX packages…",
                "empty": "No removable AppX packages were found.",
                "confirm": "Remove this exact package from the current account?\n\n{name}\n{package}\n\nThis will not remove it from other accounts or from the Windows image.",
                "done": "The package was removed from the current account.",
                "error": "Could not remove the package.",
                "found": "{count} removable packages found",
            },
            "fa": {
                "title": "برنامه‌های Store و AppX نصب‌شده",
                "intro": "این فهرست فقط بسته‌های قابل‌حذف AppX حساب فعلی ویندوز را نشان می‌دهد. روی حساب‌های دیگر یا نصب برنامه برای حساب‌های جدید اثری ندارد.",
                "search": "جستجو بر اساس نام بسته، نسخه یا ناشر…",
                "refresh": "بازخوانی",
                "remove": "حذف از این حساب",
                "close": "بستن",
                "name": "بسته",
                "version": "نسخه",
                "publisher": "شناسهٔ ناشر",
                "loading": "در حال خواندن بسته‌های AppX…",
                "empty": "بستهٔ AppX قابل‌حذف پیدا نشد.",
                "confirm": "این بستهٔ دقیق از حساب فعلی حذف شود؟\n\n{name}\n{package}\n\nاین کار بسته را از حساب‌های دیگر یا تصویر ویندوز حذف نمی‌کند.",
                "done": "بسته از حساب فعلی حذف شد.",
                "error": "حذف بسته انجام نشد.",
                "found": "{count} بستهٔ قابل‌حذف پیدا شد",
            },
        }[lang]
        self.setWindowTitle(self._labels["title"])
        self.setMinimumSize(820, 540)
        if lang == "fa":
            self.setLayoutDirection(Qt.RightToLeft)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(self._labels["intro"]))
        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(self._labels["search"])
        self.search.textChanged.connect(self._populate)
        search_row.addWidget(self.search)
        self.refresh_button = QPushButton(self._labels["refresh"])
        self.refresh_button.clicked.connect(self.refresh)
        search_row.addWidget(self.refresh_button)
        layout.addLayout(search_row)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels([
            self._labels["name"], self._labels["version"], self._labels["publisher"]
        ])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(0, self.table.horizontalHeader().Stretch)
        self.table.itemSelectionChanged.connect(self._selection_changed)
        layout.addWidget(self.table)

        self.status = QLabel("")
        layout.addWidget(self.status)
        buttons = QHBoxLayout()
        self.remove_button = QPushButton(self._labels["remove"])
        self.remove_button.setEnabled(False)
        self.remove_button.clicked.connect(self.remove_selected)
        buttons.addWidget(self.remove_button)
        buttons.addStretch()
        close_button = QPushButton(self._labels["close"])
        close_button.clicked.connect(self.reject)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)
        self.refresh()

    def _start_task(self, task, callback):
        self._task = task
        self._tasks.append(task)
        task.finished_result.connect(callback)
        task.finished.connect(lambda finished_task=task: self._task_finished(finished_task))
        task.finished.connect(task.deleteLater)
        task.start()

    def _task_finished(self, task):
        if task in self._tasks:
            self._tasks.remove(task)
        if self._task is task:
            self._task = None

    def _set_busy(self, busy, message=""):
        self.refresh_button.setEnabled(not busy)
        self.search.setEnabled(not busy)
        self.status.setText(message)
        if busy:
            self.remove_button.setEnabled(False)
        else:
            self._selection_changed()

    def refresh(self):
        self._set_busy(True, self._labels["loading"])
        self.table.setRowCount(0)
        self._start_task(_AppxTask("scan", parent=self), self._scan_finished)

    def _scan_finished(self, success, payload):
        if not success:
            self._set_busy(False, str(payload))
            QMessageBox.critical(self, self._labels["title"], str(payload))
            return
        self._apps = payload if isinstance(payload, list) else ([payload] if payload else [])
        self._populate()
        count = len(self._apps)
        message = self._labels["empty"] if not count else self._labels["found"].format(count=count)
        self._set_busy(False, message)

    def _populate(self):
        query = self.search.text().strip().casefold()
        rows = [
            app for app in self._apps
            if not query or query in " ".join(
                str(app.get(key, "")) for key in ("Name", "PackageFullName", "Version", "PublisherName")
            ).casefold()
        ]
        self.table.setRowCount(len(rows))
        for row, app in enumerate(rows):
            values = (
                app.get("Name", ""),
                app.get("Version", ""),
                app.get("PublisherName") or "—",
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(Qt.UserRole, app)
                self.table.setItem(row, column, item)
        self._selection_changed()

    def _selection_changed(self):
        selected = self.table.selectedItems()
        self.remove_button.setEnabled(bool(selected and not (self._task and self._task.isRunning())))

    def remove_selected(self):
        selected = self.table.selectedItems()
        if not selected:
            return
        app = selected[0].data(Qt.UserRole)
        answer = QMessageBox.question(
            self,
            self._labels["remove"],
            self._labels["confirm"].format(name=app.get("Name", ""), package=app.get("PackageFullName", "")),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        self._set_busy(True, self._labels["loading"])
        self._start_task(_AppxTask("uninstall", {"package": app.get("PackageFullName", "")}, self), self._remove_finished)

    def _remove_finished(self, success, payload):
        if not success:
            self._set_busy(False, str(payload))
            QMessageBox.critical(self, self._labels["error"], str(payload))
            return
        QMessageBox.information(self, self._labels["title"], self._labels["done"])
        self.refresh()

    def closeEvent(self, event):
        if any(task.isRunning() for task in self._tasks):
            QMessageBox.warning(
                self,
                self._labels["title"],
                "Wait for the current operation to finish." if self.lang == "en" else "تا پایان عملیات صبر کنید.",
            )
            event.ignore()
            return
        event.accept()
