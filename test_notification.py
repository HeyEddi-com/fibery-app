#!/usr/bin/env python3
"""
Simple notification test to verify proper app identification.
Tests if notifications show "Fibery App" instead of "Unknown app".
"""

import time
from plyer import notification

def test_basic_notification():
    """Test basic notification with app identification."""
    print("Testing basic notification...")

    notification.notify(
        title='Fibery App Test',
        message='This is a test notification to verify app identification.',
        app_name='Fibery App',
        timeout=5
    )

    print("✓ Basic notification sent")
    time.sleep(2)

def test_notification_with_icon():
    """Test notification with icon."""
    print("Testing notification with icon...")

    try:
        notification.notify(
            title='Fibery App - Icon Test',
            message='Testing notification with application icon.',
            app_name='Fibery App',
            app_icon='applications-internet',  # System icon
            timeout=5
        )
        print("✓ Icon notification sent")
    except Exception as e:
        print(f"⚠ Icon notification failed: {e}")
        # Fallback without icon
        notification.notify(
            title='Fibery App - Icon Test (Fallback)',
            message='Testing notification without icon.',
            app_name='Fibery App',
            timeout=5
        )
        print("✓ Fallback notification sent")

    time.sleep(2)

def test_urgent_notification():
    """Test urgent notification."""
    print("Testing urgent notification...")

    try:
        notification.notify(
            title='Fibery App - Urgent Test',
            message='This is an urgent test notification.',
            app_name='Fibery App',
            timeout=10
        )
        print("✓ Urgent notification sent")
    except Exception as e:
        print(f"⚠ Urgent notification failed: {e}")

    time.sleep(2)

def test_long_message_notification():
    """Test notification with longer message."""
    print("Testing long message notification...")

    long_message = """This is a longer test message to verify how the notification system handles multi-line content and longer text. The app should still be identified as "Fibery App" and not "Unknown app"."""

    notification.notify(
        title='Fibery App - Long Message Test',
        message=long_message,
        app_name='Fibery App',
        timeout=8
    )

    print("✓ Long message notification sent")
    time.sleep(2)

def main():
    """Run all notification tests."""
    print("Fibery App Notification Test")
    print("=" * 40)
    print()
    print("This script will send several test notifications.")
    print("Check if they show 'Fibery App' instead of 'Unknown app'")
    print()
    print("Starting notification tests...")
    print()

    try:
        test_basic_notification()
        test_notification_with_icon()
        test_urgent_notification()
        test_long_message_notification()

        print()
        print("=" * 40)
        print("✓ All notification tests completed!")
        print()
        print("Check your notification area/history to verify:")
        print("- Notifications show 'Fibery App' as the sender")
        print("- No 'Unknown app' notifications appear")
        print("- All messages were delivered properly")

    except Exception as e:
        print(f"✗ Notification test failed: {e}")
        print()
        print("Possible solutions:")
        print("1. Install D-Bus Python bindings:")
        print("   sudo apt-get install python3-dbus")
        print("2. Make sure notification service is running:")
        print("   systemctl --user status dunst  # or other notification daemon")
        print("3. Run the desktop integration installer:")
        print("   poetry run poe install-desktop")
        return 1

    return 0

if __name__ == '__main__':
    import sys
    sys.exit(main())
