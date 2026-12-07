#!/usr/bin/env python3
"""Generate 1920x1200 Midnight Frost Glassmorphism + Plush 3D assets for GRUB2."""

from __future__ import annotations

import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
THEME_DIR = ROOT / "midnight-frost-plush"
ASSETS_DIR = THEME_DIR / "assets"
ICONS_DIR = THEME_DIR / "icons"

WIDTH, HEIGHT = 1920, 1200


def ensure_dirs() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_DIR.mkdir(parents=True, exist_ok=True)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def lerp_color(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def generate_background() -> None:
    """Create 1920x1200 Midnight Frost bokeh wallpaper with baked frosted Glassmorphism card."""
    base = Image.new("RGBA", (WIDTH, HEIGHT), (12, 19, 34, 255))

    # Atmospheric Midnight Frost bokeh blobs
    blobs = [
        (0.20, 0.25, 0.40, (56, 139, 253, 105)),   # icy cobalt
        (0.80, 0.28, 0.36, (20, 148, 138, 100)),   # nordic teal
        (0.68, 0.80, 0.40, (116, 86, 210, 95)),    # twilight violet
        (0.26, 0.78, 0.34, (223, 159, 50, 52)),    # warm plush amber accent
        (0.50, 0.48, 0.38, (130, 185, 255, 38)),   # subtle central ice glow
    ]
    blob_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    for bx_r, by_r, br_r, color in blobs:
        layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        cx, cy = int(bx_r * WIDTH), int(by_r * HEIGHT)
        rx = int(br_r * WIDTH * 0.55)
        ry = int(br_r * HEIGHT * 0.65)
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=color)
        blob_layer = Image.alpha_composite(blob_layer, layer)

    blob_layer = blob_layer.filter(ImageFilter.GaussianBlur(radius=145))
    wallpaper = Image.alpha_composite(base, blob_layer)

    # Subtle 8-bit dither noise to prevent gradient banding
    rng = random.Random(42)
    noise_px = wallpaper.load()
    # Apply subtle grain via sparse small image tiled for speed
    grain = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    gpx = grain.load()
    for y in range(256):
        for x in range(256):
            v = rng.randint(-6, 6)
            if v > 0:
                gpx[x, y] = (255, 255, 255, v)
            elif v < 0:
                gpx[x, y] = (0, 0, 0, -v)
    for y in range(0, HEIGHT, 256):
        for x in range(0, WIDTH, 256):
            wallpaper.alpha_composite(grain, (x, y))

    # Centered Glassmorphism Card geometry (matches theme.txt coordinates)
    card_w, card_h = 1140, 860
    card_x = (WIDTH - card_w) // 2   # 390
    card_y = 148                     # leaves room for footer hints at y=1116
    radius = 48

    # 1. Soft drop shadow beneath glass card
    shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(
        (card_x, card_y + 18, card_x + card_w, card_y + card_h + 18),
        radius=radius,
        fill=(4, 8, 18, 130),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=34))
    wallpaper = Image.alpha_composite(wallpaper, shadow)

    # 2. True frosted glass backdrop inside card region
    card_mask = Image.new("L", (WIDTH, HEIGHT), 0)
    md = ImageDraw.Draw(card_mask)
    md.rounded_rectangle((card_x, card_y, card_x + card_w, card_y + card_h), radius=radius, fill=255)

    frosted_bg = wallpaper.filter(ImageFilter.GaussianBlur(radius=42))
    # Dark smoked-ice tint + top specular sheen
    tint = Image.new("RGBA", (WIDTH, HEIGHT), (16, 25, 44, 148))
    frosted_bg = Image.alpha_composite(frosted_bg, tint)

    sheen = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sh_draw = ImageDraw.Draw(sheen)
    for dy in range(int(card_h * 0.55)):
        alpha = int(28 * (1.0 - dy / (card_h * 0.55)))
        sh_draw.line((card_x, card_y + dy, card_x + card_w, card_y + dy), fill=(210, 232, 255, alpha))
    frosted_bg = Image.alpha_composite(frosted_bg, sheen)

    wallpaper.paste(frosted_bg, (0, 0), card_mask)

    # 3. Crisp 2px translucent glass border + top-left inner rim highlight
    border_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    bd = ImageDraw.Draw(border_layer)
    bd.rounded_rectangle(
        (card_x, card_y, card_x + card_w, card_y + card_h),
        radius=radius,
        outline=(186, 220, 255, 62),
        width=2,
    )
    # Subtle header divider below "Welcome [Admin]" (y=268)
    bd.line((card_x + 56, 272, card_x + card_w - 56, 272), fill=(186, 220, 255, 42), width=2)
    wallpaper = Image.alpha_composite(wallpaper, border_layer)

    out_path = THEME_DIR / "background.png"
    wallpaper.convert("RGB").save(out_path, "PNG", optimize=True)
    print(f"Saved {out_path}")


def save_9slice(img: Image.Image, prefix: str, corner: int) -> None:
    """Slice a rounded RGBA sprite into GRUB2 9-slice PNGs."""
    w, h = img.size
    parts = {
        "nw": (0, 0, corner, corner),
        "n": (corner, 0, w - corner, corner),
        "ne": (w - corner, 0, w, corner),
        "w": (0, corner, corner, h - corner),
        "c": (corner, corner, w - corner, h - corner),
        "e": (w - corner, corner, w, h - corner),
        "sw": (0, h - corner, corner, h),
        "s": (corner, h - corner, w - corner, h),
        "se": (w - corner, h - corner, w, h),
    }
    for suffix, box in parts.items():
        img.crop(box).save(ASSETS_DIR / f"{prefix}_{suffix}.png", "PNG")


def save_3slice_h(img: Image.Image, prefix: str, cap_w: int) -> None:
    """Slice a horizontal rounded RGBA pill into GRUB2 3-slice (_w, _c, _e) PNGs."""
    w, h = img.size
    img.crop((0, 0, cap_w, h)).save(ASSETS_DIR / f"{prefix}_w.png", "PNG")
    img.crop((cap_w, 0, w - cap_w, h)).save(ASSETS_DIR / f"{prefix}_c.png", "PNG")
    img.crop((w - cap_w, 0, w, h)).save(ASSETS_DIR / f"{prefix}_e.png", "PNG")


def save_3slice_v(img: Image.Image, prefix: str, cap_h: int) -> None:
    """Slice a vertical rounded RGBA bar into GRUB2 3-slice (_n, _c, _s) PNGs."""
    w, h = img.size
    img.crop((0, 0, w, cap_h)).save(ASSETS_DIR / f"{prefix}_n.png", "PNG")
    img.crop((0, cap_h, w, h - cap_h)).save(ASSETS_DIR / f"{prefix}_c.png", "PNG")
    img.crop((0, h - cap_h, w, h)).save(ASSETS_DIR / f"{prefix}_s.png", "PNG")


def generate_ui_sprites() -> None:
    """Generate GRUB2 3-slice / 9-slice UI sprites matching exact theme.txt item/bar heights."""
    # 1. Selected menu item pill highlight (3-slice horizontal, exact height = 122px)
    sw, sh, sc = 72, 122, 24
    sel = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sel)
    sd.rounded_rectangle((1, 1, sw - 2, sh - 2), radius=sc, fill=(95, 155, 245, 36))
    sd.rounded_rectangle((1, 1, sw - 2, sh - 2), radius=sc, outline=(165, 212, 255, 110), width=2)
    save_3slice_h(sel, "select", sc)

    # 2. Progress bar track (3-slice horizontal, exact height = 40px)
    pw, ph, pc = 60, 40, 20
    pbar = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pbar)
    pd.rounded_rectangle((1, 1, pw - 2, ph - 2), radius=18, fill=(10, 17, 32, 145))
    pd.rounded_rectangle((1, 1, pw - 2, ph - 2), radius=18, outline=(186, 220, 255, 60), width=2)
    save_3slice_h(pbar, "progress_bar", pc)

    # 3. Progress bar fill highlight (3-slice horizontal, exact height = 40px)
    phi = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle((2, 2, pw - 3, ph - 3), radius=17, fill=255)
    grad = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(ph):
        col = lerp_color((112, 184, 255), (58, 124, 220), y / max(1, ph - 1))
        gd.line((0, y, pw, y), fill=(*col, 220))
    phi.paste(grad, (0, 0), mask)
    save_3slice_h(phi, "progress_highlight", pc)

    # 4. Scrollbar thumb & frame (3-slice vertical, exact width = 10px)
    sb_w, sb_h, sb_c = 10, 28, 5
    sb_thumb = Image.new("RGBA", (sb_w, sb_h), (0, 0, 0, 0))
    ImageDraw.Draw(sb_thumb).rounded_rectangle((1, 1, sb_w - 2, sb_h - 2), radius=4, fill=(186, 220, 255, 115))
    save_3slice_v(sb_thumb, "scrollbar_thumb", sb_c)

    sb_frame = Image.new("RGBA", (sb_w, sb_h), (0, 0, 0, 0))
    ImageDraw.Draw(sb_frame).rounded_rectangle((1, 1, sb_w - 2, sb_h - 2), radius=4, fill=(186, 220, 255, 22))
    save_3slice_v(sb_frame, "scrollbar_frame", sb_c)

    # 5. Terminal box (full 9-slice, when pressing 'e' or 'c')
    tw, th, tc = 64, 64, 20
    term = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    td = ImageDraw.Draw(term)
    td.rounded_rectangle((1, 1, tw - 2, th - 2), radius=tc, fill=(11, 18, 34, 232))
    td.rounded_rectangle((1, 1, tw - 2, th - 2), radius=tc, outline=(165, 208, 255, 78), width=2)
    save_9slice(term, "terminal_box", tc)
    print(f"Saved UI sprites in {ASSETS_DIR}")


def draw_plush_pad(
    pad_hex: str,
    light_hex: str,
    dark_hex: str,
    fg_hex: str,
    symbol: str,
    seed: int,
) -> Image.Image:
    """Render a 256x256 supersampled plush/fuzzy wool 3D icon and downsample to 128x128."""
    S = 256
    cx, cy = S // 2, S // 2
    R = 104
    rng = random.Random(seed)

    pad_c = hex_to_rgb(pad_hex)
    light_c = hex_to_rgb(light_hex)
    dark_c = hex_to_rgb(dark_hex)
    fg_c = hex_to_rgb(fg_hex)

    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # 1. Soft drop shadow underneath cushion
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((cx - R + 2, cy - R + 8, cx + R + 8, cy + R + 14), fill=(4, 8, 18, 105))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=8))
    canvas = Image.alpha_composite(canvas, shadow)

    # 2. Outer wool fur bristles halo
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    halo_count = 1250
    for i in range(halo_count):
        ang = (i / halo_count) * math.tau + rng.uniform(-0.04, 0.04)
        length = rng.uniform(8.0, 17.0)
        r_start = R - rng.uniform(6.0, 12.0)
        x1 = cx + math.cos(ang) * r_start
        y1 = cy + math.sin(ang) * r_start
        ang_tip = ang + rng.uniform(-0.18, 0.18)
        x2 = cx + math.cos(ang_tip) * (r_start + length)
        y2 = cy + math.sin(ang_tip) * (r_start + length)
        light_dot = math.cos(ang) * -0.707 + math.sin(ang) * -0.707
        if light_dot > 0.12:
            col = lerp_color(pad_c, light_c, min(1.0, light_dot * 1.15))
        elif light_dot < -0.15:
            col = lerp_color(pad_c, dark_c, min(1.0, -light_dot * 1.15))
        else:
            col = pad_c
        alpha = rng.randint(150, 245)
        hd.line((x1, y1, x2, y2), fill=(*col, alpha), width=rng.choice([2, 3, 3, 4]))
    canvas = Image.alpha_composite(canvas, halo)

    # 3. 3D spherical cushion shading (soft feathered rim)
    sphere = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    spx = sphere.load()
    lx, ly = cx - R * 0.34, cy - R * 0.34
    for y in range(cy - R - 2, cy + R + 3):
        for x in range(cx - R - 2, cx + R + 3):
            dist_c = math.hypot(x - cx, y - cy)
            if dist_c <= R:
                dist_l = math.hypot(x - lx, y - ly) / (R * 1.45)
                if dist_l < 0.48:
                    col = lerp_color(light_c, pad_c, dist_l / 0.48)
                else:
                    col = lerp_color(pad_c, dark_c, min(1.0, (dist_l - 0.48) / 0.58))
                alpha = 255
                if dist_c > R - 6.0:
                    alpha = int(255 * max(0.0, (R - dist_c) / 6.0))
                spx[x, y] = (*col, alpha)
    canvas = Image.alpha_composite(canvas, sphere)

    # 4. Interior felt/wool micro-fibers clipped inside cushion
    fibers = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fibers)
    for _ in range(1600):
        rr = math.sqrt(rng.random()) * (R - 5)
        a = rng.random() * math.tau
        fx = cx + math.cos(a) * rr
        fy = cy + math.sin(a) * rr
        fa = rng.random() * math.tau
        fl = rng.uniform(4.5, 10.5)
        col = light_c if rng.random() > 0.5 else dark_c
        fd.line(
            (fx, fy, fx + math.cos(fa) * fl, fy + math.sin(fa) * fl),
            fill=(*col, rng.randint(40, 78)),
            width=rng.choice([1, 2]),
        )
    sphere_mask = sphere.split()[3]
    canvas.paste(Image.alpha_composite(canvas, fibers), (0, 0), sphere_mask)

    # 5. Soft felt/stitched emblem on top (with subtle recessed shadow)
    emblem = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ed = ImageDraw.Draw(emblem)

    def draw_thick_curve(draw: ImageDraw.ImageDraw, pts: list[tuple[float, float]], radius: float, color: tuple[int, int, int, int]) -> None:
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            draw.line((x1, y1, x2, y2), fill=color, width=int(radius * 2))
            draw.ellipse((x1 - radius, y1 - radius, x1 + radius, y1 + radius), fill=color)
        lx, ly = pts[-1]
        draw.ellipse((lx - radius, ly - radius, lx + radius, ly + radius), fill=color)

    def draw_symbol(draw: ImageDraw.ImageDraw, ox: int, oy: int, color: tuple[int, int, int, int]) -> None:
        x0, y0 = cx + ox, cy + oy
        if symbol == "fedora":
            r = 18.0
            stroke_r = 6.5
            top_cx, top_cy = x0 + r * 0.72, y0 - r * 1.1
            bot_cx, bot_cy = x0 - r * 0.72, y0 + r * 0.85
            stem_x = x0
            pts: list[tuple[float, float]] = []
            for deg in range(10, -181, -6):
                a = math.radians(deg)
                pts.append((top_cx + math.cos(a) * (r * 0.72), top_cy + math.sin(a) * (r * 0.72)))
            pts.append((stem_x, bot_cy))
            for deg in range(0, 271, 6):
                a = math.radians(deg)
                pts.append((bot_cx + math.cos(a) * (r * 0.72), bot_cy + math.sin(a) * (r * 0.72)))
            draw_thick_curve(draw, pts, stroke_r, color)
            cross_y = y0 - 2
            draw_thick_curve(draw, [(x0 - 20, cross_y), (x0 + 17, cross_y)], stroke_r, color)
        elif symbol == "windows":
            s = 30
            g = 7
            draw.rectangle((x0 - s - g // 2, y0 - s - g // 2, x0 - g // 2, y0 - g // 2), fill=color)
            draw.rectangle((x0 + g // 2, y0 - s - g // 2, x0 + s + g // 2, y0 - g // 2), fill=color)
            draw.rectangle((x0 - s - g // 2, y0 + g // 2, x0 - g // 2, y0 + s + g // 2), fill=color)
            draw.rectangle((x0 + g // 2, y0 + g // 2, x0 + s + g // 2, y0 + s + g // 2), fill=color)
        elif symbol == "efi":
            draw.ellipse((x0 - 30, y0 - 30, x0 + 30, y0 + 30), fill=color)
            for i in range(8):
                ang = i * math.pi / 4
                ca, sa = math.cos(ang), math.sin(ang)
                px, py = -sa, ca
                r_in, r_out, hw_in, hw_out = 25.0, 41.0, 9.0, 6.5
                tooth = [
                    (x0 + ca * r_in - px * hw_in, y0 + sa * r_in - py * hw_in),
                    (x0 + ca * r_in + px * hw_in, y0 + sa * r_in + py * hw_in),
                    (x0 + ca * r_out + px * hw_out, y0 + sa * r_out + py * hw_out),
                    (x0 + ca * r_out - px * hw_out, y0 + sa * r_out - py * hw_out),
                ]
                draw.polygon(tooth, fill=color)
            draw.ellipse((x0 - 13, y0 - 13, x0 + 13, y0 + 13), fill=(*pad_c, 255))
        elif symbol == "linux":
            draw.line((x0 - 28, y0 - 19, x0 - 4, y0), fill=color, width=11)
            draw.line((x0 - 4, y0, x0 - 28, y0 + 19), fill=color, width=11)
            draw.rounded_rectangle((x0 + 5, y0 + 12, x0 + 33, y0 + 21), radius=5, fill=color)
        elif symbol == "recovery":
            for dy in (-22, 0, 22):
                draw.rounded_rectangle((x0 - 29, y0 + dy - 6, x0 + 29, y0 + dy + 6), radius=6, fill=color)
        elif symbol == "restart":
            draw.arc((x0 - 31, y0 - 31, x0 + 31, y0 + 31), -125, 165, fill=color, width=11)
            draw.polygon([(x0 - 33, y0 - 12), (x0 - 17, y0 - 33), (x0 - 7, y0 - 12)], fill=color)
        elif symbol == "shutdown":
            draw.arc((x0 - 30, y0 - 28, x0 + 30, y0 + 32), -55, 235, fill=color, width=11)
            draw.rounded_rectangle((x0 - 5, y0 - 36, x0 + 5, y0 + 2), radius=5, fill=color)

    # Recessed shadow + crisp main emblem
    draw_symbol(ed, 0, 3, (0, 0, 0, 85))
    emblem = emblem.filter(ImageFilter.GaussianBlur(radius=1.5))
    ed2 = ImageDraw.Draw(emblem)
    draw_symbol(ed2, 0, 0, (*fg_c, 245))

    canvas = Image.alpha_composite(canvas, emblem)
    return canvas.resize((128, 128), Image.Resampling.LANCZOS)


def generate_icons() -> None:
    """Generate plush 3D icons for Fedora, Windows, UEFI, Linux utilities, and power."""
    specs = [
        # (filename_aliases, pad, light, dark, fg, symbol, seed)
        (["fedora", "fedoraos"], "#2b3b75", "#4c62b3", "#18224b", "#f6efe2", "fedora", 101),
        (["windows", "windows11", "windows-11", "win", "microsoft"], "#ebe0cc", "#fcf7ee", "#c2b195", "#1c2740", "windows", 202),
        (["efi", "find.efi"], "#14665c", "#2a9487", "#0b3b35", "#f6efe2", "efi", 303),
        (["gnu-linux", "linux", "kernel", "unknown", "os", "find.none"], "#3b4d82", "#5d73b2", "#222e52", "#eef5ff", "linux", 404),
        (["recovery", "submenu", "memtest"], "#df9f32", "#f6c15c", "#9e6b14", "#1e1a15", "recovery", 505),
        (["restart"], "#be3a2e", "#e25d50", "#7e2017", "#f8efe5", "restart", 606),
        (["shutdown"], "#a82d2d", "#d44b4b", "#6e1717", "#f8efe5", "shutdown", 707),
    ]
    for aliases, pad, light, dark, fg, sym, seed in specs:
        icon_img = draw_plush_pad(pad, light, dark, fg, sym, seed)
        for name in aliases:
            icon_img.save(ICONS_DIR / f"{name}.png", "PNG")
    print(f"Saved plush icons in {ICONS_DIR}")


def main() -> None:
    ensure_dirs()
    generate_background()
    generate_ui_sprites()
    generate_icons()


if __name__ == "__main__":
    main()
