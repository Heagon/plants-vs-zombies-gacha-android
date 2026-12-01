"""End-to-end APK builder for PvZ Gacha / Card Drawing v0.60.0 (EN, VI, and CN-Raw).

Features:
- Adds Latin and Vietnamese glyphs to five embedded fonts in data.unity3d.
  Almanac descriptions and shop text use Noto Sans Medium.
- Replaces all 50 localized UI/SFX Texture2D assets (EN or VI).
- Translates all CardClick, TMPro.TextMeshProUGUI, TMPro.TextMeshPro, and tips MonoBehaviours
  via length-safe 4-byte-aligned Unity binary splicing.
- Rebuilds IL2CPP v31 global-metadata.dat stringLiteralData (arbitrary replacement lengths)
  with strict SKIP_META key-safety guards (scenes, Resources.Load paths, GameObjects, ICU/Calendar).
- Bumps assets/bin/Data/unity_app_guid (= md5(patched metadata) UUID) & boot.config build-guid
  so in-place APK updates / language switches (VI <-> EN <-> CN) refresh metadata cache while
  preserving 100% of player save data.
- Signs all editions with Heagon's unified pvz-release.keystore via uber-apk-signer.jar.

Usage:
    python scripts/build_gacha.py vi
    python scripts/build_gacha.py en
    python scripts/build_gacha.py cn
    python scripts/build_gacha.py all
"""
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import zipfile

import numpy as np
import UnityPy
from PIL import Image, ImageDraw, ImageFont
from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from scipy.ndimage import distance_transform_edt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "source")
WORK = os.path.join(ROOT, "work")
OUTPUT = os.path.join(ROOT, "output")
TRANS = os.path.join(ROOT, "translations")
os.makedirs(WORK, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

ORIG_APK = os.environ.get("PVZ_ORIG_APK", os.path.join(SOURCE, "PvZ_Gacha_0.60.0_Official.apk"))
FONT_TTF = os.environ.get("PVZ_FONT_TTF", os.path.join(ROOT, "tools", "PvZ2_VH_Bold.ttf"))
UI_FONT_DIR = os.path.join(ROOT, "tools", "fonts")
UI_FONT_TTF = os.path.join(UI_FONT_DIR, "NotoSans-Medium.ttf")
UI_FONT_LICENSE = os.path.join(UI_FONT_DIR, "NotoSans-OFL.txt")
UI_FONT_LICENSE_ENTRY = "assets/licenses/NotoSans-OFL.txt"
JAVA_EXE = os.environ.get("JAVA_EXE", "java")
UBER_SIGNER = os.environ.get("UBER_SIGNER", os.path.join(ROOT, "tools", "uber-apk-signer.jar"))
KEYSTORE = os.environ.get("PVZ_KEYSTORE", "")
KS_ALIAS = os.environ.get("PVZ_KS_ALIAS", "")
KS_PASS = os.environ.get("PVZ_KS_PASS", "")
BUILD_ID = os.environ.get("PVZ_BUILD_ID", "B.1.13")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repack import repack_apk

CJK = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff]")
BAD_CTRL = re.compile(r"[\x00-\x08\x0c\x0e-\x1f\x7f]")

BUNDLE_ENTRY = "assets/bin/Data/data.unity3d"
META_ENTRY = "assets/bin/Data/Managed/Metadata/global-metadata.dat"
BOOT_ENTRY = "assets/bin/Data/boot.config"
APPGUID_ENTRY = "assets/bin/Data/unity_app_guid"

# Classes in data.unity3d that hold translatable UI / Almanac / Tip text
TRANSLATABLE_MB_CLASSES = {
    "CardClick",
    "TMPro.TextMeshProUGUI",
    "TMPro.TextMeshPro",
    "tips",
}

# Fonts in data.unity3d to inject full Latin + Vietnamese diacritics into
TARGET_CJK_FONTS = {"Unifont", "scjskft", "FZKTK", "FZHTK", "cezkzdbs"}
# scjskft serves Almanac and shop descriptions. cezkzdbs serves names and shop labels.
READABLE_UI_FONTS = {"scjskft", "cezkzdbs"}

# Internal code/resource/scene/calendar/unicode keys in global-metadata.dat that MUST NEVER be touched
SKIP_META_EXACT = {
    "㌀㐀", "㐀䷀", "䷀一", "一ꀀ", "\ue000豈", "豈ﬀ",
    "中華民國", "中華民國曆",
    "明", "明治", "大", "大正", "昭", "昭和", "平", "平成", "令", "令和",
    "年", "月", "日", "时", "時", "分", "秒",
    # Unity Scene names
    "图鉴界面", "植物图鉴", "僵尸图鉴",
    # Prefab / GameObject / Resource / Animator lookup keys
    "卡牌", "冰(Clone)", "墨镜", "寒冰菇", "寒冰菇 (1)", "手掌", "手臂",
    "血量条", "血量条2", "选卡格 (", "层数重置按钮", "文字",
    "植物预设体小阳光",
}

SKIP_META_PREFIXES = (
    "子弹/",
    "效果/",
    "植物预设体/",
    "音频/",
)


def is_skip_meta(s: str) -> bool:
    if s in SKIP_META_EXACT:
        return True
    if any(s.startswith(p) for p in SKIP_META_PREFIXES):
        return True
    if BAD_CTRL.search(s):
        return True
    return False


def md5_to_uuid(h: str) -> str:
    return f"{h[0:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def bump_build_guid(boot_bytes: bytes, guid: str) -> bytes:
    text = boot_bytes.decode("utf-8")
    if re.search(r"^build-guid=", text, re.M):
        text = re.sub(r"build-guid=[0-9a-fA-F]+", "build-guid=" + guid, text)
    else:
        text = text.rstrip("\n") + "\nbuild-guid=" + guid + "\n"
    return text.encode("utf-8")


def script_cls(obj) -> str:
    try:
        d = obj.read(check_read=False)
        sc = d.m_Script.read()
        ns = getattr(sc, "m_Namespace", "") or ""
        cls = getattr(sc, "m_ClassName", "") or ""
        return f"{ns}.{cls}".lstrip(".")
    except Exception:
        return ""


def load_translations(lang: str) -> dict[str, str]:
    merged = {}
    master_file = os.path.join(TRANS, "translations_master.json")
    if os.path.exists(master_file):
        raw = json.load(open(master_file, encoding="utf-8"))
        for cn, vals in raw.items():
            if isinstance(vals, dict) and lang in vals and isinstance(vals[lang], str):
                merged[cn] = vals[lang]
    else:
        for i in range(4):
            p = os.path.join(TRANS, f"shard_{i}_translated.json")
            if os.path.exists(p):
                raw = json.load(open(p, encoding="utf-8"))
                for cn, vals in raw.items():
                    if isinstance(vals, dict) and lang in vals and isinstance(vals[lang], str):
                        merged[cn] = vals[lang]

    # Apply highest-priority QA overrides if present
    ovr_path = os.path.join(TRANS, f"overrides_{lang}.json")
    if os.path.exists(ovr_path):
        ovr = json.load(open(ovr_path, encoding="utf-8"))
        for k, v in ovr.items():
            if not k.startswith("_") and isinstance(v, str):
                merged[k] = v

    # Safety strip control chars
    bad = [k for k, v in merged.items() if BAD_CTRL.search(k) or BAD_CTRL.search(v)]
    for k in bad:
        print(f"  [WARN] Dropping control-char key: {k!r}")
        del merged[k]
    return merged


def is_latin_vi_code(code: int) -> bool:
    return 0x0020 <= code <= 0x024F or 0x1EA0 <= code <= 0x1EFF


def inject_latin_vi_into_font(font_bytes: bytes, src_ttf_bytes: bytes) -> tuple[bytes, int]:
    """Inject Latin and Vietnamese glyphs from a TrueType font into a CJK TTF."""
    f_cn = TTFont(io.BytesIO(font_bytes))
    f_lat = TTFont(io.BytesIO(src_ttf_bytes))
    scale = f_cn["head"].unitsPerEm / f_lat["head"].unitsPerEm
    t = Transform(scale, 0, 0, scale, 0, 0)
    gset_lat = f_lat.getGlyphSet()
    cmap_lat = f_lat.getBestCmap()
    cmap_cn = f_cn.getBestCmap()

    # Inject all ASCII + Latin Extended (0x0020..0x024F) + Vietnamese Extended (0x1EA0..0x1EFF)
    # + common typographic punctuation (em-dash, ellipsis, curly quotes) while preserving CJK/symbols
    extra_punct = {0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x00B7, 0x00D7, 0x00F7, 0x00B1, 0x00B0}
    target_codes = [
        code for code in cmap_lat
        if is_latin_vi_code(code)
        or (code in extra_punct and code not in cmap_cn)
    ]

    order = list(f_cn.getGlyphOrder())
    order_set = set(order)
    injected = 0
    for code in target_codes:
        gname_lat = cmap_lat[code]
        gname_new = f"uni{code:04X}"
        if gname_new not in order_set:
            order.append(gname_new)
            order_set.add(gname_new)
        rec = DecomposingRecordingPen(gset_lat)
        try:
            gset_lat[gname_lat].draw(rec)
        except Exception:
            continue
        pen = TTGlyphPen(None)
        tpen = TransformPen(pen, t)
        rec.replay(tpen)
        f_cn["glyf"][gname_new] = pen.glyph()
        adv, lsb = f_lat["hmtx"].metrics.get(gname_lat, (600, 0))
        f_cn["hmtx"].metrics[gname_new] = (int(round(adv * scale)), int(round(lsb * scale)))
        if "vmtx" in f_cn:
            f_cn["vmtx"].metrics[gname_new] = (f_cn["head"].unitsPerEm, 0)
        for sub in f_cn["cmap"].tables:
            if sub.isUnicode():
                sub.cmap[code] = gname_new
        injected += 1

    f_cn.setGlyphOrder(order)
    out = io.BytesIO()
    f_cn.save(out)
    return out.getvalue(), injected


def render_ui_sdf_glyphs(ui_ttf_bytes: bytes, codes: set[int], point_size: int = 90, padding: int = 9) -> dict[int, tuple]:
    """Pre-render 8-bit SDF bitmaps and metrics for UI font glyphs at build time."""
    tt = TTFont(io.BytesIO(ui_ttf_bytes))
    cmap = tt.getBestCmap()
    gset = tt.getGlyphSet()
    hmtx = tt["hmtx"].metrics
    scale = point_size / tt["head"].unitsPerEm
    pil_font = ImageFont.truetype(io.BytesIO(ui_ttf_bytes), point_size * 2)

    rendered = {}
    for code in sorted(codes):
        gname = cmap.get(code)
        if not gname:
            continue
        adv = hmtx.get(gname, (600, 0))[0] * scale
        bp = BoundsPen(gset)
        try:
            gset[gname].draw(bp)
        except Exception:
            bp.bounds = None
        if not bp.bounds:
            rendered[code] = (0.0, 0.0, 0.0, 0.0, adv, 0, 0, None)
            continue
        x0, y0, x1, y1 = bp.bounds
        mw = max(1.0, (x1 - x0) * scale)
        mh = max(1.0, (y1 - y0) * scale)
        bx = x0 * scale
        by = y1 * scale
        rw = int(np.ceil(mw))
        rh = int(np.ceil(mh))

        # Render 2x supersampled mask with padding border, compute EDT, downsample 2x, flip bottom-up
        pad2 = padding * 2
        w2, h2 = rw * 2 + pad2 * 2, rh * 2 + pad2 * 2
        img = Image.new("L", (w2, h2), 0)
        draw = ImageDraw.Draw(img)
        ch = chr(code)
        bb = pil_font.getbbox(ch, anchor="ls")
        if bb is None:
            rendered[code] = (0.0, 0.0, 0.0, 0.0, adv, 0, 0, None)
            continue
        draw_x = pad2 - bb[0]
        draw_y = pad2 - bb[1]
        draw.text((draw_x, draw_y), ch, fill=255, font=pil_font, anchor="ls")
        mask = np.array(img) >= 128
        if not mask.any():
            rendered[code] = (0.0, 0.0, 0.0, 0.0, adv, 0, 0, None)
            continue
        dist = distance_transform_edt(mask) - distance_transform_edt(~mask)
        sdf2 = np.clip(128.0 + 127.0 * (dist / float(pad2)), 0.0, 255.0).astype(np.uint8)
        sdf1 = np.array(Image.fromarray(sdf2).resize((rw + padding * 2, rh + padding * 2), Image.BILINEAR))
        rendered[code] = (mw, mh, bx, by, adv, rw, rh, sdf1[::-1])
    return rendered


def _read_tmp_string(data: bytes, offset: int) -> tuple[bytes, int]:
    length = struct.unpack_from("<I", data, offset)[0]
    start = offset + 4
    return data[start:start + length], start + ((length + 3) & ~3)


def _parse_tmp_font_asset(data: bytes, allowed_names: set[bytes]):
    name, offset = _read_tmp_string(data, 28)
    if name not in allowed_names:
        return None
    version, offset = _read_tmp_string(data, offset + 20)
    _, offset = _read_tmp_string(data, offset)
    mode = struct.unpack_from("<I", data, offset + 12)[0]
    if version != b"1.1.0" or mode != 1:
        raise ValueError(f"Unexpected TextMeshPro font layout or atlas mode: {name!r}")

    _, offset = _read_tmp_string(data, offset + 20)
    _, offset = _read_tmp_string(data, offset)
    table_start = offset + 72
    glyph_count = struct.unpack_from("<I", data, table_start)[0]
    glyph_start = table_start + 4
    char_table = glyph_start + glyph_count * 52
    char_count = struct.unpack_from("<I", data, char_table)[0]
    char_start = char_table + 4
    table_end = char_start + char_count * 16
    if table_end + 4 > len(data):
        raise ValueError(f"Invalid TextMeshPro font table lengths: {name!r}")
    return name, table_start, glyph_start, char_table, char_start, table_end


def _expand_fzktk_atlas(tex_d, after_free: bytearray, free_rects: list, arr: np.ndarray | None = None, target: int = 4096):
    if arr is None:
        arr = np.frombuffer(tex_d.image_data, dtype=np.uint8).reshape((tex_d.m_Height, tex_d.m_Width)).copy()
    expanded = np.zeros((target, target), dtype=np.uint8)
    expanded[:1024, :1024] = arr
    tex_d.m_Width = target
    tex_d.m_Height = target
    tex_d.m_CompleteImageSize = target * target
    for a_off in (96, 100, 188, 192):
        struct.pack_into("<I", after_free, a_off, target)
    free_rects.append((0, 1024, target - 1, target - 1025))
    free_rects.append((1024, 0, target - 1025, 1023))
    return expanded


def expand_fzktk_sdf_asset(data: bytes, objs: dict, target: int = 4096) -> tuple[bytes, bool]:
    """Expand Official's 1024x1024 FZKTK SDF atlas so dynamic CJK text (e.g. SNOW-1) never exhausts space."""
    parsed = _parse_tmp_font_asset(data, {b"FZKTK SDF"})
    if parsed is None:
        return data, False
    _, _, _, _, _, table_end = parsed
    tail = data[table_end:]
    tex_pid = struct.unpack_from("<I", tail, 8)[0]
    used_cnt = struct.unpack_from("<I", tail, 28)[0]
    free_off = 32 + used_cnt * 16
    free_cnt = struct.unpack_from("<I", tail, free_off)[0]
    free_rects = [struct.unpack_from("<4i", tail, free_off + 4 + i * 16) for i in range(free_cnt)]
    after_free = bytearray(tail[free_off + 4 + free_cnt * 16:])

    tex_d = objs[("sharedassets1.assets", tex_pid)].read()
    if tex_d.m_Width != 1024 or tex_d.m_Height != 1024:
        return data, False
    expanded = _expand_fzktk_atlas(tex_d, after_free, free_rects, target=target)
    tex_d.image_data = expanded.tobytes()
    tex_d.save()

    new_tail = (
        tail[:free_off]
        + struct.pack("<I", len(free_rects)) + b"".join(struct.pack("<4i", *r) for r in free_rects)
        + bytes(after_free)
    )
    return data[:table_end] + new_tail, True


def prebake_ui_font_atlas(
    data: bytes,
    ui_codes: set[int],
    rendered_ui: dict[int, tuple],
    rendered_bold: dict[int, tuple],
    objs: dict,
) -> tuple[bytes, int]:
    """Pre-bake Latin + Vietnamese SDF glyphs into dynamic TMP_FontAsset atlases so runtime never stalls uploading 64MB atlases."""
    ui_names = {b"scjskft SDF", b"scjskft SDF 1", b"fuzhi", b"cezkzdbs SDF"}
    bold_names = {b"boci", b"guanqianeiwenzi", b"FZKTK SDF"}
    parsed = _parse_tmp_font_asset(data, ui_names | bold_names)
    if parsed is None:
        return data, 0
    name, table_start, glyph_start, char_table, char_start, table_end = parsed
    rendered_glyphs = rendered_ui if name in ui_names else rendered_bold

    glyphs = {}
    max_gid = 0
    for off in range(glyph_start, char_table, 52):
        gid = struct.unpack_from("<I", data, off)[0]
        glyphs[gid] = data[off:off + 52]
        if gid > max_gid:
            max_gid = gid

    kept_chars = []
    used_glyphs = set()
    retired_glyphs = set()
    for off in range(char_start, table_end, 16):
        element, code, gid = struct.unpack_from("<III", data, off)
        if element != 1 or gid not in glyphs:
            raise ValueError(f"Invalid TextMeshPro character in {name!r}: U+{code:04X}")
        if code in ui_codes:
            retired_glyphs.add(gid)
        else:
            used_glyphs.add(gid)
            kept_chars.append(data[off:off + 16])

    for gid in retired_glyphs - used_glyphs:
        del glyphs[gid]

    tail = data[table_end:]
    tex_pid = struct.unpack_from("<I", tail, 8)[0]
    used_cnt = struct.unpack_from("<I", tail, 28)[0]
    used_rects = [struct.unpack_from("<4i", tail, 32 + i * 16) for i in range(used_cnt)]
    free_off = 32 + used_cnt * 16
    free_cnt = struct.unpack_from("<I", tail, free_off)[0]
    free_rects = [struct.unpack_from("<4i", tail, free_off + 4 + i * 16) for i in range(free_cnt)]
    after_free = bytearray(tail[free_off + 4 + free_cnt * 16:])

    tex_obj = objs[("sharedassets1.assets", tex_pid)]
    tex_d = tex_obj.read()
    arr = np.frombuffer(tex_d.image_data, dtype=np.uint8).reshape((tex_d.m_Height, tex_d.m_Width)).copy()
    if name == b"FZKTK SDF" and tex_d.m_Width == 1024 and tex_d.m_Height == 1024:
        arr = _expand_fzktk_atlas(tex_d, after_free, free_rects, arr=arr, target=4096)

    # Pick largest free rect in atlas Texture2D
    best_idx = max(range(len(free_rects)), key=lambda i: free_rects[i][2] * free_rects[i][3])
    fx, fy, fw, fh = free_rects[best_idx]

    pad = 9
    gap = pad * 2 + 2
    cx, cy, row_h = fx + pad + 2, fy + pad + 2, 0
    baked = 0
    for code, (mw, mh, bx, by, adv, rw, rh, sdf_patch) in rendered_glyphs.items():
        gid = max_gid + 1
        max_gid = gid
        if sdf_patch is None:
            glyphs[gid] = struct.pack("<I5f4ifiI", gid, 0.0, 0.0, 0.0, 0.0, adv, 0, 0, 0, 0, 1.0, 0, 0)
        else:
            if cx + rw + gap > fx + fw:
                cx = fx + pad + 2
                cy += row_h + gap
                row_h = 0
            if cy + rh + gap > fy + fh:
                raise RuntimeError(f"Atlas {name!r} out of free rect space while pre-baking U+{code:04X}")
            arr[cy - pad : cy + rh + pad, cx - pad : cx + rw + pad] = sdf_patch
            glyphs[gid] = struct.pack("<I5f4ifiI", gid, mw, mh, bx, by, adv, cx, cy, rw, rh, 1.0, 0, 0)
            used_rects.append((cx, cy, rw, rh))
            cx += rw + gap
            if rh > row_h:
                row_h = rh
        kept_chars.append(struct.pack("<IIIf", 1, code, gid, 1.0))
        baked += 1

    # Shrink used free_rect to remaining top strip
    next_y = cy + row_h + gap
    free_rects[best_idx] = (fx, next_y, fw, max(0, fy + fh - next_y))

    tex_d.image_data = arr.tobytes()
    tex_d.save()

    tables = (
        struct.pack("<I", len(glyphs)) + b"".join(glyphs.values())
        + struct.pack("<I", len(kept_chars)) + b"".join(kept_chars)
    )
    new_tail = (
        tail[:28]
        + struct.pack("<I", len(used_rects)) + b"".join(struct.pack("<4i", *r) for r in used_rects)
        + struct.pack("<I", len(free_rects)) + b"".join(struct.pack("<4i", *r) for r in free_rects)
        + bytes(after_free)
    )
    return data[:table_start] + tables + new_tail, baked


def splice_framed_strings(data: bytes, tr_bytes: dict[bytes, bytes], max_klen: int) -> tuple[bytes, int]:
    """Length-safe 4-byte aligned splice of Unity serialized UTF-8 strings."""
    n = len(data)
    edits = []
    i = 0
    while i + 4 <= n:
        ln = struct.unpack_from("<i", data, i)[0]
        if 1 <= ln <= max_klen and i + 4 + ln <= n:
            end = i + 4 + ln
            pad = (4 - end % 4) % 4
            if end + pad <= n and data[end : end + pad] == b"\x00" * pad:
                rep = tr_bytes.get(data[i + 4 : end])
                if rep is not None:
                    edits.append((i, end + pad, rep))
                    i = end + pad
                    continue
        i += 4
    if not edits:
        return data, 0
    buf = bytearray(data)
    for start, old_end, rep in reversed(edits):
        new_pad = (4 - (start + 4 + len(rep)) % 4) % 4
        buf[start:old_end] = struct.pack("<i", len(rep)) + rep + (b"\x00" * new_pad)
    return bytes(buf), len(edits)


def patch_metadata(orig_meta: bytes, tr: dict[str, str], lang: str) -> bytes:
    gm = bytearray(orig_meta)
    sanity, version = struct.unpack_from("<Ii", gm, 0)
    assert sanity == 0xFAB11BAF, f"Unexpected metadata sanity: 0x{sanity:08X}"
    sl_off = struct.unpack_from("<I", gm, 8)[0]
    npairs = (sl_off - 8) // 8
    pairs = [list(struct.unpack_from("<II", gm, 8 + i * 8)) for i in range(npairs)]
    sld_off, sld_size = pairs[1]
    nlit = pairs[0][1] // 8

    # Build filtered bytes dictionary (never touch SKIP_META)
    tr_b = {}
    for k, v in tr.items():
        if not is_skip_meta(k):
            tr_b[k.encode("utf-8")] = v.encode("utf-8")

    new_blob = bytearray()
    remap = {}
    translated = 0
    skipped = 0
    untranslated_cjk = []

    for i in range(nlit):
        length, di = struct.unpack_from("<II", gm, sl_off + i * 8)
        key = (di, length)
        if key in remap:
            ndi, nlen = remap[key]
        else:
            orig_b = bytes(gm[sld_off + di : sld_off + di + length])
            rep_b = tr_b.get(orig_b)
            if rep_b is not None:
                out_b = rep_b
                translated += 1
            else:
                out_b = orig_b
                try:
                    s = orig_b.decode("utf-8")
                    if CJK.search(s):
                        if is_skip_meta(s) or (len(s) > 30 and sum(1 for c in s if ord(c) > 127 and not CJK.match(c)) > len(s) * 0.3):
                            skipped += 1
                        else:
                            untranslated_cjk.append((i, s))
                except UnicodeDecodeError:
                    pass
            ndi = len(new_blob)
            nlen = len(out_b)
            new_blob.extend(out_b)
            remap[key] = (ndi, nlen)
        struct.pack_into("<II", gm, sl_off + i * 8, nlen, ndi)

    # Pad new_blob to 4-byte boundary so all shifted sections remain aligned
    pad_len = (4 - len(new_blob) % 4) % 4
    new_blob.extend(b"\x00" * pad_len)
    old_end = sld_off + sld_size
    # Preserve exact original padding after sld_size if next section starts further
    after_offs = [p[0] for p in pairs if p[0] >= old_end and p[1] > 0]
    next_off = min(after_offs) if after_offs else old_end
    delta = (sld_off + len(new_blob)) - next_off

    out = bytearray(gm[:sld_off]) + new_blob + gm[next_off:]
    pairs[1][1] = len(new_blob)
    for idx in range(npairs):
        if idx != 1 and pairs[idx][0] >= next_off:
            pairs[idx][0] += delta
    for idx, (off, sz) in enumerate(pairs):
        struct.pack_into("<II", out, 8 + idx * 8, off, sz)

    print(f"  [Metadata {lang.upper()}] translated={translated} unique literals, skipped_keys={skipped}, delta={delta:+d}B")
    if untranslated_cjk:
        print(f"  [WARN] {len(untranslated_cjk)} untranslated CJK metadata literals:")
        for idx, s in untranslated_cjk[:15]:
            print(f"    [{idx}] {s[:80]!r}")
    return bytes(out)


# Level 2 challenge-card captions share a 200 x 50 design area in Gacha 0.60.0.
MINIGAME_CAPTIONS = {5923, 5930, 5932, 5963, 5983, 5984, 5987, 6003, 6006, 6018}


def fit_minigame_caption(obj):
    tree = obj.read_typetree()
    size = tree["m_SizeDelta"]
    if size["x"] != 200 or size["y"] != 50:
        return False
    # Give translated captions 47% more layout box while keeping ~4.5% inner side/bottom padding.
    factor = 0.68
    pad_scale = 0.91
    for axis in ("x", "y"):
        size[axis] /= factor
        tree["m_LocalScale"][axis] *= factor * pad_scale
    obj.save_typetree(tree)
    return True


# TMPro 3.x in the 0.60.0 credits, seed chooser and Almanac scenes.
LONG_TEXT_PANELS = {"level1": {1306}, "level2": {6050, 6056}, "level4": {59, 60},
                    "level9": {570, 571, 572}, "level10": {329, 330, 331},
                    "level11": {169}}
MINIGAME_CAPTION_TMPS = {6085, 6114, 6122, 6126, 6145, 6159, 6163, 6178, 6179, 6182}


# One-line title areas in the 0.60.0 scenes.
UI_TITLE_MINIMUMS = {
    ("level1", 1296): 12.0,  # Pause middle difficulty button ('Bình Thường').
    ("level1", 1308): 14.0,  # Seed selection plant name.
    ("level1", 1311): 14.0,  # Pause difficulty label ('Difficulty:' / 'Độ khó:').
    ("level9", 573): 14.0,   # Almanac plant name.
    ("level10", 332): 14.0,  # Almanac zombie name.
    ("level11", 170): 22.0,  # Selected shop item.
    **{("level11", path_id): 12.0 for path_id in range(157, 163)},
}
EN_UI_TITLE_MINIMUMS = {
    ("level2", 6058): 18.0,  # Limited Gacha heading.
}


def set_tmp_right_margin(raw: bytes, right_margin: float) -> bytes:
    """Update TMPro m_margin.z on serialized TMP 3.x MonoBehaviours so text wraps within parchment borders."""
    text_length = struct.unpack_from("<I", raw, 88)[0]
    after_text = 92 + ((text_length + 3) & ~3)
    size, base, weight = struct.unpack_from("<ffI", raw, after_text + 192)
    align_v = struct.unpack_from("<I", raw, after_text + 224)[0]
    margins = struct.unpack_from("<4f", raw, after_text + 352)
    if not (1 <= size == base <= 72 and weight == 400 and align_v in (256, 512, 1024)
            and all(-500.0 <= m <= 500.0 for m in margins)):
        raise ValueError("Unexpected TextMeshPro margin layout")
    updated = bytearray(raw)
    struct.pack_into("<f", updated, after_text + 360, right_margin)
    return bytes(updated)


def fit_text_panel(raw: bytes, minimum_size: float, *, single_line: bool = False) -> bytes:
    text_length = struct.unpack_from("<I", raw, 88)[0]
    after_text = 92 + ((text_length + 3) & ~3)
    # Validate the serialized TMP 3.x layout before changing auto-size and wrapping.
    size, base, weight, auto, minimum, maximum = struct.unpack_from("<ffIIff", raw, after_text + 192)
    if not (minimum_size <= size == base <= 72 and weight == 400
            and auto == 0 and minimum == 18 and maximum == 72):
        raise ValueError("Unexpected TextMeshPro font layout in a localized text panel")
    fitted = bytearray(raw)
    struct.pack_into("<Iff", fitted, after_text + 204, 1, minimum_size, size)
    if single_line:
        wrapping_offset = after_text + 256
        if struct.unpack_from("<I", raw, wrapping_offset)[0] != 1:
            raise ValueError("Unexpected TextMeshPro wrapping mode in a localized title")
        struct.pack_into("<I", fitted, wrapping_offset, 0)
    return bytes(fitted)


def patch_bundle(
    orig_bundle: bytes, tr: dict[str, str], lang: str, *, fit_titles: bool = True
) -> bytes:
    t0 = time.time()
    env = UnityPy.load(io.BytesIO(orig_bundle))

    # Load texture manifest + localized PNGs for this language
    manifest_path = os.path.join(WORK, "ui_texture_manifest.json")
    tex_by_key = {}
    if os.path.exists(manifest_path):
        manifest = json.load(open(manifest_path, encoding="utf-8"))
        tex_dir = os.path.join(WORK, f"localized_textures_{lang}")
        for slug, info in manifest.items():
            png_path = os.path.join(tex_dir, f"{slug}.png")
            if os.path.exists(png_path):
                tex_by_key[(info["file"], info["path_id"])] = (slug, png_path)

    with open(FONT_TTF, "rb") as src_ttf:
        src_ttf_bytes = src_ttf.read()
    with open(UI_FONT_TTF, "rb") as ui_ttf:
        ui_ttf_bytes = ui_ttf.read()
    with TTFont(io.BytesIO(ui_ttf_bytes)) as ui_font:
        ui_cmap = ui_font.getBestCmap()
        ui_codes = {code for code in ui_cmap if is_latin_vi_code(code)}
        extra_punct = {0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x00B7, 0x00D7, 0x00F7, 0x00B1, 0x00B0, 0x2193}
        used_chars = {ord(ch) for v in tr.values() for ch in v} | set(range(0x20, 0x7F))
        bake_codes = {c for c in used_chars if c in ui_cmap and (is_latin_vi_code(c) or c in extra_punct)}
    rendered_ui = render_ui_sdf_glyphs(ui_ttf_bytes, bake_codes)
    with TTFont(io.BytesIO(src_ttf_bytes)) as src_font:
        src_cmap = src_font.getBestCmap()
        bake_codes_bold = {c for c in used_chars if c in src_cmap and (is_latin_vi_code(c) or c in extra_punct)}
    rendered_bold = render_ui_sdf_glyphs(src_ttf_bytes, bake_codes_bold)
    print(f"  [Font atlas] Pre-rendered {len(rendered_ui)} UI + {len(rendered_bold)} Bold Latin/VI SDF glyphs")
    tr_b = {k.encode("utf-8"): v.encode("utf-8") for k, v in tr.items()}
    max_klen = max((len(k) for k in tr_b), default=0)

    # Pre-index MonoScripts & GameObject names in a fast pre-pass so MonoBehaviour matching works for ASCII too
    objs = {(o.assets_file.name, o.path_id): o for o in env.objects}
    script_cls_cache = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            sc = o.read()
            ns = getattr(sc, "m_Namespace", "") or ""
            cls = getattr(sc, "m_ClassName", "") or ""
            script_cls_cache[(o.assets_file.name, o.path_id)] = f"{ns}.{cls}".lstrip(".")

    font_n = 0
    tex_n = 0
    sprite_n = 0
    rt_n = 0
    mb_objs = 0
    mb_sites = 0

    for o in env.objects:
        tn = o.type.name
        if tn == "Font":
            tt = o.read_typetree()
            name = tt.get("m_Name")
            if name in TARGET_CJK_FONTS:
                font_bytes = bytes(tt.get("m_FontData", []))
                raw_data = o.get_raw_data()
                if font_bytes and len(font_bytes) > 100:
                    idx = raw_data.find(font_bytes[:16])
                    if idx >= 4:
                        glyph_source = ui_ttf_bytes if name in READABLE_UI_FONTS else src_ttf_bytes
                        new_font_bytes, cnt = inject_latin_vi_into_font(font_bytes, glyph_source)
                        header = raw_data[: idx - 4]
                        old_pad = (4 - len(font_bytes) % 4) % 4
                        tail = raw_data[idx + len(font_bytes) + old_pad :]
                        new_pad = (4 - len(new_font_bytes) % 4) % 4
                        new_raw = header + struct.pack("<i", len(new_font_bytes)) + new_font_bytes + (b"\x00" * new_pad) + tail
                        o.set_raw_data(new_raw)
                        font_n += 1
                        print(f"  [Font] {name:12s} +{cnt} Latin/VI glyphs ({len(font_bytes):,} -> {len(new_font_bytes):,}B)")
        elif tn == "Texture2D":
            key = (o.assets_file.name, o.path_id)
            if key in tex_by_key:
                slug, png_path = tex_by_key[key]
                d = o.read()
                img = Image.open(png_path).convert("RGBA")
                if img.size != (d.m_Width, d.m_Height):
                    img = img.resize((d.m_Width, d.m_Height), Image.LANCZOS)
                d.image = img
                d.save()
                tex_n += 1
        elif tn == "Sprite":
            tt = o.read_typetree()
            rd = tt.get("m_RD", {})
            tex = rd.get("texture", {})
            fid, pid = tex.get("m_FileID", 0), tex.get("m_PathID", 0)
            af = o.assets_file.name if fid == 0 else (o.assets_file.externals[fid - 1].name.split("/")[-1] if 0 < fid <= len(o.assets_file.externals) else "")
            if (af, pid) in tex_by_key:
                tr_rect = rd.get("textureRect", {})
                mr = tt["m_Rect"]
                vd = rd["m_VertexData"]
                vc = vd.get("m_VertexCount", 0)
                trimmed = abs(tr_rect.get("width", 0) - mr["width"]) > 0.5 or abs(tr_rect.get("height", 0) - mr["height"]) > 0.5
                if vc != 4 or trimmed:
                    ch = [(c["stream"], c["offset"], c["format"], c["dimension"]) for c in vd.get("m_Channels", []) if c["dimension"] > 0]
                    assert ch == [(0, 0, 0, 3), (1, 0, 0, 2)], f"Unexpected sprite channels on {o.assets_file.name}#{o.path_id}: {ch}"
                    assert not tt.get("m_SpriteAtlas", {}).get("m_PathID"), f"SpriteAtlas unexpected on {o.assets_file.name}#{o.path_id}"
                    rw, rh = mr["width"], mr["height"]
                    px, py = tt["m_Pivot"]["x"], tt["m_Pivot"]["y"]
                    ppu = tt["m_PixelsToUnits"]
                    x0 = -rw * px / ppu
                    x1 = rw * (1.0 - px) / ppu
                    y0 = -rh * py / ppu
                    y1 = rh * (1.0 - py) / ppu
                    vd["m_VertexCount"] = 4
                    vd["m_DataSize"] = struct.pack("<12f", x0, y1, 0.0, x1, y0, 0.0, x1, y1, 0.0, x0, y0, 0.0) + (b"\x00" * 32)
                    rd["m_IndexBuffer"] = struct.pack("<6H", 3, 0, 1, 2, 1, 0)
                    rd["m_SubMeshes"] = [{
                        "firstByte": 0, "indexCount": 6, "topology": 0, "baseVertex": 0,
                        "firstVertex": 0, "vertexCount": 4,
                        "localAABB": {"m_Center": {"x": 0.0, "y": 0.0, "z": 0.0}, "m_Extent": {"x": 0.0, "y": 0.0, "z": 0.0}},
                    }]
                    rd["textureRect"] = {"x": mr["x"], "y": mr["y"], "width": rw, "height": rh}
                    rd["textureRectOffset"] = {"x": 0.0, "y": 0.0}
                    o.save_typetree(tt)
                    sprite_n += 1
        elif (tn == "RectTransform" and o.assets_file.name == "level2"
              and o.path_id in MINIGAME_CAPTIONS and os.path.isfile(manifest_path)):
            rt_n += int(fit_minigame_caption(o))
        elif tn == "RectTransform" and o.assets_file.name == "level0":
            if o.path_id in (427, 429):
                tt = o.read_typetree()
                tt["m_AnchoredPosition"]["x"] = -76.0 if o.path_id == 429 else 202.0
                o.save_typetree(tt)
                rt_n += 1
        elif tn == "RectTransform" and o.assets_file.name == "level1":
            # Prevent overlaps: bottom-center Difficulty (#1079/#1053) vs version label (#1040),
            # and Pause Tombstone 'Độ khó hiện tại:' (#1106) vs current difficulty value (#1071).
            if o.path_id in (1053, 1079, 1071, 1106):
                tt = o.read_typetree()
                if o.path_id == 1079:
                    tt["m_AnchoredPosition"]["x"] = -66.0
                elif o.path_id == 1053:
                    tt["m_AnchoredPosition"]["x"] = -42.0
                elif o.path_id == 1106:
                    tt["m_AnchoredPosition"]["x"] = -68.0
                elif o.path_id == 1071:
                    tt["m_AnchoredPosition"]["x"] = 112.0
                o.save_typetree(tt)
                rt_n += 1
        elif tn == "RectTransform" and o.assets_file.name == "level2" and os.path.isfile(manifest_path):
            if o.path_id in (5749, 5755, 5765, 5772):
                tt = o.read_typetree()
                if o.path_id == 5772:
                    tt["m_AnchoredPosition"]["x"] = 315.0
                elif o.path_id == 5765:
                    tt["m_AnchoredPosition"]["x"] = 160.0
                    tt["m_AnchoredPosition"]["y"] = -70.0
                    tt["m_LocalScale"]["x"] = 1.90
                    tt["m_LocalScale"]["y"] = 1.90
                elif o.path_id == 5749:
                    tt["m_AnchoredPosition"]["x"] = 0.0
                    tt["m_AnchoredPosition"]["y"] = -184.0
                    tt["m_LocalScale"]["x"] = 1.90
                    tt["m_LocalScale"]["y"] = 1.90
                elif o.path_id == 5755:
                    tt["m_AnchoredPosition"]["x"] = 0.0
                    tt["m_AnchoredPosition"]["y"] = -225.0
                    tt["m_LocalScale"]["x"] = 1.68
                    tt["m_LocalScale"]["y"] = 1.68
                o.save_typetree(tt)
                rt_n += 1
        elif tn == "RectTransform" and o.assets_file.name == "level3" and o.path_id == 48:
            tt = o.read_typetree()
            tt["m_AnchoredPosition"]["y"] = -2.62
            o.save_typetree(tt)
            rt_n += 1
        elif tn == "RectTransform" and o.assets_file.name == "level4" and o.path_id in (51, 53, 54) and os.path.isfile(manifest_path):
            tt = o.read_typetree()
            # Preserve Original width (482.69) and align left edge beneath 'Creator:' instead of widening left off-panel.
            tt["m_AnchoredPosition"]["x"] = -1.68
            if o.path_id == 53:
                tt["m_AnchoredPosition"]["y"] = -1.65
            elif o.path_id == 54:
                tt["m_AnchoredPosition"]["y"] = -5.05
            o.save_typetree(tt)
            rt_n += 1
        elif tn == "MonoBehaviour":
            raw = o.get_raw_data()
            if len(raw) < 28:
                continue
            sfid, spid = struct.unpack_from("<iq", raw, 16)
            saf = o.assets_file.name if sfid == 0 else (o.assets_file.externals[sfid - 1].name.split("/")[-1] if 0 < sfid <= len(o.assets_file.externals) else "")
            cls = script_cls_cache.get((saf, spid), "")
            if cls == "TMPro.TMP_FontAsset":
                new_raw, baked = prebake_ui_font_atlas(raw, ui_codes, rendered_ui, rendered_bold, objs)
                if baked:
                    o.set_raw_data(new_raw)
                    print(f"  [Font atlas] Pre-baked {baked} Latin/VI SDF glyphs into {o.assets_file.name}#{o.path_id}")
                continue
            if cls not in TRANSLATABLE_MB_CLASSES:
                continue
            new_raw, hits = splice_framed_strings(raw, tr_b, max_klen)
            if (cls == "TMPro.TextMeshProUGUI" and os.path.isfile(manifest_path)):
                if o.assets_file.name == "level4" and o.path_id in (59, 60, 61):
                    new_raw = set_tmp_right_margin(new_raw, -225.0)
                if o.path_id in LONG_TEXT_PANELS.get(o.assets_file.name, ()):
                    new_raw = fit_text_panel(new_raw, 7.0)
                elif o.assets_file.name == "level2" and o.path_id in MINIGAME_CAPTION_TMPS:
                    new_raw = fit_text_panel(new_raw, 14.0)
            if fit_titles and cls in ("TMPro.TextMeshProUGUI", "TMPro.TextMeshPro"):
                key = (o.assets_file.name, o.path_id)
                minimum = UI_TITLE_MINIMUMS.get(key)
                if lang == "en":
                    minimum = EN_UI_TITLE_MINIMUMS.get(key, minimum)
                if minimum is not None:
                    new_raw = fit_text_panel(new_raw, minimum, single_line=True)
            if hits or new_raw != raw:
                o.set_raw_data(new_raw)
                mb_objs += 1
                mb_sites += hits

    print(f"  [Bundle {lang.upper()}] fonts={font_n}, textures={tex_n}, sprites_unclipped={sprite_n}, hud_rts={rt_n}, MB_objs={mb_objs}, MB_sites={mb_sites}")
    out_bytes = env.file.save(packer="lz4")
    print(f"  [Bundle {lang.upper()}] saved LZ4 bundle ({len(out_bytes):,} bytes) in {time.time() - t0:.1f}s")
    return out_bytes


def patch_cn_bundle(orig_bundle: bytes) -> bytes:
    """Fix the Official 1024x1024 FZKTK SDF atlas exhaustion without altering CN text, textures, or layout."""
    t0 = time.time()
    env = UnityPy.load(io.BytesIO(orig_bundle))
    objs = {(o.assets_file.name, o.path_id): o for o in env.objects}
    script_cls_cache = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            sc = o.read()
            ns = getattr(sc, "m_Namespace", "") or ""
            cls = getattr(sc, "m_ClassName", "") or ""
            script_cls_cache[(o.assets_file.name, o.path_id)] = f"{ns}.{cls}".lstrip(".")
    expanded = 0
    for o in env.objects:
        if o.assets_file.name != "sharedassets1.assets" or o.type.name != "MonoBehaviour":
            continue
        raw = o.get_raw_data()
        if len(raw) < 28:
            continue
        sfid, spid = struct.unpack_from("<iq", raw, 16)
        saf = o.assets_file.name if sfid == 0 else (o.assets_file.externals[sfid - 1].name.split("/")[-1] if 0 < sfid <= len(o.assets_file.externals) else "")
        if script_cls_cache.get((saf, spid)) == "TMPro.TMP_FontAsset":
            new_raw, did_expand = expand_fzktk_sdf_asset(raw, objs)
            if did_expand:
                o.set_raw_data(new_raw)
                expanded += 1
                print(f"  [Font atlas] Expanded CN {o.assets_file.name}#{o.path_id} FZKTK SDF 1024 -> 4096")
    out_bytes = env.file.save(packer="lz4")
    print(f"  [Bundle CN] expanded={expanded}, saved LZ4 bundle ({len(out_bytes):,} bytes) in {time.time() - t0:.1f}s")
    return out_bytes


def sign_apk(unsigned_apk: str, final_apk: str):
    sign_dir = os.path.join(WORK, "sign_tmp")
    shutil.rmtree(sign_dir, ignore_errors=True)
    os.makedirs(sign_dir, exist_ok=True)
    cmd = [
        JAVA_EXE, "-jar", UBER_SIGNER,
        "-a", unsigned_apk,
        "--ks", KEYSTORE,
        "--ksAlias", KS_ALIAS,
        "--ksPass", KS_PASS,
        "--ksKeyPass", KS_PASS,
        "--skipZipAlign",
        "-o", sign_dir,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Signing failed:\n{res.stdout}\n{res.stderr}")
    signed = [f for f in os.listdir(sign_dir) if f.endswith(".apk")]
    if not signed:
        raise RuntimeError(f"No signed APK found in {sign_dir}")
    shutil.move(os.path.join(sign_dir, signed[0]), final_apk)
    h = hashlib.sha256(open(final_apk, "rb").read()).hexdigest()
    sz = os.path.getsize(final_apk)
    print(f"  [Signed] {final_apk}")
    print(f"           size={sz:,} bytes ({sz / 1048576:.2f} MiB) | SHA-256={h}")


def patch_arsc_app_name(arsc_bytes: bytes, app_name: str) -> bytes:
    """Safely rebuild ResStringPool in resources.arsc to localize @string/app_name (index 14)."""
    t, hs, pool_sz = struct.unpack_from("<HHI", arsc_bytes, 12)
    assert t == 0x0001 and hs == 28, f"Unexpected arsc string pool header: 0x{t:04X}, hs={hs}"
    sc, stc, fl, s0, st0 = struct.unpack_from("<5I", arsc_bytes, 20)
    assert stc == 0 and (fl & 0x100) and sc == 20
    offs = struct.unpack_from(f"<{sc}I", arsc_bytes, 40)

    def read_u8_str(p: int) -> str:
        u16l = arsc_bytes[p]; p += 1
        if u16l & 0x80: u16l = ((u16l & 0x7F) << 8) | arsc_bytes[p]; p += 1
        u8l = arsc_bytes[p]; p += 1
        if u8l & 0x80: u8l = ((u8l & 0x7F) << 8) | arsc_bytes[p]; p += 1
        return arsc_bytes[p : p + u8l].decode("utf-8")

    def enc_len(val: int) -> bytes:
        return bytes([val]) if val < 0x80 else bytes([0x80 | (val >> 8), val & 0xFF])

    strings = [read_u8_str(12 + s0 + o) for o in offs]
    assert strings[14] == "抽卡版PVZ", f"Expected app_name at idx 14, got {strings[14]!r}"
    strings[14] = app_name

    new_offsets = []
    blob = bytearray()
    for s in strings:
        new_offsets.append(len(blob))
        u8 = s.encode("utf-8")
        u16_len = len(s.encode("utf-16-le")) // 2
        blob.extend(enc_len(u16_len))
        blob.extend(enc_len(len(u8)))
        blob.extend(u8)
        blob.append(0)
    while (s0 + len(blob)) % 4 != 0:
        blob.append(0)

    new_pool_sz = s0 + len(blob)
    pool_hdr = struct.pack("<HHI5I", 0x0001, 28, new_pool_sz, sc, 0, fl, s0, 0)
    off_table = struct.pack(f"<{sc}I", *new_offsets)
    rest = arsc_bytes[12 + pool_sz :]
    new_total = 12 + new_pool_sz + len(rest)
    top_hdr = struct.pack("<HHI", *struct.unpack_from("<HHI", arsc_bytes, 0)[:2], new_total) + arsc_bytes[8:12]
    return top_hdr + pool_hdr + off_table + bytes(blob) + rest


def build_edition(lang: str):
    print(f"\n================ BUILDING EDITION: {lang.upper()} ================")
    with zipfile.ZipFile(ORIG_APK) as z:
        orig_meta = z.read(META_ENTRY)
        orig_bundle = z.read(BUNDLE_ENTRY)
        orig_boot = z.read(BOOT_ENTRY)
        orig_guid = z.read(APPGUID_ENTRY).decode("utf-8", "replace")
        orig_arsc = z.read("resources.arsc")

    if lang == "cn":
        # Re-sign official CN Raw with unified keystore + dynamic guid from original metadata + FZKTK SDF atlas fix
        patched_bundle = patch_cn_bundle(orig_bundle)
        meta_hash = hashlib.md5(orig_meta).hexdigest()
        app_guid = md5_to_uuid(meta_hash)
        boot = bump_build_guid(orig_boot, meta_hash)
        unsigned = os.path.join(WORK, "unsigned_cn.apk")
        repack_apk(ORIG_APK, unsigned, {
            BUNDLE_ENTRY: patched_bundle,
            BOOT_ENTRY: boot,
            APPGUID_ENTRY: app_guid.encode("utf-8"),
        })
        final_apk = os.path.join(OUTPUT, f"PvZ-Gacha-0.60.0-CN-Raw-{BUILD_ID}.apk")
        sign_apk(unsigned, final_apk)
        return

    tr = load_translations(lang)
    print(f"  Loaded {len(tr)} {lang.upper()} translation entries.")
    patched_meta = patch_metadata(orig_meta, tr, lang)
    patched_bundle = patch_bundle(orig_bundle, tr, lang)
    app_title = "PvZ Rút Thẻ" if lang == "vi" else "PvZ Gacha"
    patched_arsc = patch_arsc_app_name(orig_arsc, app_title)

    meta_hash = hashlib.md5(patched_meta).hexdigest()
    app_guid = md5_to_uuid(meta_hash)
    boot = bump_build_guid(orig_boot, meta_hash)
    print(f"  [GUID] unity_app_guid: {orig_guid} -> {app_guid} | app_name={app_title!r}")

    unsigned = os.path.join(WORK, f"unsigned_{lang}.apk")
    with open(UI_FONT_LICENSE, "rb") as license_file:
        licenses = {UI_FONT_LICENSE_ENTRY: license_file.read()}
    replaced = repack_apk(ORIG_APK, unsigned, {
        BUNDLE_ENTRY: patched_bundle,
        META_ENTRY: patched_meta,
        BOOT_ENTRY: boot,
        APPGUID_ENTRY: app_guid.encode("utf-8"),
        "resources.arsc": patched_arsc,
    }, additions=licenses)
    print(f"  [Repack] replaced: {replaced}")
    label = "VI" if lang == "vi" else "EN"
    final_apk = os.path.join(OUTPUT, f"PvZ-Gacha-0.60.0-{label}-{BUILD_ID}.apk")
    sign_apk(unsigned, final_apk)


def main():
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    targets = ["vi", "en", "cn"] if arg == "all" else [arg]
    for t in targets:
        build_edition(t)


if __name__ == "__main__":
    main()
