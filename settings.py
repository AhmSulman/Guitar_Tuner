"""Simple JSON cache — app cycle count and the last tuning set.

On Windows it lives in %LOCALAPPDATA%\\GuitarTuner, because a Microsoft Store
install is read-only. Everywhere else it sits next to main.py. Treat it as a
cache, not a store of record: p4a re-extracts the app directory on update, so it
can legitimately vanish.

Every operation is total — a missing, corrupt, or read-only file falls back to
defaults rather than stopping the app from starting.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone


def _default_cache_path(platform: str, env) -> str:
    if platform == 'win32' and env.get('LOCALAPPDATA'):
        folder = os.path.join(env['LOCALAPPDATA'], 'GuitarTuner')
    else:
        folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder, 'tuner_cache.json')


CACHE_PATH = _default_cache_path(sys.platform, os.environ)

DEFAULTS: dict = {
    'tuning': 'Standard',
    'selected_string': -1,
    'launches': 0,
    'last_opened': '',
}


def load() -> dict:
    data = dict(DEFAULTS)
    try:
        with open(CACHE_PATH, encoding='utf-8') as fh:
            saved = json.load(fh)
        if isinstance(saved, dict):
            for key, default in DEFAULTS.items():
                if key not in saved:
                    continue
                try:
                    # Coerce to the default's type here so no caller has to guard
                    # against a hand-edited file holding the wrong kind of value.
                    data[key] = type(default)(saved[key])
                except (TypeError, ValueError):
                    pass        # wrong type on disk — keep the default
    except Exception:
        pass                # missing / corrupt / unreadable — defaults are fine
    return data


def save(**kw) -> dict:
    data = load()
    data.update({k: v for k, v in kw.items() if k in DEFAULTS})
    try:
        folder = os.path.dirname(CACHE_PATH)
        if not os.path.isdir(folder):
            os.mkdir(folder)        # first run on Windows
        with open(CACHE_PATH, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, indent=2)
    except Exception:
        pass                # read-only location — running cacheless is fine
    return data


def bump_launch() -> dict:
    """Count this run and stamp it. Returns the restored values."""
    data = load()
    data['launches'] += 1       # load() guarantees this is an int
    data['last_opened'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    return save(**data)
