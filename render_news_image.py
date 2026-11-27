#!/usr/bin/env python3
"""Render the news-image-20261127 entry: one 1024x1024 front page summing
up the world news of Friday 27 November 2026.

Every story below was first reported on 27 November 2026 in at least one
time zone, or released on the morning of 27 November: the Jazan refinery
strike and the Gaza and Kuwait attacks broke on the evening of 26 November
UTC and led the morning papers of 27 November across Asia; the market
figures (WTI, gold, Tokyo CPI, yen) are from Friday morning, 27 November.
Figures are as reported: the Jazan toll and the 400,000-barrel capacity
are the Saudi Energy Ministry's and Reuters'; the Gaza toll is hospital
officials' via Reuters and AP; the Kuwait toll is AP/Reuters'; the ECB
choice is the EU leaders' decision as reported by Reuters, AP and the FT;
the Depardieu ruling is DW's. Claims that were not confirmed are labelled
as claims. Sources: Reuters, AP, BBC, Xinhua, DW, FT.

The image is drawn with Pillow only; output is deterministic (no
timestamps, no randomness), so re-running produces identical bytes.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)
INK = (24, 24, 22)
NAVY = (16, 38, 74)
RED = (172, 30, 30)
BLUE = (28, 68, 128)
GOLD = (176, 132, 24)
GREY = (102, 100, 92)
LIGHT = (236, 231, 217)
PANEL = (255, 252, 244)
GREEN = (32, 110, 60)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SERIF = FONT_DIR + "DejaVuSerif.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def fit_lines(canvas, text, fnt, max_w):
    """Greedy word wrap; returns the list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if canvas.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(canvas, x, y, max_w, text, fnt, fill=INK, gap=None):
    """Draw wrapped text; returns the y just below the last line."""
    step = gap or int(fnt.size * 1.28)
    for line in fit_lines(canvas, text, fnt, max_w):
        canvas.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def draw_kicker(canvas, x, y, text):
    canvas.text((x, y), text.upper(), font=load(SANS_B, 17), fill=RED)
    return y + 25


def draw_headline(canvas, x, y, max_w, text, size, gap=None):
    return draw_block(canvas, x, y, max_w, text, load(SERIF_B, size),
                      gap=gap or int(size * 1.16))


def hline(canvas, x, y, w, colour=INK, width=2):
    canvas.line([(x, y), (x + w, y)], fill=colour, width=width)


def vline(canvas, x, y0, y1, colour=GREY, width=1):
    canvas.line([(x, y0), (x, y1)], fill=colour, width=width)


def story(canvas, x, y, width, kicker, headline, body,
          head_size=25, body_size=17):
    y = draw_kicker(canvas, x, y, kicker)
    y = draw_headline(canvas, x, y, width, headline, head_size)
    y = draw_block(canvas, x, y + 5, width, body, load(SANS, body_size),
                   gap=int(body_size * 1.3))
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36
    cw = W - 2 * mx  # 952

    # ---- Masthead -----------------------------------------------------
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.text((mx, 14), "THE WORLD IN ONE PAGE", font=load(SERIF_B, 52),
           fill=(250, 246, 236))
    d.text((mx, 82), "FRIDAY  27  NOVEMBER  2026",
           font=load(SANS_B, 21), fill=(232, 196, 90))
    d.text((W - mx - 238, 84), "ONE DAY  •  ONE IMAGE",
           font=load(SANS_B, 17), fill=(200, 208, 224))
    hline(d, 0, 118, W, colour=GOLD, width=4)

    # ---- Lead story: Jazan --------------------------------------------
    y = 140
    y = draw_kicker(d, mx, y, "Energy  •  Middle East — Saudi oil under fire")
    y = draw_headline(d, mx, y, cw,
                      "MISSILE HITS SAUDI REFINERY, WORKER KILLED", 44)
    y = draw_block(d, mx, y + 6, cw,
                   "A hostile projectile strikes Aramco's Jazan refinery on "
                   "the Red Sea coast, killing a Nepalese worker and "
                   "wounding several others. The fire is brought under "
                   "control and some operations halt. The Saudi-led "
                   "coalition blames Yemen's Houthis — a day after the "
                   "group claimed a strike on Ras Tanura, the kingdom's "
                   "biggest refinery.",
                   load(SANS, 19), gap=25)
    y += 14

    # ---- Markets strip --------------------------------------------------
    stats = [("WTI  $84.38", "crude, up 0.8% after Jazan"),
             ("GOLD  $3,565", "an ounce, slipping"),
             ("TOKYO CPI  2.8%", "November, steady"),
             ("YEN  159.35", "per dollar")]
    box_w = cw // 4
    top = y
    d.rectangle([mx, top, mx + cw, top + 62], fill=PANEL, outline=GREY)
    for i, (big, small) in enumerate(stats):
        bx = mx + i * box_w + 12
        d.text((bx, top + 8), big, font=load(SANS_B, 18), fill=NAVY)
        d.text((bx, top + 34), small, font=load(SANS, 14), fill=GREY)
        if i:
            vline(d, mx + i * box_w, top + 8, top + 54)
    y = top + 62 + 16
    hline(d, mx, y, cw, colour=GREY, width=1)
    y += 16

    # ---- Middle row: Gaza + Kuwait --------------------------------------
    col_w = 466
    lx, rx = mx, mx + 486
    top_y = y
    y1 = story(d, lx, top_y, col_w,
               "Gaza  •  Ceasefire under strain",
               "Israeli strikes kill 10 in Gaza; Hamas weighs reply",
               "Five strikes and a shooting overnight and on Thursday "
               "kill 10 Palestinians, hospital officials say. A strike "
               "on a Deir al-Balah apartment kills Hamas official "
               "Khaled Abu Nada and his wife. Hamas's chief says the "
               "group is \u201cnot prepared to withstand continued "
               "Israeli attacks.\u201d")
    y2 = story(d, rx, top_y, col_w,
               "Gulf  •  Kuwait",
               "Two Italians killed as drones hit Kuwait site",
               "Drones strike a site in Kuwait, killing two Italian "
               "nationals; Iran denies any involvement. A tanker also "
               "reports an explosion near it in the Gulf west of Dubai, "
               "a British military monitor says.")
    y = max(y1, y2) + 10
    vline(d, mx + 476, top_y, y - 6)
    hline(d, mx, y, cw, colour=GREY, width=1)
    y += 14

    # ---- Bottom row: ECB, Bangladesh, Depardieu -------------------------
    col3 = 304
    xs = [mx, mx + 324, mx + 648]
    top_y = y
    y1 = story(d, xs[0], top_y, col3,
               "Europe  •  Central bank",
               "Spain's de Cos chosen as next ECB chief",
               "EU leaders pick Pablo Hern\u00e1ndez de Cos, former Bank "
               "of Spain chief, to succeed Christine Lagarde, who steps "
               "down on 7 February. Formal approval is expected in "
               "December.",
               head_size=22, body_size=16)
    y2 = story(d, xs[1], top_y, col3,
               "Asia  •  Bangladesh",
               "Tear gas fired at garment worker protests",
               "Police use tear gas to disperse fresh protests by "
               "garment workers, the latest unrest in the country's "
               "export industry.",
               head_size=22, body_size=16)
    y3 = story(d, xs[2], top_y, col3,
               "France  •  Courts",
               "Depardieu to stand trial for rape",
               "A Paris appeal court rejects G\u00e9rard Depardieu's bid "
               "to avoid trial. The film star will face trial on "
               "charges of raping actor Charlotte Arnould in 2018.",
               head_size=22, body_size=16)
    y = max(y1, y2, y3) + 12
    for gx in (mx + 314, mx + 638):
        vline(d, gx, top_y, y - 8)
    hline(d, mx, y, cw, colour=INK, width=2)
    y += 10

    # ---- Footer ticker ----------------------------------------------------
    y = draw_block(d, mx, y, cw,
                   "ALSO TODAY:  Trump tells Putin to \u201cpull back\u201d "
                   "in Europe  •  EU leaders split on budget after 12 "
                   "hours of talks  •  Poland to sign Palantir AI deal "
                   "today  •  Pakistan, Saudi Arabia and Turkey meet in "
                   "Islamabad, 27\u201328 Nov  •  Sweden's Centre Party "
                   "backs right-wing PM  •  Turkey sets 2028 vote; "
                   "Erdo\u011fan to run  •  Monero slides as KuCoin "
                   "delists it  •  Sources: Reuters, AP, BBC, Xinhua, "
                   "DW, FT.",
                   load(SANS_B, 15), fill=GREY, gap=20)
    print("final y:", y, "of", H)
    assert y <= H, "content overflows the page"

    img.save("entry.png", format="PNG")


if __name__ == "__main__":
    main()
