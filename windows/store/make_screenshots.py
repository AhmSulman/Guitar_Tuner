"""Capture 1920x1080 Store screenshots from the real app.

Usage: windows\\.venv\\Scripts\\python.exe windows\\store\\make_screenshots.py
Synthetic string notes go through the app's own pitch detection, so every reading
shown is one the app computed. No microphone is used.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.update(KIVY_NO_CONFIG='1', KIVY_NO_FILELOG='1', KIVY_NO_ARGS='1',
                  KIVY_GL_BACKEND='glew')     # Kivy cannot read frames back through ANGLE

import numpy as np
from PIL import Image

import settings
settings.CACHE_PATH = os.path.join(tempfile.mkdtemp(), 'tuner_cache.json')

import main
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import Metrics
from tunings import get_string_freqs

RATE = 44100
# file, tuning, string index (0 = lowest), cents off, dropdown open
SHOTS = [
    ('01-in-tune.png', 'Standard', 1, 0.4, False),
    ('02-flat.png', 'Drop C#', 0, -31, False),
    ('03-sharp.png', 'Drop C', 2, 14, False),
    ('04-nearly-there.png', 'DADGAD', 4, -6, False),
    ('05-thirteen-tunings.png', 'Standard', 1, 0.4, True),
]


class SilentInput:
    device_name, actual_rate, is_bluetooth = 'Microphone', RATE, False

    def __init__(self, on_audio_ready):
        pass

    def start(self):
        return True

    def stop(self):
        pass


def pluck(freq):
    t = np.arange(int(RATE * 0.75)) / RATE
    return 0.09 * sum(np.sin(2 * np.pi * freq * n * t) / n for n in (1, 2, 3))


def run(app, queue):
    if not queue:
        app.stop()
        return
    name, tuning, string, cents, dropdown = queue[0]
    root = app._root
    app._freq_hist.clear()
    root.apply_tuning(tuning)
    samples = pluck(get_string_freqs(tuning)[string] * 2 ** (cents / 1200))
    for _ in range(main.FREQ_HISTORY):
        app._on_raw_audio(samples)
    if dropdown:
        root.spinner.is_open = True

    def capture(*_):
        # Read the frame before it is presented; its contents are undefined afterwards.
        Window.unbind(on_flip=capture)
        path = Window.screenshot(name=os.path.join(tempfile.mkdtemp(), 'shot.png'))
        image = Image.open(path).convert('RGB')
        if image.size != (1920, 1080):
            raise SystemExit(f'{name}: captured {image.size}, expected 1920x1080; not saved')
        image.save(os.path.join(HERE, 'screenshots', name))
        print(name, root.gauge.note_name, round(root.gauge.cents, 1), root.status_lbl.text.encode('ascii', 'replace'))
        root.spinner.is_open = False
        Clock.schedule_once(lambda _dt: run(app, queue[1:]), 0.5)

    def arm(_dt):
        Window.bind(on_flip=capture)
        Window.canvas.ask_update()

    Clock.schedule_once(arm, 2.5)           # let the needle settle


def ignore_touch(_window, touch):
    print('ignored click at', touch.pos, touch.device)
    return True                 # a stray click must not change the shot


main.AudioInput = SilentInput
Window.bind(on_touch_down=ignore_touch)
Metrics.fontscale       # Kivy leaves this at -1 (invisible text) until it is first read
Window.borderless = True
Window.size = (1920 / Metrics.density, 1080 / Metrics.density)
Window.left = Window.top = 0
app = main.GuitarTunerApp()
Clock.schedule_once(lambda _dt: run(app, SHOTS), 2)
app.run()
