"""
LNS_J — GNC Flight Dashboard
Professional GNC Flight Dashboard Interface
"""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

from Dashboard.telemetry_thread import TelemetryThread
from Dashboard.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    # Set global application font
    font = QFont("Menlo", 11)
    font.setStyleHint(QFont.StyleHint.Monospace)
    app.setFont(font)

    # Initialize telemetry thread (connects to kRPC in background)
    tm_thread = TelemetryThread()

    # Create and show the main dashboard window
    window = MainWindow(tm_thread)
    window.showMaximized()

    # Start telemetry polling
    tm_thread.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()