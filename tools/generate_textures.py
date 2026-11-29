"""Generate 64 EN and VI UI and SFX texture inputs for PvZ Gacha v0.60.0.

Reads work/orig_ui_textures/<slug>.png + work/ui_texture_manifest.json,
surgically inpaints/reconstructs baked CJK regions using scipy.ndimage harmonic diffusion
to preserve stone bevels, woodgrain, cards, skulls, leaves, and sunflower petals,
renders crisp stylized typography with PvZ2_VH_Bold.ttf / Segoe UI Bold,
and outputs exact-size PNGs to work/localized_textures_{en,vi}/ + visual contact sheets.
"""
import hashlib
import io
import json
import math
import os
import shutil
import sys
import zipfile
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import numpy as np
from scipy import ndimage
import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "work")
ORIG_DIR = os.path.join(WORK, "orig_ui_textures")
MANIFEST_PATH = os.path.join(WORK, "ui_texture_manifest.json")
REFERENCE_MANIFEST = os.path.join(os.path.dirname(__file__), "ui_texture_manifest.json")
SOURCE_APK = os.environ.get("PVZ_ORIG_APK", os.path.join(ROOT, "source", "PvZ_Gacha_0.60.0_Official.apk"))
SOURCE_SHA256 = "f723a4726a3f32a03d85f52bb75d7b1fb08d0508a74e9b86bfeaeb727ffe0f6b"
PREVIEW_DIR = os.path.join(WORK, "tex_preview")

FONT_PVZ = os.environ.get("PVZ_FONT_TTF", os.path.join(ROOT, "tools", "PvZ2_VH_Bold.ttf"))
FONT_SANS = r"C:\Windows\Fonts\segoeuib.ttf"
if not os.path.exists(FONT_SANS):
    FONT_SANS = r"C:\Windows\Fonts\arialbd.ttf"

_FONT_CACHE = {}


def get_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, int(size))
    return _FONT_CACHE[key]


def load_orig(slug: str) -> Image.Image:
    return Image.open(os.path.join(ORIG_DIR, f"{slug}.png")).convert("RGBA")


def save_loc(lang: str, slug: str, img: Image.Image, target_size: tuple[int, int]):
    out_dir = os.path.join(WORK, f"localized_textures_{lang}")
    os.makedirs(out_dir, exist_ok=True)
    if img.size != target_size:
        img = img.resize(target_size, Image.LANCZOS)
    img.convert("RGBA").save(os.path.join(out_dir, f"{slug}.png"))


def inpaint_rgba(img: Image.Image, mask: np.ndarray, iters: int = 35, inpaint_alpha: bool = False) -> Image.Image:
    """Fast scipy harmonic diffusion inpainting seeded from nearest unmasked neighbor."""
    arr = np.array(img, dtype=np.float32)
    mask = mask.astype(bool)
    if not mask.any():
        return img.copy()

    # Nearest-neighbor initialization
    _, indices = ndimage.distance_transform_edt(mask, return_indices=True)
    filled = arr.copy()
    filled[mask] = arr[indices[0][mask], indices[1][mask]]

    # Restrict channels (preserve alpha unless requested)
    orig_alpha = arr[:, :, 3].copy()
    ch_end = 4 if inpaint_alpha else 3

    # Bounding crop for speed
    ys, xs = np.where(mask)
    y0, y1 = max(0, int(ys.min()) - 4), min(arr.shape[0], int(ys.max()) + 5)
    x0, x1 = max(0, int(xs.min()) - 4), min(arr.shape[1], int(xs.max()) + 5)
    sub = filled[y0:y1, x0:x1, :ch_end].copy()
    sub_orig = arr[y0:y1, x0:x1, :ch_end]
    sub_mask = mask[y0:y1, x0:x1]

    for _ in range(iters):
        smoothed = ndimage.uniform_filter(sub, size=(3, 3, 1), mode="nearest")
        sub[sub_mask] = smoothed[sub_mask]
        sub[~sub_mask] = sub_orig[~sub_mask]

    out = arr.copy()
    out[y0:y1, x0:x1, :ch_end] = sub
    if not inpaint_alpha:
        out[:, :, 3] = orig_alpha
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def fit_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_path: str,
    max_w: float,
    max_h: float,
    max_size: int = 120,
    min_size: int = 10,
    spacing: int = 4,
) -> ImageFont.FreeTypeFont:
    """Pick largest font size so text (single or multiline) fits within (max_w, max_h)."""
    for sz in range(max_size, min_size - 1, -1):
        font = get_font(font_path, sz)
        if "\n" in text:
            bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align="center")
        else:
            bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        if w <= max_w and h <= max_h:
            return font
    return get_font(font_path, min_size)


def draw_centered_text(
    base: Image.Image,
    box: tuple[int, int, int, int],
    text: str,
    font_path: str = FONT_PVZ,
    fill=(255, 255, 255, 255),
    stroke_fill=None,
    stroke_width: int = 0,
    shadow_offset: tuple[int, int] | None = None,
    shadow_color=(0, 0, 0, 160),
    bevel_offset: tuple[int, int] | None = None,
    bevel_color=None,
    angle: float = 0.0,
    max_size: int = 120,
    spacing: int = 4,
    y_bias: int = 0,
) -> Image.Image:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    # Draw on slightly padded transparent layer so rotation never clips
    pad = max(24, stroke_width * 3 + 12)
    layer = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    font = fit_text(d, text, font_path, bw * 0.94, bh * 0.88, max_size=max_size, spacing=spacing)
    if "\n" in text:
        tb = d.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align="center")
    else:
        tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx = pad + (bw - tw) / 2 - tb[0]
    ty = pad + (bh - th) / 2 - tb[1] + y_bias

    def _put(ox, oy, col, sw=0, sf=None):
        if "\n" in text:
            d.multiline_text(
                (tx + ox, ty + oy),
                text,
                font=font,
                fill=col,
                spacing=spacing,
                align="center",
                stroke_width=sw,
                stroke_fill=sf,
            )
        else:
            d.text((tx + ox, ty + oy), text, font=font, fill=col, stroke_width=sw, stroke_fill=sf)

    if bevel_offset and bevel_color:
        _put(bevel_offset[0], bevel_offset[1], bevel_color)
    if shadow_offset:
        _put(shadow_offset[0], shadow_offset[1], shadow_color)
    if stroke_width > 0 and stroke_fill is not None:
        _put(0, 0, fill, sw=stroke_width, sf=stroke_fill)
    else:
        _put(0, 0, fill)

    if abs(angle) > 0.1:
        layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)

    out = base.copy()
    # Crop layer back to fit neatly on target
    paste_x, paste_y = x0 - pad, y0 - pad
    out.alpha_composite(layer, dest=(paste_x, paste_y))
    return out


# ==============================================================================
# 1. SPLASH NOTICE (splash_notice_orig & splash_notice_btn)
# ==============================================================================
def localize_profile_examples(out: Image.Image, lang: str):
    # The source embeds two screenshots. Keep avatars, scenery and verification marks.
    original = out.copy()
    d = ImageDraw.Draw(out)
    vi = lang == "vi"
    def field(box, value, color, background, size):
        d.rectangle(box, fill=background)
        x, y, right, bottom = box
        font = fit_text(d, value, FONT_SANS, right-x-4, bottom-y-2, max_size=size, min_size=8)
        d.text((x+2, (y+bottom)//2), value, font=font, fill=color, anchor="lm")

    white, dark, blue = "#ffffff", "#222222", "#00a8d6"
    field((326, 164, 455, 210), "MiaoDouzi", dark, white, 25)
    field((515, 166, 635, 203), "+ Theo dõi" if vi else "+ Follow", white, blue, 19)
    field((325, 214, 753, 247), "94.000 lượt theo dõi · 155 video · Liên kết tải…" if vi else
          "94,000 followers · 155 videos · Download link…", "#565656", white, 17)
    field((279, 464, 500, 508), "PvZ Bản Rút Thẻ" if vi else "PvZ Gacha Edition", dark, white, 22)
    field((548, 468, 671, 505), "+ Theo dõi" if vi else "+ Follow", white, blue, 19)
    field((279, 509, 1578, 550), "80.000 lượt theo dõi · 4 video · “Muốn nhận bộ cài, hãy theo dõi rồi nhắn ‘tải trò chơi’.”" if vi else
          "80,000 followers · 4 videos · “For the installer, follow this account and message ‘game download’.”", "#484848", white, 21)

    # Rebuild the two promotional thumbnail captions. Both were already annotated
    # as misleading in the game. Keep the other two photographic thumbnails intact.
    for x, title in [(175, "PvZ Rút Thẻ" if vi else "PvZ Gacha"), (510, "PvZ Naruto")]:
        d.rectangle((x+1, 570, x+313, 716), fill="#163c35")
        field((x+8, 580, x+304, 634), title, "#87ffda", "#163c35", 40)
        field((x+8, 642, x+304, 705), "Tải miễn phí bản mới" if vi else "Latest version — free download",
              "#ffe475", "#163c35", 24)
    field((525, 717, 598, 741), "51.000" if vi else "51,000", white, "#353b30", 17)
    field((172, 753, 490, 787), "PvZ Rút Thẻ: tải và cài miễn phí" if vi else "PvZ Gacha: free download and setup", dark, white, 20)
    field((172, 788, 490, 822), "Nội dung mới năm 2025" if vi else "New content for 2025", dark, white, 20)
    field((507, 753, 825, 787), "PvZ Naruto: tải và cài đặt" if vi else "PvZ Naruto: download and setup", dark, white, 20)
    field((507, 788, 825, 822), "Phiên bản mới năm 2025" if vi else "New version for 2025", dark, white, 20)
    field((1176, 753, 1482, 806), "Phong cảnh buổi sáng" if vi else "Morning scenery", dark, white, 22)
    # Restore the actual check and cross, including their white outlines.
    arr = np.asarray(original)
    for box, green in [((470, 125, 755, 361), True), ((660, 595, 1138, 1007), False)]:
        x,y,r,b = box
        rgb = arr[y:b,x:r,:3]
        mask = ((rgb[:,:,1]>200) & (rgb[:,:,0]<85) & (rgb[:,:,2]<85)) if green else (
                (rgb[:,:,0]>220) & (rgb[:,:,1]<35) & (rgb[:,:,2]<35))
        mask = ndimage.binary_dilation(mask, iterations=3)
        out.paste(original.crop(box), (x,y), Image.fromarray(mask.astype("uint8")*255))


def gen_splash(lang: str):
    orig = load_orig("splash_notice_orig")
    btn = load_orig("splash_notice_btn")
    out = orig.copy()
    d = ImageDraw.Draw(out)

    # Erase only Chinese text zones on black background while preserving both Bilibili cards, Green Checkmark, and Red X!
    erase_rects = [
        (785, 130, 1450, 310),     # <- Official channel text right of checkmark
        (100, 880, 665, 1015),     # ^ Wrong channel text left of Red X
        (1150, 895, 2045, 1185),   # Similar 4399 warning right of Red X
        (25, 1020, 1270, 1265),    # Bottom multi-line virus/uninstall warning
        (520, 1268, 1520, 1358),   # Tap to continue area
    ]
    for r in erase_rects:
        d.rectangle(r, fill=(0, 0, 0, 255))

    if lang == "en":
        t_official = "← Official download source\n   (MiaoDouzi on Bilibili)"
        t_wrong = "↑ Unauthorized Repost ↑"
        t_side = "Versions on 4399 and Haoyou Kuaibao\nare unauthorized copies too.\nThank you for supporting the creator!"
        t_bot = "If your copy did not come from MiaoDouzi,\nuninstall it immediately. Unauthorized copies may contain viruses."
        t_btn = "← Tap here to continue"
    else:
        t_official = "← Nguồn tải chính thức\n   (MiaoDouzi - Bilibili)"
        t_wrong = "↑ Nguồn tải giả mạo ↑"
        t_side = "Bản trên 4399 và Haoyou Kuaibao\ncũng là bản sao trái phép.\nCảm ơn bạn đã ủng hộ tác giả!"
        t_bot = "Nếu bạn tải trò chơi từ nơi khác ngoài MiaoDouzi,\nhãy gỡ ngay. Bản sao trái phép có thể chứa vi-rút!"
        t_btn = "← Bấm vào đây để tiếp tục"

    # Draw crisp localized notices matching original color scheme
    f_ok = get_font(FONT_SANS, 44)
    d.multiline_text((810, 155), t_official, font=f_ok, fill=(245, 245, 245, 255), spacing=8)

    f_wr = get_font(FONT_SANS, 42)
    d.text((135, 910), t_wrong, font=f_wr, fill=(255, 255, 255, 255))

    f_side = get_font(FONT_SANS, 38)
    d.multiline_text((1175, 915), t_side, font=f_side, fill=(100, 255, 70, 255), spacing=10)

    f_bot = get_font(FONT_SANS, 36)
    lines = t_bot.split("\n")
    d.text((48, 1085), lines[0], font=f_bot, fill=(90, 245, 200, 255))
    d.text((48, 1165), lines[1], font=f_bot, fill=(255, 95, 95, 255))

    localize_profile_examples(out, lang)

    # Normal state (clear & readable on first frame)
    out_orig = out.copy()
    d_o = ImageDraw.Draw(out_orig)
    f_btn = fit_text(d_o, t_btn, FONT_SANS, 470, 52, max_size=40)
    tb = d_o.textbbox((0, 0), t_btn, font=f_btn)
    bx = 658 + (482 - (tb[2] - tb[0])) // 2 - tb[0]
    by = 1282 + (56 - (tb[3] - tb[1])) // 2 - tb[1]
    d_o.text((bx, by), t_btn, font=f_btn, fill=(225, 165, 235, 255))

    # Highlight/Button frame (bright glowing pink-white inside exact button rect 658,1282,1140,1339)
    out_btn = out.copy()
    d_b = ImageDraw.Draw(out_btn)
    d_b.text((bx, by), t_btn, font=f_btn, fill=(255, 235, 255, 255), stroke_width=1, stroke_fill=(245, 130, 245, 255))

    save_loc(lang, "splash_notice_orig", out_orig, orig.size)
    save_loc(lang, "splash_notice_btn", out_btn, btn.size)


# ==============================================================================
# 2. MAIN LOGO (menu_logo 2048x979)
# ==============================================================================
def gen_logo(lang: str):
    w, h = 2048, 979
    text = "GACHA ED." if lang == "en" else "BẢN RÚT THẺ"

    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    font = fit_text(d, text, FONT_PVZ, 1280, 350, max_size=260)
    tb = d.textbbox((0, 0), text, font=font, stroke_width=24)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx = (w - tw) / 2 - tb[0]
    ty = (h - th) / 2 - tb[1] - 10

    # 1. Soft dark drop shadow
    shad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(shad).text((tx + 18, ty + 24), text, font=font, fill=(25, 5, 40, 220), stroke_width=26, stroke_fill=(25, 5, 40, 220))
    shad = shad.filter(ImageFilter.GaussianBlur(12))

    # 2. Thick outer white-pink glow + deep purple outline
    d.text((tx, ty), text, font=font, fill=(140, 40, 230, 255), stroke_width=24, stroke_fill=(48, 8, 72, 255))

    # 3. Inner bright magenta->purple vertical gradient mask inside glyph interior
    fill_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(fill_mask).text((tx, ty), text, font=font, fill=255)
    grad = np.zeros((h, w, 4), dtype=np.uint8)
    y_coords = np.linspace(0.0, 1.0, h)[:, None]
    # Top bright pink-violet -> middle rich magenta -> bottom deep purple
    t_norm = np.clip((y_coords - 0.25) / 0.50, 0.0, 1.0)
    r = (255 * (1 - t_norm) + 125 * t_norm).astype(np.uint8)
    g = (175 * (1 - t_norm) + 35 * t_norm).astype(np.uint8)
    b = (255 * (1 - t_norm) + 225 * t_norm).astype(np.uint8)
    grad[:, :, 0] = r
    grad[:, :, 1] = g
    grad[:, :, 2] = b
    grad[:, :, 3] = np.array(fill_mask)
    grad_img = Image.fromarray(grad, "RGBA")

    comp = Image.alpha_composite(shad, layer)
    comp = Image.alpha_composite(comp, grad_img)

    # Tilt slightly (-4 deg) to match vibrant PvZ style & add sparkles
    comp = comp.rotate(4, resample=Image.BICUBIC, expand=False)
    dc = ImageDraw.Draw(comp)
    for sx, sy, rad in [(380, 280, 34), (960, 230, 40), (1540, 260, 32), (620, 720, 26), (1320, 700, 30)]:
        dc.polygon([(sx, sy - rad), (sx + rad // 4, sy - rad // 4), (sx + rad, sy), (sx + rad // 4, sy + rad // 4),
                    (sx, sy + rad), (sx - rad // 4, sy + rad // 4), (sx - rad, sy), (sx - rad // 4, sy - rad // 4)],
                   fill=(255, 255, 255, 235))

    save_loc(lang, "menu_logo", comp, (w, h))


# ==============================================================================
# 3. RIGHT TOMBSTONE BG (menu_bg_right_tombstone 1105x560)
# ==============================================================================
def gen_right_tombstone(lang: str):
    orig = load_orig("menu_bg_right_tombstone")
    arr = np.array(orig)
    mask = np.zeros(arr.shape[:2], dtype=bool)

    # 1. Angled right bevel face containing carved "此处关卡均可抽卡" (only cool slate stone, preserving black border & warm fence)
    sub1 = arr[132:298, 638:738]
    m1_mean = sub1[:, :, :3].mean(axis=2)
    carved1 = (
        (sub1[:, :, 3] > 220)
        & (m1_mean > 90)
        & (m1_mean < 138)
        & ((sub1[:, :, 1].astype(int) - sub1[:, :, 2].astype(int)) < 6)
        & ((sub1[:, :, 2].astype(int) - sub1[:, :, 0].astype(int)) < 24)
    )
    mask[132:298, 638:738] = ndimage.binary_dilation(carved1, iterations=1)

    # 2. Front stone step bevel containing light-grey carved "抽卡!" at exact box (310, 362, 398, 398)
    sub2 = arr[364:397, 310:398]
    m2_mean = sub2[:, :, :3].mean(axis=2)
    carved2 = (sub2[:, :, 3] > 220) & (m2_mean > 112) & (m2_mean < 195)
    mask[364:397, 310:398] = ndimage.binary_dilation(carved2, iterations=2)

    clean = inpaint_rgba(orig, mask, iters=35)
    pillar_txt = "ALL\nSTAGES\nDROP\nCARDS" if lang == "en" else "MỌI\nMÀN\nRÚT\nTHẺ"
    step_txt = "GACHA!" if lang == "en" else "RÚT THẺ!"
    out = draw_centered_text(
        clean, (638, 146, 728, 294), pillar_txt, FONT_PVZ,
        fill=(128, 134, 144, 240), stroke_width=1, stroke_fill=(52, 56, 64, 220),
        angle=-11.0, max_size=20, spacing=3,
    )
    out = draw_centered_text(
        out, (308, 362, 398, 398), step_txt, FONT_PVZ,
        fill=(146, 150, 158, 240), stroke_width=1, stroke_fill=(44, 46, 52, 220),
        angle=-8.0, max_size=20,
    )
    save_loc(lang, "menu_bg_right_tombstone", out, orig.size)


# ==============================================================================
# 4. GRAVESTONE & MENU BUTTONS + OPTIONS + ALMANAC + DELETE SAVE + WOODSIGN + GUIDE
# ==============================================================================
def _clean_stone_box(orig: Image.Image, box: tuple[int, int, int, int], dark_thresh: int = 52) -> Image.Image:
    arr = np.array(orig)
    x0, y0, x1, y1 = box
    sub = arr[y0:y1, x0:x1]
    dark = (sub[:, :, 3] > 180) & (sub[:, :, 0] < dark_thresh) & (sub[:, :, 1] < dark_thresh) & (sub[:, :, 2] < dark_thresh + 10)
    mask = np.zeros(arr.shape[:2], dtype=bool)
    mask[y0:y1, x0:x1] = ndimage.binary_dilation(dark, iterations=3)
    return inpaint_rgba(orig, mask, iters=40)


def gen_seed_packets_and_mats(lang: str):
    card_slugs = (
        "battle_seed_packet",
        "almanac_seed_packet",
        "card_lianyu",
        "card_liezhika",
        "card_chuanqika",
        "card_chuanqi2",
        "card_shishika",
        "card_xiyouka",
        "card_shishi2",
        "card_zombie",
    )
    for slug in (*card_slugs, "lawn_day_mat", "lawn_night_mat"):
        original = load_orig(slug)
        result = original.copy()
        if slug in card_slugs:
            # The publisher's name occupies only the narrow strip above the card art.
            strip = original.crop((4, 2, 5, 12)).resize((92, 10))
            result.paste(strip, (4, 2))
            mean_lum = np.asarray(strip.convert("L")).mean()
            fill_col = (255, 236, 230, 255) if mean_lum < 115 else (28, 42, 24, 255)
            if lang == "en":
                label_txt = "ZOMBIE SEEDS" if slug == "card_zombie" else "PLANT SEEDS"
            else:
                label_txt = "HẠT GIỐNG ZOMBIE" if slug == "card_zombie" else "HẠT GIỐNG CÂY CỎ"
            d = ImageDraw.Draw(result)
            font = fit_text(d, label_txt, FONT_SANS, 88, 9, max_size=8, min_size=6)
            d.text((50, 7), label_txt, font=font, anchor="mm", fill=fill_col)
        else:
            # Sample intact mat fibres from the same row to preserve day/night lighting.
            result.paste(original.crop((169, 357, 171, 405)).resize((17, 48)), (152, 357))
            ink = original.getpixel((158, 380))
            label = Image.new("RGBA", (52, 15))
            label_txt = "WELCOME" if lang == "en" else "MỜI VÀO"
            ImageDraw.Draw(label).text((26, 7), label_txt, font=get_font(FONT_SANS, 10),
                                       anchor="mm", fill=ink)
            result.alpha_composite(label.transpose(Image.Transpose.ROTATE_90), (153, 355))
        save_loc(lang, slug, result, original.size)


def gen_menu_labels(lang: str):
    for slug in ("menu_snow", "menu_snow_hi", "menu_shop_label", "menu_ifa", "menu_ifa_hi"):
        original = load_orig(slug)
        result = original
        if lang == "vi" and slug == "menu_shop_label":
            result = draw_centered_text(Image.new("RGBA", original.size), (4, 4, 77, 39),
                                        "TIỆM", FONT_PVZ, stroke_width=2,
                                        stroke_fill=(38, 26, 24, 255), angle=6, max_size=32)
        elif lang == "vi" and slug.startswith("menu_snow"):
            # Follow the sloping face of the stone, leaving both snowflakes intact.
            mask = Image.new("L", original.size)
            ImageDraw.Draw(mask).polygon([(54, 23), (216, 50), (216, 94), (54, 64)], fill=255)
            stone = inpaint_rgba(original, np.asarray(mask) > 0)
            result = draw_centered_text(stone, (59, 28, 207, 86), "TUYẾT", FONT_PVZ,
                                        fill=(24, 24, 32, 255), angle=-10, max_size=36)
        elif slug.startswith("menu_ifa"):
            arr = np.array(original)
            sub = arr[22:100, 44:224]
            dark = (sub[:, :, 3] > 180) & (sub[:, :, :3].max(axis=2) < 65)
            mask = np.zeros(arr.shape[:2], dtype=bool)
            mask[22:100, 44:224] = ndimage.binary_dilation(dark, iterations=3)
            stone = inpaint_rgba(original, mask, iters=40)
            txt_ifa = "PHIÊU LƯU\nIF-A" if lang == "vi" else "ADVENTURE\nIF-A"
            result = draw_centered_text(
                stone, (42, 22, 224, 100), txt_ifa, FONT_PVZ,
                fill=(24, 24, 32, 255), bevel_offset=(0, 1), bevel_color=(128, 132, 148, 150),
                angle=-9.5, max_size=26, spacing=2,
            )
        save_loc(lang, slug, result, original.size)


def gen_stone_buttons(lang: str):
    specs = [
        # (slug, hi_slug, box, en_text, vi_text, max_sz, angle)
        ("menu_adventure", "menu_adventure_hi", (46, 20, 286, 114), "START\nADVENTURE", "BẮT ĐẦU\nPHIÊU LƯU", 32, 3.0),
        ("menu_adventure_ifa", "menu_adventure_ifa_hi", (46, 20, 286, 114), "ADVENTURE\nIF-A", "PHIÊU LƯU\nIF-A", 30, 3.0),
        ("menu_minigames", "menu_minigames_hi", (42, 18, 272, 108), "MINI-GAMES", "TRÒ CHƠI\nNHỎ", 29, 3.0),
        ("menu_limited_gacha", "menu_limited_gacha_hi", (42, 18, 272, 108), "LIMITED\nGACHA", "RÚT THẺ\nGIỚI HẠN", 31, 3.0),
    ]
    for s_norm, s_hi, box, t_en, t_vi, msz, ang in specs:
        txt = t_en if lang == "en" else t_vi
        for slug, is_hi in [(s_norm, False), (s_hi, True)]:
            orig = load_orig(slug)
            clean = _clean_stone_box(orig, box, dark_thresh=60 if is_hi else 48)
            if "limited_gacha" in slug and is_hi:
                fill_col = (28, 52, 62, 245)
                bev_col = (145, 225, 235, 190)
            elif is_hi:
                fill_col = (36, 38, 48, 245)
                bev_col = (155, 160, 182, 180)
            else:
                fill_col = (22, 24, 30, 240)
                bev_col = (112, 116, 134, 150)
            out = draw_centered_text(
                clean, box, txt, FONT_PVZ,
                fill=fill_col, bevel_offset=(0, 2), bevel_color=bev_col,
                angle=ang, max_size=msz, spacing=2,
            )
            save_loc(lang, slug, out, orig.size)

    # options_menuback (top stone arch)
    orig = load_orig("options_menuback")
    box = (116, 18, 302, 86)
    clean = _clean_stone_box(orig, box, dark_thresh=55)
    txt = "MENU" if lang == "en" else "TÙY CHỌN"
    out = draw_centered_text(
        clean, box, txt, FONT_PVZ,
        fill=(32, 34, 42, 245), bevel_offset=(0, 2), bevel_color=(140, 144, 168, 180),
        max_size=36,
    )
    save_loc(lang, "options_menuback", out, orig.size)

    # menu_almanac & _hi (99x99 book cover)
    txt_alm = "ALMANAC" if lang == "en" else "SỔ TAY"
    for slug, is_hi in [("menu_almanac", False), ("menu_almanac_hi", True)]:
        orig = load_orig(slug)
        arr = np.array(orig)
        sub = arr[10:72, 16:84]
        dark = (sub[:, :, 3] > 180) & (sub[:, :, 0] < 105) & (sub[:, :, 1] < 90)
        mask = np.zeros(arr.shape[:2], dtype=bool)
        mask[10:72, 16:84] = ndimage.binary_dilation(dark, iterations=2)
        clean = inpaint_rgba(orig, mask, iters=30)
        out = draw_centered_text(
            clean, (14, 22, 86, 70), txt_alm, FONT_PVZ,
            fill=(65, 42, 18, 255) if not is_hi else (95, 62, 22, 255),
            bevel_offset=(0, 1), bevel_color=(210, 170, 95, 180),
            angle=11.0, max_size=18,
        )
        save_loc(lang, slug, out, orig.size)

    # menu_delete_save (198x204 icy bottom strip)
    orig = load_orig("menu_delete_save")
    arr = np.array(orig)
    mask = np.zeros(arr.shape[:2], dtype=bool)
    sub = arr[145:192, 12:188]
    # Bright white letters OR black outline around them on the icy ribbon
    wmask = ((sub[:, :, 0] > 210) & (sub[:, :, 1] > 210) & (sub[:, :, 2] > 210)) | ((sub[:, :, 0] < 45) & (sub[:, :, 1] < 45) & (sub[:, :, 2] < 45))
    mask[145:192, 12:188] = ndimage.binary_dilation(wmask & (sub[:, :, 3] > 120), iterations=2)
    clean = inpaint_rgba(orig, mask, iters=35)
    txt_del = "WIPE SAVE" if lang == "en" else "XÓA DỮ LIỆU"
    out = draw_centered_text(
        clean, (12, 148, 186, 190), txt_del, FONT_PVZ,
        fill=(255, 245, 245, 255), stroke_width=3, stroke_fill=(45, 10, 10, 255),
        max_size=26,
    )
    save_loc(lang, "menu_delete_save", out, orig.size)


def gen_guide_icons(lang: str):
    txt = "GAME\nGUIDE" if lang == "en" else "HƯỚNG\nDẪN"
    for slug, is_hi in [("menu_guide_icon", False), ("menu_guide_icon_hi", True)]:
        orig = load_orig(slug)
        arr = np.array(orig)
        # Dilate white glyphs + remove soft black drop-shadow while staying strictly below sunflower eyes (y>=133)
        sub = arr[133:258, 10:194]
        white = (sub[:, :, 3] > 180) & (sub[:, :, 0] > 218) & (sub[:, :, 1] > 218) & (sub[:, :, 2] > 218)
        dark_halo = (sub[:, :, 3] > 180) & (sub[:, :, 0] < 60) & (sub[:, :, 1] < 60) & (sub[:, :, 2] < 60)
        # Only remove dark pixels within 8px of white letters (keeps distant sunflower petal outline intact!)
        near_text = ndimage.binary_dilation(white, iterations=8)
        mask_sub = ndimage.binary_dilation(white, iterations=5) | (dark_halo & near_text)
        mask = np.zeros(arr.shape[:2], dtype=bool)
        mask[133:258, 10:194] = mask_sub
        clean = inpaint_rgba(orig, mask, iters=50)
        out = draw_centered_text(
            clean, (10, 145, 196, 256), txt, FONT_PVZ,
            fill=(255, 252, 220, 255) if is_hi else (255, 255, 255, 255),
            stroke_width=4, stroke_fill=(20, 12, 4, 255),
            max_size=40, spacing=2,
        )
        save_loc(lang, slug, out, orig.size)


def gen_woodsign(lang: str):
    notes = [
        ((10, 174, 208, 252), "MINI-GAMES" if lang == "en" else "TRÒ CHƠI NHỎ", 6.0),
        ((224, 174, 424, 262), "SURVIVAL" if lang == "en" else "SINH TỒN", -6.0),
        ((556, 1698, 756, 1782), "COMING SOON" if lang == "en" else "SẮP RA MẮT", -6.0),
        ((556, 1936, 756, 2022), "COMING SOON" if lang == "en" else "SẮP RA MẮT", 5.0),
    ]
    plank_box = (72, 772, 368, 898)
    plank_txt = "NO-GACHA ZONE" if lang == "en" else "KHU KHÔNG RÚT THẺ"

    for slug, is_hi in [("menu_woodsign", False), ("menu_woodsign_hi", True)]:
        orig = load_orig(slug)
        arr = np.array(orig)
        mask = np.zeros(arr.shape[:2], dtype=bool)
        for (x0, y0, x1, y1), _, _ in notes:
            sub = arr[y0:y1, x0:x1]
            dark = (sub[:, :, 3] > 180) & (sub[:, :, 0] < 85) & (sub[:, :, 1] < 85)
            mask[y0:y1, x0:x1] = ndimage.binary_dilation(dark, iterations=3)

        # Bottom plank: remove BOTH bright cream letters AND thick black drop-shadow halo cleanly
        px0, py0, px1, py1 = (68, 772, 374, 908)
        sub_p = arr[py0:py1, px0:px1]
        bright_p = (sub_p[:, :, 3] > 180) & (sub_p[:, :, 0] > 205) & (sub_p[:, :, 1] > 195) & (sub_p[:, :, 2] > 155)
        dark_p = (sub_p[:, :, 3] > 180) & (sub_p[:, :, 0] < 95) & (sub_p[:, :, 1] < 75) & (sub_p[:, :, 2] < 60)
        mask[py0:py1, px0:px1] = ndimage.binary_dilation(bright_p, iterations=9) | (dark_p & ndimage.binary_dilation(bright_p, iterations=12))

        clean = inpaint_rgba(orig, mask, iters=45)
        out = clean
        for box, ntxt, ang in notes:
            out = draw_centered_text(
                out, box, ntxt, FONT_PVZ,
                fill=(38, 30, 22, 255), stroke_width=2, stroke_fill=(248, 245, 232, 230),
                angle=ang, max_size=28,
            )
        out = draw_centered_text(
            out, (45, 785, 395, 890), plank_txt, FONT_PVZ,
            fill=(252, 242, 200, 255) if not is_hi else (255, 250, 220, 255),
            stroke_width=4, stroke_fill=(48, 28, 12, 255),
            angle=-7.5, max_size=34,
        )
        save_loc(lang, slug, out, orig.size)


# ==============================================================================
# 5. GUIDE DROP RATES (guide_drop_rates 800x600)
# ==============================================================================
def gen_guide_drop_rates(lang: str):
    orig = load_orig("guide_drop_rates")
    arr = np.array(orig)
    mask = np.zeros(arr.shape[:2], dtype=bool)

    # 1. Top stone header "游戏说明": interior gray slab is y=28..68 (highlight rim y=25 stays sharp!)
    sub_h = arr[28:68, 260:540]
    bright_h = (sub_h[:, :, 0] > 180) & (sub_h[:, :, 1] > 180) & (sub_h[:, :, 2] > 190)
    mask[28:68, 260:540] = ndimage.binary_dilation(bright_h, iterations=3)

    # 2. Top sentence "冒险游戏中..."
    mask[116:156, 54:746] = True

    # 3. Seven column rarity labels (keeps % row untouched)
    mask[316:349, 64:736] = True

    clean = inpaint_rgba(orig, mask, iters=45)
    out = clean
    hdr = "GAME GUIDE" if lang == "en" else "HƯỚNG DẪN TỈ LỆ"
    sub_s = (
        "In Adventure Mode, every card reward is drawn at random:"
        if lang == "en"
        else "Trong Chế Độ Phiêu Lưu, mỗi lần nhận thẻ đều rút ngẫu nhiên:"
    )
    out = draw_centered_text(
        out, (260, 28, 540, 68), hdr, FONT_PVZ,
        fill=(248, 250, 255, 255), stroke_width=2, stroke_fill=(52, 54, 68, 230),
        max_size=30,
    )
    out = draw_centered_text(
        out, (54, 114, 746, 156), sub_s, FONT_SANS,
        fill=(30, 20, 12, 255), max_size=24,
    )

    # 7 columns exact centers from vertical borders [71, 164, 259, 353, 447, 542, 637, 727]
    col_bounds = [(71, 164), (164, 259), (259, 353), (353, 447), (447, 542), (542, 637), (637, 727)]
    labels_en = ["Junk", "Classic", "Common", "Rare", "Epic", "Legend", "Inferno"]
    labels_vi = ["Phế", "Tím Gốc", "Thường", "Hiếm", "Sử Thi", "H.Thoại", "Luyện Ngục"]
    labels = labels_en if lang == "en" else labels_vi

    d = ImageDraw.Draw(out)
    for (cx0, cx1), lbl in zip(col_bounds, labels):
        bw = (cx1 - cx0) - 4
        font = fit_text(d, lbl, FONT_SANS, bw, 28, max_size=21, min_size=12)
        tb = d.textbbox((0, 0), lbl, font=font)
        tx = cx0 + ((cx1 - cx0) - (tb[2] - tb[0])) / 2 - tb[0]
        ty = 317 + (30 - (tb[3] - tb[1])) / 2 - tb[1]
        d.text((tx, ty), lbl, font=font, fill=(25, 18, 10, 255))

    save_loc(lang, "guide_drop_rates", out, orig.size)


# ==============================================================================
# 6. DIFFICULTY BUTTONS (diff_normal, diff_easy, diff_hard, diff_sheet)
# ==============================================================================
def _localize_diff_banner(
    orig: Image.Image,
    bar_y0: int,
    bar_y1: int,
    x_bar_start: int,
    x_bar_end: int,
    text: str,
    bar_fill: tuple,
    bar_x_sample: int,
    protect_flag_x1: int | None = None,
    clean_skull_right: int | None = None,
) -> Image.Image:
    """Replace CJK inside horizontal ribbon cleanly + clear overhanging CJK above/below bar."""
    arr = np.array(orig)
    h, w = arr.shape[:2]

    # Sample clean horizontal gradient profile from obstruction-free ribbon column
    strip = arr[bar_y0 : bar_y1 + 1, bar_x_sample - 4 : bar_x_sample + 5].mean(axis=1)
    out = arr.copy()

    # 1. Reconstruct pure ribbon across the obstruction-free horizontal span
    out[bar_y0 : bar_y1 + 1, x_bar_start:x_bar_end] = np.clip(strip[:, None, :], 0, 255).astype(np.uint8)

    # 2. If skull/char sits immediately at [x_bar_end .. clean_skull_right], keep Skull top & replace lower bar + any white stroke
    if clean_skull_right and clean_skull_right > x_bar_end:
        sub_y0 = bar_y0 + 118
        out[sub_y0 : bar_y1 + 1, x_bar_end:clean_skull_right] = np.clip(strip[118:, None, :], 0, 255).astype(np.uint8)
        # Remove leftover white stroke near skull top-left inside [bar_y0..sub_y0]
        roi = out[bar_y0:sub_y0, x_bar_end:clean_skull_right]
        w_m = (roi[:, :, 3] > 180) & (roi[:, :, 0] > 215) & (roi[:, :, 1] > 215) & (roi[:, :, 2] > 215)
        if w_m.any():
            full_m = np.zeros((h, w), dtype=bool)
            full_m[bar_y0:sub_y0, x_bar_end:clean_skull_right] = ndimage.binary_dilation(w_m, iterations=2)
            out = np.array(inpaint_rgba(Image.fromarray(out, "RGBA"), full_m, iters=25))

    # 3. Clear overhanging CJK strokes ABOVE bar_y0 or BELOW bar_y1 (all overhang in bottom is pure CJK; top clears x > flag)
    out[bar_y1 + 1 :, x_bar_start : (clean_skull_right or x_bar_end)] = (0, 0, 0, 0)
    top_x0 = max(x_bar_start, protect_flag_x1) if protect_flag_x1 else x_bar_start
    out[:bar_y0, top_x0:x_bar_end] = (0, 0, 0, 0)

    clean_img = Image.fromarray(out, "RGBA")
    right_cap = 1138 if clean_skull_right else min(x_bar_end, 1175)
    left_pad = 10 if clean_skull_right else 30
    top_pad = 48 if clean_skull_right else 36
    bot_pad = 44 if clean_skull_right else 36
    msz = 165 if clean_skull_right else 195
    return draw_centered_text(
        clean_img,
        (x_bar_start - left_pad, bar_y0 + top_pad, right_cap, bar_y1 - bot_pad),
        text,
        FONT_PVZ,
        fill=bar_fill,
        stroke_width=14,
        stroke_fill=(255, 255, 255, 255),
        max_size=msz,
    )


def gen_difficulty_buttons(lang: str):
    t_norm = "NORMAL" if lang == "en" else "BÌNH THƯỜNG"
    t_easy = "EASY" if lang == "en" else "DỄ"
    t_hard = "HARD" if lang == "en" else "KHÓ"

    img_norm = _localize_diff_banner(load_orig("diff_normal"), 193, 517, 602, 1196, t_norm, (66, 68, 72, 255), 600, clean_skull_right=1246)
    img_easy = _localize_diff_banner(load_orig("diff_easy"), 221, 545, 602, 1252, t_easy, (6, 128, 52, 255), 600)
    img_hard = _localize_diff_banner(load_orig("diff_hard"), 250, 574, 480, 1122, t_hard, (105, 12, 12, 255), 475, protect_flag_x1=775)

    save_loc(lang, "diff_normal", img_norm, (1549, 599))
    save_loc(lang, "diff_easy", img_easy, (1558, 630))
    save_loc(lang, "diff_hard", img_hard, (1425, 678))

    sheet = load_orig("diff_sheet")
    sheet_out = sheet.copy()
    s_n = sheet.crop((0, 120, 1565, 725))
    s_h = sheet.crop((0, 730, 1565, 1412))
    s_e = sheet.crop((0, 1414, 1565, 2045))

    ln = _localize_diff_banner(s_n, 191, 515, 606, 1200, t_norm, (66, 68, 72, 255), 600, clean_skull_right=1250)
    lh = _localize_diff_banner(s_h, 248, 572, 484, 1126, t_hard, (105, 12, 12, 255), 475, protect_flag_x1=779)
    le = _localize_diff_banner(s_e, 221, 545, 606, 1256, t_easy, (6, 128, 52, 255), 600)
    sheet_out.paste(ln, (0, 120))
    sheet_out.paste(lh, (0, 730))
    sheet_out.paste(le, (0, 1414))
    save_loc(lang, "diff_sheet", sheet_out, sheet.size)


# ==============================================================================
# 7. SNOW MAP, ALMANAC BUTTONS, SHOP, BATTLE UI, BANNERS, SFX
# ==============================================================================
def gen_misc_ui(lang: str):
    # snow_map_bg (1240x697): top-left badge (12, 10, 250, 70) — full smooth mask erases blue-lavender "冰天雪地" completely
    orig = load_orig("snow_map_bg")
    arr = np.array(orig)
    mask = np.zeros(arr.shape[:2], dtype=bool)
    mask[10:70, 12:250] = True
    clean = inpaint_rgba(orig, mask, iters=45)
    t_snow = "FROZEN TUNDRA" if lang == "en" else "ĐỒNG BĂNG TUYẾT"
    out = draw_centered_text(clean, (16, 12, 275, 68), t_snow, FONT_PVZ, fill=(75, 42, 16, 255), max_size=30)
    save_loc(lang, "snow_map_bg", out, orig.size)

    # almanac_view_plants & _hi, almanac_view_zombies & _hi (156x42)
    for base_slug, t_txt in [
        ("almanac_view_plants", "VIEW PLANTS" if lang == "en" else "XEM CÂY"),
        ("almanac_view_zombies", "VIEW ZOMBIES" if lang == "en" else "XEM ZOMBIE"),
    ]:
        for suffix in ("", "_hi"):
            slug = base_slug + suffix
            o = load_orig(slug)
            a = np.array(o)
            # Reconstruct crisp horizontal beveled wood/stone interior from clean left/right borders
            left_col = a[3:39, 4:8].mean(axis=1)
            right_col = a[3:39, 148:152].mean(axis=1)
            row_col = np.clip((left_col + right_col) * 0.5, 0, 255).astype(np.uint8)
            a[3:39, 10:146] = row_col[:, None, :]
            c = Image.fromarray(a, "RGBA")
            r = draw_centered_text(
                c, (10, 5, 146, 36), t_txt, FONT_PVZ,
                fill=(255, 225, 145, 255) if not suffix else (255, 242, 185, 255),
                stroke_width=2, stroke_fill=(35, 16, 6, 255),
                max_size=22,
            )
            save_loc(lang, slug, r, o.size)

    # shop_banner (791x186): mask ONLY white CJK + dark brown outline inside ribbon so top stripe & gold sheen stay razor-sharp
    o = load_orig("shop_banner")
    a = np.array(o)
    m = np.zeros(a.shape[:2], dtype=bool)
    roi = a[52:154, 140:645]
    cjk_m = (roi[:, :, 2] >= 120) | (roi[:, :, 1] <= 135)
    m[52:154, 140:645] = ndimage.binary_dilation(cjk_m, iterations=3)
    c = inpaint_rgba(o, m, iters=45)
    t_shop = "MIAODOUZI'S SHOP" if lang == "en" else "TIỆM MÈO ĐẬU"
    r = draw_centered_text(
        c, (105, 52, 685, 152), t_shop, FONT_PVZ,
        fill=(92, 52, 18, 255), stroke_width=3, stroke_fill=(255, 246, 175, 220),
        bevel_offset=(0, 3), bevel_color=(255, 240, 145, 180),
        max_size=70,
    )
    save_loc(lang, "shop_banner", r, o.size)

    # shop_buy_btn & _hi (242x171): reconstruct smooth metallic 2D Coons patch over interior CJK
    top_t = "ALL IN NOW!" if lang == "en" else "TẤT TAY NGAY!"
    bot_t = "BUY" if lang == "en" else "MUA"
    for suffix in ("", "_hi"):
        slug = "shop_buy_btn" + suffix
        o = load_orig(slug)
        a = np.array(o, dtype=np.float32)
        x0, y0, x1, y1 = 16, 15, 226, 156
        # Interpolate cleanly along rows using left/right metallic gold edges + slight top/bot blend
        u = np.linspace(0.0, 1.0, x1 - x0)[None, :, None]
        v = np.linspace(0.0, 1.0, y1 - y0)[:, None, None]
        left_edge = a[y0:y1, x0 - 3 : x0, :3].mean(axis=1, keepdims=True)
        right_edge = a[y0:y1, x1 : x1 + 3, :3].mean(axis=1, keepdims=True)
        top_edge = a[y0 - 3 : y0, x0:x1, :3].mean(axis=0, keepdims=True)
        bot_edge = a[y1 : y1 + 3, x0:x1, :3].mean(axis=0, keepdims=True)
        # Coons patch formula preserves metallic sheen from all 4 border rims smoothly
        tl, tr = left_edge[0:1, 0:1], right_edge[0:1, 0:1]
        bl, br = left_edge[-1:, 0:1], right_edge[-1:, 0:1]
        horiz = (1 - u) * left_edge + u * right_edge
        vert = (1 - v) * top_edge + v * bot_edge
        bilinear = (1 - u) * (1 - v) * tl + u * (1 - v) * tr + (1 - u) * v * bl + u * v * br
        a[y0:y1, x0:x1, :3] = np.clip(horiz + vert - bilinear, 0, 255)
        c = Image.fromarray(a.astype(np.uint8), "RGBA")
        r = draw_centered_text(c, (12, 16, 230, 54), top_t, FONT_PVZ, fill=(75, 42, 6, 255), max_size=28)
        r = draw_centered_text(
            r, (20, 56, 222, 152), bot_t, FONT_PVZ,
            fill=(55, 28, 4, 255), bevel_offset=(0, 2), bevel_color=(255, 242, 140, 160),
            max_size=76,
        )
        save_loc(lang, slug, r, o.size)

    # battle_cancel_pick (616x87): translucent red bar [229,0,0,166]
    o = load_orig("battle_cancel_pick")
    a = np.array(o)
    # Sample clean vertical strip at x=30 across full height
    col_strip = a[:, 30:35].mean(axis=1)
    a[:, 85:535] = np.clip(col_strip[:, None, :], 0, 255).astype(np.uint8)
    c = Image.fromarray(a, "RGBA")
    t_can = "TAP HERE TO CANCEL" if lang == "en" else "CHẠM ĐỂ HỦY CHỌN THẺ"
    r = draw_centered_text(
        c, (40, 8, 576, 79), t_can, FONT_PVZ,
        fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(90, 0, 0, 220), max_size=42,
    )
    save_loc(lang, "battle_cancel_pick", r, o.size)

    # battle_repick_last & _hi (349x100)
    t_rep = "RE-PICK LAST" if lang == "en" else "CHỌN LẠI THẺ CŨ"
    for suffix in ("", "_hi"):
        slug = "battle_repick_last" + suffix
        o = load_orig(slug)
        a = np.array(o)
        m = np.zeros(a.shape[:2], dtype=bool)
        m[20:76, 24:318] = True
        c = inpaint_rgba(o, m, iters=25)
        r = draw_centered_text(
            c, (22, 16, 320, 80), t_rep, FONT_PVZ,
            fill=(255, 220, 145, 255) if not suffix else (255, 245, 190, 255),
            stroke_width=3, stroke_fill=(55, 20, 6, 255), max_size=36,
        )
        save_loc(lang, slug, r, o.size)


def gen_banners_and_sfx(lang: str):
    # Clean transparent battle banners
    banners = [
        ("battle_start_ready", (300, 133), "READY..." if lang == "en" else "CHUẨN BỊ...", (248, 12, 12, 255), (0, 0, 0, 255), 6, 62),
        ("battle_start_set", (300, 133), "SET..." if lang == "en" else "SẴN SÀNG...", (248, 12, 12, 255), (0, 0, 0, 255), 6, 66),
        ("battle_start_plant", (300, 133), "PLANT!" if lang == "en" else "TRỒNG!", (255, 16, 10, 255), (0, 0, 0, 255), 7, 82),
        ("battle_final_wave", (341, 80), "FINAL WAVE!" if lang == "en" else "ĐỢT CUỐI!", (220, 10, 10, 255), (0, 0, 0, 255), 5, 56),
    ]
    for slug, sz, txt, fill, sf, sw, msz in banners:
        canvas = Image.new("RGBA", sz, (0, 0, 0, 0))
        out = draw_centered_text(
            canvas, (8, 4, sz[0] - 8, sz[1] - 4), txt, FONT_PVZ,
            fill=fill, stroke_width=sw, stroke_fill=sf,
            shadow_offset=(3, 4), shadow_color=(0, 0, 0, 170),
            max_size=msz,
        )
        save_loc(lang, slug, out, sz)

    # battle_zombies_won (564x468): Classic dripping-green PvZ "THE ZOMBIES ATE YOUR BRAINS!"
    sz = (564, 468)
    canvas = Image.new("RGBA", sz, (0, 0, 0, 0))
    txt = "THE ZOMBIES\nATE YOUR\nBRAINS!" if lang == "en" else "ZOMBIE ĐÃ\nĂN NÃO\nCỦA BẠN!"
    out = draw_centered_text(
        canvas, (20, 16, 544, 452), txt, FONT_PVZ,
        fill=(68, 225, 42, 255), stroke_width=10, stroke_fill=(8, 32, 4, 255),
        shadow_offset=(6, 8), shadow_color=(0, 0, 0, 210),
        max_size=88, spacing=6,
    )
    save_loc(lang, "battle_zombies_won", out, sz)

    # Comic SFX (clean transparent canvas)
    sfx_specs = [
        ("sfx_doom_hong", (190, 190), "BOOM!!" if lang == "en" else "BÙM!!", (255, 255, 255, 255), (0, 0, 0, 255), 5, 6.0, 56),
        ("sfx_doom_dong", (200, 200), "THOOM!" if lang == "en" else "ĐÙNG!", (255, 255, 255, 255), (0, 0, 0, 255), 5, 16.0, 54),
        ("sfx_powie", (200, 200), "POWIE!" if lang == "en" else "BỐP!", (12, 12, 12, 255), (255, 255, 255, 220), 3, 6.0, 54),
        ("sfx_spudow", (200, 200), "SPUDOW!!" if lang == "en" else "BÙM!!", (215, 22, 8, 255), (255, 240, 240, 255), 4, 4.0, 48),
        ("sfx_sproing", (200, 200), "SPROING!!" if lang == "en" else "BOONG!!", (255, 225, 12, 255), (20, 12, 0, 255), 4, 4.0, 44),
    ]
    for slug, sz, txt, fill, sf, sw, ang, msz in sfx_specs:
        canvas = Image.new("RGBA", sz, (0, 0, 0, 0))
        out = draw_centered_text(
            canvas, (8, 28, sz[0] - 8, sz[1] - 28), txt, FONT_PVZ,
            fill=fill, stroke_width=sw, stroke_fill=sf, angle=ang, max_size=msz,
        )
        save_loc(lang, slug, out, sz)

    # sfx_pow (136x123): redraw crisp orange spiky comic burst + clean white/black POW!! / BỤP!!
    sz_pow = (136, 123)
    burst = Image.new("RGBA", sz_pow, (0, 0, 0, 0))
    db = ImageDraw.Draw(burst)
    cx, cy = 68, 62
    pts = []
    spikes = 11
    for i in range(spikes * 2):
        th = (i * math.pi / spikes) - 0.3
        r = 56 if i % 2 == 0 else 28
        pts.append((cx + r * math.cos(th) * 1.08, cy + r * math.sin(th) * 0.96))
    db.polygon(pts, fill=(255, 125, 10, 255), outline=(0, 0, 0, 255))
    inner_pts = [((x - cx) * 0.72 + cx, (y - cy) * 0.72 + cy) for x, y in pts]
    db.polygon(inner_pts, fill=(255, 195, 20, 255))
    out_pow = draw_centered_text(
        burst, (8, 32, 128, 92), "POW!!" if lang == "en" else "BỤP!!", FONT_PVZ,
        fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255), max_size=40,
    )
    save_loc(lang, "sfx_pow", out_pow, sz_pow)


def build_previews(lang: str, slugs: list[str]):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    out_dir = os.path.join(WORK, f"localized_textures_{lang}")

    # Checkerboard contact sheets, 24 textures per page
    cell_w, cell_h = 340, 230
    cols = 4
    for batch_idx, chunk in enumerate(slugs[i:i + 24] for i in range(0, len(slugs), 24)):
        rows = math.ceil(len(chunk) / cols)
        sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (48, 52, 60))
        d = ImageDraw.Draw(sheet)
        f_lbl = get_font(FONT_SANS, 16)
        for idx, slug in enumerate(chunk):
            r, c = divmod(idx, cols)
            x0, y0 = c * cell_w, r * cell_h
            im = Image.open(os.path.join(out_dir, f"{slug}.png")).convert("RGBA")
            # Checkerboard card bg
            card = Image.new("RGB", (cell_w - 8, cell_h - 32), (68, 72, 82))
            dc = ImageDraw.Draw(card)
            for cy_ in range(0, card.height, 16):
                for cx_ in range(0, card.width, 16):
                    if ((cx_ // 16) + (cy_ // 16)) % 2 == 0:
                        dc.rectangle((cx_, cy_, cx_ + 15, cy_ + 15), fill=(84, 88, 98))
            im.thumbnail((card.width - 8, card.height - 8), Image.LANCZOS)
            px = (card.width - im.width) // 2
            py = (card.height - im.height) // 2
            card.paste(im, (px, py), im)
            sheet.paste(card, (x0 + 4, y0 + 4))
            d.text((x0 + 8, y0 + cell_h - 24), slug, font=f_lbl, fill=(235, 240, 248))
        sheet.save(os.path.join(PREVIEW_DIR, f"preview_{lang}_{batch_idx}.png"))


def generate_for_lang(lang: str, manifest: dict):
    print(f"Generating {len(manifest)} menu and game textures for [{lang.upper()}]...")
    gen_splash(lang)
    gen_logo(lang)
    gen_right_tombstone(lang)
    gen_stone_buttons(lang)
    gen_menu_labels(lang)
    gen_seed_packets_and_mats(lang)
    gen_guide_icons(lang)
    gen_woodsign(lang)
    gen_guide_drop_rates(lang)
    gen_difficulty_buttons(lang)
    gen_misc_ui(lang)
    gen_banners_and_sfx(lang)

    slugs = sorted(manifest.keys())
    out_dir = os.path.join(WORK, f"localized_textures_{lang}")
    missing = [s for s in slugs if not os.path.exists(os.path.join(out_dir, f"{s}.png"))]
    if missing:
        raise RuntimeError(f"Missing generated textures for {lang}: {missing}")
    build_previews(lang, slugs)
    print(f"  [OK] {len(slugs)}/{len(slugs)} textures saved + contact sheets in work/tex_preview/")


def prepare_original_textures():
    manifest_path = MANIFEST_PATH if os.path.isfile(MANIFEST_PATH) else REFERENCE_MANIFEST
    with open(manifest_path, encoding="utf-8") as source:
        manifest = json.load(source)
    missing = {(entry["file"], entry["path_id"]): slug for slug, entry in manifest.items()
               if not os.path.isfile(os.path.join(ORIG_DIR, f"{slug}.png"))}
    if missing:
        digest = hashlib.sha256()
        with open(SOURCE_APK, "rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != SOURCE_SHA256:
            raise ValueError("The texture manifest requires the official Gacha 0.60.0 APK")
        with zipfile.ZipFile(SOURCE_APK) as apk:
            bundle = UnityPy.load(io.BytesIO(apk.read("assets/bin/Data/data.unity3d")))
        os.makedirs(ORIG_DIR, exist_ok=True)
        for obj in bundle.objects:
            key = (obj.assets_file.name, obj.path_id)
            if obj.type.name == "Texture2D" and key in missing:
                slug = missing.pop(key)
                obj.read().image.convert("RGBA").save(os.path.join(ORIG_DIR, f"{slug}.png"))
        if missing:
            raise ValueError(f"Missing original textures: {sorted(missing.values())}")
    if manifest_path != MANIFEST_PATH:
        shutil.copyfile(manifest_path, MANIFEST_PATH)
    return manifest


def main():
    manifest = prepare_original_textures()
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    langs = ["vi", "en"] if arg == "all" else [arg]
    for lang in langs:
        generate_for_lang(lang, manifest)


if __name__ == "__main__":
    main()
