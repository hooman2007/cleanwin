import tempfile
from pathlib import Path
from unittest.mock import patch
from PyQt5.QtCore import QSettings, Qt
from PyQt5.QtWidgets import QApplication
import cleanwin
import updater

app = QApplication([])
with tempfile.TemporaryDirectory() as temp:
    settings = lambda *args: QSettings(str(Path(temp) / "settings.ini"), QSettings.IniFormat)
    with patch.object(cleanwin, "QSettings", settings), patch.object(cleanwin.ConceptBWindow, "refresh_inventory"), patch.object(updater.UpdateController, "check_automatically"):
        win = cleanwin.ConceptBWindow("en")
        assert win.about_page.isAncestorOf(win.update_button)
        win.show()
        win._show_section("about")
        app.processEvents()
        assert win.update_button.isVisible()
        win._apps = [{"key": "test", "display_name": "Test App", "kind": "desktop", "removable": True}]
        win._populate_table()
        win._toggle_clicked_row(0, 1)
        assert win.table.item(0, 0).checkState() == Qt.Checked
        win._toggle_clicked_row(0, 1)
        assert win.table.item(0, 0).checkState() == Qt.Unchecked
        win._change_table_text_size(5)
        assert int(settings().value("tableTextSize")) == win.table_text_size
        win.close()
assert updater.version_tuple("v2.0.10") > updater.version_tuple(updater.VERSION)
print("UI and version tests passed")
