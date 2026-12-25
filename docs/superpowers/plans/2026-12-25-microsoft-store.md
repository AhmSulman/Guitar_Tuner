# Microsoft Store Release Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Execution: native, in-session (user said go ahead on 2026-12-25).

**Goal:** An installable, certification-checked MSIX of the existing app, plus everything needed for the Store listing.
**Architecture:** PyInstaller one-folder build, staged with a generated manifest and icons, packed by MakeAppx.
**Tech Stack:** Python 3.12, Kivy 2.3.1, PyInstaller, Pillow, Windows SDK 10.0.26100.
**Spec:** docs/superpowers/specs/2026-12-25-microsoft-store-design.md

## Global Constraints
- Branch `windows-store` only. Never edit `buildozer.spec`, `docs/privacy-policy.html` or `store/listing.md`.
- x64, MinVersion 10.0.19041.0, package version 1.0.4.0, capabilities `microphone` + `runFullTrust` only.
- Every change to shared code must leave Android behaviour identical.

## Review Focus
- Read-only install folder: tuning still survives a restart (Tasks 1, 3).
- No usable OpenGL (VM, remote desktop): window still renders (Task 3, ANGLE backend).
- Mic missing or blocked: clear message, no crash (Task 3).
- High-DPI display: window fits on screen and stays portrait (Task 2).
- Placeholder identity: the build says plainly that the package cannot be uploaded (Task 3).

### Task 1: Settings location
Files: `settings.py`, `test_tuner.py`
- [ ] Failing tests: `_default_cache_path('win32', {'LOCALAPPDATA': X}) == X/GuitarTuner/tuner_cache.json`;
      any other platform, or no LOCALAPPDATA, gives the path next to `settings.py`; `save()` creates the missing app folder.
- [ ] Implement `_default_cache_path(platform: str, env) -> str`; run `python -m unittest test_tuner`; commit.

### Task 2: Desktop window
Files: `main.py`
- [ ] Windows only: portrait default size, minimum size, no right-click touch dots, no F1 developer panel.
- [ ] Run and screenshot; commit.

### Task 3: Package
Files: `windows/{build.ps1,make_assets.py,guitar_tuner.spec,rthook.py,AppxManifest.template.xml,identity.json,requirements-build.txt}`, `.gitignore`
- [ ] `build.ps1` runs tests, PyInstaller, icons, manifest, MakeAppx; warns on placeholder identity.
- [ ] Install a test copy, launch, change tuning, restart, confirm it persisted. Run appcert.
- [ ] Commit.

### Task 4: Store material
Files: `windows/store/{listing.md,privacy-windows.md,GUIDE.md,screenshots/}`, `CLAUDE.md`
- [ ] Listing makes no claim that Windows blocks networking. Screenshots at least 1366x768 PNG of the Windows app.
- [ ] Step-by-step Partner Center guide; commit.
