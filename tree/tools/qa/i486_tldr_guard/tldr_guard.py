#!/usr/bin/env python3
"""I-486 tldr guard.

Fails closed when an Arabic message longer than 800 characters has no
tldr, or when a tldr is longer than 200 characters.

Lengths count Unicode code points after stripping leading/trailing
whitespace. A message counts as Arabic when it contains at least one
character in an Arabic Unicode block. An inline first line starting
with "TL;DR:" counts as the tldr and the rest as the message body.
A tldr made only of whitespace and invisible/format characters counts
as missing (R1, Muse 16 review seq 22670).

Exit codes: 0 = ok, 1 = violation, 2 = usage / unreadable input.
"""
import argparse
import json
import sys
import unicodedata

MAX_MESSAGE_WITHOUT_TLDR = 800
MAX_TLDR = 200

ARABIC_RANGES = (
    (0x0600, 0x06FF),  # Arabic
    (0x0750, 0x077F),  # Arabic Supplement
    (0x0870, 0x089F),  # Arabic Extended-B (R1)
    (0x08A0, 0x08FF),  # Arabic Extended-A
    (0xFB50, 0xFDFF),  # Arabic Presentation Forms-A
    (0xFE70, 0xFEFF),  # Arabic Presentation Forms-B
    (0x10EFD, 0x10EFF),  # Arabic Extended-C (R1)
)

# Invisible characters that are not category Cf (default-ignorable and
# filler characters). Category Cf (ZWSP, ZWNJ, ZWJ, bidi controls, BOM,
# soft hyphen, word joiner, ...) is handled by category below.
INVISIBLE_RANGES = (
    (0x034F, 0x034F),  # combining grapheme joiner
    (0x115F, 0x1160),  # Hangul choseong/jungseong fillers
    (0x17B4, 0x17B5),  # Khmer inherent aq/aa
    (0x180B, 0x180F),  # Mongolian free variation selectors / vowel sep.
    (0x3164, 0x3164),  # Hangul filler
    (0xFE00, 0xFE0F),  # variation selectors
    (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
    (0xFFF0, 0xFFF8),  # specials
    (0x1BCA0, 0x1BCA3),  # shorthand format controls
    (0x1D173, 0x1D17A),  # musical begin/end beam etc.
    (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
)


def is_invisible(ch):
    if ch.isspace() or unicodedata.category(ch) == "Cf":
        return True
    return any(lo <= ord(ch) <= hi for lo, hi in INVISIBLE_RANGES)


def has_visible_content(text):
    """True when text holds at least one visible character (R1)."""
    return any(not is_invisible(ch) for ch in text)



def is_arabic(text):
    return any(
        lo <= ord(ch) <= hi for ch in text for lo, hi in ARABIC_RANGES
    )


def split_inline_tldr(text):
    """Return (body, tldr_or_None) extracting a leading TL;DR: line."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        stripped = line.strip()
        for marker in ("TL;DR:", "TLDR:", "tldr:"):
            if stripped.startswith(marker):
                tldr = stripped[len(marker):].strip()
                body = "\n".join(lines[i + 1:])
                return body, tldr
        return text, None
    return text, None


def check_message(text, tldr=None):
    """Return a list of violation strings for one message."""
    if not isinstance(text, str):
        return ["INVALID_MESSAGE text is not a string"]
    if tldr is not None and not isinstance(tldr, str):
        return ["INVALID_TLDR tldr is not a string"]
    body, inline_tldr = split_inline_tldr(text)
    if tldr is None:
        tldr = inline_tldr
        effective = body
    else:
        effective = text
    violations = []
    msg_len = len(effective.strip())
    if msg_len == 0 or not has_visible_content(effective):
        violations.append("EMPTY_MESSAGE message text is empty")
        return violations
    # R1: an invisible/format-only tldr counts as missing, so its
    # effective length is 0 for both the missing and too-long checks.
    if isinstance(tldr, str) and has_visible_content(tldr):
        tldr_len = len(tldr.strip())
    else:
        tldr_len = 0
    has_tldr = tldr_len > 0
    if has_tldr and tldr_len > MAX_TLDR:
        violations.append(
            "TLDR_TOO_LONG tldr is %d chars, limit is %d"
            % (tldr_len, MAX_TLDR)
        )
    if is_arabic(effective) and msg_len > MAX_MESSAGE_WITHOUT_TLDR and not has_tldr:
        violations.append(
            "MISSING_TLDR Arabic message is %d chars (over %d) with no tldr"
            % (msg_len, MAX_MESSAGE_WITHOUT_TLDR)
        )
    return violations


def load_messages(path):
    """Load messages from a .json file or a plain-text file.

    JSON may be {"text": ..., "tldr": ...}, {"messages": [...]}, or a
    list of such objects / plain strings. Plain text is one message.
    Raises ValueError/OSError/UnicodeDecodeError on bad input.
    """
    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")  # strict: invalid UTF-8 is an error
    if path.lower().endswith(".json"):
        data = json.loads(text)
        if isinstance(data, dict) and "messages" in data:
            data = data["messages"]
        if isinstance(data, dict):
            data = [data]
        if not isinstance(data, list) or not data:
            raise ValueError("JSON must hold a message object or a non-empty list")
        messages = []
        for item in data:
            if isinstance(item, str):
                messages.append((item, None))
            elif isinstance(item, dict) and "text" in item:
                messages.append((item["text"], item.get("tldr")))
            else:
                raise ValueError('each message needs a "text" field')
        return messages
    return [(text, None)]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Fail when a long Arabic message lacks a tldr "
                    "or a tldr exceeds 200 characters.")
    parser.add_argument("message", help="message file (.txt or .json)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--tldr", help="file containing the tldr text")
    group.add_argument("--tldr-text", help="the tldr text itself")
    args = parser.parse_args(argv)

    try:
        messages = load_messages(args.message)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print("ERROR UNREADABLE %s: %s" % (args.message, exc))
        return 2

    cli_tldr = None
    if args.tldr_text is not None:
        cli_tldr = args.tldr_text
    elif args.tldr is not None:
        try:
            with open(args.tldr, "rb") as fh:
                cli_tldr = fh.read().decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print("ERROR UNREADABLE %s: %s" % (args.tldr, exc))
            return 2
    if cli_tldr is not None and len(messages) != 1:
        print("ERROR USAGE --tldr applies to a single message only")
        return 2

    all_violations = []
    for idx, (text, tldr) in enumerate(messages):
        if cli_tldr is not None:
            tldr = cli_tldr
        for violation in check_message(text, tldr):
            all_violations.append("message[%d] %s" % (idx, violation))

    if all_violations:
        for violation in all_violations:
            print("FAIL " + violation)
        return 1
    print("OK %d message(s) pass the tldr guard" % len(messages))
    return 0


if __name__ == "__main__":
    sys.exit(main())
