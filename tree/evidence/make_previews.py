#!/usr/bin/env python3
"""Drawn 390x844 previews for I-07 (NOT Flutter screenshots).

Font rule (review R5): NotoSansArabic has no Latin glyphs and
NotoSans has no Arabic, so every mixed line is drawn as script runs,
each run in its own font (Arabic runs shaped/bidi via libraqm).
No icon-font or emoji glyphs: icons are vector shapes, so nothing
renders as a missing-glyph box.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path(__file__).resolve().parent / 'screenshots'
OUT.mkdir(exist_ok=True)
W, H = 390, 844
NAVY, GOLD, SURFACE, INK, MUTED, CARD = (
    (18, 38, 58), (201, 162, 39), (247, 243, 234), (26, 26, 26),
    (110, 105, 95), (255, 255, 255))
AR = '/usr/share/fonts/truetype/noto/NotoSansArabic-%s.ttf'
LA = '/usr/share/fonts/truetype/noto/NotoSans-%s.ttf'
_cache = {}


def font(script, size, bold=False):
    key = (script, size, bold)
    if key not in _cache:
        path = (AR if script == 'ar' else LA) % ('Bold' if bold else 'Regular')
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def A(text, size=14, bold=False, color=INK):
    return (text, font('ar', size, bold), color, 'rtl')


def L(text, size=14, bold=False, color=INK):
    return (text, font('la', size, bold), color, 'ltr')


def seg_w(d, seg):
    text, f, _, direction = seg
    return d.textlength(text, font=f, direction=direction,
                        language='ar' if direction == 'rtl' else 'en')


def draw_rtl(d, right_x, y, segments):
    """Logical-order segments laid out right to left."""
    cursor = right_x
    for seg in segments:
        w = seg_w(d, seg)
        text, f, color, direction = seg
        d.text((cursor - w, y), text, font=f, fill=color,
               direction=direction,
               language='ar' if direction == 'rtl' else 'en')
        cursor -= w
    return cursor


def draw_ltr(d, left_x, y, segments):
    cursor = left_x
    for seg in segments:
        text, f, color, direction = seg
        d.text((cursor, y), text, font=f, fill=color,
               direction=direction,
               language='ar' if direction == 'rtl' else 'en')
        cursor += seg_w(d, seg)
    return cursor


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(box, radius=radius, **kw)


def icon(d, kind, cx, cy, s=15, color=NAVY):
    """Vector type icons mirroring the code's Material icons."""
    if kind in ('doc', 'note'):
        d.rectangle([cx - s * .62, cy - s, cx + s * .62, cy + s],
                    outline=color, width=2)
        d.line([cx + s * .2, cy - s, cx + s * .62, cy - s * .58],
               fill=color, width=2)
        for i, frac in enumerate((-.35, -.05, .25)):
            d.line([cx - s * .4, cy + s * frac,
                    cx + s * (.4 if i < 2 else .1), cy + s * frac],
                   fill=color, width=2)
    elif kind == 'image':
        d.rectangle([cx - s, cy - s * .8, cx + s, cy + s * .8],
                    outline=color, width=2)
        d.ellipse([cx - s * .55, cy - s * .55, cx - s * .15, cy - s * .15],
                  outline=color, width=2)
        d.line([cx - s, cy + s * .8, cx - s * .1, cy - s * .05,
                cx + s * .35, cy + s * .4, cx + s * .62, cy + s * .05,
                cx + s, cy + s * .8], fill=color, width=2)
    elif kind == 'archive':
        d.rectangle([cx - s * .8, cy - s, cx + s * .8, cy + s],
                    outline=color, width=2)
        for frac in (-.6, -.3, 0, .3):
            d.rectangle([cx - 2, cy + s * frac, cx + 2, cy + s * frac + 4],
                        fill=color)
    elif kind == 'link':
        d.ellipse([cx - s, cy - s * .45, cx + s * .15, cy + s * .7],
                  outline=color, width=2)
        d.ellipse([cx - s * .15, cy - s * .7, cx + s, cy + s * .45],
                  outline=color, width=2)
    elif kind == 'search':
        d.ellipse([cx - s * .75, cy - s * .75, cx + s * .35, cy + s * .35],
                  outline=color, width=2)
        d.line([cx + s * .3, cy + s * .3, cx + s * .85, cy + s * .85],
               fill=color, width=3)
    elif kind == 'sort':
        for i, frac in enumerate((-.6, -.2, .2)):
            d.line([cx - s * .8, cy + s * frac,
                    cx + s * (.8 - i * .45), cy + s * frac],
                   fill=color, width=2)
        d.line([cx + s * .55, cy + s * .45, cx + s * .55, cy + s * .95],
               fill=color, width=2)
        d.polygon([(cx + s * .3, cy + s * .7), (cx + s * .8, cy + s * .7),
                   (cx + s * .55, cy + s)], fill=color)
    elif kind == 'lock':
        d.rectangle([cx - s * .7, cy - s * .1, cx + s * .7, cy + s],
                    outline=color, width=2)
        d.arc([cx - s * .45, cy - s, cx + s * .45, cy + s * .35],
              180, 360, fill=color, width=2)
        d.ellipse([cx - 3, cy + s * .3, cx + 3, cy + s * .3 + 6], fill=color)
    elif kind == 'folder':
        d.polygon([(cx - s, cy + s * .8), (cx - s, cy - s * .55),
                   (cx - s * .25, cy - s * .55), (cx, cy - s * .25),
                   (cx + s, cy - s * .25), (cx + s, cy + s * .8)],
                  outline=color, width=2)
    elif kind == 'cloud_off':
        d.arc([cx - s, cy - s * .6, cx + s * .2, cy + s * .7], 90, 300,
              fill=color, width=2)
        d.arc([cx - s * .3, cy - s, cx + s, cy + s * .7], 200, 40,
              fill=color, width=2)
        d.line([cx - s * .8, cy + s * .8, cx + s * .8, cy - s * .8],
               fill=(180, 60, 50), width=3)
    elif kind == 'download':
        d.line([cx, cy - s, cx, cy + s * .45], fill=color, width=3)
        d.polygon([(cx - s * .45, cy + s * .1), (cx + s * .45, cy + s * .1),
                   (cx, cy + s * .65)], fill=color)
        d.line([cx - s * .8, cy + s, cx + s * .8, cy + s], fill=color, width=3)
    elif kind == 'copy':
        d.rectangle([cx - s * .35, cy - s * .35, cx + s * .75, cy + s * .75],
                    outline=color, width=2)
        d.rectangle([cx - s * .75, cy - s * .75, cx + s * .35, cy + s * .35],
                    outline=color, width=2)
    elif kind == 'chevron_down':
        d.line([cx - s * .6, cy - s * .3, cx, cy + s * .35, cx + s * .6,
                cy - s * .3], fill=color, width=3)
    elif kind == 'filter_off':
        d.polygon([(cx - s, cy - s * .7), (cx + s, cy - s * .7),
                   (cx + s * .25, cy + s * .1), (cx + s * .25, cy + s * .8),
                   (cx - s * .25, cy + s * .8), (cx - s * .25, cy + s * .1)],
                  outline=color, width=2)
        d.line([cx - s * .85, cy + s * .85, cx + s * .85, cy - s * .85],
               fill=(180, 60, 50), width=3)


def base():
    img = Image.new('RGB', (W, H), SURFACE)
    return img, ImageDraw.Draw(img)


def footer(d):
    draw_rtl(d, W - 16, H - 30,
             [A('معاينة مرسومة ', 12, color=MUTED),
              L('- ', 12, color=MUTED),
              A('ليست لقطة ', 12, color=MUTED),
              L('Flutter', 12, color=MUTED),
              L('390x844 - ', 12, color=MUTED)])


def appbar(d, title_segments, rtl=True, sub_segments=None):
    d.rectangle([0, 0, W, 86], fill=NAVY)
    if rtl:
        draw_rtl(d, W - 16, 14, title_segments)
        if sub_segments:
            draw_rtl(d, W - 16, 50, sub_segments)
    else:
        draw_ltr(d, 16, 14, title_segments)
        if sub_segments:
            draw_ltr(d, 16, 50, sub_segments)


def chip(d, x, y, segments, selected=False, rtl=True):
    w = sum(seg_w(d, s) for s in segments) + 24
    box = [x - w, y, x, y + 34] if rtl else [x, y, x + w, y + 34]
    rrect(d, box, 17, fill=NAVY if selected else CARD,
          outline=GOLD if selected else (200, 195, 185), width=2 if selected else 1)
    segs = [(t, f, (255, 255, 255) if selected else INK, dr)
            for t, f, _, dr in segments]
    if rtl:
        draw_rtl(d, x - 12, y + 5, segs)
        return x - w - 8
    draw_ltr(d, x + 12, y + 5, segs)
    return x + w + 8


def button(d, x, y, segments, filled=True, rtl=True):
    w = sum(seg_w(d, s) for s in segments) + 36
    box = [x - w, y, x, y + 38] if rtl else [x, y, x + w, y + 38]
    rrect(d, box, 21, fill=NAVY if filled else CARD,
          outline=NAVY, width=1)
    segs = [(t, f, (255, 255, 255) if filled else NAVY, dr)
            for t, f, _, dr in segments]
    if rtl:
        draw_rtl(d, x - 18, y + 6, segs)
        return x - w - 10
    draw_ltr(d, x + 18, y + 6, segs)
    return x + w + 10


def row_ar(d, y, kind, name, owner, size, relative, badge=None):
    rrect(d, [12, y, W - 12, y + 78], 10, fill=CARD)
    icon(d, kind, W - 42, y + 39)
    draw_rtl(d, W - 72, y + 10, [L(name, 14, bold=True)])
    draw_rtl(d, W - 72, y + 42,
             [L(owner, 12, color=MUTED), L('  •  ', 12, color=MUTED),
              L(size, 12, color=MUTED), L('  •  ', 12, color=MUTED),
              A(relative, 12, color=MUTED)])
    if badge:
        chip(d, 92, y + 22, [A(badge, 12, bold=True)], selected=False)


def list_ar():
    img, d = base()
    appbar(d, [A('المعرفة والملفات', 20, bold=True, color=(255, 255, 255))],
           sub_segments=[L('14.9 KB', 12, color=GOLD),
                         A(' من ', 12, color=(255, 255, 255)),
                         L('200 MB', 12, color=GOLD)])
    # Updates banner (R2/R3): text + View button.
    d.rectangle([0, 86, W, 134], fill=(255, 244, 214))
    draw_rtl(d, W - 16, 98, [A('توجد تحديثات جديدة', 14, bold=True)])
    button(d, 84, 92, [A('عرض', 14, bold=True)])
    # Search.
    rrect(d, [12, 146, W - 12, 198], 8, fill=CARD, outline=(190, 185, 175))
    icon(d, 'search', W - 38, 172, s=13, color=MUTED)
    draw_rtl(d, W - 64, 160, [A('ابحث بالاسم أو المالك أو رقم المهمة', 13,
                                color=MUTED)])
    # Filter chips + sort control (sort at the trailing/left end).
    x = W - 12
    for label, sel in [('الكل', True), ('ملفاتي', False),
                       ('ملفات الحالة', False), ('التسليمات', False)]:
        x = chip(d, x, 210, [A(label, 13)], selected=sel)
    icon(d, 'sort', 30, 220, s=13)
    draw_rtl(d, 62, 240, [A('ترتيب حسب', 11, color=MUTED)])
    rows = [
        ('doc', 'I14-MUSE8-KNOWLEDGE-…UX.md', 'Muse 8',
         '14.8 KB', 'قبل ساعتين', 'مستبدل'),
        ('note', 'MUSE8-STATUS.md', 'Muse 8', '4.3 KB',
         'قبل ساعة', 'جديد'),
        ('image', 'i07-list-ar-390.png', 'Muse 8', '38.0 KB',
         'قبل 3 ساعات', None),
        ('archive', 'I07-MUSE8-KNOWLEDGE-UI.zip', 'Muse 8',
         '134.8 KB', 'قبل يومين', None),
        ('link', 'pachat-group-link', 'Leader', '1.0 KB', 'قبل 5 أيام', None),
    ]
    y = 268
    for r in rows:
        row_ar(d, y, *r)
        y += 90
    footer(d)
    img.save(OUT / 'i07-list-ar-390.png')


def list_en():
    img, d = base()
    appbar(d, [L('Knowledge & files', 20, bold=True, color=(255, 255, 255))],
           rtl=False,
           sub_segments=[L('14.9 KB of 200 MB', 12, color=GOLD)])
    rrect(d, [12, 98, W - 12, 150], 8, fill=CARD, outline=(190, 185, 175))
    icon(d, 'search', 38, 124, s=13, color=MUTED)
    # Query 'I-14' typed: task-number search (R1), match highlighted (R4).
    draw_ltr(d, 64, 112, [L('I-14', 15, bold=True)])
    x = 12
    for label, sel in [('All', True), ('My files', False), ('Status', False),
                       ('Deliveries', False)]:
        x = chip(d, x, 162, [L(label, 13)], selected=sel, rtl=False)
    icon(d, 'sort', W - 30, 172, s=13)
    draw_rtl(d, W - 12, 192, [L('Sort by', 11, color=MUTED)])
    draw_ltr(d, 16, 218, [L('1 result', 12, color=MUTED)])
    rrect(d, [12, 244, W - 12, 322], 10, fill=CARD)
    icon(d, 'doc', 42, 283)
    # Highlighted 'I14' span.
    name_x = 72
    hl_w = seg_w(d, L('I14', 14, bold=True))
    d.rectangle([name_x - 2, 252, name_x + hl_w + 2, 278], fill=(255, 233, 168))
    draw_ltr(d, name_x, 254,
             [L('I14', 14, bold=True),
              L('-MUSE8-KNOWLEDGE-…UX.md', 14, bold=True)])
    draw_ltr(d, 72, 288,
             [L('Muse 8  •  14.8 KB  •  2 hours ago', 12,
                color=MUTED)])
    chip(d, W - 104, 266, [L('Replaced', 12, bold=True)], rtl=False)
    footer(d)
    img.save(OUT / 'i07-list-en-390.png')


def detail_ar():
    img, d = base()
    appbar(d, [L('I14-MUSE8-KNOWLEDGE-FILES-UX.md', 15, bold=True,
                 color=(255, 255, 255))])
    draw_rtl(d, W - 16, 102,
             [L('I14-MUSE8-KNOWLEDGE-FILES-UX.md', 16, bold=True)])
    draw_rtl(d, W - 16, 136,
             [L('DreamScape Muse 8', 13, color=MUTED),
              L('  •  ', 13, color=MUTED),
              L('14.8 KB (15143 B)', 13, color=MUTED)])
    draw_rtl(d, W - 16, 162,
             [A('نوع الملف: ', 13, color=MUTED), L('MD', 13, color=MUTED)])
    draw_rtl(d, W - 16, 188,
             [A('أُضيف في: ', 13, color=MUTED),
              A('24 ديسمبر 2026 ', 13, color=MUTED),
              L('8:00 PM', 13, color=MUTED)])
    draw_rtl(d, W - 16, 214,
             [A('مستبدل: ', 13, color=MUTED),
              A('24 ديسمبر 2026 ', 13, color=MUTED),
              L('10:00 PM', 13, color=MUTED)])
    # Preview card (text preview, RTL by content).
    rrect(d, [12, 252, W - 12, 470], 10, fill=CARD, outline=(220, 215, 205))
    lines = ['مواصفة واجهة المعرفة والملفات',
             'البحث بالاسم أو المالك أو رقم المهمة،',
             'مع مطابقة دقيقة قبل المطوية،',
             'وحالات العرض العشر كاملة.']
    y = 272
    for i, line in enumerate(lines):
        draw_rtl(d, W - 28, y, [A(line, 15, bold=(i == 0))])
        y += 38
    # Actions: download (handler provided) + copy name.
    x = button(d, W - 16, 492, [A('تنزيل', 14, bold=True)])
    button(d, x, 492, [A('نسخ الاسم', 14)])
    # Pro section COLLAPSED, as in the code (ExpansionTile default).
    rrect(d, [12, 560, W - 12, 624], 10, fill=CARD, outline=(220, 215, 205))
    draw_rtl(d, W - 28, 578, [L('Pro', 16, bold=True)])
    icon(d, 'chevron_down', 40, 592, s=14, color=MUTED)
    footer(d)
    img.save(OUT / 'i07-detail-ar-390.png')


def panel(d, y, title, height=136):
    rrect(d, [12, y, W - 12, y + height], 10, fill=CARD,
          outline=(220, 215, 205))
    draw_rtl(d, W - 24, y + 6, [A(title, 13, bold=True, color=NAVY)])
    return y + 32


def states_a():
    img, d = base()
    appbar(d, [A('حالات العرض: الجزء الأول', 18, bold=True,
                 color=(255, 255, 255))])
    y = 94
    # 1 loading skeletons
    cy = panel(d, y, 'التحميل')
    for i in range(2):
        d.ellipse([W - 62, cy + i * 36, W - 28, cy + 34 + i * 36],
                  fill=(225, 220, 210))
        d.rectangle([70, cy + 3 + i * 36, W - 74, cy + 15 + i * 36],
                    fill=(225, 220, 210))
        d.rectangle([150, cy + 20 + i * 36, W - 74, cy + 30 + i * 36],
                    fill=(235, 230, 222))
    draw_rtl(d, W - 24, cy + 76, [A('جارٍ تحميل المعرفة', 12, color=MUTED), L('...', 12, color=MUTED)])
    y += 144
    # 2 empty -> Refresh (R2)
    cy = panel(d, y, 'فارغ')
    icon(d, 'folder', W // 2, cy + 18, s=18)
    draw_rtl(d, W // 2 + 52, cy + 40, [A('لا ملفات بعد', 15, bold=True)])
    button(d, W // 2 + 44, cy + 64, [A('تحديث', 14, bold=True)])
    y += 144
    # 3 no results
    cy = panel(d, y, 'لا نتائج بحث')
    icon(d, 'search', W // 2, cy + 18, s=16)
    draw_rtl(d, W - 40, cy + 38,
             [A('لا نتائج عن ', 14), L('"xyz"', 14)])
    button(d, W - 40, cy + 62, [A('مسح البحث', 14, bold=True)])
    y += 144
    # 4 filter empty
    cy = panel(d, y, 'مرشح فارغ')
    icon(d, 'filter_off', W // 2, cy + 18, s=16)
    draw_rtl(d, W - 40, cy + 38, [A('لا بنود في هذا المرشح', 14)])
    button(d, W - 40, cy + 62, [A('عرض الكل', 14, bold=True)])
    y += 144
    # 5 network error + cached-copy banner (R3)
    cy = panel(d, y, 'خطأ الشبكة والنسخة المحفوظة')
    icon(d, 'cloud_off', W - 46, cy + 14, s=16)
    draw_rtl(d, W - 78, cy + 2, [A('تعذر الاتصال بالخادم', 14, bold=True)])
    d.rectangle([24, cy + 32, W - 24, cy + 62], fill=(255, 244, 214))
    draw_rtl(d, W - 36, cy + 40,
             [A('تعذر التحديث: تعذر الاتصال، تُعرض نسخة محفوظة من ', 12),
              L('10:00 PM', 12)])
    button(d, W - 40, cy + 66, [A('إعادة المحاولة', 13, bold=True)])
    footer(d)
    img.save(OUT / 'i07-states-a-ar-390.png')


def states_b():
    img, d = base()
    appbar(d, [A('حالات العرض: الجزء الثاني', 18, bold=True,
                 color=(255, 255, 255))])
    y = 94
    # 6 offline
    cy = panel(d, y, 'غير متصل')
    d.rectangle([24, cy + 2, W - 24, cy + 40], fill=(255, 244, 214))
    draw_rtl(d, W - 36, cy + 12,
             [A('غير متصل، آخر نسخة محفوظة من ', 13), L('10:00 PM', 13)])
    button(d, W - 40, cy + 50, [A('إعادة المحاولة', 13, bold=True)])
    y += 144
    # 7 uploading
    cy = panel(d, y, 'الرفع جارٍ')
    icon(d, 'doc', W - 46, cy + 20)
    draw_rtl(d, W - 76, cy + 8, [L('report-final.md', 14, bold=True)])
    rrect(d, [36, cy + 38, W - 36, cy + 50], 6, fill=(230, 225, 215))
    rrect(d, [W - 36 - int((W - 72) * .62), cy + 38, W - 36, cy + 50], 6,
          fill=GOLD)
    draw_rtl(d, W - 36, cy + 58,
             [A('جارٍ الرفع ', 13), L('62%', 13)])
    button(d, 150, cy + 56, [A('إلغاء الرفع', 13)], filled=False)
    y += 144
    # 8 upload failed
    cy = panel(d, y, 'فشل الرفع')
    draw_rtl(d, W - 36, cy + 6,
             [A('فشل الرفع: ', 14, bold=True), A('انقطع الاتصال', 14)])
    x = button(d, W - 36, cy + 40, [A('إعادة المحاولة', 13, bold=True)])
    button(d, x, cy + 40, [A('إزالة من القائمة المحلية', 13)], filled=False)
    y += 144
    # 9 too large
    cy = panel(d, y, 'ضخم لا يُعاين')
    icon(d, 'archive', W - 46, cy + 28, s=18)
    draw_rtl(d, W - 78, cy + 8, [A('ملف ضخم لا يُعاين هنا', 15, bold=True)])
    draw_rtl(d, W - 78, cy + 40, [L('48.0 MB', 13, color=MUTED)])
    icon(d, 'download', 48, cy + 28, s=16)
    y += 144
    # 10 no permission
    cy = panel(d, y, 'لا صلاحية')
    icon(d, 'lock', W // 2, cy + 22, s=18)
    draw_rtl(d, W // 2 + 118, cy + 50,
             [A('لا صلاحية لفتح هذا البند', 15, bold=True)])
    footer(d)
    img.save(OUT / 'i07-states-b-ar-390.png')


def detail_states_ar():
    # Slice 3: adapter-backed detail states (loading seed, error over
    # seed, not-found, newer-version banner).
    img, d = base()
    appbar(d, [A('حالات التفاصيل عبر المحوّل', 18, bold=True,
                 color=(255, 255, 255))])
    y = 94
    cy = panel(d, y, 'تحميل التفاصيل والبذرة ظاهرة')
    d.rectangle([24, cy + 2, W - 24, cy + 8], fill=(225, 220, 210))
    d.rectangle([W - 160, cy + 2, W - 24, cy + 8], fill=GOLD)
    draw_rtl(d, W - 24, cy + 20, [L('MUSE8-STATUS.md', 14, bold=True)])
    draw_rtl(d, W - 24, cy + 52,
             [A('جارٍ تحميل التفاصيل', 12, color=MUTED),
              L('...', 12, color=MUTED)])
    y += 144
    cy = panel(d, y, 'خطأ فوق البذرة مع إعادة محاولة')
    d.rectangle([24, cy + 2, W - 24, cy + 36], fill=(255, 244, 214))
    draw_rtl(d, W - 36, cy + 10, [A('تعذر الاتصال بالخادم', 13, bold=True)])
    draw_rtl(d, W - 24, cy + 48, [L('MUSE8-STATUS.md', 14, bold=True)])
    button(d, W - 40, cy + 76, [A('إعادة المحاولة', 13, bold=True)])
    y += 144
    cy = panel(d, y, 'البند لم يعد موجودًا')
    icon(d, 'search', W // 2, cy + 16, s=16)
    draw_rtl(d, W // 2 + 92, cy + 38, [A('هذا البند لم يعد موجودًا', 14, bold=True)])
    button(d, W // 2 + 52, cy + 66, [A('إعادة المحاولة', 13, bold=True)])
    y += 144
    cy = panel(d, y, 'نسخة أحدث بانتظار إعادة التحميل')
    d.rectangle([24, cy + 2, W - 24, cy + 36], fill=(255, 244, 214))
    draw_rtl(d, W - 36, cy + 10, [A('استُبدل هذا الملف بنسخة أحدث', 13, bold=True)])
    draw_rtl(d, W - 24, cy + 48, [L('MUSE8-STATUS.md', 14, bold=True)])
    button(d, W - 40, cy + 76, [A('إعادة تحميل', 13, bold=True)])
    y += 144
    cy = panel(d, y, 'لا صلاحية بلا تسريب محتوى')
    icon(d, 'lock', W // 2, cy + 20, s=18)
    draw_rtl(d, W // 2 + 118, cy + 48,
             [A('لا صلاحية لفتح هذا البند', 15, bold=True)])
    footer(d)
    img.save(OUT / 'i07-detail-states-ar-390.png')


def search_filter_ar():
    # Slice 3: search + filter state preserved together (query stays
    # active while the mine filter narrows the results).
    img, d = base()
    appbar(d, [A('المعرفة والملفات', 20, bold=True, color=(255, 255, 255))],
           sub_segments=[L('14.9 KB', 12, color=GOLD),
                         A(' من ', 12, color=(255, 255, 255)),
                         L('200 MB', 12, color=GOLD)])
    rrect(d, [12, 98, W - 12, 150], 8, fill=CARD, outline=(190, 185, 175))
    icon(d, 'search', W - 38, 124, s=13, color=MUTED)
    draw_rtl(d, W - 64, 112, [L('alpha', 15, bold=True)])
    x = W - 12
    for label, sel in [('الكل', False), ('ملفاتي', True),
                       ('ملفات الحالة', False), ('التسليمات', False)]:
        x = chip(d, x, 162, [A(label, 13)], selected=sel)
    icon(d, 'sort', 30, 172, s=13)
    draw_rtl(d, W - 12, 202,
             [A('البحث والمرشح معًا: ', 13, bold=True, color=NAVY),
              L('alpha', 13, bold=True, color=NAVY),
              A(' في ملفاتي، نتيجة واحدة', 13, color=NAVY)])
    row_ar(d, 238, 'doc', 'alpha-mine.md', 'Muse 8', '4.3 KB',
           'قبل ساعة', 'جديد')
    draw_rtl(d, W - 16, 340,
             [A('تغيير المرشح لا يمسح البحث،', 13, color=MUTED)])
    draw_rtl(d, W - 16, 372,
             [A('وتغيير البحث لا يمسح المرشح أو الترتيب.', 13, color=MUTED)])
    footer(d)
    img.save(OUT / 'i07-search-filter-ar-390.png')


def pagination_stale_ar():
    # Slice 4: large list behind the pagination guard (first page of
    # 50 shown of 120, load-more footer) under a stale-cache banner
    # (cached copy older than 15 minutes, Refresh action).
    img, d = base()
    appbar(d, [A('المعرفة والملفات', 20, bold=True, color=(255, 255, 255))],
           sub_segments=[L('14.9 KB', 12, color=GOLD),
                         A(' من ', 12, color=(255, 255, 255)),
                         L('200 MB', 12, color=GOLD)])
    # Stale banner: distinct from the cached-error/offline banners.
    d.rectangle([0, 86, W, 150], fill=(255, 244, 214))
    draw_rtl(d, W - 16, 94,
             [A('نسخة محفوظة قديمة من ', 14, bold=True), L('9:00 AM', 14, bold=True)])
    draw_rtl(d, W - 16, 120, [A('قد لا تكون الأحدث', 13, color=MUTED)])
    button(d, 84, 104, [A('تحديث', 14, bold=True)])
    # Search.
    rrect(d, [12, 162, W - 12, 214], 8, fill=CARD, outline=(190, 185, 175))
    icon(d, 'search', W - 38, 188, s=13, color=MUTED)
    draw_rtl(d, W - 64, 176, [A('ابحث بالاسم أو المالك أو رقم المهمة', 13,
                                color=MUTED)])
    x = W - 12
    for label, sel in [('الكل', True), ('ملفاتي', False),
                       ('ملفات الحالة', False), ('التسليمات', False)]:
        x = chip(d, x, 226, [A(label, 13)], selected=sel)
    icon(d, 'sort', 30, 236, s=13)
    rows = [
        ('doc', 'item-00.md', 'Muse 8', '4.3 KB', 'قبل ساعة', 'جديد'),
        ('note', 'MUSE8-STATUS.md', 'Muse 8', '4.3 KB', 'قبل ساعتين', None),
        ('doc', 'I07-DELIVERY.md', 'Muse 8', '8.1 KB', 'قبل 3 ساعات', None),
        ('archive', 'I07-KNOWLEDGE.zip', 'Muse 8', '279.2 KB', 'قبل يومين', None),
    ]
    y = 274
    for r in rows:
        row_ar(d, y, *r)
        y += 90
    # Load-more footer: 48dp target, honest showing count.
    rrect(d, [12, y, W - 12, y + 56], 10, fill=CARD, outline=NAVY, width=2)
    segs = [A('عرض المزيد', 15, bold=True, color=NAVY),
            L(' — ', 15, color=NAVY),
            A('يُعرض ', 15, color=NAVY), L('50', 15, color=NAVY),
            A(' من ', 15, color=NAVY), L('120', 15, color=NAVY)]
    total_w = sum(seg_w(d, s) for s in segs)
    draw_rtl(d, W // 2 + total_w / 2, y + 14, segs)
    draw_rtl(d, W - 16, y + 72,
             [A('القائمة الكبيرة تُبنى صفحة صفحة،', 13, color=MUTED)])
    draw_rtl(d, W - 16, y + 102,
             [A('والبحث أو المرشح يعيدها للصفحة الأولى.', 13, color=MUTED)])
    footer(d)
    img.save(OUT / 'i07-pagination-stale-ar-390.png')


def return_detail_stale_ar():
    # Slice 5: detail screen over a stale cached copy (banner with
    # cached time + Refresh), and the list state it returns to:
    # search text, filter, sort and the revealed pagination window
    # are restored with no reload.
    img, d = base()
    appbar(d, [L('MUSE8-STATUS.md', 17, bold=True, color=(255, 255, 255))])
    d.rectangle([0, 86, W, 150], fill=(255, 244, 214))
    draw_rtl(d, W - 16, 94,
             [A('نسخة محفوظة قديمة من ', 14, bold=True),
              L('9:00 AM', 14, bold=True)])
    draw_rtl(d, W - 16, 120, [A('قد لا تكون الأحدث', 13, color=MUTED)])
    button(d, 84, 104, [A('تحديث', 14, bold=True)])
    draw_rtl(d, W - 16, 166, [L('MUSE8-STATUS.md', 16, bold=True)])
    draw_rtl(d, W - 16, 196,
             [L('Muse 8', 13, color=MUTED), L(' - ', 13, color=MUTED),
              L('4.3 KB', 13, color=MUTED)])
    rrect(d, [12, 232, W - 12, 330], 10, fill=CARD, outline=(190, 185, 175))
    draw_rtl(d, W - 28, 248, [A('معاينة الملف', 14, bold=True)])
    draw_rtl(d, W - 28, 278,
             [A('الحالة محفوظة كما هي عند العودة.', 13, color=MUTED)])
    y = 356
    draw_rtl(d, W - 16, y, [A('عند العودة للقائمة يبقى كما كان:', 15, bold=True)])
    lines = [
        [A('نص البحث ', 14), L('item', 14), A(' والمرشح والترتيب', 14)],
        [A('الصفحة المكشوفة: يُعرض ', 14), L('6', 14), A(' من ', 14),
         L('7', 14)],
        [A('موضع التمرير بلا قفز ولا إعادة تحميل', 14)],
    ]
    for segs in lines:
        y += 38
        draw_rtl(d, W - 16, y, segs)
    footer(d)
    img.save(OUT / 'i07-return-detail-stale-ar-390.png')



if __name__ == '__main__':
    list_ar()
    list_en()
    detail_ar()
    states_a()
    states_b()
    detail_states_ar()
    search_filter_ar()
    pagination_stale_ar()
    return_detail_stale_ar()
    print('wrote', sorted(p.name for p in OUT.glob('*.png')))
