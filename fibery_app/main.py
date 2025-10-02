import sys
import os
from kivy.utils import platform

def run_desktop():
    """Run desktop version with configurable webview backend"""
    # Check for Qt preference
    use_qt = os.environ.get('FIBERY_USE_QT', 'false').lower() in ('true', '1', 'yes')

    if use_qt:
        run_desktop_qt()
    else:
        run_desktop_webview()

def run_desktop_qt():
    """Run desktop version with Qt WebEngine"""
    try:
        from .qt_webview import run_qt_webview
        from plyer import notification

        # Send startup notification
        try:
            notification.notify(
                title='Fibery App',
                message='Starting Fibery app with Qt...',
                app_name='Fibery',
                app_icon=None
            )
        except Exception:
            print("Notification system not available")

        # Run Qt application
        return run_qt_webview('https://fibery.io/login')

    except ImportError as e:
        print(f"Qt not available: {e}")
        print("Falling back to pywebview...")
        run_desktop_webview()

def run_desktop_webview():
    """Run desktop version with pywebview"""
    import webview
    from plyer import notification

    try:
        # We can still use plyer for notifications without a Kivy app
        notification.notify(
            title='Fibery App',
            message='Starting the Fibery app...',
            app_name='Fibery',
            app_icon=None
        )
    except Exception:
        print("Notification system not available")

    webview.create_window('Fibery App', 'https://fibery.io/login')
    webview.start()

def run_mobile():
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from plyer import notification

    if platform == 'android':
        from .android_webview import WebView
    elif platform == 'ios':
        from .ios_webview import WebView
    else:
        # This should not happen
        return

    class FiberyApp(App):
        def build(self):
            layout = BoxLayout(orientation='vertical')
            self.webview = WebView('https://fibery.io/login', enable_javascript=True)
            layout.add_widget(self.webview)

            notification_button = Button(text='Send Test Notification', size_hint_y=None, height='48dp')
            notification_button.bind(on_press=self.send_notification)
            layout.add_widget(notification_button)

            return layout

        def send_notification(self, *args):
            notification.notify(
                title='Fibery Notification',
                message='This is a test notification from the Fibery app.',
                app_name='Fibery App'
            )

    FiberyApp().run()


if __name__ == '__main__':
    if platform in ('win', 'linux', 'macosx'):
        exit_code = run_desktop()
        sys.exit(exit_code if exit_code is not None else 0)
    elif platform in ('android', 'ios'):
        run_mobile()
    else:
        print(f"Unsupported platform: {platform}")
        sys.exit(1)
