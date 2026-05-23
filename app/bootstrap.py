from typing import Any, Callable

from PySide6.QtCore import QObject, Signal, Slot

from configs.config import Config, load_config
from utils.logger import get_logger, setup_logger


class BootstrapWorker(QObject):
    bootstrap = Signal()
    ready = Signal(object)
    error = Signal(object)
    progress = Signal(int, str)

    def __init__(self):
        super().__init__()

        self.config: Config | None = None
        self.logger = None
        self.assets: list[Any] = []

    @Slot()
    def run(self):
        try:
            self.bootstrap.emit()
            self._bootstrap()
            self.ready.emit(self.config)

        except Exception as error:
            self.error.emit(error)

    def _bootstrap(self):
        self._run_step(
            self.load_configs,
            progress=30,
            message="Loading configs...",
            done_message="Configs loaded",
        )

        self._run_step(
            self.setup_app_logger,
            progress=60,
            message="Setting up logger...",
            done_message="Logger initialized",
        )

        self._run_step(
            self.load_assets,
            progress=90,
            message="Loading assets...",
            done_message="Assets loaded",
        )

        self.progress.emit(100, "Starting application...")

    def _run_step(
        self,
        func: Callable,
        *args,
        progress: int,
        message: str,
        done_message: str,
        **kwargs,
    ):
        try:
            self.progress.emit(max(progress - 20, 0), message)

            func(*args, **kwargs)

            self.progress.emit(progress, done_message)

            if self.logger:
                self.logger.info(done_message)

        except Exception as error:
            raise RuntimeError(f"{done_message} failed: {error}") from error

    def load_configs(self):
        self.config = load_config()

    def setup_app_logger(self):
        if self.config is None:
            raise RuntimeError("Config must be loaded before logger setup.")

        setup_logger(self.config.log_level)

        self.logger = get_logger(__name__)
        self.logger.info("Bootstrap started.")

    def load_assets(self):
        self.assets = []