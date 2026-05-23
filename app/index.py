import sys
import time
import traceback
from pathlib import Path

from PySide6.QtCore import QObject, QThread, QTimer, Slot
from PySide6.QtWidgets import QApplication, QMessageBox

from app.bootstrap import BootstrapWorker
from ui.windows.main_window import MainWindow
from ui.windows.splash_screen import SplashScreen


class App(QObject):
    def __init__(self):
        super().__init__()

        self.main_window = None

        self.qt_app = QApplication(sys.argv)
        self.qt_app.setQuitOnLastWindowClosed(True)
        self._register_exception_handlers()
        self._load_stylesheet()

        self.splash = SplashScreen()
        self.splash.show()
        self.splash.raise_()
        self.splash.activateWindow()

        self.bootstrap_thread = QThread()
        self.bootstrap_worker = BootstrapWorker()

        self.bootstrap_worker.moveToThread(self.bootstrap_thread)

        self.bootstrap_thread.started.connect(self.bootstrap_worker.run)

        self.bootstrap_worker.bootstrap.connect(self.on_bootstrapping)
        self.bootstrap_worker.progress.connect(self.on_progress)
        self.bootstrap_worker.progress.connect(self.splash.update_progress)
        self.bootstrap_worker.ready.connect(self.on_ready)
        self.bootstrap_worker.error.connect(self.on_error)

        self.bootstrap_worker.ready.connect(self.bootstrap_thread.quit)
        self.bootstrap_worker.error.connect(self.bootstrap_thread.quit)

        self.bootstrap_thread.finished.connect(self.bootstrap_worker.deleteLater)

    def _load_stylesheet(self):
        qss_file = Path("ui/styles/app.qss")

        if not qss_file.exists():
            print(f"QSS file not found: {qss_file}")
            return

        self.qt_app.setStyleSheet(qss_file.read_text(encoding="utf-8"))

    def _register_exception_handlers(self):
        sys.excepthook = self._handle_uncaught_exception

    def _handle_uncaught_exception(
        self,
        exc_type: type[BaseException],
        exc_value: BaseException,
        exc_traceback,
    ):
        if exc_type is KeyboardInterrupt:
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return

        error_text = "".join(
            traceback.format_exception(exc_type, exc_value, exc_traceback)
        )
        print(error_text, file=sys.stderr)

        QMessageBox.critical(
            None,
            "Unexpected Error",
            "An unexpected error occurred:\n\n"
            f"{exc_value}\n\n"
            "The application will close.",
        )

        self.qt_app.quit()

    def run(self):
        QTimer.singleShot(400, self.bootstrap_thread.start)

        try:
            exit_code = self.qt_app.exec()
        except Exception as error:
            self._show_startup_error(error)
            exit_code = 1

        self.bootstrap_thread.quit()
        self.bootstrap_thread.wait()

        sys.exit(exit_code)

    @Slot()
    def on_bootstrapping(self):
        print("App is bootstrapping...")

    @Slot(int, str)
    def on_progress(self, value: int, message: str):
        print(f"{value}% - {message}")

    @Slot(object)
    def on_ready(self, config):
        print("App is ready!")

        if self.splash is not None:
            self.splash.close()
            self.splash = None

        try:
            self.main_window = MainWindow(config=config)
            self.main_window.show()
        except Exception as error:
            self._show_startup_error(error)

    @Slot(object)
    def on_error(self, error):
        if self.splash is not None:
            self.splash.close()
            self.splash = None

        self._show_startup_error(error)

    def _show_startup_error(self, error: object):
        print(f"Startup error: {error}", file=sys.stderr)
        traceback.print_exc()

        QMessageBox.critical(
            None,
            "Startup Error",
            f"Application failed to start:\n\n{error}",
        )

        self.qt_app.quit()