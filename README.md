<p align="center">
  <img src="https://raw.githubusercontent.com/hooman2007/cleanwin/v2.0.2/icons/cleanwin.png" width="116" alt="CleanWin CW logo">
</p>

<h1 align="center">CleanWin</h1>

<p align="center">Review and manage installed Windows apps from one window.</p>

<p align="center">
  <a href="https://github.com/hooman2007/cleanwin/releases/download/v2.0.2/CleanWin-2.0.2-Windows-x64.zip"><strong>Download v2.0.2 for Windows x64</strong></a> ·
  <a href="https://github.com/hooman2007/cleanwin/releases/tag/v2.0.2">Release notes</a> ·
  <a href="#persian">راهنمای فارسی</a> ·
  <a href="docs/it-admin-guide-fa.md">راهنمای مدیران IT</a>
</p>

## Get started

1. Download the ZIP from [GitHub Releases](https://github.com/hooman2007/cleanwin/releases/tag/v2.0.2) and extract it.
2. Run `CleanWin.exe` on Windows 10 or 11 (64-bit). The packaged build includes its Python dependencies.
3. Open **Installed Apps**, search or filter the list, and select the apps you want to review.
4. Open **Preview** to inspect your selection. Use **Uninstall Selected** and confirm only after checking the exact selection and removal scope.

The file is **unsigned**. The ZIP includes `SHA256SUMS.txt` for the executable. To verify the ZIP itself, compare the result of the following command with the digest shown under **Assets** on the release page.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\CleanWin-2.0.2-Windows-x64.zip'
```

SHA-256 for the v2.0.2 Windows ZIP: `09025ca60f18f8b05355217da8bcb8ffab233913f5d0faddd5ad89ffe6f1bde1`.

## Try CleanWin and share feedback

Try the unsigned release in a Windows 10 or 11 x64 virtual machine. In **Installed Apps**, find a desktop app or a Microsoft Store app and open **Preview**. No uninstall is needed.

[Share your experience on GitHub](https://github.com/hooman2007/cleanwin/issues/new?title=%5BFeedback%5D%20): include your Windows and CleanWin versions, what you tried, and whether the preview made it clear what would be removed and for which accounts. Please leave out personal or company information.

## What’s in v2.0.2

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

## Build v2.0.2 from source

The tag points to the exact source used for the published build. The commands below require Git, Windows x64 and Python 3.13. The Windows build uses PyQt5 5.15.10 and PyInstaller.

```powershell
git clone --branch v2.0.2 https://github.com/hooman2007/cleanwin.git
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
| `cleanwin_translations.py` | French and Spanish interface strings |
| `concept_b_icons.py` and `icons/` | Interface icons and CleanWin branding |
| `requirements.txt` and `Version.txt` | Python dependency and executable version metadata |

<a id="persian"></a>

## راهنمای فارسی

<div dir="rtl">

<strong>CleanWin ۲.۰.۲</strong> ابزاری برای دیدن و مدیریت برنامه‌های نصب‌شدهٔ ویندوز است. برنامه‌های Microsoft Store و برنامه‌های دسکتاپ در یک جدول نمایش داده می‌شوند. رابط برنامه به فارسی، انگلیسی، فرانسوی و اسپانیایی در دسترس است و حالت فارسی راست‌به‌چپ است.

<h3>دانلود و شروع</h3>

<ol>
<li><a href="https://github.com/hooman2007/cleanwin/releases/download/v2.0.2/CleanWin-2.0.2-Windows-x64.zip">بستهٔ ویندوز ۶۴ بیتی را دریافت کنید</a> و از حالت فشرده خارج کنید.</li>
<li>فایل <code>CleanWin.exe</code> را روی ویندوز ۱۰ یا ۱۱ اجرا کنید. فایل اجرایی امضای دیجیتال ندارد. هش آن در <code>SHA256SUMS.txt</code> است.</li>
<li>در بخش برنامه‌های نصب‌شده، جست‌وجو یا فیلتر کنید و برنامه‌ها را انتخاب کنید. پیش‌نمایش را باز کنید و بعد از بررسی فهرست، حذف را تأیید کنید.</li>
</ol>

<h3>تست کلین‌وین و ثبت تجربه</h3>

<p>نسخهٔ بدون امضا را در ماشین مجازی ویندوز ۱۰ یا ۱۱ (۶۴ بیتی) امتحان کنید. در بخش برنامه‌های نصب‌شده، یک برنامهٔ دسکتاپ یا Microsoft Store را پیدا کنید و پیش‌نمایش حذف را باز کنید. نیازی به حذف برنامه نیست.</p>

<p><a href="https://github.com/hooman2007/cleanwin/issues/new?title=%5BFeedback%5D%20">تجربه‌تان را در گیت‌هاب ثبت کنید</a>: نسخهٔ ویندوز و کلین‌وین، چیزی که امتحان کردید و اینکه آیا پیش‌نمایش روشن می‌کرد چه چیزی و برای کدام حساب‌ها حذف می‌شود را بنویسید. لطفاً اطلاعات شخصی یا سازمانی را وارد نکنید.</p>

<h3>امکانات و محدودهٔ حذف</h3>

<ul>
<li><strong>نمای کلی:</strong> آمار برنامه‌های Store و دسکتاپ و میان‌برهای مدیریت برنامه و ابزارهای ویندوز.</li>
<li><strong>برنامه‌های نصب‌شده:</strong> جست‌وجو، فیلتر، مرتب‌سازی، انتخاب چند برنامه و پیش‌نمایش. اگر نام ناشر، حجم یا تاریخ نصب در دسترس نباشد، خط تیره نمایش داده می‌شود. حجم ثبت‌شده، میزان قطعی فضای آزادشده نیست.</li>
<li><strong>حساب فعلی:</strong> حذف برنامهٔ Store به‌طور پیش‌فرض فقط برای حساب فعلی است. هنگام حذف گروهی از فهرست برنامه‌ها نیز برنامه‌های Store فقط از همین حساب حذف می‌شوند.</li>
<li><strong>همهٔ حساب‌ها:</strong> اگر این محدوده را برای AppX انتخاب کنید یا از بخش حذف برنامه‌های داخلی استفاده کنید، دسترسی مدیر لازم است. پیش از تأیید، نام بسته‌ها را بررسی کنید. حذف بسته‌های ازپیش‌آماده‌شده روی حساب‌های تازه هم اثر می‌گذارد.</li>
<li><strong>برنامه‌های دسکتاپ:</strong> CleanWin حذف‌کنندهٔ ثبت‌شدهٔ برنامه را باز می‌کند. بعضی حذف‌کننده‌ها تأیید مدیر یا راه‌اندازی دوبارهٔ ویندوز می‌خواهند. اگر حذف انجام نشد، بخش برنامه‌ها در تنظیمات ویندوز را بررسی کنید.</li>
<li><strong>ابزارهای ویندوز:</strong> بخش‌های راه‌اندازی و پاک‌سازی، ابزارهای خود ویندوز را باز می‌کنند و تأیید عملیات در همان ابزارها انجام می‌شود.</li>
</ul>

برای اجرای سورس یا ساخت فایل اجرایی، دستورهای بخش <a href="#build-v202-from-source">ساخت نسخهٔ ۲.۰.۲</a> در بالا را ببینید. برای گزارش خطا، نسخهٔ ویندوز، زبان، نوع برنامه و مراحل رخ دادن خطا را بنویسید. <a href="https://github.com/hooman2007/cleanwin/issues/new">ثبت گزارش در GitHub</a>

</div>

## License and author

CleanWin source is published under the [MIT License](LICENSE). Dependencies have their own licenses. Developed by **Hooman Moezzi Azimi**. [Project website](https://hoomanmoezzi.ir)
