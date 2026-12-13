"""Console mode operations for ASCII Studio on Windows."""
import ctypes
from ctypes import wintypes
import msvcrt

TCSADRAIN = 1
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
kernel.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]


def tcgetattr(fd):
    mode = wintypes.DWORD()
    if not kernel.GetConsoleMode(msvcrt.get_osfhandle(fd), ctypes.byref(mode)):
        raise ctypes.WinError(ctypes.get_last_error())
    return mode.value


def tcsetattr(fd, when, mode):
    if not kernel.SetConsoleMode(msvcrt.get_osfhandle(fd), mode):
        raise ctypes.WinError(ctypes.get_last_error())
