# CleanWin

A bilingual (English/Persian) Windows utility for reviewing and removing selected Windows AppX packages.

[English](#english) · [فارسی](#فارسی) · [Latest release](https://github.com/hooman2007/cleanwin/releases)

## English

### What CleanWin does

CleanWin provides a graphical way to review a curated list of built-in Windows apps and remove matching AppX packages. It is built with Python and PyQt5.

CleanWin manages AppX packages only. It does not uninstall traditional Win32 desktop applications.

### Important: removal scope

Removing apps requires administrator privileges. Before removal, CleanWin searches for exact configured package identities, shows the package matches, and asks for confirmation.

- Installed packages are removed for all user accounts on the computer.
- Provisioned packages are removed from the running Windows image, so they will not be installed for newly created accounts.
- Provisioned-package removal does not itself remove an app from existing accounts.
- Package names vary between Windows editions and versions. If no exact match is found, CleanWin reports that nothing was removed.

Review the package list before confirming. Removing Windows packages may affect other users or system features.

### Features

- 28 curated app entries with icons and English/Persian descriptions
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
py -m pip install PyQt5==5.15.10
py cleanwin.py
```

The interface can be opened normally. Run CleanWin as administrator when you want to remove packages.

### Download the published release

Download [CleanWin_v1.0.1.zip](https://github.com/hooman2007/cleanwin/releases/tag/v1.0.1), extract it, then run `CleanWinApp.exe` as administrator to remove packages.

> **Release note:** The published v1.0.1 executable predates the latest source changes on the `main` branch. It does not include the current package-preview and removal safeguards. Do not use that binary for package removal; build from the current source or wait for a new release.

### Build an executable from the current source

```powershell
py -m pip install PyInstaller
py -m PyInstaller --noconfirm --onefile --windowed --icon "icons/default.png" --add-data "icons;icons" --version-file "Version.txt" --name "CleanWinApp" cleanwin.py
```

The executable is created at `dist/CleanWinApp.exe`.

### Repository structure

```text
cleanwin.py              Application source
Version.txt              Windows executable version metadata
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

CleanWin یک برنامهٔ ویندوزی با رابط فارسی و انگلیسی است که بسته‌های AppX مربوط به تعدادی از برنامه‌های داخلی ویندوز را پیدا می‌کند و امکان حذف آن‌ها را می‌دهد. برنامه با Python و PyQt5 ساخته شده است. برنامه‌های دسکتاپ معمولی Win32 را حذف نمی‌کند.

### نکات مهم پیش از حذف

- حذف بسته‌ها به اجرای برنامه با دسترسی مدیر نیاز دارد.
- پیش از حذف، نام دقیق بسته‌های پیدا‌شده نمایش داده می‌شود و تأیید کاربر گرفته می‌شود.
- بسته‌های نصب‌شده برای همهٔ حساب‌های کاربری رایانه حذف می‌شوند.
- بسته‌های Provisioned از تصویر فعال ویندوز حذف می‌شوند تا برای حساب‌های جدید نصب نشوند؛ این کار به‌تنهایی برنامه را از حساب‌های موجود حذف نمی‌کند.
- نام بسته‌ها در نسخه‌های مختلف ویندوز ممکن است فرق کند. اگر تطبیق دقیق پیدا نشود، برنامه اعلام می‌کند چیزی حذف نشده است.

فهرست بسته‌ها را پیش از تأیید بررسی کنید؛ حذف بعضی برنامه‌های ویندوز ممکن است روی کاربران دیگر یا قابلیت‌های سیستم اثر بگذارد.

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
