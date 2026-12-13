# CleanWin

CleanWin 2.0.1 is a bilingual Windows utility for managing built-in AppX packages and installed desktop applications.

[English](#english) · [فارسی](#فارسی) · [Latest release](https://github.com/hooman2007/cleanwin/releases)

## English

### What CleanWin does

CleanWin provides a graphical way to review and remove built-in Windows AppX packages and traditional desktop applications (Win32/MSI). It is built with Python and PyQt5. Desktop applications are removed through their registered Windows or vendor uninstaller; CleanWin does not delete program folders or registry keys.

### Important: removal scope

Built-in AppX removal requires administrator privileges. CleanWin previews exact package matches and asks for confirmation before removal.

- AppX removal defaults to the current account. The selected app can optionally be removed for all accounts and from the active Windows image, so it will not be installed for new profiles; this requires administrator access and an exact-match preview.
- Windows frameworks and protected system packages are excluded from the installed AppX inventory.
- Traditional desktop apps are listed from the current user's and computer-wide Windows uninstall registry entries. CleanWin runs the registered uninstaller and may request administrator approval for computer-wide apps.
- Some desktop uninstallers need interactive steps or cannot be safely parsed. CleanWin reports those cases and directs the user to Windows Settings.
- CleanWin does not force-delete leftover files or registry entries. Use each application's uninstaller and review its prompts.

Review the package list before confirming. Removing Windows packages may affect other users or system features.

### Features

- A single, searchable inventory for installed AppX and traditional desktop applications
- App type and install scope shown in the same table
- Current-account AppX removal by default, with an explicit all-accounts option
- English and Persian interface with right-to-left layout support
- Search by app name or description in either language
- Preview of the exact package matches before removal
- Per-package success and error reporting
- Background package processing so the interface remains responsive

### Screenshots

> The screenshots below need an update for the unified 2.0.1 interface.

**Main window**

![CleanWin main window](screenshots/main_window.png)

**About dialog**

![CleanWin about dialog](screenshots/about_dialog.png)

### Requirements

- Windows 10 or Windows 11, 64-bit
- Python 3.13 or newer for development
- PyQt5 5.15.10

### Run from source

```powershell
git clone https://github.com/hooman2007/cleanwin.git
cd cleanwin
py -m pip install -r requirements.txt
py cleanwin.py
```

The interface can be opened normally. Run CleanWin as administrator to use the curated all-user AppX removal flow. Current-account AppX removals do not require administrator access; computer-wide desktop uninstallers may request approval through Windows UAC.

### Download the published release

Download [CleanWin-v2.0.1-Windows-x64.zip](https://github.com/hooman2007/cleanwin/releases/tag/v2.0.1), extract it, and run CleanWinApp.exe. The v1.0.1 binary is obsolete and should not be used for package removal.

### Build an executable from the current source

```powershell
py -m pip install PyInstaller
py -m PyInstaller --noconfirm --onefile --windowed --icon "icons/default.png" --add-data "icons;icons" --version-file "Version.txt" --name "CleanWinApp" cleanwin.py
```

The executable is created at `dist/CleanWinApp.exe`.

### Repository structure

```text
cleanwin.py              Main application source
desktop_apps.py          Desktop app inventory and uninstall dialog
Version.txt              Windows executable version metadata
requirements.txt         Pinned Python dependencies
icons/                   App and interface icons
screenshots/             README screenshots
README.md                Project documentation
LICENSE                  MIT license
```

### Contributing

Issues and pull requests are welcome. For a change, include a short description of the behavior changed and the Windows/Python versions you used.

### License

This project is released under the [MIT License](LICENSE).

## فارسی

### معرفی

CleanWin یک ابزار فارسی و انگلیسی برای حذف برنامه‌های داخلی ویندوز (AppX) و برنامه‌های دسکتاپ معمولی (Win32/MSI) است. برنامه‌های دسکتاپ با حذف‌کنندهٔ رسمی خودشان حذف می‌شوند؛ CleanWin پوشه‌ها یا کلیدهای رجیستری باقی‌مانده را به‌زور پاک نمی‌کند.

### نکات مهم پیش از حذف

- همهٔ برنامه‌های AppX و دسکتاپ در یک فهرست جستجوپذیر نمایش داده می‌شوند؛ نوع برنامه و محدودهٔ نصب هم در همان صفحه دیده می‌شود.
- حذف AppX به‌طور پیش‌فرض فقط برای حساب فعلی است. گزینهٔ حذف از همهٔ حساب‌ها و پروفایل‌های جدید جداگانه انتخاب می‌شود، به دسترسی مدیر نیاز دارد و پیش از اجرا بسته‌های دقیق را نمایش می‌دهد.
- چارچوب‌های ویندوز و بسته‌های سیستمی محافظت‌شده از فهرست AppX کنار گذاشته می‌شوند.
- برنامه‌های دسکتاپ با حذف‌کنندهٔ رسمی خودشان حذف می‌شوند؛ بعضی حذف‌کننده‌ها نیاز به مراحل دستی در تنظیمات ویندوز دارند.
- CleanWin فایل‌ها و کلیدهای رجیستری باقی‌مانده را به‌زور حذف نمی‌کند.

فهرست بسته‌ها را پیش از تأیید بررسی کنید؛ حذف بعضی برنامه‌های ویندوز ممکن است روی کاربران دیگر یا قابلیت‌های سیستم اثر بگذارد.

### مدیریت برنامه‌های دسکتاپ

همهٔ برنامه‌های AppX و دسکتاپ در همان پنجرهٔ اصلی فهرست می‌شوند. می‌توانید جستجو کنید، نوع برنامه را فیلتر کنید و برنامه را همان‌جا انتخاب و حذف کنید. محدودهٔ حذف AppX هنگام انتخاب برنامه در همین صفحه مشخص می‌شود؛ حذف برنامه‌های دسکتاپ با حذف‌کنندهٔ ثبت‌شدهٔ خودشان انجام می‌شود.

### اجرا از سورس

```powershell
git clone https://github.com/hooman2007/cleanwin.git
cd cleanwin
py -m pip install -r requirements.txt
py cleanwin.py
```

برای حذف AppX از همهٔ حساب‌ها در پنجرهٔ اصلی، CleanWin را با دسترسی مدیر اجرا کنید. حذف AppX از حساب فعلی به دسترسی مدیر نیاز ندارد؛ حذف‌کنندهٔ بعضی برنامه‌های دسکتاپ ممکن است درخواست UAC نمایش دهد.

### نسخهٔ منتشرشده

فایل [CleanWin-v2.0.1-Windows-x64.zip](https://github.com/hooman2007/cleanwin/releases/tag/v2.0.1) را دریافت و از حالت فشرده خارج کنید، سپس CleanWinApp.exe را اجرا کنید. فایل اجرایی v1.0.1 قدیمی است و برای حذف برنامه‌ها مناسب نیست.

### مجوز

این پروژه تحت مجوز [MIT](LICENSE) منتشر شده است.
