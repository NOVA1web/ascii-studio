"""Windows console adapter for the unmodified ASCII Studio 4.0 sources."""
import msvcrt
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import termios
import tty
import ascii_studio as app


def read_key():
    if not msvcrt.kbhit():
        time.sleep(0.045)
        return None
    key = msvcrt.getwch()
    if key in ('\x00', '\xe0'):
        return {'H': 'up', 'P': 'down'}.get(msvcrt.getwch())
    return {'\r': 'enter', '\x1b': 'esc'}.get(key, key.lower())


class WindowsStudio(app.Studio):
    def run(self, path=None):
        fd = sys.stdin.fileno()
        self.old = termios.tcgetattr(fd)
        output = sys.stdout.fileno()
        previous = termios.tcgetattr(output)
        try:
            termios.tcsetattr(output, 0, previous | 4)
            tty.setcbreak(fd)
            app.out(app.ESC+'?1049h'+app.ESC+'?25l'+app.ESC+'2J'+app.BLACK)
            if path:
                self.import_video(path)
            while True:
                self.draw()
                key = read_key()
                if key is not None:
                    try:
                        if not self.handle(key):
                            break
                    except (Exception, KeyboardInterrupt) as exc:
                        self.status = 'ERREUR'
                        self.log('Erreur : '+(str(exc) or 'annulé'))
                        self.reset_play()
        finally:
            termios.tcsetattr(fd, 0, self.old)
            try:
                app.out(app.RESET+app.ESC+'?25h'+app.ESC+'?1049l')
            finally:
                termios.tcsetattr(output, 0, previous)


if __name__ == '__main__':
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        sys.exit('Ouvrez ASCII Studio dans Windows Terminal.')
    sys.stdout.reconfigure(newline='')
    try:
        WindowsStudio().run(Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else None)
    except KeyboardInterrupt:
        pass
