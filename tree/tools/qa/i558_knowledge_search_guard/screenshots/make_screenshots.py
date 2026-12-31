#!/usr/bin/env python3
"""Render the four I-558 guard states at 390px phone width (Pillow, raqm).

These are state mock renders of the guard outcomes (empty / too long /
control characters / ok) in the Majlis navy+gold identity, not Flutter
widget captures: no Flutter SDK exists in this environment (NOT_RUN).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 390, 560
NAVY = (13, 27, 62)
GOLD = (201, 162, 39)
BG = (247, 245, 240)
INK = (24, 28, 40)
MUTED = (96, 104, 122)
CARD = (255, 255, 255)

AR = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ENB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


STATES = [
    ("01-empty", "بحث فارغ", "", "اكتب كلمة للبحث في المعرفة.",
     "empty — canSearch=false"),
    ("02-too-long", "بحث طويل جدًا", "ب" * 40 + "…",
     "بحث طويل جدًا؛ قُصّ إلى 120 حرفًا.", "tooLong — trimmed to 120 runes"),
    ("03-control", "أحرف تحكم", "مجلسة",
     "أُزيلت أحرف تحكم غير مسموحة من البحث.",
     "controlCharacters — stripped, safe to search"),
    ("04-ok", "بحث سليم", "مجلس المعرفة", "",
     "ok — sanitizedQuery passed to search"),
]


def render(name, title, query, message, caption):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 96], fill=NAVY)
    d.rectangle([0, 96, W, 100], fill=GOLD)
    d.text((W - 24, 30), "مجلس: المعرفة", font=font(AR, 26),
           fill=(255, 255, 255), anchor="ra", direction="rtl", language="ar")
    d.text((24, 122), title, font=font(AR, 22), fill=INK,
           anchor="la", direction="rtl", language="ar")
    # Search field (RTL: text right-aligned inside the card).
    d.rounded_rectangle([20, 168, W - 20, 228], radius=14, fill=CARD,
                        outline=GOLD, width=2)
    shown = query if query else "ابحث في المعرفة…"
    d.text((W - 40, 184), shown, font=font(AR, 20),
           fill=INK if query else MUTED, anchor="ra",
           direction="rtl", language="ar")
    # Guard message card.
    d.rounded_rectangle([20, 252, W - 20, 372], radius=14, fill=CARD,
                        outline=(222, 218, 208), width=1)
    if message:
        d.text((W - 40, 276), message, font=font(AR, 19), fill=INK,
               anchor="ra", direction="rtl", language="ar")
    else:
        d.text((W - 40, 276), "نتائج البحث تظهر هنا.", font=font(AR, 19),
               fill=MUTED, anchor="ra", direction="rtl", language="ar")
    d.text((24, H - 64), caption, font=font(EN, 15), fill=MUTED, anchor="la")
    d.text((24, H - 36), "I-558 knowledge search guard — 390px",
           font=font(ENB, 14), fill=NAVY, anchor="la")
    out = HERE / f"{name}.png"
    img.save(out)
    print(out.name, img.size, out.stat().st_size)


if __name__ == "__main__":
    for state in STATES:
        render(*state)
