#!/usr/bin/env python3
"""I-193 ZIP edge guard: encrypted / ZIP64 / nested entries. Fail closed.

Stdlib only, no network. Inspects central-directory metadata and raw
end-of-central-directory signatures only; never extracts, decompresses,
or reads entry payloads, so untrusted content is never unpacked.
Exit 0 = PASS, 1 = violations, 2 = unreadable / not a ZIP (including a
central-directory name flagged UTF-8 that is not valid UTF-8). The EOCD
record itself is validated: ZIP64 sentinels in it, multi-disk fields, and
any mismatch with the central directory it claims (cd_size hiding entries,
a fake EOCD in the comment) fail closed. Nested-archive suffixes are also
checked after stripping trailing dots/spaces Windows would strip
and trailing control whitespace (tab/newline/CR etc.).
"""
import argparse
import struct
import sys
import zipfile

NESTED_SUFFIXES = (".zip", ".jar", ".war", ".ear", ".apk", ".ipa", ".whl",
                   ".egg", ".cbz", ".epub", ".docx", ".xlsx", ".pptx", ".odt")
ZIP64_EOCD = b"PK\x06\x06"
ZIP64_LOCATOR = b"PK\x06\x07"
EOCD_SIG = b"PK\x05\x06"
CENTRAL_SIG = b"PK\x01\x02"
ALLOWED_METHODS = {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}
# Trailing characters stripped before the nested-suffix check: dots and
# spaces Windows strips, plus every C0 control / space (tab, newline, CR,
# VT, FF, ...) so control whitespace cannot disguise an archive suffix.
TRAILING_STRIP = "." + "".join(chr(c) for c in range(0x21))


def eocd_issues(raw, info_count=None):
    """Validate the end-of-central-directory record against the raw bytes.

    Fail closed on ZIP64 sentinels in the EOCD itself (0xFFFF entry counts,
    0xFFFFFFFF central-directory size/offset), on multi-disk EOCD fields,
    and on any inconsistency between the EOCD and the central directory it
    claims to describe -- e.g. cd_size=0 hiding real entries, or a fake
    EOCD record planted in the archive comment so a reader that trusts the
    last record sees zero entries while the real directory is still there.
    The central directory is walked by length fields only; entry names and
    payloads are never decoded or read here.
    """
    issues = []
    if not raw:
        return issues
    # EOCD is the last record: 22 fixed bytes + up to 65535 comment bytes.
    window_start = max(0, len(raw) - (22 + 65535))
    candidates = []
    pos = raw.find(EOCD_SIG, window_start)
    while pos != -1:
        if pos + 22 <= len(raw):
            comment_len = struct.unpack_from("<H", raw, pos + 20)[0]
            if pos + 22 + comment_len == len(raw):
                candidates.append(pos)
        pos = raw.find(EOCD_SIG, pos + 1)
    if not candidates:
        return ["MALFORMED_EOCD no end-of-central-directory record"]
    if len(candidates) > 1:
        # A second well-formed EOCD (e.g. planted in the comment) makes
        # readers disagree about the directory; fail closed.
        issues.append(f"MULTIPLE_EOCD_RECORDS count={len(candidates)}")
    pos = candidates[-1]
    (_sig, disk_no, cd_disk, entries_disk, entries_total,
     cd_size, cd_offset, _comment_len) = struct.unpack_from("<4sHHHHIIH", raw, pos)
    sentinel = False
    for field, value, mark in (("entries_on_disk", entries_disk, 0xFFFF),
                               ("entries_total", entries_total, 0xFFFF),
                               ("cd_size", cd_size, 0xFFFFFFFF),
                               ("cd_offset", cd_offset, 0xFFFFFFFF)):
        if value == mark:
            issues.append(f"ZIP64_EOCD_SENTINEL {field}={value:#x}")
            sentinel = True
    if disk_no or cd_disk or (not sentinel and entries_disk != entries_total):
        issues.append(f"MULTI_DISK_EOCD disk={disk_no} cd_disk={cd_disk} "
                      f"entries_on_disk={entries_disk} entries_total={entries_total}")
    if sentinel:
        return issues
    if info_count is not None and entries_total != info_count:
        issues.append(f"EOCD_COUNT_MISMATCH eocd_entries={entries_total} "
                      f"listed_entries={info_count}")
    # A self-extracting prefix shifts every offset by a constant; anything
    # else (cd_size lying, fake EOCD in the comment) leaves the claimed
    # directory somewhere that does not walk cleanly to this record.
    concat = pos - (cd_offset + cd_size)
    if concat < 0:
        issues.append(f"MALFORMED_EOCD cd_offset+cd_size={cd_offset + cd_size} "
                      f"past eocd at {pos}")
        return issues
    cursor = cd_offset + concat
    for index in range(entries_total):
        if raw[cursor:cursor + 4] != CENTRAL_SIG or cursor + 46 > pos:
            issues.append(f"MALFORMED_CENTRAL_DIRECTORY entry={index} "
                          f"at={cursor} eocd_at={pos}")
            return issues
        name_len, extra_len, comment_len = struct.unpack_from("<HHH", raw, cursor + 28)
        cursor += 46 + name_len + extra_len + comment_len
        if cursor > pos:
            issues.append(f"MALFORMED_CENTRAL_DIRECTORY entry={index} "
                          f"overruns eocd at {pos}")
            return issues
    if cursor != pos:
        issues.append(f"MALFORMED_EOCD central directory ends at {cursor}, "
                      f"eocd at {pos}")
    return issues


def extra_field_ids(extra):
    """Yield extra-field header IDs; raise ValueError if malformed."""
    pos = 0
    while pos < len(extra):
        if pos + 4 > len(extra):
            raise ValueError("truncated extra field header")
        field_id, size = struct.unpack_from("<HH", extra, pos)
        pos += 4
        if pos + size > len(extra):
            raise ValueError("truncated extra field body")
        yield field_id
        pos += size


def inspect_infos(infos, raw=b"", max_entries=10000,
                  max_total_uncompressed=512 * 1024 * 1024, max_ratio=200):
    """Return a list of violation strings for ZipInfo-like entries."""
    issues = []
    if len(infos) > max_entries:
        issues.append(f"TOO_MANY_ENTRIES count={len(infos)} limit={max_entries}")
    if ZIP64_EOCD in raw:
        issues.append("ZIP64_EOCD_RECORD present")
    if ZIP64_LOCATOR in raw:
        issues.append("ZIP64_EOCD_LOCATOR present")
    issues.extend(eocd_issues(raw, info_count=len(infos) if raw else None))
    total = 0
    for info in infos:
        name = info.filename or ""
        if info.flag_bits & 0x1:
            issues.append(f"ENCRYPTED_ENTRY {name}")
        if info.flag_bits & 0x40:
            issues.append(f"STRONG_ENCRYPTION {name}")
        if info.flag_bits & 0x2000:
            issues.append(f"MASKED_LOCAL_HEADER {name}")
        try:
            ids = list(extra_field_ids(info.extra or b""))
        except ValueError as exc:
            issues.append(f"MALFORMED_EXTRA {name}: {exc}")
            ids = []
        if 0x0001 in ids:
            issues.append(f"ZIP64_EXTRA {name}")
        if 0x0017 in ids:
            issues.append(f"STRONG_ENCRYPTION_EXTRA {name}")
        if info.file_size == 0xFFFFFFFF or info.compress_size == 0xFFFFFFFF:
            issues.append(f"ZIP64_SIZE_SENTINEL {name}")
        if getattr(info, "header_offset", 0) == 0xFFFFFFFF:
            issues.append(f"ZIP64_OFFSET_SENTINEL {name}")
        if getattr(info, "extract_version", 0) >= 45:
            issues.append(f"ZIP64_VERSION_NEEDED {name} v={info.extract_version}")
        if getattr(info, "volume", 0):
            issues.append(f"MULTI_DISK_ENTRY {name} disk={info.volume}")
        # Windows strips trailing dots/spaces from path components, so
        # "inner.zip." and "inner.zip " extract as inner.zip there; strip
        # trailing control whitespace (tab/newline/CR/VT/FF and other C0
        # controls) too, so "inner.zip\t" cannot hide the suffix either.
        last = name.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]
        if last.rstrip(TRAILING_STRIP).lower().endswith(NESTED_SUFFIXES):
            issues.append(f"NESTED_ARCHIVE {name}")
        if info.compress_type not in ALLOWED_METHODS:
            issues.append(f"UNSUPPORTED_METHOD {name} method={info.compress_type}")
        total += max(0, info.file_size)
        if info.compress_size > 0 and info.file_size > max_ratio * info.compress_size \
                and info.file_size > 1024 * 1024:
            issues.append(f"EXCESSIVE_RATIO {name}")
    if total > max_total_uncompressed:
        issues.append(f"TOTAL_TOO_LARGE total={total} limit={max_total_uncompressed}")
    return issues


def inspect_zip(path, **limits):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        return None, [f"UNREADABLE {exc}"]
    try:
        with zipfile.ZipFile(path) as zf:
            infos = zf.infolist()
    except (zipfile.BadZipFile, OSError, RuntimeError,
            UnicodeDecodeError, struct.error) as exc:
        # A central-directory name flagged UTF-8 (0x800) but not valid
        # UTF-8 raises UnicodeDecodeError inside zipfile; that is a
        # malformed archive (exit 2), never a traceback.
        sentinels = [i for i in eocd_issues(raw)
                     if i.startswith("ZIP64_EOCD_SENTINEL")]
        if sentinels:
            # ZIP64 sentinels are a violation (exit 1) even when zipfile
            # itself refuses the archive before listing entries.
            return 0, sentinels
        return None, [f"NOT_A_ZIP {exc}"]
    # Only signatures can appear in the tail; scan raw bytes, no payload read.
    return len(infos), inspect_infos(infos, raw=raw, **limits)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive")
    ap.add_argument("--max-entries", type=int, default=10000)
    args = ap.parse_args(argv)
    count, issues = inspect_zip(args.archive, max_entries=args.max_entries)
    if count is None:
        print("FAIL " + "; ".join(issues))
        return 2
    if issues:
        for issue in issues:
            print("FAIL " + issue)
        return 1
    print(f"PASS entries={count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
