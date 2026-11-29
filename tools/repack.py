"""Rebuild an APK from a source APK, replacing specified entries cleanly.

- Preserves compress_type for every entry.
- Strips old JAR signatures (META-INF/*.SF/*.RSA/*.DSA/MANIFEST.MF) for re-signing.
- 4-byte aligns STORED entries (4096-byte aligns any STORED .so) per Android 11+ / Unity mmap requirements.
"""
import zipfile

ALIGN_DEFAULT = 4
ALIGN_SO = 4096


def _is_old_sig(name: str) -> bool:
    if not name.startswith("META-INF/"):
        return False
    base = name.rsplit("/", 1)[-1].upper()
    return base == "MANIFEST.MF" or base.endswith((".SF", ".RSA", ".DSA"))


def repack_apk(
    src_apk: str,
    out_apk: str,
    replacements: dict[str, bytes] | None = None,
    *,
    additions: dict[str, bytes] | None = None,
) -> list[str]:
    replacements = replacements or {}
    replaced = []
    with zipfile.ZipFile(src_apk, "r") as zin, zipfile.ZipFile(out_apk, "w") as zout:
        for info in zin.infolist():
            name = info.filename
            if _is_old_sig(name):
                continue
            if name in replacements:
                data = replacements[name]
                replaced.append(name)
            else:
                data = zin.read(name)
            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.internal_attr = info.internal_attr
            zi.create_system = info.create_system
            if zi.compress_type == zipfile.ZIP_STORED:
                align = ALIGN_SO if name.endswith(".so") else ALIGN_DEFAULT
                offset = zout.fp.tell()
                nlen = len(name.encode("utf-8"))
                pad = (align - (offset + 30 + nlen) % align) % align
                zi.extra = b"\x00" * pad
            zout.writestr(zi, data)
        for name, data in (additions or {}).items():
            if name in zout.NameToInfo:
                raise ValueError(f"APK entry already exists: {name}")
            zout.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)
    return replaced
