"""Generate the exe icon, package tiles and exe version info. Usage: make_assets.py VERSION OUT"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

version, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
src = Image.open(os.path.join(here, '..', 'Guitar_Tuner_AppIcon.png')).convert('RGBA')
# The cut-out has ragged coloured pixels outside the metal rim: mask them off,
# keeping the headstock that pokes above it.
mask = Image.new('L', src.size, 0)
draw = ImageDraw.Draw(mask)
draw.rounded_rectangle((36, 46, 1216, 1176), radius=190, fill=255)
draw.polygon([(452, 72), (627, 24), (802, 72), (802, 90), (452, 90)], fill=255)
src.putalpha(ImageChops.multiply(src.getchannel('A'), mask))
src = src.crop((26, 10, 1226, 1210))

assets = os.path.join(out, 'Assets')
os.makedirs(assets, exist_ok=True)


def save(name, size):
    src.resize((size, size), Image.LANCZOS).save(os.path.join(assets, name))


for base, px in (('Square44x44Logo', 44), ('Square150x150Logo', 150), ('StoreLogo', 50)):
    # A 400% medium tile exceeds the Store's 200 KB image limit.
    for scale in (100, 125, 150, 200) + ((400,) if px < 100 else ()):
        save(f'{base}.scale-{scale}.png', round(px * scale / 100))
for px in (16, 24, 32, 48, 256):
    save(f'Square44x44Logo.targetsize-{px}.png', px)
    save(f'Square44x44Logo.targetsize-{px}_altform-unplated.png', px)
    save(f'Square44x44Logo.targetsize-{px}_altform-lightunplated.png', px)

src.save(os.path.join(out, 'app.ico'),
         sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
src.resize((300, 300), Image.LANCZOS).save(os.path.join(out, 'store-logo-300.png'))

nums = tuple(int(n) for n in version.split('.'))
with open(os.path.join(out, 'version_info.txt'), 'w', encoding='utf-8') as fh:
    fh.write(f'''VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}),
  kids=[StringFileInfo([StringTable('040904B0', [
    StringStruct('CompanyName', 'Ahmed Salman'),
    StringStruct('FileDescription', 'Guitar Tuner'),
    StringStruct('FileVersion', '{version}'),
    StringStruct('ProductName', 'Guitar Tuner'),
    StringStruct('ProductVersion', '{version}')])]),
  VarFileInfo([VarStruct('Translation', [1033, 1200])])])
''')
