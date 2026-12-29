"""Generate TableSnap icons, Chrome Web Store assets (440x280, 1280x800), and release zip."""
from __future__ import annotations

import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\FarmMoney\chrome_ext_tablesnap")
EXT = ROOT / "ext"
ICONS = EXT / "icons"
STORE = ROOT / "store_assets"
ICONS.mkdir(parents=True, exist_ok=True)
STORE.mkdir(parents=True, exist_ok=True)

GREEN = (20, 83, 45)
GREEN_SOFT = (238, 245, 240)
BG = (246, 245, 242)
INK = (24, 24, 27)
MUTED = (99, 99, 106)
LINE = (229, 228, 223)
WHITE = (255, 255, 255)


def make_icon(size: int, out_path: Path) -> None:
    # Supersample 4x for crisp rounded corners & grid lines
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = max(4, int(s * 0.22))
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=GREEN)

    # Minimal 2x2 table grid in white
    pad = int(s * 0.22)
    box = [pad, pad, s - pad, s - pad]
    lw = max(3, int(s * 0.065))
    d.rounded_rectangle(box, radius=max(2, int(s * 0.08)), outline=WHITE, width=lw)
    mid_x = s // 2
    mid_y = int(s * 0.44)
    d.line([(pad, mid_y), (s - pad, mid_y)], fill=WHITE, width=lw)
    d.line([(mid_x, mid_y), (mid_x, s - pad)], fill=WHITE, width=lw)
    # Header bar accent
    d.rectangle([pad + lw // 2, pad + lw // 2, s - pad - lw // 2, mid_y], fill=(220, 252, 231, 220))

    img = img.resize((size, size), Image.Resampling.LANCZOS)
    img.save(out_path)


def _font(name: str, size: int):
    try:
        return ImageFont.truetype(name, size)
    except Exception:
        return ImageFont.load_default()


def make_promo_440x280(out_path: Path) -> None:
    img = Image.new("RGB", (440, 280), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 440, 8], fill=GREEN)
    d.rounded_rectangle([28, 34, 72, 78], radius=10, fill=GREEN)
    d.text((40, 41), "⊞", fill=WHITE, font=_font("arialbd.ttf", 28))
    d.text((86, 36), "TableSnap", fill=INK, font=_font("arialbd.ttf", 26))
    d.text((86, 66), "by Qyxel", fill=MUTED, font=_font("arial.ttf", 13))

    d.text((28, 108), "Export any HTML table", fill=INK, font=_font("arialbd.ttf", 24))
    d.text((28, 138), "to CSV, Excel & JSON", fill=GREEN, font=_font("arialbd.ttf", 24))
    d.text((28, 178), "1-click copy for Google Sheets • UTF-8 accents", fill=MUTED, font=_font("arial.ttf", 14))
    d.text((28, 200), "Zero data collected • Runs 100% locally", fill=MUTED, font=_font("arial.ttf", 14))

    for i, label in enumerate(["CSV", "Sheets", "JSON"]):
        x = 28 + i * 96
        bg = GREEN if i == 0 else WHITE
        fg = WHITE if i == 0 else INK
        d.rounded_rectangle([x, 230, x + 84, 260], radius=7, fill=bg, outline=LINE)
        d.text((x + 18, 237), label, fill=fg, font=_font("arialbd.ttf", 13))

    img.save(out_path)


def make_screenshot(out_path: Path, headline: str, sub: str, bullets: list[str]) -> None:
    w, h = 1280, 800
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 12], fill=GREEN)

    # Left editorial copy
    d.rounded_rectangle([72, 92, 128, 148], radius=12, fill=GREEN)
    d.text((87, 102), "⊞", fill=WHITE, font=_font("arialbd.ttf", 34))
    d.text((146, 98), "TableSnap", fill=INK, font=_font("arialbd.ttf", 32))
    d.text((146, 134), "Manifest V3 • Privacy-First", fill=MUTED, font=_font("arial.ttf", 16))

    d.text((72, 210), headline, fill=INK, font=_font("arialbd.ttf", 46))
    d.text((72, 276), sub, fill=MUTED, font=_font("arial.ttf", 22))

    y = 365
    for b in bullets:
        d.rounded_rectangle([72, y + 6, 86, y + 20], radius=4, fill=GREEN)
        d.text((104, y), b, fill=INK, font=_font("arial.ttf", 22))
        y += 56

    # Right side: realistic popup preview card
    px, py, pw, ph = 750, 96, 456, 608
    d.rounded_rectangle([px + 8, py + 12, px + pw + 8, py + ph + 12], radius=18, fill=(224, 222, 216))
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=18, fill=BG, outline=LINE, width=2)
    # Popup header
    d.rounded_rectangle([px, py, px + pw, py + 76], radius=18, fill=WHITE)
    d.rectangle([px, py + 58, px + pw, py + 76], fill=WHITE)
    d.line([(px, py + 76), (px + pw, py + 76)], fill=LINE, width=2)
    d.rounded_rectangle([px + 20, py + 20, px + 56, py + 56], radius=8, fill=GREEN)
    d.text((px + 29, py + 25), "⊞", fill=WHITE, font=_font("arialbd.ttf", 22))
    d.text((px + 70, py + 20), "TableSnap", fill=INK, font=_font("arialbd.ttf", 18))
    d.text((px + 70, py + 43), "Export tables to CSV, Sheets & JSON", fill=MUTED, font=_font("arial.ttf", 13))

    d.text((px + 22, py + 94), "Found 3 tables on this page:", fill=MUTED, font=_font("arial.ttf", 15))

    sample_cards = [
        ("Table #1 — Quarterly Revenue", "42 × 6", "Region | Q1 | Q2 | Q3 | Growth"),
        ("Table #2 — Top Products", "18 × 5", "SKU | Product | Price | Margin"),
        ("Table #3 — Country Summary", "27 × 4", "Country | Users | Share | YoY"),
    ]
    cy = py + 128
    for title, dims, prev in sample_cards:
        d.rounded_rectangle([px + 20, cy, px + pw - 20, cy + 132], radius=12, fill=WHITE, outline=LINE, width=2)
        d.text((px + 36, cy + 16), title, fill=INK, font=_font("arialbd.ttf", 16))
        d.rounded_rectangle([px + pw - 108, cy + 14, px + pw - 36, cy + 38], radius=12, fill=GREEN_SOFT)
        d.text((px + pw - 96, cy + 18), dims, fill=GREEN, font=_font("arialbd.ttf", 13))
        d.rounded_rectangle([px + 36, cy + 48, px + pw - 36, cy + 78], radius=6, fill=BG)
        d.text((px + 46, cy + 55), prev, fill=MUTED, font=_font("consola.ttf", 13))
        for j, btn_lbl in enumerate(["CSV", "Copy Sheets", "JSON"]):
            bx = px + 36 + j * 126
            bfill = GREEN if j == 0 else BG
            bfg = WHITE if j == 0 else INK
            d.rounded_rectangle([bx, cy + 88, bx + 116, cy + 118], radius=7, fill=bfill, outline=LINE)
            d.text((bx + (38 if j == 0 else 16 if j == 1 else 36), cy + 95), btn_lbl, fill=bfg, font=_font("arialbd.ttf", 13))
        cy += 148

    img.save(out_path)


def main() -> None:
    for sz in (16, 32, 48, 128):
        make_icon(sz, ICONS / f"icon{sz}.png")
    make_promo_440x280(STORE / "promo_440x280.png")
    make_screenshot(
        STORE / "screenshot_1_1280x800.png",
        "Export any HTML table\nin one click.",
        "Instant CSV, Google Sheets & JSON from any webpage.",
        [
            "Detects all tables on the active tab automatically",
            "Live green highlight preview when hovering each table",
            "Excel UTF-8 BOM option preserves accents (PT/ES/FR)",
            "100% local processing — zero tracking, zero servers",
        ],
    )
    make_screenshot(
        STORE / "screenshot_2_1280x800.png",
        "Built for analysts,\nfounders & devs.",
        "Clean headers, proper CSV quoting, zero copy-paste mess.",
        [
            "Copy directly to Google Sheets / Excel as clean TSV",
            "Download structured JSON array keyed by headers",
            "Minimal permissions: activeTab + scripting only",
            "Fast, lightweight Manifest V3 — under 30 KB",
        ],
    )

    zp = ROOT / "qyxel_tablesnap_v1.0.0.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(EXT.rglob("*")):
            if p.is_file():
                zf.write(p, arcname=p.relative_to(EXT).as_posix())
    print("BUILT ZIP:", zp, f"({zp.stat().st_size} bytes)")
    for p in sorted(STORE.glob("*.png")):
        print("  ASSET:", p.name, f"({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
