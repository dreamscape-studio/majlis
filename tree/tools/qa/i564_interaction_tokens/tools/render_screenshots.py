#!/usr/bin/env python3
"""Render 390px interaction-token previews (I-564) with Pillow + Noto.

Previews only: they mirror the Dart token values and non-colour cues.
They are not Flutter goldens.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)
W = 390
EN = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
ENB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
AR = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
ARB = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"

# state: (fg, bg, border, accent)
LIGHT = dict(paper=(247, 248, 250), caption=(20, 33, 58), ring=(122, 94, 14),
             inner=(255, 255, 255), states={
    "base":     ((20,33,58), (255,255,255), (95,107,125), (122,94,14)),
    "focus":    ((20,33,58), (255,255,255), (122,94,14), (122,94,14)),
    "hover":    ((20,33,58), (234,240,250), (23,92,211), (23,92,211)),
    "pressed":  ((15,31,58), (214,226,245), (18,35,61), (18,35,61)),
    "disabled": ((67,83,107), (238,241,245), (95,107,125), (67,83,107)),
    "selected": ((255,255,255), (18,35,61), (122,94,14), (227,197,101)),
})
DARK = dict(paper=(10, 22, 40), caption=(237, 242, 248), ring=(227, 197, 101),
            inner=(10, 22, 40), states={
    "base":     ((237,242,248), (18,35,61), (147,167,192), (227,197,101)),
    "focus":    ((237,242,248), (18,35,61), (227,197,101), (227,197,101)),
    "hover":    ((237,242,248), (27,51,87), (127,179,247), (127,179,247)),
    "pressed":  ((255,255,255), (36,64,107), (227,197,101), (227,197,101)),
    "disabled": ((180,194,214), (22,42,71), (147,167,192), (180,194,214)),
    "selected": ((10,22,40), (227,197,101), (227,197,101), (10,22,40)),
})
ORDER = ["base", "focus", "hover", "pressed", "disabled", "selected"]
LABELS_EN = {"base": "Base", "focus": "Focus", "hover": "Hover",
             "pressed": "Pressed", "disabled": "Disabled — no connection",
             "selected": "Selected"}
LABELS_AR = {"base": "أساسي", "focus": "تركيز", "hover": "تمرير",
             "pressed": "ضغط", "disabled": "معطّل: لا اتصال",
             "selected": "محدّد"}
ACTION_EN, ACTION_AR = "Send message", "إرسال الرسالة"

def dashed_rounded(draw, box, radius, color, width=2, dash=6, gap=4):
    x0, y0, x1, y1 = box
    # straight edges dashed; corners approximated by the edge runs
    for x in range(x0 + radius, x1 - radius, dash + gap):
        draw.line([(x, y0), (min(x + dash, x1 - radius), y0)], fill=color, width=width)
        draw.line([(x, y1), (min(x + dash, x1 - radius), y1)], fill=color, width=width)
    for y in range(y0 + radius, y1 - radius, dash + gap):
        draw.line([(x0, y), (x0, min(y + dash, y1 - radius))], fill=color, width=width)
        draw.line([(x1, y), (x1, min(y + dash, y1 - radius))], fill=color, width=width)
    for cx, cy, a0 in [(x0+radius, y0+radius, 180), (x1-radius, y0+radius, 270),
                       (x1-radius, y1-radius, 0), (x0+radius, y1-radius, 90)]:
        draw.arc([cx-radius, cy-radius, cx+radius, cy+radius], a0, a0+90,
                 fill=color, width=width)

def render(name, pal, labels, action, rtl):
    cap_font = ImageFont.truetype(ARB if rtl else ENB, 13)
    font = ImageFont.truetype(AR if rtl else EN, 15)
    bold = ImageFont.truetype(ARB if rtl else ENB, 15)
    row_h, gap, top = 82, 14, 16
    H = top + len(ORDER) * (row_h + gap) + 8
    img = Image.new("RGB", (W, H), pal["paper"])
    draw = ImageDraw.Draw(img)
    y = top
    for state in ORDER:
        fg, bg, border, accent = pal["states"][state]
        # caption naming the state (never colour alone)
        if rtl:
            draw.text((W - 20, y), labels[state], font=cap_font,
                      fill=pal["caption"], anchor="ra")
        else:
            draw.text((20, y), labels[state], font=cap_font, fill=pal["caption"])
        box = [20, y + 28, W - 20, y + 28 + 48]
        if state == "hover":  # lift shadow
            draw.rounded_rectangle([box[0]+2, box[1]+5, box[2]+2, box[3]+5],
                                   radius=12, fill=(120, 130, 145))
        draw.rounded_rectangle(box, radius=12, fill=bg)
        if state == "disabled":
            dashed_rounded(draw, box, 12, border)
        else:
            draw.rounded_rectangle(box, radius=12, outline=border,
                                   width=3 if state in ("hover", "pressed", "selected") else 2)
        if state == "focus":  # double ring: inner gap ring + outer gold ring
            draw.rounded_rectangle([box[0]-4, box[1]-4, box[2]+4, box[3]+4],
                                   radius=15, outline=pal["inner"], width=2)
            draw.rounded_rectangle([box[0]-7, box[1]-7, box[2]+7, box[3]+7],
                                   radius=17, outline=pal["ring"], width=3)
        if state == "selected":  # leading bar + check
            bx = box[2] - 12 if rtl else box[0] + 6
            draw.rectangle([bx, box[1] + 8, bx + 6, box[3] - 8], fill=accent)
            cx = box[0] + 24 if rtl else box[2] - 24
            cy = (box[1] + box[3]) // 2
            draw.line([(cx-7, cy), (cx-2, cy+6), (cx+8, cy-7)], fill=accent, width=3)
        f = bold if state in ("pressed", "selected") else font
        cx = W // 2
        cy = (box[1] + box[3]) // 2
        draw.text((cx, cy), action, font=f, fill=fg, anchor="mm")
        if state == "hover":  # underline cue
            tw = draw.textlength(action, font=f)
            draw.line([(cx - tw/2, cy + 13), (cx + tw/2, cy + 13)],
                      fill=accent, width=2)
        y += row_h + gap
    img.save(OUT / name)
    print(name, img.size)

render("interaction-390-light-en.png", LIGHT, LABELS_EN, ACTION_EN, False)
render("interaction-390-dark-en.png", DARK, LABELS_EN, ACTION_EN, False)
render("interaction-390-light-ar.png", LIGHT, LABELS_AR, ACTION_AR, True)
render("interaction-390-dark-ar.png", DARK, LABELS_AR, ACTION_AR, True)
