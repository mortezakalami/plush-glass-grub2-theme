<div dir="rtl">

[English](README.md) | **فارسی**

# تم GRUB2 مدل Midnight Frost Plush

یک تم مدرن و مینیمال برای بوت‌لودر **GRUB2** (با رزولوشن `1920×1200` / نسبت `16:10`) که ترکیب پنل شیشه‌ای مات (**Glassmorphism**) و آیکون‌های سه‌بعدی خزدار/پشمی (**Plush 3D**) را همراه با فونت **Fira Code** برای سیستم‌های **فدورا (Fedora)** و **ویندوز (Windows Dual-Boot)** ارائه می‌دهد.

![پیش‌نمایش تم گراب Midnight Frost Plush](preview.png)

## ویژگی‌ها
* **طراحی Glassmorphism + آیکون‌های Plush 3D:** کارت شیشه‌ای مات روی پس‌زمینه Midnight Frost همراه با آیکون‌های پشمی برای **Fedora**، **Windows**، **UEFI Firmware Settings**، **Linux**، **Recovery**، **Reboot** و **Shutdown**.
* **فونت Fira Code آماده:** فایل‌های `.pf2` بهینه‌شده برای تیتر (`Welcome [Admin]`)، لیست منو، نوار شمارش معکوس و پنجره ترمینال گراب.
* **نصب سریع و امن:** اسکریپت `install.sh` قبل از اعمال تغییرات از `/etc/default/grub` بکاپ می‌گیرد، مسیر `/boot/grub2` (فدورا) یا `/boot/grub` (اوبونتو/دبیان/آرچ) را تشخیص می‌دهد و پیکربندی را به‌صورت خودکار بازسازی می‌کند.
* **قابل شخصی‌سازی:** تمام گرافیک‌ها با اسکریپت پایتون `scripts/generate_assets.py` قابل تغییر و تولید مجدد هستند.

## نصب سریع

</div>

```bash
git clone https://github.com/mortezakalami/plush-glass-grub2-theme.git
cd plush-glass-grub2-theme
chmod +x install.sh
sudo ./install.sh
```

<div dir="rtl">

پس از اتمام، سیستم را `reboot` کنید تا منوی جدید GRUB نمایش داده شود.

### حذف تم (Uninstall)

</div>

```bash
sudo ./install.sh --uninstall
```

<div dir="rtl">

## شخصی‌سازی
* **تغییر متن تیتر بالا:** خط `text = "Welcome [Admin]"` را در فایل `midnight-frost-plush/theme.txt` ویرایش کنید.
* **تغییر رنگ یا آیکون‌ها:** فایل `scripts/generate_assets.py` را ویرایش کرده و دستور `python3 scripts/generate_assets.py` را اجرا کنید.
* **تنظیم رزولوشن دیگر:** می‌توانید هنگام نصب از فلگ `--gfxmode 1920x1080,auto` استفاده کنید.

## مجوز (License)
تحت مجوز **MIT** منتشر شده است و برای استفاده، ویرایش و اشتراک‌گذاری آزاد است.

</div>
