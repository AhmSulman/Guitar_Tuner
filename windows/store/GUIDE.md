# Publishing to the Microsoft Store

You do the steps marked **You**. Nothing is submitted until you press the final button.

## 1. Open a developer account (You)
1. Go to <https://storedeveloper.microsoft.com> and choose **Get started for free**. There is no fee.
2. Choose the account type carefully: **it can't be changed later**.
   - *Individual* is for hobby or personal projects not related to your trade or business.
   - *Company* is for publishing in relation to your trade or business, freelancers included.
   - You declared yourself a **trader** on Google Play, so read those definitions before choosing.
3. Verify your identity with a government ID and a selfie.

## 2. Reserve the name (You)
1. Open <https://aka.ms/submitwindowsapp>, then **New product > MSIX or PWA app**.
2. Try `Guitar Tuner`. It is probably taken; `Guitar Tuner - 13 Tunings` is a good second choice.

## 3. Put your identity in the package
1. In Partner Center open **Product management > Product identity**.
2. Copy the values into `windows/identity.json`. Spelling, spaces and capitals must match exactly.

| Partner Center | identity.json |
|---|---|
| Package/Identity/Name | `name` |
| Package/Identity/Publisher (starts with `CN=`) | `publisher` |
| Package/Properties/PublisherDisplayName | `publisherDisplayName` |
| The name you reserved | `displayName` |

3. Build: `powershell -ExecutionPolicy Bypass -File windows\build.ps1`
4. The file to upload is `windows\out\GuitarTuner_1.0.5.0_x64.msix`. The build must finish **without**
   the placeholder warning. Never upload the file with `LOCAL-TEST` in its name.

## 4. Privacy policy
Partner Center accepts pasted text, so the Windows app has its own policy:
`windows/store/privacy-policy-text.txt`. The Google Play policy page is not used and need not change first.

## 5. Fill in the submission (You)
| Page | What to enter |
|---|---|
| Pricing and availability | All markets, **Free** |
| Properties | Category **Music**. Secondary **Utilities + tools**. Personal information: **Yes** (the microphone counts), then paste the policy text. Turn **off** OneDrive backup, or the policy is untrue. Microphone: minimum hardware |
| Age ratings | Answer the questionnaire: no violence, no user content, no purchases, no data sharing |
| Packages | Upload the `.msix`. Leave only **Windows 10/11 Desktop** ticked |
| Store listing | Copy from `windows/store/listing.md` |

### Submission options: why the app needs `runFullTrust`
```
This is a packaged Win32 desktop app (Python and Kivy). Desktop apps need runFullTrust to run from an MSIX package. The app does not ask for administrator rights, installs no drivers or services, and changes no system settings. It only reads the microphone and saves one small settings file in its own app data folder.
```

### Notes for certification
```
No account or internet connection is needed. The app needs a microphone.
To test: play or hum a steady note, or play a 110 Hz tone from a phone near the microphone. In Standard tuning it shows A2.
Without a microphone the app still opens and shows "Mic unavailable".
```

## 6. Submit (You)
Press **Submit for certification**. If it fails, send me the report.

## Later updates
Raise `version` in `buildozer.spec` (the Windows version follows it), rebuild, and create a new
submission. The Store rejects a version number that isn't higher than the last one.
