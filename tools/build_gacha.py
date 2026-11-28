"""End-to-end APK builder for PvZ Gacha / Card Drawing v0.60.0 (EN, VI, and CN-Raw).

Features:
- Patches all 5 embedded CJK TTF Font objects inside data.unity3d with PvZ2_VH_Bold.ttf
  so all 10 Dynamic TMP_FontAsset objects render 100% Vietnamese accents & crisp Latin.
- Replaces all 47 localized UI/SFX Texture2D assets (EN or VI).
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

import UnityPy
from PIL import Image
from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "source")
WORK = os.path.join(ROOT, "work")
OUTPUT = os.path.join(ROOT, "output")
TRANS = os.path.join(ROOT, "translations")
os.makedirs(WORK, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

ORIG_APK = os.environ.get("PVZ_ORIG_APK", os.path.join(SOURCE, "PvZ_Gacha_0.60.0_Official.apk"))
FONT_TTF = os.environ.get("PVZ_FONT_TTF", os.path.join(ROOT, "tools", "PvZ2_VH_Bold.ttf"))
JAVA_EXE = os.environ.get("JAVA_EXE", "java")
UBER_SIGNER = os.environ.get("UBER_SIGNER", os.path.join(ROOT, "tools", "uber-apk-signer.jar"))
KEYSTORE = os.environ.get("PVZ_KEYSTORE", "")
KS_ALIAS = os.environ.get("PVZ_KS_ALIAS", "")
KS_PASS = os.environ.get("PVZ_KS_PASS", "")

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


def inject_latin_vi_into_font(font_bytes: bytes, src_ttf_bytes: bytes) -> tuple[bytes, int]:
    """Inject crisp Latin + complete Vietnamese diacritic glyphs from PvZ2_VH_Bold.ttf into a CJK TTF."""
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
        if (0x0020 <= code <= 0x024F)
        or (0x1EA0 <= code <= 0x1EFF)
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


def patch_bundle(orig_bundle: bytes, tr: dict[str, str], lang: str) -> bytes:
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

    src_ttf_bytes = open(FONT_TTF, "rb").read()
    tr_b = {k.encode("utf-8"): v.encode("utf-8") for k, v in tr.items()}
    max_klen = max((len(k) for k in tr_b), default=0)

    font_n = 0
    tex_n = 0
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
                        new_font_bytes, cnt = inject_latin_vi_into_font(font_bytes, src_ttf_bytes)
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
        elif tn == "MonoBehaviour":
            raw = o.get_raw_data()
            if not any(b in raw for b in (b"\xe4", b"\xe5", b"\xe6", b"\xe7", b"\xe8", b"\xe9")):
                continue
            cls = script_cls(o)
            if cls not in TRANSLATABLE_MB_CLASSES:
                continue
            new_raw, hits = splice_framed_strings(raw, tr_b, max_klen)
            if hits:
                o.set_raw_data(new_raw)
                mb_objs += 1
                mb_sites += hits

    print(f"  [Bundle {lang.upper()}] fonts={font_n}, textures={tex_n}, MB_objs={mb_objs}, MB_sites={mb_sites}")
    out_bytes = env.file.save(packer="lz4")
    print(f"  [Bundle {lang.upper()}] saved LZ4 bundle ({len(out_bytes):,} bytes) in {time.time() - t0:.1f}s")
    return out_bytes


def sign_apk(unsigned_apk: str, final_apk: str):
    sign_dir = os.path.join(WORK, "sign_tmp")
    shutil.rmtree(sign_dir, ignore_errors=True)
    os.makedirs(sign_dir, exist_ok=True)
    cmd = [JAVA_EXE, "-jar", UBER_SIGNER, "-a", unsigned_apk, "--skipZipAlign", "-o", sign_dir]
    if KEYSTORE:
        cmd.extend(["--ks", KEYSTORE, "--ksAlias", KS_ALIAS, "--ksPass", KS_PASS, "--ksKeyPass", KS_PASS])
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
        # Re-sign official CN Raw with unified keystore + dynamic guid from original metadata
        meta_hash = hashlib.md5(orig_meta).hexdigest()
        app_guid = md5_to_uuid(meta_hash)
        boot = bump_build_guid(orig_boot, meta_hash)
        unsigned = os.path.join(WORK, "unsigned_cn.apk")
        repack_apk(ORIG_APK, unsigned, {
            BOOT_ENTRY: boot,
            APPGUID_ENTRY: app_guid.encode("utf-8"),
        })
        final_apk = os.path.join(OUTPUT, "PvZ-Gacha-0.60.0-CN-Raw-B.0.1.apk")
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
    replaced = repack_apk(ORIG_APK, unsigned, {
        BUNDLE_ENTRY: patched_bundle,
        META_ENTRY: patched_meta,
        BOOT_ENTRY: boot,
        APPGUID_ENTRY: app_guid.encode("utf-8"),
        "resources.arsc": patched_arsc,
    })
    print(f"  [Repack] replaced: {replaced}")
    label = "VI" if lang == "vi" else "EN"
    final_apk = os.path.join(OUTPUT, f"PvZ-Gacha-0.60.0-{label}-B.0.1.apk")
    sign_apk(unsigned, final_apk)


def main():
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    targets = ["vi", "en", "cn"] if arg == "all" else [arg]
    for t in targets:
        build_edition(t)


if __name__ == "__main__":
    main()
