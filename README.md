# Fibery App

A cross-platform Fibery.io client application with multiple backend options for optimal compatibility across desktop and mobile platforms.

## Features

- **Multiple Desktop Backends**: Choose between Qt WebEngine (recommended) or pywebview
- **XCB Session Type Support**: Full compatibility with Linux XCB for Qt applications
- **Mobile Support**: Native Kivy implementation for Android and iOS
- **Cross-platform Notifications**: Integrated notification system using plyer
- **Native UI Integration**: Qt backend provides native menus, shortcuts, and controls

## Architecture

### Desktop Platforms (Windows, macOS, Linux)

The application supports two webview backends:

1. **Qt WebEngine (Recommended)** - Uses PySide6 with QWebEngineView
   - Superior web standards compliance
   - Native Qt menu integration and keyboard shortcuts  
   - XCB session type compatibility on Linux
   - Better handling of modern web applications
   - Full-featured browser engine with proper JavaScript support

2. **pywebview (Fallback)** - Lightweight webview wrapper
   - Smaller memory footprint
   - Simple implementation
   - May have compatibility issues with some web applications

### Mobile Platforms (Android, iOS)

Uses Kivy framework with platform-specific webview implementations:
- **Android**: Custom WebView integration via Jnius
- **iOS**: Native WebView implementation
- Full-screen webview with navigation controls
- Download handling and back button support

## Installation

### Prerequisites

- Python ≥3.10, <3.14
- Poetry for dependency management

### Install Dependencies

```bash
poetry install
```

For Qt backend (desktop), PySide6 is automatically installed. For mobile development:

```bash
poetry install --with mobile
```

## Usage

### Desktop Application

#### Qt Backend (Recommended)

```bash
# Enable Qt WebEngine backend
FIBERY_USE_QT=true poe run

# Or using poetry directly
FIBERY_USE_QT=true poetry run python -m fibery_app.main
```

#### pywebview Backend

```bash
# Default behavior (no environment variable)
poe run

# Or explicitly disable Qt
FIBERY_USE_QT=false poe run
```

#### XCB Session Type

The Qt backend automatically uses XCB session type on Linux systems. You can verify this by checking the console output:

```
Qt Platform: xcb
XCB compatibility: ✓
```

### Mobile Application

Mobile builds use the Kivy backend automatically based on platform detection.

## Development Commands

All commands are available via Poetry's `poe` task runner:

```bash
# Run desktop application (default: pywebview)
poe run

# Run with Qt backend
FIBERY_USE_QT=true poe run

# Build for different platforms
poe build_android    # Android APK
poe build_ios        # iOS package  
poe build_linux      # Linux package
poe build_osx        # macOS package

# Testing and integration
poe test-backends       # Test both Qt and pywebview backends
poe test-notifications  # Test notification system
poe install-desktop     # Install desktop integration (Linux)
poe uninstall-desktop   # Remove desktop integration
```

## Technical Details

### Qt Implementation

- **Framework**: PySide6 6.9.3+
- **WebEngine**: Chromium-based with full JavaScript support
- **Platform**: Automatic XCB selection on Linux
- **Features**: 
  - Menu bar with File, Navigate, and View menus
  - Status bar with load feedback
  - Keyboard shortcuts (F5 refresh, Ctrl+Q quit, etc.)
  - Zoom controls (Ctrl+/-, Ctrl+0)
  - Navigation controls (Alt+Left/Right)

### pywebview Implementation

- **Framework**: pywebview 5.4+
- **Backend**: Platform-specific (GTK on Linux)
- **Features**: Basic webview with notification support

### Mobile Implementation

- **Framework**: Kivy 2.3+
- **Android WebView**: Via Jnius with android.webkit.WebView
- **iOS WebView**: Custom implementation
- **Features**: Download handling, back navigation, JavaScript controls

## Configuration

### Environment Variables

- `FIBERY_USE_QT`: Set to `true`/`1`/`yes` to use Qt backend (case-insensitive)
- `QT_QPA_PLATFORM`: Automatically set to `xcb` on Linux (can be overridden)

### Qt WebEngine Settings

The Qt implementation configures these WebEngine features:
- JavaScript: Enabled
- Local Storage: Enabled  
- Plugins: Disabled (security)
- Fullscreen: Supported
- Insecure Content: Blocked

## Troubleshooting

### Qt Backend Issues

If Qt backend fails to load, the application automatically falls back to pywebview:

```
Qt not available: [error details]
Falling back to pywebview...
```

### XCB Compatibility

If you encounter XCB issues on Linux, verify your system has the required libraries:

```bash
# Ubuntu/Debian
sudo apt-get install libxcb-xinerama0-dev libxcb-xinput0 libxcb-cursor0

# Fedora/RHEL
sudo dnf install libxcb-devel xcb-util-cursor-devel
```

### Missing Notifications

If notifications aren't working, install the D-Bus Python package:

```bash
# System package (recommended)
sudo apt-get install python3-dbus  # Ubuntu/Debian
sudo dnf install python3-dbus      # Fedora/RHEL

# Or via pip (if system package unavailable)
pip install dbus-python
```

### "Unknown app" in Notifications

If notifications show "Unknown app" instead of "Fibery App":

1. **Install desktop integration** (recommended):
   ```bash
   poe install-desktop
   ```

2. **Test notifications**:
   ```bash
   poe test-notifications
   ```

3. **Manual fix**: The issue occurs when `app_name` parameter is missing from notification calls. All notification calls in the codebase now include:
   ```python
   notification.notify(
       title='Fibery App',
       message='Your message',
       app_name='Fibery App',  # This fixes "Unknown app"
       timeout=5
   )
   ```

## Performance Notes

- **Qt WebEngine**: Higher memory usage (~100-200MB) but superior web compatibility
- **pywebview**: Lower memory usage (~50-100MB) but may have JavaScript limitations
- **XCB Session**: Optimal performance on Linux with proper hardware acceleration

## Contributing

1. Use the Qt backend for development when possible
2. Test both desktop backends before submitting changes
3. Ensure mobile compatibility is maintained
4. Follow the established error handling patterns

## License

[Add your license information here]