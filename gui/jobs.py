"""A small Qt worker for database and benchmarking tasks."""

import logging

from PySide6.QtCore import QObject, QRunnable, Signal


class JobSignals(QObject):
    complete = Signal(object)
    failed = Signal(str)


class Job(QRunnable):
    def __init__(self, operation):
        super().__init__()
        self.operation = operation
        self.signals = JobSignals()

    def run(self):
        try:
            outcome = self.operation()
        except Exception as error:
            logging.getLogger(__name__).exception("Background job failed")
            self.signals.failed.emit(str(error))
        else:
            self.signals.complete.emit(outcome)
