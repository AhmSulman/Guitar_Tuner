# Microsoft Store release: design (approved 2026-12-25)

**Why:** ship the existing Windows app through the Microsoft Store while Google Play reviews the Android app.

**Approaches**
- **MSIX with bundled Python (picked).** PyInstaller one-folder build packed by MakeAppx. The Store signs it for free.
- EXE/MSI installer. Rejected: needs a paid signing certificate and our own hosting.

**Goals**
- x64 MSIX, Windows 10 2004 (19041) or later, version 1.0.4.0.
- Settings move to the user's app data folder on Windows only. Android path unchanged.
- Portrait window with a minimum size and a proper icon.
- Capabilities: `microphone` and `runFullTrust` only.
- One-command build. Identity comes from a file, so placeholders swap out without code edits.
- Tested as an installed package, plus the Windows App Certification Kit.
- Store listing, privacy wording draft, Windows screenshots, Partner Center guide.

**Non-goals:** pitch changes, new features, ARM64/x86 packages, submitting on the user's behalf.

**Constraints**
- Work stays on `windows-store`; nothing merges to `main` until the user says so.
- No change to the Android build, version, tags, Play listing, or the live `docs/privacy-policy.html`
  while Google's review runs. Windows privacy wording is a separate draft.
- Do not claim Windows blocks network access; that is only true of the Android build.

**Builder's call:** window dimensions, PyInstaller excludes, file layout under `windows/`.
