# Midnight Frost Plush — GRUB2 Theme

**English** | [فارسی](README.fa.md)

A modern **GRUB2 bootloader theme** (`1920×1200`, 16:10) combining a frosted **Glassmorphism** card over a Midnight Frost bokeh backdrop with **Plush / Fluffy 3D wool icons** and **Fira Code** typography — crafted for **Fedora** & **Windows** dual-boot setups.

![Midnight Frost Plush GRUB2 Theme Preview](preview.png)

## Features
- **Glassmorphism + Plush 3D Aesthetic:** Frosted translucent card with custom wool-textured OS icons (`Fedora`, `Windows`, `UEFI Settings`, `Linux`, `Recovery`, `Reboot`, `Shutdown`).
- **Sharp Typography:** Bundled `FiraCode` `.pf2` bitmap fonts (`42px` title, `20px` menu items, `18px` hints & terminal).
- **Safe One-Command Installer:** Automatically backs up `/etc/default/grub`, detects `/boot/grub2` (Fedora) or `/boot/grub` (Debian/Ubuntu/Arch), configures `gfxterm`, and rebuilds `grub.cfg`.
- **Reproducible Assets:** Includes `scripts/generate_assets.py` (Python Pillow) to customize colors, icons, or wallpaper.

## Quick Install

```bash
git clone https://github.com/mortezakalami/plush-glass-grub2-theme.git
cd plush-glass-grub2-theme
chmod +x install.sh
sudo ./install.sh
```

Then reboot to see the new GRUB2 menu.

### Uninstall

```bash
sudo ./install.sh --uninstall
```

## Customization
- **Change the Header Title:** Edit `text = "Welcome [Admin]"` in `midnight-frost-plush/theme.txt`.
- **Regenerate Wallpaper or Icons:** Edit `scripts/generate_assets.py` and run `python3 scripts/generate_assets.py`.
- **Different Resolution:** Pass `--gfxmode 1920x1080,auto` to `sudo ./install.sh`.

## License
MIT License — free to use, modify, and share.
