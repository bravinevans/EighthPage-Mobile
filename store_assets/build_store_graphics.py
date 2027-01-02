import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HOME = Path.home()
REPO = HOME / "EighthPage-Mobile"
RAW_SRC = HOME / "Desktop/new"
RAW_REPO = REPO / "store_assets/raw"
OUT_REPO = REPO / "store_assets/out"
STAGE = HOME / "Desktop/EighthPage-PlayStore-Ready"

LOGO_CANDIDATES = [
    HOME / "eighthpage-site/eighthpage-logo.png",
    REPO / "app/assets/branding/eighthpage-logo.png",
    RAW_REPO / "eighthpage-logo.png",
]
LOGO_SRC = next((p for p in LOGO_CANDIDATES if p.exists()), None)
assert LOGO_SRC is not None, "Missing eighthpage-logo.png"

APK_SRC = HOME / "Downloads/eighthpage-apk/app-release.apk"
AAB_SRC = HOME / "Downloads/eighthpage-aab/app-release.aab"

# EighthPage high-contrast charcoal/zinc palette (exact match to feature_graphic_1024x500.png)
BG = "#09090B"
SURFACE = "#18181B"
BORDER = "#27272A"
INK = "#FAFAFA"
MUTED = "#A1A1AA"
PILL_TEXT = "#E4E4E7"

SHOTS = [
    (
        "01_screenplay_editor",
        "Screenshot_20270102-142930.png",
        "COURIER PRIME 12PT",
        "Write Real\nScreenplays.",
        "Automatic WGA margins, character cues,\nand a fast thumb bar.",
        ("WGA MARGINS", "OFFLINE", "UNDO / REDO"),
        0.046,
        1.000,
    ),
    (
        "02_project_hub",
        "Screenshot_20270102-142909.png",
        "OFFLINE STUDIO",
        "Every Draft,\nAlways Local.",
        "Manage scripts, page counts, and imports\nwith zero cloud lock-in.",
        ("LOCAL STORAGE", "SEARCH", "NO ACCOUNT"),
        0.046,
        1.000,
    ),
    (
        "03_export_formats",
        "Screenshot_20270102-142954.png",
        "INDUSTRY EXPORTS",
        "PDF, Fountain\n& Final Draft.",
        "Export US Letter PDFs, .fountain, .fdx,\nand Character Sides.",
        ("PDF", "FINAL DRAFT (.FDX)", "FOUNTAIN", "SIDES PDF"),
        0.046,
        1.000,
    ),
    (
        "04_production_tools",
        "Screenshot_20270102-142943.png",
        "PRODUCTION TOOLS",
        "Break Down\nEvery Scene.",
        "Focus Mode, Beat Board, WGA revisions,\nand scene locking.",
        ("BEAT BOARD", "BREAKDOWN", "WGA REVISIONS"),
        0.046,
        1.000,
    ),
    (
        "05_import_script",
        "Screenshot_20270102-142920.png",
        "UNIVERSAL IMPORT",
        "Bring Any\nDraft Along.",
        "Import .fdx, .fountain, WGA PDF,\nor auto-format plain text.",
        (".FDX (PRO)", ".FOUNTAIN / PDF", "PLAIN TEXT"),
        0.046,
        1.000,
    ),
    (
        "06_wga_title_page",
        "Screenshot_20270102-142951.png",
        "WGA TITLE PAGE",
        "Ready to Print\nor Pitch.",
        "Editable title metadata, draft dates,\nand custom watermarks.",
        ("WGA METADATA", "DRAFT DATE", "WATERMARK (PRO)"),
        0.046,
        1.000,
    ),
    (
        "07_pro_studio",
        "Screenshot_20270102-142916.png",
        "NO SUBSCRIPTIONS",
        "Pay Once ($2).\nOwn It Forever.",
        "Zero-ad exports and Pro tools\nwith a 5-min free preview.",
        ("ZERO ADS", "$2 LIFETIME", "5-MIN PREVIEW"),
        0.048,
        0.948,
    ),
    (
        "08_fast_thumb_workflow",
        "Screenshot_20270102-142904.png",
        "BUILT FOR MOBILE",
        "Less Tapping.\nMore Pages.",
        "One-tap INT./EXT. headers and\nEnter-jump dialogue flow.",
        ("INT. / EXT.", "QUICK BAR", "FOCUS MODE"),
        0.046,
        1.000,
    ),
]


def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


def wrap_text(draw, text, font, max_w):
    lines = []
    for raw_line in text.split("\n"):
        words = raw_line.split()
        cur = ""
        for w in words:
            trial = w if not cur else f"{cur} {w}"
            if draw.textlength(trial, font=font) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return "\n".join(lines)


def paste_rounded(base, img, x, y, radius):
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=radius, fill=255)
    base.paste(img, (x, y), mask)


def draw_pill(draw, x, y, h, label, font, text_fill=PILL_TEXT, pad_x=22, radius=10):
    pw = int(draw.textlength(label, font=font)) + pad_x * 2
    draw.rounded_rectangle([x, y, x + pw, y + h], radius=radius, fill=SURFACE, outline=BORDER, width=2)
    bb = draw.textbbox((0, 0), label, font=font)
    tx = x + (pw - (bb[2] - bb[0])) // 2 - bb[0]
    ty = y + (h - (bb[3] - bb[1])) // 2 - bb[1]
    draw.text((tx, ty), label, fill=text_fill, font=font)
    return pw


def build_app_icon(out_dirs):
    icon = Image.open(LOGO_SRC).convert("RGB").resize((512, 512), Image.Resampling.LANCZOS)
    for d in out_dirs:
        icon.save(d / "app_icon_512x512.png", "PNG", optimize=True)


def build_feature_graphic(out_dirs):
    W, H = 1024, 500
    banner = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(banner)
    draw.rectangle([0, 0, W - 1, H - 1], outline=BORDER, width=2)

    f_tag = load_font(15, bold=True)
    f_brand = load_font(25, bold=True)
    f_h1 = load_font(42, bold=True)
    f_sub = load_font(19, bold=False)
    f_pill = load_font(14, bold=True)

    draw_pill(draw, 54, 42, 34, "OFFLINE SCREENPLAY STUDIO", f_tag, pad_x=14, radius=6)

    logo_sm = Image.open(LOGO_SRC).convert("RGB").resize((36, 36), Image.Resampling.LANCZOS)
    paste_rounded(banner, logo_sm, 54, 98, 8)
    draw.text((102, 101), "EighthPage", fill=PILL_TEXT, font=f_brand)

    draw.multiline_text((54, 156), "Write WGA-Formatted\nScripts Anywhere.", fill=INK, font=f_h1, spacing=8)
    draw.multiline_text(
        (54, 282),
        "12pt Courier Prime editor, scene breakdowns,\nWGA title pages & offline exports.",
        fill=MUTED,
        font=f_sub,
        spacing=6,
    )

    px = 54
    for label in ("PDF", "FINAL DRAFT (.FDX)", "FOUNTAIN"):
        pw = draw_pill(draw, px, 404, 36, label, f_pill, text_fill=INK, pad_x=12, radius=6)
        px += pw + 10

    hero_path = RAW_SRC / "Screenshot_20270102-142930.png"
    assert hero_path.exists(), f"Missing hero screenshot: {hero_path}"
    card_x, card_y, card_w, card_h = 612, 36, 360, 428
    draw.rounded_rectangle(
        [card_x - 8, card_y - 8, card_x + card_w + 8, card_y + card_h + 8],
        radius=20,
        fill=SURFACE,
        outline=BORDER,
        width=2,
    )
    shot = Image.open(hero_path).convert("RGB")
    sw, sh = shot.size
    cropped = shot.crop((0, int(sh * 0.046), sw, sh))
    scale = card_w / cropped.width
    resized = cropped.resize((card_w, int(cropped.height * scale)), Image.Resampling.LANCZOS)
    panel = resized.crop((0, 0, card_w, min(card_h, resized.height)))
    if panel.height < card_h:
        bg_panel = Image.new("RGB", (card_w, card_h), "#FFFFFF")
        bg_panel.paste(panel, (0, 0))
        panel = bg_panel
    paste_rounded(banner, panel, card_x, card_y, 14)

    for d in out_dirs:
        banner.save(d / "feature_graphic_1024x500.png", "PNG", optimize=True)


def build_screenshot_card(slug, filename, badge, headline, subtitle, pills, top_frac, bot_frac):
    src = RAW_SRC / filename
    assert src.exists(), f"Missing screenshot: {src}"

    # Side-by-side 16:9 landscape (Play Store compliant: <= 2:1 ratio)
    W, H = 1920, 1080
    PAD_X = 104
    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, W - 1, H - 1], outline=BORDER, width=3)

    # Right side: full-height rounded phone card (aspect preserved, no cutoff)
    shot = Image.open(src).convert("RGB")
    iw, ih = shot.size
    cropped = shot.crop((0, int(ih * top_frac), iw, int(ih * bot_frac)))

    bezel = 16
    vert_margin = 76
    max_screen_h = H - vert_margin * 2 - bezel * 2
    max_screen_w = 640
    scale = min(max_screen_w / cropped.width, max_screen_h / cropped.height)
    pw = int(cropped.width * scale)
    ph = int(cropped.height * scale)
    resized = cropped.resize((pw, ph), Image.Resampling.LANCZOS)

    bezel_x2 = W - PAD_X
    bezel_x1 = bezel_x2 - (pw + bezel * 2)
    bezel_y1 = (H - (ph + bezel * 2)) // 2
    bezel_y2 = bezel_y1 + ph + bezel * 2

    draw.rounded_rectangle(
        [bezel_x1, bezel_y1, bezel_x2, bezel_y2],
        radius=38,
        fill=SURFACE,
        outline=BORDER,
        width=3,
    )
    paste_rounded(canvas, resized, bezel_x1 + bezel, bezel_y1 + bezel, 26)

    # Left side: exact feature_graphic_1024x500.png stack
    max_left_w = bezel_x1 - PAD_X - 72
    f_tag = load_font(27, bold=True)
    f_brand = load_font(46, bold=True)
    f_h1 = load_font(84, bold=True)
    f_sub = load_font(36, bold=False)
    f_pill = load_font(25, bold=True)

    # 1. Tag pill
    y_tag = bezel_y1 + 28
    h_tag = 64
    draw_pill(draw, PAD_X, y_tag, h_tag, badge, f_tag, pad_x=24, radius=10)

    # 2. EighthPage logo + wordmark
    y_brand = y_tag + h_tag + 44
    logo_size = 68
    logo_img = Image.open(LOGO_SRC).convert("RGB").resize((logo_size, logo_size), Image.Resampling.LANCZOS)
    paste_rounded(canvas, logo_img, PAD_X, y_brand, 15)
    bb_brand = draw.textbbox((0, 0), "EighthPage", font=f_brand)
    bh_brand = bb_brand[3] - bb_brand[1]
    draw.text(
        (PAD_X + logo_size + 22, y_brand + (logo_size - bh_brand) // 2 - bb_brand[1]),
        "EighthPage",
        fill=PILL_TEXT,
        font=f_brand,
    )

    # 3. Bold 2-line headline
    y_h1 = y_brand + logo_size + 48
    hb = draw.multiline_textbbox((0, 0), headline, font=f_h1, spacing=14, align="left")
    draw.multiline_text((PAD_X - hb[0], y_h1 - hb[1]), headline, fill=INK, font=f_h1, spacing=14, align="left")

    # 4. Muted subtitle
    y_sub = y_h1 + (hb[3] - hb[1]) + 42
    sub_wrapped = wrap_text(draw, subtitle, f_sub, max_left_w)
    sb = draw.multiline_textbbox((0, 0), sub_wrapped, font=f_sub, spacing=12, align="left")
    draw.multiline_text((PAD_X - sb[0], y_sub - sb[1]), sub_wrapped, fill=MUTED, font=f_sub, spacing=12, align="left")

    # 5. Bottom spec pills (aligned near bezel bottom; wraps upward if ever wide)
    pill_h = 66
    pill_gap_x = 18
    pill_gap_y = 14
    rows = [[]]
    cur_w = 0
    for label in pills:
        w = int(draw.textlength(label, font=f_pill)) + 44
        if rows[-1] and cur_w + pill_gap_x + w > max_left_w:
            rows.append([label])
            cur_w = w
        else:
            rows[-1].append(label)
            cur_w = w if len(rows[-1]) == 1 else cur_w + pill_gap_x + w

    bottom_y = bezel_y2 - 28
    total_pills_h = len(rows) * pill_h + (len(rows) - 1) * pill_gap_y
    py = bottom_y - total_pills_h
    for row in rows:
        px = PAD_X
        for label in row:
            pw_pill = draw_pill(draw, px, py, pill_h, label, f_pill, text_fill=INK, pad_x=22, radius=10)
            px += pw_pill + pill_gap_x
        py += pill_h + pill_gap_y

    out_name = f"{slug}.png"
    canvas.save(STAGE / "screenshots" / out_name, "PNG", optimize=True)
    canvas.save(OUT_REPO / out_name, "PNG", optimize=True)
    print(f"  saved {out_name} ({W}x{H}) <- {filename}")


def stage_extras():
    assert APK_SRC.exists(), f"Missing APK: {APK_SRC}"
    assert AAB_SRC.exists(), f"Missing AAB: {AAB_SRC}"
    shutil.copy2(APK_SRC, STAGE / "builds/eighthpage-release.apk")
    shutil.copy2(AAB_SRC, STAGE / "builds/eighthpage-release.aab")
    shutil.copy2(LOGO_SRC, STAGE / "graphics/eighthpage-logo.png")
    for name in ("PLAY_STORE_LISTING.md", "release_notes_v1.0.0.txt"):
        p = REPO / "store_assets" / name
        if p.exists():
            shutil.copy2(p, STAGE / "listing" / name)
    ads_src = HOME / "eighthpage-site/app-ads.txt"
    if ads_src.exists():
        shutil.copy2(ads_src, STAGE / "listing/app-ads.txt")


def main():
    screenshots_only = "--screenshots-only" in sys.argv
    (STAGE / "screenshots").mkdir(parents=True, exist_ok=True)
    OUT_REPO.mkdir(parents=True, exist_ok=True)

    if not screenshots_only:
        for sub in ("builds", "graphics", "screenshots_raw", "listing"):
            (STAGE / sub).mkdir(parents=True, exist_ok=True)
        RAW_REPO.mkdir(parents=True, exist_ok=True)
        build_app_icon([STAGE / "graphics", OUT_REPO])
        build_feature_graphic([STAGE / "graphics", OUT_REPO])

    for row in SHOTS:
        build_screenshot_card(*row)

    if not screenshots_only:
        for _, filename, *_ in SHOTS:
            src = RAW_SRC / filename
            if src.exists():
                shutil.copy2(src, RAW_REPO / filename)
        stage_extras()

    print(f"\nDone! Updated 1920x1080 side-by-side screenshots in {STAGE / 'screenshots'}")


if __name__ == "__main__":
    main()
