# PyInstaller spec for the Microsoft Store build. Run through build.ps1.
import os

from kivy.tools.packaging.pyinstaller_hooks import get_deps_minimal
from kivy_deps import angle, sdl2

ROOT = os.path.dirname(SPECPATH)
OUT = os.path.join(SPECPATH, 'out')

deps = get_deps_minimal(video=None, audio=None, camera=None, spelling=None,
                        window='sdl2', text='sdl2', image='sdl2')
deps['excludes'] = deps.get('excludes', []) + [
    'tkinter', 'PIL', 'requests', 'urllib3', 'certifi', 'docutils', 'pygments',
    'unittest', 'pytest', 'win32com', 'pythoncom',
]

a = Analysis(
    [os.path.join(ROOT, 'main.py')],
    pathex=[ROOT],
    binaries=deps.get('binaries', []),
    datas=[(os.path.join(ROOT, 'icon.png'), '.')],
    hiddenimports=deps.get('hiddenimports', []),
    excludes=deps['excludes'],
    runtime_hooks=[os.path.join(SPECPATH, 'rthook.py')],
)
# sounddevice ships PortAudio for every architecture; keep plain x64.
a.binaries = [b for b in a.binaries
              if 'libportaudio' not in b[0] or b[0].endswith('libportaudio64bit.dll')]
a.datas = [d for d in a.datas
           if 'libportaudio' not in d[0] or d[0].endswith('libportaudio64bit.dll')]

exe = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name='GuitarTuner',
          console=False, upx=False, icon=os.path.join(OUT, 'app.ico'),
          version=os.path.join(OUT, 'version_info.txt'),
          manifest=os.path.join(SPECPATH, 'GuitarTuner.exe.manifest'))
COLLECT(exe, a.binaries, a.datas,
        *[Tree(p) for p in sdl2.dep_bins + angle.dep_bins],
        upx=False, name='GuitarTuner')
