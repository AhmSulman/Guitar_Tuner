"""Make Buildozer ignore preview Android build-tools.

Buildozer installs the newest build-tools sdkmanager lists, previews included, and
normalises "38.0.0-rc2" to "38.0.0rc2", which sdkmanager cannot find. The build then
stops with "Aidl not found". Fails loudly if Buildozer's code no longer matches.

Usage: python patch-buildozer.py [path/to/buildozer/targets/android.py]
"""
import importlib.util
import os
import sys

OLD = "            build_tools_versions.append(parse(version))\n"
NEW = ("            if not parse(version).is_prerelease:\n"
       "                build_tools_versions.append(parse(version))\n")

if len(sys.argv) > 1:
    path = sys.argv[1]
else:
    package = importlib.util.find_spec('buildozer').submodule_search_locations[0]
    path = os.path.join(package, 'targets', 'android.py')

with open(path, encoding='utf-8') as fh:
    source = fh.read()
if NEW in source:
    print('already patched:', path)
elif source.count(OLD) == 1:
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(source.replace(OLD, NEW))
    print('patched:', path)
else:
    sys.exit(f'{path}: build-tools code not recognised; update patch-buildozer.py')
