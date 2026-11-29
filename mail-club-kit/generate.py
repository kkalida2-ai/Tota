"""
Mail Club Kit — print templates with exact measurements.
Run:  python3 generate.py   ->  writes pdf/ and png/ next to this file.
All measurements in millimetres. Origin = bottom-left of the TRIM (final size).
"""
import os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, black, white

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HERE, "pdf"); os.makedirs(PDF, exist_ok=True)

BLEED_C = Color(0.90, 0.20, 0.25)
SAFE_C  = Color(0.10, 0.45, 0.90)
FOLD_C  = Color(0.80, 0.10, 0.70)
CUT_C   = Color(0.10, 0.10, 0.10)
GUIDE_C = Color(0.35, 0.65, 0.35)
NOTE_C  = Color(0.45, 0.45, 0.50)
SCALE = 30  # room scale 1:30  ->  1 m = 33.3 mm

class Sheet:
    def __init__(self, name, w, h, bleed=3.0, safe=5.0, title=""):
        self.w, self.h, self.b, self.s = w, h, bleed, safe
        self.c = canvas.Canvas(os.path.join(PDF, name), pagesize=((w + 2*bleed)*mm, (h + 2*bleed)*mm))
        self.c.setTitle(title or name)
        self.title = title

    def new_page(self):
        self.c.showPage()

    # convert trim-space mm to canvas points
    def P(self, x, y): return ((x + self.b)*mm, (y + self.b)*mm)

    def rect(self, x, y, w, h, color=black, lw=0.25, dash=None, fill=None, r=0):
        c = self.c; c.saveState()
        c.setStrokeColor(color); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
        if fill is not None: c.setFillColor(fill)
        px, py = self.P(x, y)
        if r: c.roundRect(px, py, w*mm, h*mm, r*mm, stroke=1, fill=1 if fill is not None else 0)
        else: c.rect(px, py, w*mm, h*mm, stroke=1, fill=1 if fill is not None else 0)
        c.restoreState()

    def line(self, x1, y1, x2, y2, color=black, lw=0.25, dash=None):
        c = self.c; c.saveState(); c.setStrokeColor(color); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
        c.line(*self.P(x1, y1), *self.P(x2, y2)); c.restoreState()

    def circle(self, x, y, r, color=black, lw=0.25, dash=None):
        c = self.c; c.saveState(); c.setStrokeColor(color); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
        c.circle(*self.P(x, y), r*mm, stroke=1, fill=0); c.restoreState()

    def ellipse(self, x, y, w, h, color=black, lw=0.25, dash=None):
        c = self.c; c.saveState(); c.setStrokeColor(color); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
        x1, y1 = self.P(x, y); x2, y2 = self.P(x + w, y + h)
        c.ellipse(x1, y1, x2, y2, stroke=1, fill=0); c.restoreState()

    def text(self, x, y, s, size=6, color=NOTE_C, font="Helvetica", align="left"):
        c = self.c; c.saveState(); c.setFillColor(color); c.setFont(font, size)
        px, py = self.P(x, y)
        {"left": c.drawString, "center": c.drawCentredString, "right": c.drawRightString}[align](px, py, s)
        c.restoreState()

    def frame(self, safe=None, label=True):
        """bleed tint, trim line, safe line, legend."""
        b, w, h = self.b, self.w, self.h
        s = self.s if safe is None else safe
        c = self.c
        if b:
            c.saveState(); c.setFillColor(Color(0.9, 0.2, 0.25, alpha=0.12)); c.setStrokeColor(white)
            W, H = (w + 2*b)*mm, (h + 2*b)*mm
            c.rect(0, 0, W, b*mm, stroke=0, fill=1); c.rect(0, H - b*mm, W, b*mm, stroke=0, fill=1)
            c.rect(0, b*mm, b*mm, h*mm, stroke=0, fill=1); c.rect(W - b*mm, b*mm, b*mm, h*mm, stroke=0, fill=1)
            c.restoreState()
        self.rect(0, 0, w, h, CUT_C, 0.4)
        self.rect(s, s, w - 2*s, h - 2*s, SAFE_C, 0.3, dash=(2, 2))
        if label:
            info = f"{self.title}  |  TRIM {w:g} x {h:g} mm  |  BLEED {b:g} mm  |  SAFE {s:g} mm"
            self.text(s, 1.2, info, 4.5, NOTE_C)

    def dim_h(self, x1, x2, y, label, color=NOTE_C):
        self.line(x1, y, x2, y, color, 0.2)
        self.line(x1, y - 1, x1, y + 1, color, 0.2); self.line(x2, y - 1, x2, y + 1, color, 0.2)
        self.text((x1 + x2)/2, y + 0.8, label, 4.5, color, align="center")

    def dim_v(self, x, y1, y2, label, color=NOTE_C):
        self.line(x, y1, x, y2, color, 0.2)
        self.line(x - 1, y1, x + 1, y1, color, 0.2); self.line(x - 1, y2, x + 1, y2, color, 0.2)
        c = self.c; c.saveState(); c.setFillColor(color); c.setFont("Helvetica", 4.5)
        px, py = self.P(x - 0.8, (y1 + y2)/2); c.translate(px, py); c.rotate(90)
        c.drawCentredString(0, 0, label); c.restoreState()

    def save(self): self.c.save()


# ---------------------------------------------------------------- 1. cut-out + room sheet (A4, folds to A5)
def cutout_room_sheet():
    W, H = 210, 297
    s = Sheet("01_cutouts_and_room_A4.pdf", W, H, bleed=0, safe=6, title="CUT-OUTS + ROOM  A4 (folds to A5)")
    s.frame()
    fold = H / 2  # 148.5
    s.line(-0, fold, W, fold, FOLD_C, 0.4, dash=(4, 2))
    s.text(W - 6, fold + 1, "FOLD 148.5 mm", 5, FOLD_C, align="right")

    # ---- ROOM (bottom half)
    rx, ry, rw, rh = 6, 8, 198, 134.5          # room art box
    floor = ry + 28                            # floor line (wall meets floor)
    s.rect(rx, ry, rw, rh, CUT_C, 0.35)
    s.text(rx, ry + rh + 1.2, f"ROOM ARTWORK  {rw:g} x {rh:g} mm   |   SCALE 1:{SCALE}  (1 m = {1000/SCALE:.1f} mm)", 5.5, CUT_C, "Helvetica-Bold")
    m = lambda metres: metres * 1000 / SCALE   # metres -> mm on paper
    s.line(rx, floor, rx + rw, floor, GUIDE_C, 0.5)
    s.text(rx + rw - 1, floor + 1, "FLOOR LINE - furniture stands here", 4.8, GUIDE_C, align="right")
    s.line(rx, floor + m(0.15), rx + rw, floor + m(0.15), GUIDE_C, 0.2, dash=(1, 1))
    s.text(rx + 1, floor + m(0.15) + 0.6, "skirting 15 cm", 4.2, GUIDE_C)
    s.line(rx, floor + m(0.9), rx + rw, floor + m(0.9), GUIDE_C, 0.2, dash=(1, 1))
    s.text(rx + 1, floor + m(0.9) + 0.6, "dado / wainscot 90 cm", 4.2, GUIDE_C)
    s.line(rx, floor + m(2.1), rx + rw, floor + m(2.1), GUIDE_C, 0.2, dash=(1, 1))
    s.text(rx + 1, floor + m(2.1) + 0.6, "door top 2.10 m", 4.2, GUIDE_C)
    cornice = ry + rh - m(0.35)
    s.line(rx, cornice, rx + rw, cornice, GUIDE_C, 0.3, dash=(3, 1))
    s.text(rx + 1, cornice + 0.6, "cornice / ceiling band 35 cm", 4.2, GUIDE_C)
    s.line(rx + rw/2, ry, rx + rw/2, ry + rh, GUIDE_C, 0.2, dash=(1, 2))
    # hanging-painting zone: centre of art at 1.55 m (gallery standard)
    s.line(rx, floor + m(1.55), rx + rw, floor + m(1.55), Color(0.85, 0.55, 0.1), 0.2, dash=(0.5, 1.5))
    s.text(rx + 1, floor + m(1.55) + 0.6, "eye level 1.55 m - centre of paintings", 4.2, Color(0.85, 0.55, 0.1))
    # front placement line
    s.line(rx, ry + 10, rx + rw, ry + 10, GUIDE_C, 0.2, dash=(2, 2))
    s.text(rx + 1, ry + 10.6, "front line - pieces in front of furniture", 4.2, GUIDE_C)
    # wall panels: 3 panels separated by pilasters (each 0.5 m)
    pil = m(0.5)
    for i in range(4):
        px = rx + 8 + i * (rw - 16 - pil) / 3
        s.rect(px, floor, pil, cornice - floor, GUIDE_C, 0.15, dash=(0.6, 1.2))
    # scale bar + person
    sb_x, sb_y = rx + 4, ry + 3
    for i in range(5):
        x0 = sb_x + i * m(0.5)
        s.rect(x0, sb_y, m(0.5), 1.4, NOTE_C, 0.2, fill=NOTE_C if i % 2 == 0 else white)
    s.text(sb_x, sb_y + 2.2, "0", 4.2); s.text(sb_x + m(1), sb_y + 2.2, "1 m", 4.2, align="center")
    s.text(sb_x + m(2.5), sb_y + 2.2, "2.5 m", 4.2, align="center")
    px = rx + rw - 14
    s.rect(px, floor, 5, m(1.70), NOTE_C, 0.2, dash=(1, 1))
    s.circle(px + 2.5, floor + m(1.70) - 3, 2.4, NOTE_C, 0.2)
    s.text(px + 2.5, floor - 3, "person 1.70 m", 4, align="center")
    s.text(px + 2.5, floor - 5, f"= {m(1.7):.1f} mm", 4, align="center")
    s.dim_v(rx + rw + 3, floor, cornice, f"wall {cornice - floor:.1f} mm = {(cornice - floor) * SCALE / 1000:.2f} m")
    s.dim_v(rx - 2.5, ry, floor, "floor 28 mm")

    # ---- CUT-OUT pieces (top half)
    top0 = fold + 6
    s.text(6, H - 10, "ISSUE  __  |  DECORATE YOUR OWN ROOM", 8, CUT_C, "Helvetica-Bold")
    s.text(6, H - 14.5, "1. Cut out the pieces on the dashed line   2. Arrange on the room below   3. Glue / tape", 5.5, NOTE_C)
    s.text(W - 6, H - 10, f"all pieces at scale 1:{SCALE}", 5.5, CUT_C, align="right")
    #          name               real W x H (m)
    pieces = [("Bust + pedestal",    0.45, 1.60),
              ("Bust + pedestal",    0.45, 1.60),
              ("Fireplace",          1.50, 1.20),
              ("Large painting",     1.00, 1.30),
              ("Potted plant",       0.55, 1.20),
              ("Chandelier",         0.80, 1.00),
              ("Armchair",           0.75, 1.00),
              ("Armchair",           0.75, 1.00),
              ("Clock",              0.30, 0.50),
              ("Sofa",               2.00, 0.90),
              ("Console table",      1.20, 0.80),
              ("Oval mirror",        0.50, 0.70),
              ("Side table",         0.50, 0.60),
              ("Small painting",     0.40, 0.50),
              ("Small painting",     0.40, 0.50),
              ("Vase",               0.25, 0.40),
              ("Candle stand",       0.30, 1.50)]
    margin, gap = 2.0, 2.5          # white cut margin around art, gap between cut lines
    area_x0, area_x1 = 6, W - 6
    area_top = H - 18
    items = sorted(((n, m(a), m(b)) for n, a, b in pieces), key=lambda t: -(t[1] + 4) * (t[2] + 4))
    area_bottom = top0
    placed, boxes = [], []           # boxes = cut rectangles already used
    def free(x, y, w, h):
        if x < area_x0 or x + w > area_x1 or y < area_bottom or y + h > area_top: return False
        return all(x + w + gap <= bx or bx + bw + gap <= x or y + h + gap <= by or by + bh + gap <= y
                   for bx, by, bw, bh in boxes)
    for n, aw, ah in items:          # top-left first fit on a 0.5 mm grid
        cw, ch = aw + 2*margin, ah + 2*margin
        spot = None
        yy = area_top - ch
        while yy >= area_bottom and spot is None:
            xx = area_x0
            while xx + cw <= area_x1:
                if free(xx, yy, cw, ch): spot = (xx, yy); break
                xx += 0.5
            yy -= 0.5
        assert spot, f"no room for {n}"
        boxes.append((spot[0], spot[1], cw, ch)); placed.append((n, aw, ah, *spot))
    lowest = min(p[4] for p in placed)
    assert lowest >= top0, f"cut-outs overflow into fold area: {lowest:.1f} < {top0}"
    for n, aw, ah, cx, cy in placed:
        cw, ch = aw + 2*margin, ah + 2*margin
        s.rect(cx, cy, cw, ch, CUT_C, 0.3, dash=(1.5, 1), r=1.5)
        if "mirror" in n.lower() or n == "Clock":
            s.ellipse(cx + margin, cy + margin, aw, ah, SAFE_C, 0.2)
        else:
            s.rect(cx + margin, cy + margin, aw, ah, SAFE_C, 0.2)
        fs = 4.2 if aw >= 14 else 3.2
        s.text(cx + cw/2, cy + ch/2 + 1, n if aw >= 14 else n.split()[0], fs, CUT_C, align="center")
        s.text(cx + cw/2, cy + ch/2 - 1.5, f"{aw:.0f}x{ah:.0f}", fs, NOTE_C, align="center")
    s.text(6, top0 - 3.5, "dashed = cut line (2 mm white edge)   blue = artwork size   keep 2.5 mm between pieces", 4.5, NOTE_C)
    s.save()
    return placed


# ---------------------------------------------------------------- 2. newsletter (A4, folds to A5)
def newsletter():
    W, H = 210, 297
    s = Sheet("02_newsletter_A4.pdf", W, H, bleed=0, safe=12, title="NEWSLETTER  A4 (folds to A5)")
    s.frame()
    fold = H / 2
    s.line(0, fold, W, fold, FOLD_C, 0.4, dash=(4, 2)); s.text(W - 12, fold + 1, "FOLD 148.5 mm", 5, FOLD_C, align="right")
    L, R, T = 12, W - 12, H - 12
    col_gap = 6; col_w = (R - L - col_gap) / 2
    # masthead
    s.rect(L, T - 30, R - L, 30, SAFE_C, 0.25); s.text(W/2, T - 15, "MASTHEAD / CLUB NAME", 9, SAFE_C, "Helvetica-Bold", "center")
    s.text(W/2, T - 21, f"{R - L:g} x 30 mm", 5, NOTE_C, align="center")
    s.line(L, T - 35, R, T - 35, NOTE_C, 0.2); s.text(L, T - 34, "MONTH YEAR   |   ISSUE NO.   |   PLACE OF THE MONTH", 5.5)
    # photo
    s.rect(L, T - 35 - 4 - 60, col_w, 60, SAFE_C, 0.25); s.text(L + col_w/2, T - 70, f"PHOTO {col_w:g} x 60", 5, SAFE_C, align="center")
    # columns of text
    s.rect(L + col_w + col_gap, T - 99, col_w, 60, NOTE_C, 0.2, dash=(1, 1)); s.text(L + col_w*1.5 + col_gap, T - 70, "STORY - column 2", 5, align="center")
    s.rect(L, 40, col_w, T - 103 - 40, NOTE_C, 0.2, dash=(1, 1)); s.text(L + col_w/2, 100, "STORY - column 1", 5, align="center")
    s.rect(L + col_w + col_gap, 75, col_w, T - 103 - 75, NOTE_C, 0.2, dash=(1, 1)); s.text(L + col_w*1.5 + col_gap, 120, "STORY - column 2 (cont.)", 5, align="center")
    s.rect(L + col_w + col_gap, 40, col_w, 31, SAFE_C, 0.25); s.text(L + col_w*1.5 + col_gap, 55, f"PHOTO {col_w:g} x 31", 5, SAFE_C, align="center")
    s.rect(L, 12, R - L, 24, NOTE_C, 0.2); s.text(L + 3, 28, "SIGN-OFF + SIGNATURE", 5.5); s.text(L + 3, 22, "handle / website", 5)
    s.dim_h(L, L + col_w, T - 101.5, f"column {col_w:g} mm")
    s.text(L, 9.5, "body text 9-10 pt, leading 13 pt  |  column gap 6 mm", 4.5)
    s.save()


# ---------------------------------------------------------------- 3. art print 5x7 in
def art_print():
    W, H = 127, 177.8
    s = Sheet("03_art_print_5x7in.pdf", W, H, bleed=3, safe=5, title="ART PRINT 5x7 in")
    s.frame()
    s.rect(6, 6, W - 12, H - 12, GUIDE_C, 0.25, dash=(3, 1.5))
    s.text(8, H - 10, "optional white border 6 mm (art = 115 x 165.8 mm)", 4.5, GUIDE_C)
    s.text(W/2, H/2, "ARTWORK - extend colour to the red bleed edge", 6, NOTE_C, align="center")
    s.rect(W - 5 - 30, 5, 30, 6, NOTE_C, 0.2, dash=(1, 1)); s.text(W - 20, 7, "signature", 4.5, align="center")
    s.save()


# ---------------------------------------------------------------- 4. place card A6 (front + back)
def place_card():
    W, H = 105, 148
    s = Sheet("04_place_card_A6.pdf", W, H, bleed=3, safe=5, title="PLACE CARD A6")
    # front
    s.frame()
    s.text(W/2, H - 22, "WISH YOU WERE HERE", 9, CUT_C, "Helvetica-Bold", "center")
    s.rect(10, H - 40, W - 20, 12, NOTE_C, 0.2, dash=(1, 1)); s.text(W/2, H - 35, "place name  |  city, country", 5, align="center")
    s.text(W/2, 74, "COLOUR PALETTE OF THE MONTH  (5 swatches, 14 mm)", 5, align="center")
    d = 14; gap = (W - 20 - 5*d) / 4
    for i in range(5):
        s.circle(10 + d/2 + i*(d + gap), 62, d/2, SAFE_C, 0.25)
    s.rect(10, 18, W - 20, 30, NOTE_C, 0.2, dash=(1, 1)); s.text(W/2, 32, "colour names / notes", 5, align="center")
    s.text(W/2, 10, "month year", 5, align="center")
    s.new_page()
    # back (postcard layout)
    s.frame()
    s.line(W/2, 10, W/2, H - 10, NOTE_C, 0.2)
    s.rect(W - 5 - 22, H - 5 - 27, 22, 27, SAFE_C, 0.25); s.text(W - 16, H - 19, "STAMP", 5, SAFE_C, align="center")
    s.text(W - 16, H - 23, "22 x 27", 4.5, align="center")
    for i in range(4):
        s.line(W/2 + 4, 60 - i*9, W - 6, 60 - i*9, NOTE_C, 0.2)
    s.text(W/2 + 4, 64, "address", 4.5)
    s.rect(6, 10, W/2 - 10, H - 20, NOTE_C, 0.2, dash=(1, 1)); s.text(W/4 + 1, H/2, "message", 5, align="center")
    s.save()


# ---------------------------------------------------------------- 5. envelope C5
def envelope():
    W, H = 229, 162
    s = Sheet("05_envelope_C5.pdf", W, H, bleed=0, safe=10, title="ENVELOPE C5 (front)")
    s.frame()
    s.rect(10, H - 10 - 25, 70, 25, NOTE_C, 0.25, dash=(1, 1)); s.text(12, H - 15, "RETURN ADDRESS / logo  70 x 25", 5)
    s.rect(W - 10 - 30, H - 10 - 35, 30, 35, SAFE_C, 0.3); s.text(W - 25, H - 28, "STAMP", 6, SAFE_C, align="center")
    s.text(W - 25, H - 32, "30 x 35", 4.5, align="center")
    s.rect(W/2 - 15, 30, 100, 45, NOTE_C, 0.25); s.text(W/2 - 13, 70, "RECIPIENT ADDRESS  100 x 45 (keep plain - for post scanners)", 5)
    s.rect(10, 10, 60, 15, NOTE_C, 0.2, dash=(1, 1)); s.text(12, 16, "barcode-free zone bottom 15 mm", 4.5)
    s.new_page()
    s.title = "ENVELOPE C5 (back / flap)"; s.frame()
    s.line(0, H - 45, W/2, H - 10, FOLD_C, 0.3, dash=(3, 2)); s.line(W, H - 45, W/2, H - 10, FOLD_C, 0.3, dash=(3, 2))
    s.circle(W/2, H - 45, 15, Color(0.75, 0.15, 0.2), 0.4); s.text(W/2, H - 46, "WAX / STICKER SEAL  30 mm", 4.5, align="center")
    s.text(W/2, H - 70, "flap approx. 45 mm (check your envelope supplier)", 5, align="center")
    s.save()


if __name__ == "__main__":
    placed = cutout_room_sheet()
    newsletter(); art_print(); place_card(); envelope()
    print("pieces placed:", len(placed))
    print("done ->", PDF)


# ---------------------------------------------------------------- PNG overlays (300 dpi, transparent) for Procreate / Photoshop
def png_overlays():
    import shutil, subprocess, glob
    if not shutil.which("pdftoppm"):
        print("pdftoppm not found - skipping PNG overlays"); return
    from PIL import Image
    out = os.path.join(HERE, "png"); os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(PDF, "*.pdf"))):
        base = os.path.join(out, os.path.basename(f)[:-4])
        subprocess.run(["pdftoppm", "-r", "300", "-png", f, base], check=True)
    for p in glob.glob(os.path.join(out, "*.png")):
        im = Image.open(p).convert("L")
        alpha = im.point(lambda v: 255 - v)              # white -> transparent
        rgba = Image.new("RGBA", im.size, (0, 0, 0, 0))
        rgba.putalpha(alpha)
        src = Image.open(p).convert("RGB")
        rgba = Image.merge("RGBA", (*src.split(), alpha))
        rgba.save(p, dpi=(300, 300))
        print(f"{os.path.basename(p):40s} {im.size[0]} x {im.size[1]} px")

if __name__ == "__main__":
    png_overlays()
