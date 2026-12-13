# CleanWin

A bilingual (English/Persian) Windows utility for managing built-in AppX packages and installed desktop applications.

[English](#english) · [فارسی](#فارسی) · [Latest release](https://github.com/hooman2007/cleanwin/releases)

## English

### What CleanWin does

CleanWin provides a graphical way to review and remove built-in Windows AppX packages and traditional desktop applications (Win32/MSI). It is built with Python and PyQt5. Desktop applications are removed through their registered Windows or vendor uninstaller; CleanWin does not delete program folders or registry keys.

### Important: removal scope

Built-in AppX removal requires administrator privileges. CleanWin previews exact package matches and asks for confirmation before removal.

- AppX packages selected in the main window are removed for all user accounts; matching provisioned packages are also removed from the running Windows image so they will not be installed for newly created accounts.
- The full installed AppX list can be searched and removed from the current account only; Windows frameworks and protected system packages are hidden from that list.
- Traditional desktop apps are listed from the current user's and computer-wide Windows uninstall registry entries. CleanWin runs the registered uninstaller and may request administrator approval for computer-wide apps.
- Some desktop uninstallers need interactive steps or cannot be safely parsed. CleanWin reports those cases and directs the user to Windows Settings.
- CleanWin does not force-delete leftover files or registry entries. Use each application's uninstaller and review its prompts.

Review the package list before confirming. Removing Windows packages may affect other users or system features.

### Features

- 28 curated built-in AppX entries with icons and English/Persian descriptions
- Searchable inventory of installed AppX packages for the current account
- Searchable inventory of traditional desktop applications with version, publisher, and install scope
- English and Persian interface with right-to-left layout support
- Search by app name or description in either language
- Preview of the exact package matches before removal
- Per-package success and error reporting
- Background package processing so the interface remains responsive

### Screenshots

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

The interface can be opened normally. Run CleanWin as administrator when you want to remove packages.

### Download the published release

Download [CleanWin_v1.0.1.zip](https://github.com/hooman2007/cleanwin/releases/tag/v1.0.1), extract it, then run `CleanWinApp.exe` as administrator to remove packages.

> **Release note:** The published v1.0.1 executable predates the latest source changes on the `main` branch. It does not include the current package-preview safeguards or the new desktop and current-account AppX inventory features. Do not use that binary for package removal; build from the current source or wait for a new release.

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

- حذف AppX داخلی به دسترسی مدیر نیاز دارد؛ نام دقیق بسته‌های پیدا‌شده پیش از حذف نمایش داده می‌شود و تأیید گرفته می‌شود.
- بسته‌های انتخاب‌شده در پنجرهٔ اصلی از همهٔ حساب‌های فعلی حذف می‌شوند؛ بسته‌های Provisioned نیز از تصویر فعال ویندوز برداشته می‌شوند تا برای حساب‌های جدید نصب نشوند.
- برنامه‌های دسکتاپ از فهرست حذف ویندوز خوانده می‌شوند و با حذف‌کنندهٔ رسمی خودشان حذف می‌شوند. برای نصب‌های سراسری ممکن است تأیید دسترسی مدیر لازم باشد.
- بعضی حذف‌کننده‌ها مراحل تعاملی دارند یا فرمانشان قابل اجرای امن نیست؛ در این حالت از تنظیمات ویندوز استفاده کنید.
- CleanWin فایل‌ها و کلیدهای رجیستری باقی‌مانده را به‌زور حذف نمی‌کند.

فهرست بسته‌ها را پیش از تأیید بررسی کنید؛ حذف بعضی برنامه‌های ویندوز ممکن است روی کاربران دیگر یا قابلیت‌های سیستم اثر بگذارد.

### مدیریت برنامه‌های دسکتاپ

در پنجرهٔ اصلی گزینهٔ «مدیریت برنامه‌های دسکتاپ» را بزنید. گزینهٔ «مدیریت همهٔ بسته‌های AppX» فهرست بسته‌های قابل‌حذف حساب فعلی را نشان می‌دهد؛ بسته‌های سیستمی و چارچوب‌های ضروری از آن فهرست کنار گذاشته می‌شوند. این بخش روی حساب‌های دیگر یا بسته‌های Provisioned اثری ندارد.

فهرست برنامه‌های دسکتاپ شامل نام، نسخه، ناشر و محدودهٔ نصب برنامه‌های ثبت‌شده در ویندوز است. برنامهٔ انتخابی فقط پس از تأیید با حذف‌کنندهٔ خودش اجرا می‌شود؛ برای نصب‌های سراسری ممکن است پنجرهٔ تأیید مدیر ویندوز باز شود.

### اجرا از سورس

```powershell
git clone https://github.com/hooman2007/cleanwin.git
cd cleanwin
py -m pip install PyQt5==5.15.10
py cleanwin.py
```

برای حذف بسته‌ها، CleanWin را با دسترسی مدیر اجرا کنید.

### نسخهٔ منتشرشده

فایل [CleanWin_v1.0.1.zip](https://github.com/hooman2007/cleanwin/releases/tag/v1.0.1) شامل نسخهٔ اجرایی قدیمی است و اصلاحات ایمنی فعلی شاخهٔ `main` را ندارد. فعلاً برای حذف برنامه‌ها از آن فایل استفاده نکنید؛ از سورس فعلی خروجی بسازید یا منتظر انتشار نسخهٔ جدید بمانید.

### مجوز

این پروژه تحت مجوز [MIT](LICENSE) منتشر شده است.
