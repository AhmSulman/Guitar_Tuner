# Windows wording for the privacy policy (draft)

`docs/privacy-policy.html` covers both platforms but describes some things only as they work on
Android. **Apply these edits after Google's review clears and before submitting to Microsoft**, and
update the effective date.

**The microphone: add after the Android sentence**
> On Windows, microphone access is controlled in Settings > Privacy & security > Microphone, and you
> can turn it off there at any time.

**No network access: add at the end**
> Windows does not offer desktop apps the same operating-system block. The Windows version contains no
> code that opens a network connection, and you can check this in the public source code.

**What is stored on your device: add after the table**
> On Windows the file is kept in your user profile under `AppData\Local`, in storage that belongs to
> the app. Uninstalling the app removes it.

**No third parties: replace the runtime components sentence**
> Its runtime components are the Kivy framework, the NumPy numerical library and, on Windows, the
> PortAudio library that reads the microphone. All of them run entirely on your device.
