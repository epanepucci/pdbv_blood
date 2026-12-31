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


MOVIES = {"overview": overview}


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
        shutil.rmtree(os.path.join(home, "config"), ignore_errors=True)
        shutil.rmtree(os.path.join(home, "data"), ignore_errors=True)
        for kind in ("config", "data", "cache"):
            env[f"XDG_{kind.upper()}_HOME"] = os.path.join(home, kind)
            # Without this folder it would be a first run, which opens the help.
            os.makedirs(os.path.join(home, kind, "pdbv"), exist_ok=True)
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

    def click(self, x, y):
        self.move(x, y)
        self.pause(0.1)
        self.pointer.button(1, True)
        self.pause(0.06)
        self.pointer.button(1, False)
        self.pause(0.3)

    def drag(self, x, y, seconds):
        self.pointer.button(1, True)
        self.move(x, y, seconds)
        self.pointer.button(1, False)
        self.pause(0.15)

    def wheel(self, x, y, notches):
        """Zooms in, or out when it is negative."""
        self.move(x, y, 0)
        for _ in range(abs(notches)):
            self.pointer.button(4 if notches > 0 else 5, True)
            self.pointer.button(4 if notches > 0 else 5, False)
            self.pause(0.05)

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
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", self.raw, "-vf", "fps=1,scale=800:-1,tile=3x5",
                            "-frames:v", "1", out], check=True)
        else:
            out = os.path.join(ROOT, "movies", self.name + ".webp")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", self.raw, "-c:v", "libwebp_anim", "-quality", "70",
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
