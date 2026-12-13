"""Disable line editing and echo while the menu reads individual keys."""
import termios


def setcbreak(fd):
    mode = termios.tcgetattr(fd)
    termios.tcsetattr(fd, termios.TCSADRAIN, mode & ~(0x02 | 0x04))
