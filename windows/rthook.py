"""Runs before main.py in the packaged Windows app only."""
import os

_data = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'GuitarTuner')
os.makedirs(_data, exist_ok=True)

os.environ['KIVY_HOME'] = os.path.join(_data, 'kivy')
os.environ['KIVY_NO_CONFIG'] = '1'      # never read or write a Kivy config file
os.environ['KIVY_NO_FILELOG'] = '1'     # the privacy policy says one small file is stored
os.environ['KIVY_NO_CONSOLELOG'] = '1'  # a windowed exe has no console to write to
os.environ['KIVY_NO_ARGS'] = '1'
# Direct3D through ANGLE. Desktop OpenGL is missing on many VMs and remote sessions.
os.environ.setdefault('KIVY_GL_BACKEND', 'angle_sdl2')
