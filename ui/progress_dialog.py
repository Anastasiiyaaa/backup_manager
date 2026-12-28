from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QThread, pyqtSignal

class ArchiveWorker(QThread):
    """Поток, выполняющий архивацию и сообщающий о прогрессе."""
    progress = pyqtSignal(int)
    finished = pyqtSignal(object, bool, str)

    def __init__(self, engine_func, *args, **kwargs):
        super().__init__()
        self.engine_func = engine_func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            # Передаём callback для обновления прогресса
            def callback(percent):
                self.progress.emit(int(percent * 100))
            self.kwargs['progress_callback'] = callback
            result = self.engine_func(*self.args, **self.kwargs)
            self.finished.emit(result, True, "")
        except Exception as e:
            self.finished.emit(None, False, str(e))

class ProgressDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Архивация...")
        self.resize(400, 80)
        self.setModal(True)
        self.setStyleSheet("background-color: white;")
        layout = QVBoxLayout(self)
        self.label = QLabel("Подготовка...")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.label)
        layout.addWidget(self.progress_bar)

    def set_status(self, text):
        self.label.setText(text)

    def set_value(self, value):
        self.progress_bar.setValue(value)