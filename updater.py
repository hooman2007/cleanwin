import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication, QMessageBox, QProgressDialog

VERSION = "2.0.3"
API = "https://api.github.com/repos/hooman2007/cleanwin/releases/latest"
LIMIT = 250 * 1024 * 1024


def version_tuple(tag):
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", tag.strip())
    if not match:
        raise ValueError("Unsupported release version")
    return tuple(map(int, match.groups()))


def download(url, limit):
    if not url.startswith(("https://api.github.com/", "https://github.com/")):
        raise ValueError("Unexpected download address")
    req = urllib.request.Request(url, headers={"User-Agent": "CleanWin/" + VERSION})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Download too large")
    return data


def latest_release():
    release = json.loads(download(API, 2 * 1024 * 1024))
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("Release is not stable")
    version_tuple(release["tag_name"])
    return release


def stage_update(release):
    version = release["tag_name"].lstrip("v")
    name = "CleanWin-" + version + "-Windows-x64.zip"
    asset = next((a for a in release["assets"] if a["name"] == name), None)
    if not asset:
        raise ValueError("Windows package is unavailable")
    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[a-fA-F0-9]{64}", digest):
        raise ValueError("Release has no SHA-256 digest")
    data = download(asset["browser_download_url"], LIMIT)
    if hashlib.sha256(data).hexdigest() != digest[7:].lower():
        raise ValueError("SHA-256 verification failed")
    import io
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        matches = [i for i in archive.infolist() if Path(i.filename).name == "CleanWin.exe" and not i.is_dir()]
        if len(matches) != 1 or matches[0].file_size > LIMIT:
            raise ValueError("Invalid executable in package")
        exe = archive.read(matches[0])
    if not exe.startswith(b"MZ"):
        raise ValueError("Invalid Windows executable")
    folder = Path(tempfile.mkdtemp(prefix="CleanWin-update-"))
    target = folder / "CleanWin.exe"
    target.write_bytes(exe)
    return target


INSTALL = """
param([string]$Source, [string]$Target, [int]$ParentId)
$ErrorActionPreference = 'Stop'
$backup = $Target + '.' + [Guid]::NewGuid().ToString('N') + '.previous'
$new = $backup + '.new'
$replaced = $false
try {
    Wait-Process -Id $ParentId -ErrorAction SilentlyContinue
    for ($i=0; $i -lt 40; $i++) {
        try {
            [IO.File]::Copy($Source, $new, $true)
            [IO.File]::Replace($new, $Target, $backup, $true)
            $replaced = $true
            break
        } catch {
            if ($i -eq 39) { throw }
            Start-Sleep -Milliseconds 500
        }
    }
    Start-Process -FilePath $Target
} catch {
    if ($replaced -and (Test-Path -LiteralPath $backup)) {
        try { [IO.File]::Copy($backup, $Target, $true) } catch {}
    }
    Add-Type -AssemblyName System.Windows.Forms
    [System.Windows.Forms.MessageBox]::Show("Update failed. Check folder permissions. " + $_.Exception.Message, "CleanWin")
}
"""


def install(staged):
    if not getattr(sys, "frozen", False):
        raise ValueError("In-app installation requires the packaged EXE")
    script = staged.parent / "install.ps1"
    script.write_text(INSTALL, encoding="utf-8-sig")
    subprocess.Popen(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                      "-File", str(script), "-Source", str(staged), "-Target", sys.executable,
                      "-ParentId", str(os.getpid())], creationflags=subprocess.CREATE_NO_WINDOW)


class Worker(QThread):
    completed = pyqtSignal(object, str)

    def __init__(self, release=None, parent=None):
        super().__init__(parent)
        self.release = release

    def run(self):
        try:
            self.completed.emit(stage_update(self.release) if self.release else latest_release(), "")
        except Exception as exc:
            self.completed.emit(None, str(exc))


class UpdateController:
    def __init__(self, window, language):
        self.window = window
        self.language = language
        self.worker = None
        self.progress = None

    def tr(self, en, fa):
        return fa if self.language == "fa" else en

    def check_automatically(self):
        self.check(silent=True)

    def check(self, checked=False, silent=False):
        if self.worker and self.worker.isRunning():
            return
        self.worker = Worker(parent=self.window)
        self.worker.completed.connect(lambda result, error: self.checked(result, error, silent))
        self.worker.finished.connect(self.worker.deleteLater)
        worker = self.worker
        worker.finished.connect(lambda: self._clear_worker(worker))
        self.worker.start()

    def _clear_worker(self, worker):
        if self.worker is worker:
            self.worker = None

    def checked(self, release, error, silent):
        if error:
            if not silent:
                QMessageBox.warning(self.window, "CleanWin", self.tr("Update check failed. ", "بررسی به‌روزرسانی ناموفق بود. ") + error)
            return
        tag = release["tag_name"]
        if version_tuple(tag) <= version_tuple(VERSION):
            if not silent:
                QMessageBox.information(self.window, "CleanWin", self.tr("You have the latest version.", "آخرین نسخه را دارید."))
            return
        box = QMessageBox(self.window)
        box.setWindowTitle("CleanWin")
        box.setText(self.tr("CleanWin " + tag + " is available. Download and install now?",
                            "نسخه " + tag + " منتشر شده است. اکنون دانلود و نصب شود؟"))
        now = box.addButton(self.tr("Update now", "الان به‌روزرسانی کن"), QMessageBox.AcceptRole)
        box.addButton(self.tr("Later", "بعداً"), QMessageBox.RejectRole)
        box.exec_()
        if box.clickedButton() != now:
            return
        self.progress = QProgressDialog(self.tr("Downloading update…", "در حال دانلود به‌روزرسانی…"), "", 0, 0, self.window)
        self.progress.setCancelButton(None)
        self.progress.show()
        self.worker = Worker(release, self.window)
        self.worker.completed.connect(self.downloaded)
        self.worker.finished.connect(self.worker.deleteLater)
        worker = self.worker
        worker.finished.connect(lambda: self._clear_worker(worker))
        self.worker.start()

    def downloaded(self, staged, error):
        self.progress.close()
        if error:
            QMessageBox.warning(self.window, "CleanWin", self.tr("Update failed. ", "به‌روزرسانی ناموفق بود. ") + error)
            return
        try:
            install(staged)
        except Exception as exc:
            QMessageBox.warning(self.window, "CleanWin", str(exc))
            return
        QApplication.instance().quit()
