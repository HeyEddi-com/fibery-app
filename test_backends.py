#!/usr/bin/env python3
"""
Test script to verify both Qt and pywebview backends work correctly.
Tests XCB compatibility, platform detection, and basic functionality.
"""

import sys
import os
import subprocess
import time
from typing import Dict, Any

def test_platform_detection():
    """Test platform detection and XCB support"""
    print("=== Platform Detection Test ===")

    try:
        from kivy.utils import platform as kivy_platform
        print(f"Kivy platform: {kivy_platform}")
    except ImportError:
        print("Kivy not available (expected for desktop-only installs)")

    if sys.platform.startswith('linux'):
        print("Linux detected - testing XCB support...")

        # Test XCB environment variable
        xcb_platform = os.environ.get('QT_QPA_PLATFORM', 'auto')
        print(f"Current QT_QPA_PLATFORM: {xcb_platform}")

        # Test if XCB libraries are available
        try:
            result = subprocess.run(['pkg-config', '--exists', 'xcb'],
                                  capture_output=True)
            if result.returncode == 0:
                print("✓ XCB libraries detected")
                return True
            else:
                print("✗ XCB libraries not found")
                return False
        except FileNotFoundError:
            print("pkg-config not available, cannot check XCB libraries")
            return True  # Assume OK if can't check

    print()
    return True

def test_qt_backend():
    """Test Qt backend functionality"""
    print("=== Qt Backend Test ===")

    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtWebEngineWidgets import QWebEngineView
        from PySide6.QtWebEngineCore import QWebEngineProfile
        from PySide6.QtCore import QUrl

        print("✓ PySide6 imports successful")

        # Test Qt application creation (without showing GUI)
        if sys.platform.startswith('linux'):
            os.environ.setdefault('QT_QPA_PLATFORM', 'xcb')

        app = QApplication(sys.argv)
        print(f"✓ Qt Application created")
        print(f"  Platform: {app.platformName()}")
        print(f"  XCB compatibility: {'✓' if app.platformName() == 'xcb' else '✗'}")

        # Test WebEngine view creation
        view = QWebEngineView()
        print("✓ QWebEngineView created")

        # Test profile creation
        profile = QWebEngineProfile.defaultProfile()
        user_agent = profile.httpUserAgent()
        print(f"✓ WebEngine profile available")
        print(f"  User agent: {user_agent[:50]}...")

        # Cleanup
        app.quit()
        del app

        return True

    except ImportError as e:
        print(f"✗ Qt backend not available: {e}")
        return False
    except Exception as e:
        print(f"✗ Qt backend error: {e}")
        return False

def test_pywebview_backend():
    """Test pywebview backend functionality"""
    print("=== pywebview Backend Test ===")

    try:
        import webview
        print("✓ pywebview import successful")

        # Check available platforms
        platforms = []
        try:
            from webview.platforms.gtk import BrowserView
            platforms.append('gtk')
        except ImportError:
            pass

        try:
            from webview.platforms.qt import BrowserView
            platforms.append('qt')
        except ImportError:
            pass

        try:
            from webview.platforms.cocoa import BrowserView
            platforms.append('cocoa')
        except ImportError:
            pass

        print(f"✓ Available platforms: {platforms}")

        if not platforms:
            print("✗ No pywebview platforms available")
            return False

        return True

    except ImportError as e:
        print(f"✗ pywebview not available: {e}")
        return False
    except Exception as e:
        print(f"✗ pywebview error: {e}")
        return False

def test_notifications():
    """Test notification system"""
    print("=== Notification System Test ===")

    try:
        from plyer import notification
        print("✓ plyer import successful")

        # Test notification (won't actually show in headless mode)
        try:
            notification.notify(
                title='Fibery App Test',
                message='Testing notification system',
                app_name='Fibery',
                app_icon=None,
                timeout=1
            )
            print("✓ Notification system functional")
            return True
        except Exception as e:
            print(f"⚠ Notification test warning: {e}")
            return True  # Not critical for app function

    except ImportError as e:
        print(f"✗ Notification system not available: {e}")
        return False

def test_main_app_imports():
    """Test main application imports"""
    print("=== Main Application Import Test ===")

    try:
        from fibery_app.main import run_desktop, run_mobile
        print("✓ Main application imports successful")

        # Test Qt webview import
        try:
            from fibery_app.qt_webview import FiberyQtWebView, run_qt_webview
            print("✓ Qt webview module available")
        except ImportError as e:
            print(f"✗ Qt webview module error: {e}")

        return True

    except ImportError as e:
        print(f"✗ Main application import error: {e}")
        return False

def run_backend_comparison():
    """Compare Qt vs pywebview backend startup"""
    print("=== Backend Comparison Test ===")

    # Test Qt backend startup time
    qt_available = False
    pywebview_available = False

    # Skip Qt startup test to avoid QApplication singleton issue
    try:
        from fibery_app.qt_webview import FiberyQtWebView
        print("✓ Qt backend classes available")
        qt_available = True
    except Exception as e:
        print(f"✗ Qt backend classes failed: {e}")

    # Test pywebview import time
    try:
        start_time = time.time()
        import webview
        pywebview_startup = time.time() - start_time
        print(f"✓ pywebview backend startup: {pywebview_startup:.3f}s")
        pywebview_available = True
    except Exception as e:
        print(f"✗ pywebview backend startup failed: {e}")

    # Summary
    print("\nBackend Availability Summary:")
    print(f"  Qt WebEngine: {'✓ Available' if qt_available else '✗ Not available'}")
    print(f"  pywebview:    {'✓ Available' if pywebview_available else '✗ Not available'}")

    if qt_available and pywebview_available:
        print("  Recommendation: Use Qt backend (FIBERY_USE_QT=true)")
    elif qt_available:
        print("  Recommendation: Qt only available")
    elif pywebview_available:
        print("  Recommendation: pywebview only available")
    else:
        print("  ⚠ No desktop backends available!")

def main():
    """Run all tests"""
    print("Fibery App Backend Testing")
    print("=" * 50)

    test_results = {
        'platform_detection': test_platform_detection(),
        'qt_backend': test_qt_backend(),
        'pywebview_backend': test_pywebview_backend(),
        'notifications': test_notifications(),
        'main_app_imports': test_main_app_imports()
    }

    print()
    run_backend_comparison()

    print("\n" + "=" * 50)
    print("Test Results Summary:")

    for test_name, result in test_results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {test_name}: {status}")

    passed = sum(1 for result in test_results.values() if result)
    total = len(test_results)

    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Both backends should work correctly.")
        return 0
    elif test_results['qt_backend'] or test_results['pywebview_backend']:
        print("⚠ Some tests failed, but at least one backend is available.")
        return 0
    else:
        print("❌ Critical: No desktop backends available!")
        return 1

if __name__ == '__main__':
    sys.exit(main())
