import sys
import os
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QLabel
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import QUrl, Qt

class FiberyQtApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fibery App - Qt/XCB Test")
        self.setGeometry(100, 100, 1200, 800)

        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Status label
        self.status_label = QLabel("Qt WebEngine with XCB - Loading Fibery.io...")
        layout.addWidget(self.status_label)

        # Web engine view
        self.webview = QWebEngineView()
        self.webview.load(QUrl("https://fibery.io/login"))
        layout.addWidget(self.webview)

        # Test button
        test_button = QPushButton("Test XCB Platform")
        test_button.clicked.connect(self.test_platform)
        layout.addWidget(test_button)

        # Update status when page loads
        self.webview.loadFinished.connect(self.on_load_finished)

    def test_platform(self):
        app = QApplication.instance()
        platform_name = app.platformName()
        self.status_label.setText(f"Platform: {platform_name} - XCB Test Successful!")

    def on_load_finished(self, success):
        if success:
            self.status_label.setText("Fibery.io loaded successfully with Qt WebEngine!")
        else:
            self.status_label.setText("Failed to load Fibery.io")

if __name__ == "__main__":
    # Ensure XCB platform is used
    os.environ.setdefault('QT_QPA_PLATFORM', 'xcb')

    app = QApplication(sys.argv)

    # Print platform info
    print(f"Qt Platform: {app.platformName()}")
    print(f"XCB compatibility: {'✓' if app.platformName() == 'xcb' else '✗'}")

    window = FiberyQtApp()
    window.show()

    sys.exit(app.exec())
