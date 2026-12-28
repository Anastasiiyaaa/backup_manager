import sys
from PyQt6.QtWidgets import QApplication
from ui.main_window import ArchiveManagerApp
from ui.styles import DIALOG_STYLE

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(DIALOG_STYLE)
    window = ArchiveManagerApp()
    window.show()
    sys.exit(app.exec())