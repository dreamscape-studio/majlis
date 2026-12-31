#!/usr/bin/env python3
"""Render 390px status-token previews (I-556) with Pillow + Noto fonts.

Previews only: they mirror the Dart token values to show layout at 100%
and 200% text scale. They are not Flutter goldens.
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

LIGHT = dict(bg=(247,248,250), card=(255,255,255), text=(20,33,58), accent=(122,94,14),
             info=(23,92,211), warning=(154,98,6), error=(180,35,24), success=(27,122,77))
DARK = dict(bg=(10,22,40), card=(18,35,61), text=(237,242,248), accent=(227,197,101),
            info=(127,179,247), warning=(255,180,84), error=(255,138,122), success=(62,207,142))

ROWS_EN = [("info","Info","Sync finished. Everything is up to date."),
           ("warning","Warning","Storage is almost full. Free up space soon."),
           ("error","Error","Could not send. Check the connection and retry."),
           ("success","Success","Saved. The change is now live for the team.")]
ROWS_AR = [("info","معلومة","اكتملت المزامنة وكل شيء محدّث الآن."),
           ("warning","تحذير","مساحة التخزين أوشكت على الامتلاء، حرّر مساحة قريبًا حتى لا تتوقف المزامنة."),
           ("error","خطأ","تعذّر الإرسال. تحقق من الاتصال ثم حاول مرة أخرى."),
           ("success","نجاح","تم الحفظ وأصبح التغيير ظاهرًا للفريق الآن.")]

def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def icon(draw, kind, cx, cy, r, color):
    if kind == "warning":
        draw.polygon([(cx,cy-r),(cx-r,cy+r),(cx+r,cy+r)], outline=color, width=2)
        draw.line([(cx,cy-2),(cx,cy+4)], fill=color, width=2)
        draw.ellipse([cx-1,cy+6,cx+1,cy+8], fill=color)
    elif kind == "error":
        pts=[(cx-r*0.7,cy-r),(cx+r*0.7,cy-r),(cx+r,cy-r*0.7),(cx+r,cy+r*0.7),
             (cx+r*0.7,cy+r),(cx-r*0.7,cy+r),(cx-r,cy+r*0.7),(cx-r,cy-r*0.7)]
        draw.polygon(pts, outline=color, width=2)
        draw.line([(cx-4,cy-4),(cx+4,cy+4)], fill=color, width=2)
        draw.line([(cx+4,cy-4),(cx-4,cy+4)], fill=color, width=2)
    elif kind == "success":
        draw.ellipse([cx-r,cy-r,cx+r,cy+r], outline=color, width=2)
        draw.line([(cx-5,cy),(cx-1,cy+5),(cx+6,cy-5)], fill=color, width=2)
    else:
        draw.ellipse([cx-r,cy-r,cx+r,cy+r], outline=color, width=2)
        draw.ellipse([cx-1,cy-r+4,cx+1,cy-r+6], fill=color)
        draw.line([(cx,cy-2),(cx,cy+6)], fill=color, width=2)

def render(name, palette, rows, scale, rtl):
    label_font = ImageFont.truetype(ARB if rtl else ENB, int(14*scale))
    body_font = ImageFont.truetype(AR if rtl else EN, int(14*scale))
    lh = int(14*scale*(1.7 if rtl else 1.45))
    pad = 16 if scale > 1 else 12
    # measure
    tmp = Image.new("RGB",(W,10)); d = ImageDraw.Draw(tmp)
    heights=[]
    for kind,label,msg in rows:
        lines = wrap(d, msg, body_font, W-32-pad*2-(0 if scale>1 else 36))
        heights.append(pad*2 + lh + (len(lines)*lh if scale>1 else max(lh, len(lines)*lh)))
    H = 16 + sum(heights) + 12*len(rows) + 16
    img = Image.new("RGB",(W,H),palette["bg"]); draw = ImageDraw.Draw(img)
    y=16
    for (kind,label,msg),h in zip(rows,heights):
        draw.rounded_rectangle([16,y,W-16,y+h], radius=12, fill=palette["card"],
                               outline=palette[kind], width=2)
        # gold leading rule (right in RTL, left in LTR)
        rx = W-16-5 if rtl else 16
        draw.rectangle([rx,y+10,rx+5,y+h-10], fill=palette["accent"])
        lines = wrap(draw, msg, body_font, W-32-pad*2-(0 if scale>1 else 36))
        if rtl:
            icon(draw,kind,W-16-pad-12,y+pad+12,10,palette[kind])
            draw.text((W-16-pad-32,y+pad),label,font=label_font,fill=palette[kind],anchor="ra")
            ty = y+pad+(lh if scale>1 else 0)
            tx = W-16-pad if scale>1 else W-16-pad-32
            if scale==1:
                # label+message stacked on the right side at 100% too for clarity
                ty = y+pad+lh
            for ln in lines:
                draw.text((tx,ty),ln,font=body_font,fill=palette["text"],anchor="ra"); ty+=lh
        else:
            icon(draw,kind,16+pad+12,y+pad+12,10,palette[kind])
            draw.text((16+pad+32,y+pad),label,font=label_font,fill=palette[kind])
            ty = y+pad+lh
            tx = 16+pad if scale>1 else 16+pad+32
            for ln in lines:
                draw.text((tx,ty),ln,font=body_font,fill=palette["text"]); ty+=lh
        y += h+12
    img.save(OUT/name)
    print(name, img.size)

render("status-390-light-100.png", LIGHT, ROWS_EN, 1.0, False)
render("status-390-dark-100.png", DARK, ROWS_AR, 1.0, True)
render("status-390-light-200.png", LIGHT, ROWS_AR, 2.0, True)
render("status-390-dark-200.png", DARK, ROWS_EN, 2.0, False)
