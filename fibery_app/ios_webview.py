# iOS only HTML viewer, always full screen.
#
# This implementation uses pyobjus to create a native WKWebView.
#
# Base Class: https://kivy.org/doc/stable/api-kivy.uix.modalview.html

from kivy.uix.modalview import ModalView
from kivy.utils import platform

if platform == 'ios':
    from pyobjus import autoclass, objc_method, objc_str
    from pyobjus.dylib_manager import load_framework

    load_framework('/System/Library/Frameworks/WebKit.framework')
    load_framework('/System/Library/Frameworks/Foundation.framework')

    UIView = autoclass('UIView')
    NSURL = autoclass('NSURL')
    NSURLRequest = autoclass('NSURLRequest')
    WKWebView = autoclass('WKWebView')
    WKWebViewConfiguration = autoclass('WKWebViewConfiguration')
    CGRect = autoclass('CGRect')

    class WebView(ModalView):
        def __init__(self, url, **kwargs):
            super().__init__(**kwargs)
            self.url = url
            self.webview = None
            self.open()

        @objc_method
        def on_open(self):
            if not self.webview:
                # Create a WKWebView configuration
                config = WKWebViewConfiguration.alloc().init()

                # Get the main screen bounds
                main_screen = autoclass('UIScreen').mainScreen()
                bounds = main_screen.bounds()
                
                # Create the WKWebView
                self.webview = WKWebView.alloc().initWithFrame_configuration_(bounds, config)

                # Load the URL
                ns_url = NSURL.URLWithString_(objc_str(self.url))
                ns_request = NSURLRequest.requestWithURL_(ns_url)
                self.webview.loadRequest_(ns_request)

                # Add the webview to the Kivy window
                UIApplication = autoclass('UIApplication')
                key_window = UIApplication.sharedApplication().keyWindow()
                key_window.addSubview_(self.webview)

        @objc_method
        def on_dismiss(self):
            if self.webview:
                self.webview.removeFromSuperview()
                self.webview = None
