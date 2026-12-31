#!/usr/bin/env python3
"""Records the movies of the README: it plays the mouse and the keys on a hidden display.

    movies/record.py                 all movies
    movies/record.py overview        one of them
    movies/record.py overview --try  a few pictures instead, to look at while changing it

It runs on Linux, with a built build/pdbv, ffmpeg, and either Xvfb or mutter with Xwayland. No window
appears on the screen, and the settings and bookmarks of the user are left alone. The movies go to
movies/NAME.webp, and what is needed on the way to build/movies.
"""
import argparse
import ctypes as C
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "build", "movies")
WIDTH, HEIGHT = 1200, 750
RATE = 25


# What is in the movies. The places are for a window of WIDTH x HEIGHT.

# Those below Ribbons are where they go once it is on.
RIBBONS, TRACE = (216, 171), (216, 234)
SURFACE, CHARGE = (216, 482), (140, 511)
# Those of the panel without ribbons, and of the panel scrolled to its end.
DENSITY = (216, 604)
CELL, SYMMETRY = (216, 554), (216, 585)
LIGANDS, DRUG = (1172, 721), (1054, 666)
BOOKMARKS, NEW, NOTE, SAVE = (879, 26), (1147, 72), (606, 238), (853, 341)


def overview(m):
    """The trace, the ribbons and the surface with its charges."""
    m.open("3POZ")
    m.wheel(700, 380, 5)
    m.pause(6)  # The surface is calculated in the background.
    m.move(620, 420, 0)
    m.roll()
    m.drag(860, 390, 1.6)
    m.click(*RIBBONS)
    m.click(*TRACE)
    m.move(620, 400)
    m.drag(860, 420, 1.6)
    m.click(*SURFACE)
    m.pause(0.5)
    m.click(*CHARGE)
    m.move(620, 420)
    m.drag(900, 380, 2.2)
    m.pause(0.8)


def ligand(m):
    """The drug of 3POZ, close up, its neighbours and its electron density."""
    m.open("3POZ")
    # Once before the movie, so that the map is here already, and only near the drug.
    m.click(*DENSITY)
    m.pause(7)
    m.wheel(120, 500, -4)
    m.click(84, 649)
    m.click(216, 509)
    m.wheel(120, 500, 8)
    m.move(700, 560, 0)
    m.roll()
    m.click(*LIGANDS)
    m.pause(0.4)
    m.click(*DRUG)
    m.pause(0.7)
    m.move(730, 370)
    m.wheel(730, 370, 19, 0.05)
    m.pause(0.5)
    m.click(730, 370, 3)
    m.pause(0.4)
    m.click(799, 551)
    m.pause(0.5)
    m.move(620, 440)
    m.drag(740, 425, 1.5)
    m.click(*DENSITY)
    m.pause(0.5)
    m.move(620, 420)
    m.drag(750, 405, 1.8)
    m.pause(0.8)


def plot(m):
    """From the outlier of the Ramachandran plot to its residue."""
    m.open("3POZ")
    m.wheel(700, 380, 4)
    m.move(640, 300, 0)
    m.roll()
    m.click(686, 26)
    m.pause(0.8)
    m.click(1100, 393)
    m.pause(1.6)
    m.move(480, 420)
    m.drag(680, 390, 1.8)
    m.pause(0.3)
    m.click(917, 492)
    m.pause(1.8)


def crystal(m):
    """The unit cell and symmetry elements of 1HEL, and copies around a fourfold screw axis."""
    m.open("1HEL")
    m.click(*RIBBONS)
    m.click(*TRACE)
    m.wheel(120, 600, -8)
    m.move(500, 600, 0)
    m.pause(1)
    m.roll()
    m.click(*CELL)
    m.pause(0.8)
    m.click(*SYMMETRY)
    m.pause(0.8)
    m.click(921, 371)
    for _ in range(2):
        m.pause(0.7)
        m.click(921, 371)
    m.pause(0.6)
    m.move(620, 600)
    m.drag(740, 440, 2.4)
    m.pause(0.8)


def bookmarks(m):
    """Keeping a view with a note, and going through the bookmarks."""
    m.open("3POZ")
    m.click(*BOOKMARKS)
    m.click(*RIBBONS)
    m.click(*TRACE)
    m.wheel(600, 380, 4)
    m.bookmark("The whole domain", "Two lobes, with the drug between them.")
    m.click(*SURFACE)
    m.click(*CHARGE)
    m.pause(6)
    m.bookmark("Charges", "Red is negative and blue is positive.")
    m.click(*SURFACE)
    m.click(*LIGANDS)
    m.pause(0.4)
    m.click(*DRUG)
    m.wheel(600, 380, 14)
    m.move(700, 560, 0)
    m.pause(1.5)
    m.roll()
    m.bookmark("The drug", "It sits where ATP would bind.", 0.045)
    m.pause(0.6)
    for seconds in 1.2, 2, 2:
        m.key("comma")
        m.pause(seconds)


MOVIES = {"overview": overview, "ligand": ligand, "plot": plot, "bookmarks": bookmarks, "crystal": crystal}
# Pictures a second and quality. The mesh of the density takes much room.
SAVED = {"ligand": (15, 60)}


class Display:
    """A display that nobody sees."""

    def __init__(self):
        self.started, self.folder = [], None
        number = next(n for n in range(90, 200) if not os.path.exists(f"/tmp/.X11-unix/X{n}"))
        self.name = f":{number}"
        size = f"{WIDTH}x{HEIGHT}"
        env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
        if shutil.which("Xvfb"):
            self.start(["Xvfb", self.name, "-screen", "0", size + "x24"], env)
        elif shutil.which("mutter") and shutil.which("Xwayland"):
            # Its own folder and message bus keep it apart from the desktop.
            self.folder = tempfile.mkdtemp(prefix="pdbv-movies-")
            env["XDG_RUNTIME_DIR"], env["WAYLAND_DISPLAY"] = self.folder, "movies"
            env["GVFS_DISABLE_FUSE"] = "1"  # It would keep the folder from being removed.
            self.start(["dbus-run-session", "--", "mutter", "--headless", "--wayland", "--no-x11", "--virtual-monitor", "1920x1200",
                        "--wayland-display", env["WAYLAND_DISPLAY"]], env)
            self.wait(os.path.join(self.folder, "movies"))
            self.start(["Xwayland", self.name, "-geometry", size], env)
        else:
            sys.exit("This needs Xvfb, or mutter and Xwayland")
        self.wait(f"/tmp/.X11-unix/X{number}")
        time.sleep(0.5)

    def start(self, command, env):
        self.started.append(subprocess.Popen(command, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                             start_new_session=True))

    def wait(self, path):
        for _ in range(100):
            if os.path.exists(path):
                return
            time.sleep(0.1)
        self.close()
        sys.exit("The hidden display didn't start")

    def close(self):
        for p in reversed(self.started):
            # With all that it started itself.
            os.killpg(p.pid, signal.SIGTERM)
            p.wait()
        if self.folder:
            shutil.rmtree(self.folder, ignore_errors=True)


class Pointer:
    """The mouse of a display, through the XTest extension."""

    def __init__(self, name):
        self.x11, self.test = C.CDLL("libX11.so.6"), C.CDLL("libXtst.so.6")
        self.x11.XOpenDisplay.restype = C.c_void_p
        self.x11.XFlush.argtypes = [C.c_void_p]
        self.test.XTestFakeMotionEvent.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int, C.c_ulong]
        self.test.XTestFakeButtonEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]
        self.test.XTestFakeKeyEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]
        self.x11.XStringToKeysym.restype = C.c_ulong
        self.x11.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]
        self.display = self.x11.XOpenDisplay(name.encode())
        if not self.display:
            sys.exit("The hidden display can't be reached")
        # An arrow, in place of the cross of an empty display.
        self.x11.XDefaultRootWindow.argtypes = [C.c_void_p]
        self.x11.XDefaultRootWindow.restype = self.x11.XCreateFontCursor.restype = C.c_ulong
        self.x11.XCreateFontCursor.argtypes = [C.c_void_p, C.c_uint]
        self.x11.XDefineCursor.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong]
        arrow = self.x11.XCreateFontCursor(self.display, 68)
        self.x11.XDefineCursor(self.display, self.x11.XDefaultRootWindow(self.display), arrow)
        self.x11.XFlush(self.display)

    def move(self, x, y):
        self.test.XTestFakeMotionEvent(self.display, -1, round(x), round(y), 0)
        self.x11.XFlush(self.display)

    def key(self, name, shift=False):
        for k, down in ((b"Shift_L", 1),) * shift + ((name.encode(), 1), (name.encode(), 0)) + ((b"Shift_L", 0),) * shift:
            code = self.x11.XKeysymToKeycode(self.display, self.x11.XStringToKeysym(k))
            self.test.XTestFakeKeyEvent(self.display, code, down, 0)
        self.x11.XFlush(self.display)

    def button(self, number, down):
        self.test.XTestFakeButtonEvent(self.display, number, down, 0)
        self.x11.XFlush(self.display)


class Movie:
    def __init__(self, name, only_try):
        self.name, self.only_try = name, only_try
        self.raw = os.path.join(WORK, name + ".mkv")
        self.program = self.camera = None
        self.at = (WIDTH // 2, HEIGHT // 2)
        self.display = Display()
        self.pointer = Pointer(self.display.name)

    def open(self, code):
        """Starts the program with its own settings, and waits until the entry is there."""
        file = code + ".cif.gz"
        args = [file] if os.path.exists(os.path.join(WORK, file)) else ["--fetch", code]
        env = {k: v for k, v in os.environ.items() if k != "WAYLAND_DISPLAY"}
        env["DISPLAY"] = self.display.name
        home = os.path.join(WORK, "home")
        shutil.rmtree(os.path.join(home, self.name), ignore_errors=True)
        # The maps stay for the next time.
        for kind, folder in ("config", self.name + "/config"), ("data", self.name + "/data"), ("cache", "cache"):
            env[f"XDG_{kind.upper()}_HOME"] = os.path.join(home, folder)
            # Without this folder it would be a first run, which opens the help.
            os.makedirs(os.path.join(home, folder, "pdbv"), exist_ok=True)
        with open(os.path.join(WORK, self.name + ".log"), "w") as log:
            self.program = subprocess.Popen(
                [os.path.join(ROOT, "build", "pdbv"), "--width", str(WIDTH), "--height", str(HEIGHT), *args],
                cwd=WORK, env=env, stdout=log, stderr=log)
        self.pause(4)
        if self.program.poll() is not None:
            sys.exit(f"pdbv ended early: see {WORK}/{self.name}.log")

    def roll(self):
        """Starts the camera. What was done before isn't in the movie."""
        self.camera = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-framerate", str(RATE), "-draw_mouse", "1",
             "-video_size", f"{WIDTH}x{HEIGHT}", "-i", self.display.name, "-c:v", "libx264rgb", "-preset", "ultrafast",
             "-qp", "0", self.raw])
        self.pause(0.8)

    def pause(self, seconds):
        time.sleep(seconds)

    def move(self, x, y, seconds=0.45):
        """Moves the pointer like a hand: slow at both ends."""
        (x0, y0), start = self.at, time.monotonic()
        while True:
            t = min((time.monotonic() - start) / seconds, 1.0) if seconds else 1.0
            s = t * t * (3 - 2 * t)
            self.pointer.move(x0 + (x - x0) * s, y0 + (y - y0) * s)
            if t >= 1.0:
                break
            time.sleep(1 / 60)
        self.at = (x, y)

    def click(self, x, y, button=1):
        self.move(x, y)
        self.pause(0.1)
        self.pointer.button(button, True)
        self.pause(0.06)
        self.pointer.button(button, False)
        self.pause(0.3)

    def drag(self, x, y, seconds):
        self.pointer.button(1, True)
        self.move(x, y, seconds)
        self.pointer.button(1, False)
        self.pause(0.15)

    def key(self, name):
        self.pointer.key(name)

    def write(self, text, seconds):
        for c in text:
            self.pointer.key({" ": "space", ",": "comma", ".": "period"}.get(c, c.lower()), c.isupper())
            self.pause(seconds)

    def bookmark(self, name, note, seconds=0.01):
        """Keeps the view. The list of bookmarks has to be open."""
        self.click(*NEW)
        self.pause(0.3)
        # In place of the name that it proposes.
        for _ in range(24):
            self.pointer.key("BackSpace")
        self.write(name, seconds)
        self.click(*NOTE)
        self.write(note, seconds)
        self.click(*SAVE)
        self.pause(0.3)

    def wheel(self, x, y, notches, seconds=0.05):
        """Zooms in, or out when it is negative."""
        self.move(x, y, 0)
        for _ in range(abs(notches)):
            self.pointer.button(4 if notches > 0 else 5, True)
            self.pointer.button(4 if notches > 0 else 5, False)
            self.pause(seconds)

    def close(self):
        if self.camera:
            self.camera.send_signal(signal.SIGINT)
            self.camera.wait()
        if self.program and self.program.poll() is None:
            self.program.terminate()
            self.program.wait()
        self.display.close()

    def save(self):
        if self.only_try:
            out = os.path.join(WORK, self.name + ".png")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", self.raw, "-vf", "fps=1.5,scale=600:-1,tile=4x6",
                            "-frames:v", "1", out], check=True)
        else:
            out = os.path.join(ROOT, "movies", self.name + ".webp")
            rate, quality = SAVED.get(self.name, (RATE, 70))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", self.raw, "-vf", f"fps={rate}",
                            "-c:v", "libwebp_anim", "-quality", str(quality),
                            "-compression_level", "6", "-loop", "0", "-pix_fmt", "yuv420p", out], check=True)
        print(f"{out}: {os.path.getsize(out) / 1e6:.1f} MB")


def main():
    parser = argparse.ArgumentParser(description="Records the movies of the README on a hidden display.")
    parser.add_argument("names", nargs="*", metavar="NAME", help="one of: " + ", ".join(MOVIES))
    parser.add_argument("--try", action="store_true", dest="only_try", help="make a sheet of pictures in build/movies")
    options = parser.parse_args()
    for name in options.names:
        if name not in MOVIES:
            parser.error(f"there is no movie {name}")
    os.makedirs(WORK, exist_ok=True)
    for name in options.names or MOVIES:
        movie = Movie(name, options.only_try)
        try:
            MOVIES[name](movie)
        finally:
            movie.close()
        movie.save()


if __name__ == "__main__":
    main()
