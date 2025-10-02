#!/usr/bin/env python3
"""
Desktop integration installer for Fibery App.
Installs desktop file and sets up proper notification support on Linux systems.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def get_user_directories():
    """Get user-specific directories for desktop integration."""
    home = Path.home()

    # XDG directories
    xdg_data_home = os.environ.get('XDG_DATA_HOME', home / '.local' / 'share')
    xdg_config_home = os.environ.get('XDG_CONFIG_HOME', home / '.config')

    return {
        'applications': Path(xdg_data_home) / 'applications',
        'icons': Path(xdg_data_home) / 'icons' / 'hicolor',
        'config': Path(xdg_config_home)
    }


def create_executable_wrapper():
    """Create executable wrapper script for the application."""
    script_dir = Path(__file__).parent
    wrapper_content = f"""#!/bin/bash
# Fibery App launcher wrapper
cd "{script_dir.absolute()}"

# Try Qt backend first, fallback to pywebview
if command -v poetry &> /dev/null; then
    FIBERY_USE_QT=true poetry run python -m fibery_app.main "$@"
else
    echo "Poetry not found. Please install poetry or run from project directory."
    exit 1
fi
"""

    # Create wrapper in user's local bin
    local_bin = Path.home() / '.local' / 'bin'
    local_bin.mkdir(parents=True, exist_ok=True)

    wrapper_path = local_bin / 'fibery-app'

    with open(wrapper_path, 'w') as f:
        f.write(wrapper_content)

    # Make executable
    os.chmod(wrapper_path, 0o755)

    print(f"✓ Created executable wrapper: {wrapper_path}")
    return wrapper_path


def install_desktop_file():
    """Install the .desktop file for application menu integration."""
    script_dir = Path(__file__).parent
    desktop_file = script_dir / 'fibery-app.desktop'

    if not desktop_file.exists():
        print("✗ Desktop file not found. Creating basic one...")
        desktop_content = """[Desktop Entry]
Version=1.0
Type=Application
Name=Fibery App
Comment=Cross-platform Fibery.io client with Qt WebEngine support
GenericName=Fibery Client
Exec=fibery-app
Icon=fibery-app
Terminal=false
StartupNotify=true
Categories=Network;Office;ProjectManagement;
Keywords=fibery;productivity;collaboration;workspace;qt;webengine;
StartupWMClass=FiberyApp
X-GNOME-UsesNotifications=true
"""
        with open(desktop_file, 'w') as f:
            f.write(desktop_content)

    # Get user directories
    dirs = get_user_directories()
    dirs['applications'].mkdir(parents=True, exist_ok=True)

    # Copy desktop file
    target = dirs['applications'] / 'fibery-app.desktop'
    shutil.copy2(desktop_file, target)

    # Make executable
    os.chmod(target, 0o755)

    print(f"✓ Installed desktop file: {target}")
    return target


def create_default_icon():
    """Create a simple default icon if none exists."""
    dirs = get_user_directories()
    icon_dir = dirs['icons'] / '48x48' / 'apps'
    icon_dir.mkdir(parents=True, exist_ok=True)

    icon_path = icon_dir / 'fibery-app.png'

    # Try to create a simple icon using Python imaging
    try:
        from PIL import Image, ImageDraw, ImageFont

        # Create 48x48 icon
        img = Image.new('RGBA', (48, 48), (70, 130, 180, 255))  # Steel blue
        draw = ImageDraw.Draw(img)

        # Draw simple "F" for Fibery
        try:
            # Try to use a system font
            font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 32)
        except:
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 32)
            except:
                font = ImageFont.load_default()

        # Draw "F" in center
        draw.text((14, 8), "F", fill=(255, 255, 255, 255), font=font)

        img.save(icon_path)
        print(f"✓ Created default icon: {icon_path}")

    except ImportError:
        print("⚠ PIL not available, skipping icon creation")
        print("  Install with: pip install Pillow")
    except Exception as e:
        print(f"⚠ Could not create icon: {e}")

    return icon_path if icon_path.exists() else None


def update_desktop_database():
    """Update desktop database to register the new application."""
    try:
        subprocess.run(['update-desktop-database', str(get_user_directories()['applications'])],
                      check=True, capture_output=True)
        print("✓ Updated desktop database")
    except subprocess.CalledProcessError:
        print("⚠ Could not update desktop database (this is usually okay)")
    except FileNotFoundError:
        print("⚠ update-desktop-database not found (this is usually okay)")


def setup_notification_permissions():
    """Set up notification permissions and app identification."""
    print("\n=== Notification Setup ===")

    # Check if running under systemd (most modern Linux systems)
    if shutil.which('systemctl'):
        print("✓ systemd detected - notifications should work")

    # Check for D-Bus
    if shutil.which('dbus-send'):
        print("✓ D-Bus available - notifications supported")

        # Test notification
        try:
            result = subprocess.run([
                'dbus-send', '--session', '--print-reply',
                '--dest=org.freedesktop.Notifications',
                '/org/freedesktop/Notifications',
                'org.freedesktop.Notifications.GetCapabilities'
            ], capture_output=True, text=True, timeout=5)

            if result.returncode == 0:
                print("✓ Notification service is available")
            else:
                print("⚠ Notification service may not be running")
        except subprocess.TimeoutExpired:
            print("⚠ Notification service check timed out")
        except Exception as e:
            print(f"⚠ Could not test notification service: {e}")
    else:
        print("✗ D-Bus not available - notifications may not work")
        print("  Install with: sudo apt-get install dbus (Ubuntu/Debian)")
        print("                sudo dnf install dbus (Fedora/RHEL)")


def check_qt_requirements():
    """Check Qt and XCB requirements."""
    print("\n=== Qt/XCB Requirements ===")

    # Check XCB libraries
    xcb_libs = [
        'xcb', 'xcb-render', 'xcb-shape', 'xcb-xfixes',
        'xcb-shm', 'xcb-icccm', 'xcb-keysyms', 'xcb-image'
    ]

    missing_libs = []
    for lib in xcb_libs:
        result = subprocess.run(['pkg-config', '--exists', lib],
                              capture_output=True)
        if result.returncode != 0:
            missing_libs.append(lib)

    if not missing_libs:
        print("✓ All required XCB libraries are available")
    else:
        print(f"⚠ Missing XCB libraries: {', '.join(missing_libs)}")
        print("  Install with: sudo apt-get install libxcb-dev (Ubuntu/Debian)")
        print("                sudo dnf install libxcb-devel (Fedora/RHEL)")


def main():
    """Main installation function."""
    print("Fibery App Desktop Integration Installer")
    print("=" * 50)

    if os.name != 'posix':
        print("✗ This installer is for Linux/Unix systems only")
        return 1

    try:
        # Create executable wrapper
        wrapper_path = create_executable_wrapper()

        # Install desktop file
        desktop_path = install_desktop_file()

        # Create default icon
        icon_path = create_default_icon()

        # Update desktop database
        update_desktop_database()

        # Check system requirements
        setup_notification_permissions()
        check_qt_requirements()

        print("\n" + "=" * 50)
        print("Installation completed!")
        print()
        print("Next steps:")
        print(f"1. Make sure ~/.local/bin is in your PATH")
        print(f"   Add to ~/.bashrc: export PATH=\"$HOME/.local/bin:$PATH\"")
        print(f"2. Restart your desktop session or run: source ~/.bashrc")
        print(f"3. The application should appear in your application menu")
        print(f"4. You can also run directly: {wrapper_path}")
        print()
        print("To test notifications:")
        print("  python test_backends.py")
        print()
        print("To run with Qt backend:")
        print("  fibery-app  (uses Qt by default)")
        print("  FIBERY_USE_QT=false fibery-app  (force pywebview)")

        return 0

    except Exception as e:
        print(f"✗ Installation failed: {e}")
        return 1


def uninstall():
    """Remove desktop integration."""
    print("Removing Fibery App desktop integration...")

    dirs = get_user_directories()
    files_to_remove = [
        dirs['applications'] / 'fibery-app.desktop',
        Path.home() / '.local' / 'bin' / 'fibery-app',
        dirs['icons'] / '48x48' / 'apps' / 'fibery-app.png'
    ]

    for file_path in files_to_remove:
        if file_path.exists():
            file_path.unlink()
            print(f"✓ Removed: {file_path}")

    # Update desktop database
    update_desktop_database()
    print("✓ Desktop integration removed")


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--uninstall':
        sys.exit(uninstall())
    else:
        sys.exit(main())
