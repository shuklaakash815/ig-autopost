"""posts.csv -> images/<id>.jpg, always on assets/Template.jpeg (resized to 1080x1350 = Instagram 4:5)."""
import csv, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
FONT = os.path.join("assets", "NotoSansDevanagari-Bold.ttf")
RED, DARK, GREY, BLUE = (215, 25, 35), (20, 20, 20), (60, 60, 60), (20, 90, 190)
X = 64


def f(size):
    return ImageFont.truetype(FONT, size)


def content_bounds(tpl):
    """Find the white content area between the two gradient banners."""
    px, x = tpl.load(), W - 200
    top = next(y for y in range(H) if min(px[x, y]) > 245)
    bot = next(y for y in range(H - 1, 0, -1) if min(px[x, y]) > 245)
    return top + 20, bot - 20


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, start, maxw, minsize=56):
    s = start
    while s > minsize and d.textlength(text, font=f(s)) > maxw:
        s -= 2
    return f(s)


def render(row, out_path):
    img = Image.open(os.path.join("assets", "Template.jpeg")).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    top, bot = content_bounds(img)
    maxw = W - 2 * X

    tag = row.get("tag", "").strip()
    lines = [l.strip() for l in row["headline"].split("|") if l.strip()]
    body = row.get("body", "").strip()
    cta = row.get("cta", "").strip()

    hfont = min((fit(d, l, 104, maxw) for l in lines), key=lambda ft: ft.size)
    bfont, cfont, pfont = f(46), f(44), f(36)
    hstep = int(hfont.size * 1.45)
    blines = wrap(d, body, bfont, maxw) if body else []

    # measure block height, then centre it vertically in the content area
    h = 0
    if tag: h += 62 + 38
    h += hstep * len(lines) + 40
    if blines: h += 12 + 76 * len(blines) + 30
    if cta: h += 105
    y = top + max(0, (bot - top - h) // 2)

    if tag:
        tw = int(d.textlength(tag, font=pfont)) + 70
        d.rounded_rectangle((X, y, X + tw, y + 62), radius=31, fill=RED)
        d.text((X + tw // 2, y + 31), tag, font=pfont, fill="white", anchor="mm")
        y += 62 + 38
    for i, line in enumerate(lines):
        d.text((X, y), line, font=hfont, fill=RED if i == len(lines) - 1 and len(lines) > 1 else DARK)
        y += hstep
    d.rectangle((X, y + 8, X + 200, y + 19), fill=(240, 100, 170))
    y += 40
    if blines:
        y += 12
        for ln in blines:
            d.text((X, y), ln, font=bfont, fill=GREY)
            y += 76
        y += 30
    if cta:
        d.rounded_rectangle((X, y, W - X, y + 105), radius=22, fill=(235, 247, 255), outline=(20, 130, 230), width=4)
        d.text((W // 2, y + 52), cta, font=fit(d, cta, 44, maxw - 40, 30), fill=BLUE, anchor="mm")
    img.save(out_path, "JPEG", quality=95)


def main():
    os.makedirs("images", exist_ok=True)
    only_approved = "--all" not in sys.argv
    made = 0
    with open("posts.csv", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if not row.get("id") or not row.get("headline"):
                continue
            if only_approved and row.get("approved", "").strip().lower() != "yes":
                continue
            out = os.path.join("images", f"{row['id'].strip()}.jpg")
            if os.path.exists(out) and "--force" not in sys.argv:
                continue
            render(row, out)
            made += 1
            print("made", out)
    print(f"{made} image(s) generated")


if __name__ == "__main__":
    main()
