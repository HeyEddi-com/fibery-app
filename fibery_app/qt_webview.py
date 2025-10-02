import sys
import os
from typing import Optional
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QStatusBar, QMenuBar
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import QUrl, QTimer, Signal, Qt
from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWebEngineCore import QWebEngineSettings


class FiberyQtWebView(QMainWindow):
    """
    Qt-based webview implementation for Fibery.io desktop application.
    Supports XCB session type and provides native Qt integration.
    """

    # Signals for integration with notification system
    page_loaded = Signal(str)  # Emits URL when page loads
    page_load_failed = Signal(str)  # Emits error message

    def __init__(self, url: str = "https://fibery.io/login", parent: Optional[QWidget] = None):
        super().__init__(parent)

        self.initial_url = url
        self._setup_window()
        self._setup_webview()
        self._setup_menu()
        self._setup_status_bar()
        self._load_initial_page()

    def _setup_window(self):
        """Configure main window properties"""
        self.setWindowTitle("Fibery App")
        self.setGeometry(100, 100, 1400, 900)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        self.layout = QVBoxLayout(central_widget)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

    def _setup_webview(self):
        """Configure Qt WebEngine view with proper settings"""
        # Create web engine profile for better security and features
        profile = QWebEngineProfile.defaultProfile()
        profile.setHttpUserAgent("FiberyApp/1.0 (Qt WebEngine)")

        # Create webview
        self.webview = QWebEngineView()

        # Configure webview settings
        settings = self.webview.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)

        # Connect signals
        self.webview.loadFinished.connect(self._on_load_finished)
        self.webview.loadStarted.connect(self._on_load_started)
        self.webview.urlChanged.connect(self._on_url_changed)

        # Add to layout
        self.layout.addWidget(self.webview)

    def _setup_menu(self):
        """Create application menu bar"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        refresh_action = QAction("&Refresh", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.refresh_page)
        file_menu.addAction(refresh_action)

        file_menu.addSeparator()

        quit_action = QAction("&Quit", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # Navigate menu
        navigate_menu = menubar.addMenu("&Navigate")

        back_action = QAction("&Back", self)
        back_action.setShortcut("Alt+Left")
        back_action.triggered.connect(self.webview.back)
        navigate_menu.addAction(back_action)

        forward_action = QAction("&Forward", self)
        forward_action.setShortcut("Alt+Right")
        forward_action.triggered.connect(self.webview.forward)
        navigate_menu.addAction(forward_action)

        home_action = QAction("&Home", self)
        home_action.setShortcut("Ctrl+H")
        home_action.triggered.connect(self.go_home)
        navigate_menu.addAction(home_action)

        # View menu
        view_menu = menubar.addMenu("&View")

        zoom_in_action = QAction("Zoom &In", self)
        zoom_in_action.setShortcut("Ctrl+=")
        zoom_in_action.triggered.connect(lambda: self.webview.setZoomFactor(self.webview.zoomFactor() * 1.1))
        view_menu.addAction(zoom_in_action)

        zoom_out_action = QAction("Zoom &Out", self)
        zoom_out_action.setShortcut("Ctrl+-")
        zoom_out_action.triggered.connect(lambda: self.webview.setZoomFactor(self.webview.zoomFactor() * 0.9))
        view_menu.addAction(zoom_out_action)

        zoom_reset_action = QAction("&Reset Zoom", self)
        zoom_reset_action.setShortcut("Ctrl+0")
        zoom_reset_action.triggered.connect(lambda: self.webview.setZoomFactor(1.0))
        view_menu.addAction(zoom_reset_action)

    def _setup_status_bar(self):
        """Create status bar for displaying load status"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def _load_initial_page(self):
        """Load the initial Fibery URL"""
        self.webview.load(QUrl(self.initial_url))

    def _on_load_started(self):
        """Handle page load start"""
        self.status_bar.showMessage("Loading...")

    def _on_load_finished(self, success: bool):
        """Handle page load completion"""
        if success:
            self.status_bar.showMessage("Ready")
            current_url = self.webview.url().toString()
            self.page_loaded.emit(current_url)
        else:
            self.status_bar.showMessage("Failed to load page")
            self.page_load_failed.emit("Page load failed")

    def _on_url_changed(self, url: QUrl):
        """Handle URL changes"""
        self.setWindowTitle(f"Fibery App - {url.host()}")

    def refresh_page(self):
        """Refresh current page"""
        self.webview.reload()

    def go_home(self):
        """Navigate to home URL"""
        self.webview.load(QUrl(self.initial_url))

    def load_url(self, url: str):
        """Load a specific URL"""
        self.webview.load(QUrl(url))

    def get_current_url(self) -> str:
        """Get current URL"""
        return self.webview.url().toString()

    def closeEvent(self, event):
        """Handle window close event"""
        # Clean up webview resources
        self.webview.stop()
        event.accept()


def create_qt_application() -> QApplication:
    """
    Create and configure Qt application with XCB platform support.

    Returns:
        QApplication: Configured Qt application instance
    """
    # Ensure XCB platform is used on Linux
    if sys.platform.startswith('linux'):
        os.environ.setdefault('QT_QPA_PLATFORM', 'xcb')

    # Handle high DPI displays - enable high DPI support
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("Fibery App")
    app.setApplicationDisplayName("Fibery App")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("HeyEddi")
    app.setOrganizationDomain("heyeddi.com")
    app.setDesktopFileName("fibery-app")

    # Set application metadata for better system integration
    if hasattr(app, 'setWindowIcon'):
        # Set window icon if available (helps with notifications)
        try:
            from PySide6.QtGui import QIcon
            # Use default application icon or set custom one
            app.setWindowIcon(QIcon.fromTheme("applications-internet", QIcon()))
        except:
            pass

    return app


def run_qt_webview(url: str = "https://fibery.io/login") -> int:
    """
    Run the Qt-based Fibery webview application.

    Args:
        url: Initial URL to load

    Returns:
        int: Application exit code
    """
    app = create_qt_application()

    # Print platform information for debugging
    print(f"Qt Platform: {app.platformName()}")
    print(f"XCB compatibility: {'✓' if app.platformName() == 'xcb' else '✗'}")

    # Create and show main window
    window = FiberyQtWebView(url)
    window.show()

    return app.exec()


if __name__ == "__main__":
    # Run standalone for testing
    sys.exit(run_qt_webview())
