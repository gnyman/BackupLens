"""Fail early when the selected Python cannot produce a usable macOS app."""

import platform
import struct
import sys


def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


if sys.platform != "darwin":
    fail("macOS packages must be built on macOS")

machine = platform.machine().lower()
if machine not in {"arm64", "x86_64"}:
    fail(f"unsupported machine architecture: {machine}")

python_arch = "arm64" if machine == "arm64" else "x86_64"
if struct.calcsize("P") != 8:
    fail("a 64-bit Python installation is required")

try:
    import tkinter
    import iphone_backup_decrypt
    import PyInstaller
except ImportError as exc:
    fail(f"missing build dependency: {exc.name}")

tkinter.Tcl()

print(f"ready: macOS {python_arch}, Python {platform.python_version()}")
