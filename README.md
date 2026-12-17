<p align="center">
  <img src="https://raw.githubusercontent.com/hooman2007/cleanwin/v2.0.3/icons/cleanwin.png" width="116" alt="CleanWin CW logo">
</p>

<h1 align="center">CleanWin</h1>

<p align="center">Review and manage installed Windows apps from one window.</p>

<p align="center">
  <a href="https://github.com/hooman2007/cleanwin/releases/latest"><strong>Download Latest Version (Windows x64)</strong></a> ·
  <a href="https://github.com/hooman2007/cleanwin/releases/latest">Release Notes</a> ·
  <a href="#get-started">User Guide</a>
</p>

<p align="center" dir="rtl">
  <a href="docs/README-fa.md">راهنمای فارسی</a>
</p>

## Get started

1. Download the Windows x64 ZIP under **Assets** from [GitHub Releases](https://github.com/hooman2007/cleanwin/releases/latest) and extract it.
2. Run `CleanWin.exe` on Windows 10 or 11 (64-bit). The packaged build includes its Python dependencies.
3. Open **Installed Apps**, search or filter the list, and select the apps you want to review.
4. Open **Preview** to inspect your selection. Use **Uninstall Selected** and confirm only after checking the exact selection and removal scope.

The file is **unsigned**. The ZIP includes `SHA256SUMS.txt` for the executable. To verify the ZIP itself, compare the result of the following command with the digest shown under **Assets** on the release page.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\CleanWin-2.0.3-Windows-x64.zip'
```

Replace the example ZIP filename with the filename of the version you downloaded. Use the digest from that release; hashes differ between versions.

## Try CleanWin and share feedback

Try the unsigned release in a Windows 10 or 11 x64 virtual machine. In **Installed Apps**, find a desktop app or a Microsoft Store app and open **Preview**. No uninstall is needed.

[Share your experience on GitHub](https://github.com/hooman2007/cleanwin/issues/new?title=%5BFeedback%5D%20): include your Windows and CleanWin versions, what you tried, and whether the preview made it clear what would be removed and for which accounts. Please leave out personal or company information.

## Features

### New in v2.0.3

- Select or deselect an app by clicking its table row.
- Resize table text with **A+** and **A−**; the preference is saved.
- Check for updates from **About** or the **View** menu.
- Download and install newer releases from GitHub after SHA-256 verification.

### Core features

- **Overview:** Counts for managed apps, Microsoft Store packages and desktop apps, plus shortcuts to common tasks.
- **Installed Apps:** Search by app or publisher, filter by app type, sort the list, and preview single or multiple selections. The table shows version, publisher, status, size and install date when available.
- **Built-in Apps:** Review recognized Windows packages and preview exact matches before removing them. **Safe Select** marks recognized removable built-in apps for review.
- **Startup, Cleanup and Tools:** Shortcuts to Windows Startup Apps, Storage, Disk Cleanup, Task Manager, Installed Apps settings and Windows Update.
- **Languages:** English, Persian, French and Spanish. Persian uses a right-to-left layout. Change the language from the drop-down at the top or in Settings.
- **Branding and fixes:** New CW icon, readable publisher names where Windows provides suitable metadata, and corrected handling of desktop uninstallers that take no arguments.

## Screenshots

Screenshots show v2.0.2 rendered with sample inventory. The app reads your installed software when opened.

| Installed Apps | Overview |
| --- | --- |
| ![Installed Apps in CleanWin 2.0.2](docs/installed-apps-2.0.2.png) | ![Overview in CleanWin 2.0.2](docs/overview-2.0.2.png) |

## What removal affects

| Action | Scope |
| --- | --- |
| AppX / Microsoft Store, current-account scope | Removes the app from the current Windows account. This is the default setting and the scope used for Store apps in a multi-app uninstall. |
| AppX, all-accounts scope, including the Built-in Apps removal flow | Requires administrator access. The exact installed and provisioned package matches are shown before confirmation. Removing a provisioned package can also affect newly created accounts. |
| Desktop app (Win32/MSI) | Launches the registered Windows or vendor uninstaller. Computer-wide installs may prompt for elevation. Follow the uninstaller's prompts. |
| Cleanup shortcuts | Open Windows tools, which provide their own review and confirmation controls. |

Windows frameworks and protected system packages are filtered out of the Store inventory. CleanWin does not force-delete leftover program folders or registry keys.

## Frequently asked questions

**Why are some values shown as a dash?** Windows or the installer may not provide a usable publisher, install date or size. The reported total size sums the available installer estimates and is not a measurement of disk space you will recover.

**Why did a desktop app stay installed?** Its uninstaller may require input or a restart. Refresh the list after it finishes. If CleanWin cannot run the registered command, try uninstalling from Windows **Settings → Apps**.

**Where can I report a bug?** Include your Windows version, CleanWin version, language, app type, steps to reproduce, and any visible error. [Open a GitHub issue](https://github.com/hooman2007/cleanwin/issues/new)

## Build v2.0.3 from source

The tag points to the exact source used for the published build. The commands below require Git, Windows x64 and Python 3.13. The Windows build uses PyQt5 5.15.10 and PyInstaller.

```powershell
git clone --branch v2.0.3 https://github.com/hooman2007/cleanwin.git
Set-Location cleanwin
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe cleanwin.py
```

To produce the Windows executable in `dist\CleanWin.exe`:

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.14.2
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name CleanWin --add-data "icons;icons" --icon icons/cleanwin.ico --version-file Version.txt cleanwin.py
```

| Path in the release tag | Role |
| --- | --- |
| `cleanwin.py` | Main window, inventory, selection and removal flows |
| `desktop_apps.py` | Windows inventory and uninstaller integrations |
| `updater.py` | Update checks, download and verification |
| `cleanwin_translations.py` | French and Spanish interface strings |
| `concept_b_icons.py` and `icons/` | Interface icons and CleanWin branding |
| `requirements.txt` and `Version.txt` | Python dependency and executable version metadata |

## License and author

CleanWin source is published under the [MIT License](LICENSE). Dependencies have their own licenses. Developed by **Hooman Moezzi Azimi**. [Project website](https://hoomanmoezzi.ir)
