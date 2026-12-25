#!/usr/bin/env python3
"""A deterministic, standard-library-only editorial cartoon renderer."""
import math
import os
import struct
import time
import zlib

SCALE = 2
W = H = 1024
CW = CH = W * SCALE
pixels = bytearray(CW * CH * 3)
INK = (61, 39, 31)
FLUFF = (255, 241, 211)


def s(v):
    return int(round(v * SCALE))


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = map(s, (cx, cy, rx, ry))
    if rx < 1 or ry < 1:
        return
    raw = bytes(color)
    for y in range(max(0, cy - ry), min(CH, cy + ry + 1)):
        yy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - yy * yy)))
        x0, x1 = max(0, cx - dx), min(CW - 1, cx + dx)
        if x1 >= x0:
            i = (y * CW + x0) * 3
            pixels[i:i + (x1 - x0 + 1) * 3] = raw * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = map(s, (x0, y0, x1, y1))
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(CW, x1), min(CH, y1)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * CW + x0) * 3
        pixels[i:i + len(row)] = row


def polygon(points, color):
    pts = [(s(x), s(y)) for x, y in points]
    raw = bytes(color)
    ymin = max(0, min(y for x, y in pts))
    ymax = min(CH - 1, max(y for x, y in pts))
    for y in range(ymin, ymax + 1):
        xs = []
        for i, (x1, y1) in enumerate(pts):
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            x0, x1 = max(0, xs[j]), min(CW - 1, xs[j + 1])
            if x1 >= x0:
                i = (y * CW + x0) * 3
                pixels[i:i + (x1 - x0 + 1) * 3] = raw * (x1 - x0 + 1)


def line(points, color=INK, width=4):
    r = width / 2
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) * SCALE / max(1, r)))
        for k in range(n + 1):
            t = k / n
            ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, color)


def bezier(a, b, c, d, n=24):
    out = []
    for i in range(n + 1):
        t, u = i / n, 1 - i / n
        out.append((u**3*a[0] + 3*u*u*t*b[0] + 3*u*t*t*c[0] + t**3*d[0],
                    u**3*a[1] + 3*u*u*t*b[1] + 3*u*t*t*c[1] + t**3*d[1]))
    return out


def shape(points, fill, width=5):
    polygon(points, fill)
    line(points + [points[0]], INK, width)


def puff(x, y, r, color=FLUFF):
    ellipse(x-r*.58, y+r*.10, r*.52, r*.40, color)
    ellipse(x-r*.30, y-r*.18, r*.49, r*.52, color)
    ellipse(x+r*.12, y-r*.28, r*.47, r*.55, color)
    ellipse(x+r*.48, y-r*.08, r*.54, r*.47, color)
    ellipse(x+r*.67, y+r*.17, r*.38, r*.32, color)


def draw_background():
    # Warm wall, baseboard and wooden floor.
    rect(0, 0, 1024, 760, (255, 237, 202))
    for x in range(0, 1024, 210):
        rect(x, 0, x+2, 760, (245, 220, 181))
    rect(0, 740, 1024, 781, (184, 108, 64))
    line([(0, 740), (1024, 740)], (117, 70, 47), 5)
    rect(0, 781, 1024, 1024, (194, 127, 70))
    for y in (858, 950):
        line([(0, y), (1024, y)], (145, 87, 51), 2)
    for x in (110, 340, 590, 830):
        line([(x, 784), (x-28, 1024)], (163, 98, 57), 2)

    # Soft shadow under the sofa, then a rust-and-cream oval rug.
    ellipse(514, 724, 420, 28, (158, 102, 62))
    ellipse(514, 880, 410, 132, (133, 75, 53))
    ellipse(514, 872, 400, 122, (194, 112, 73))
    ellipse(514, 872, 373, 104, (242, 218, 174))
    ellipse(514, 872, 346, 86, (190, 104, 69))
    ellipse(514, 872, 320, 69, (239, 214, 168))
    ellipse(514, 872, 290, 53, (216, 143, 91))

    # Crooked picture frame.
    line([(111, 104), (292, 86), (311, 252), (130, 270), (111, 104)], INK, 7)
    polygon([(126, 115), (281, 99), (296, 239), (143, 255)], (203, 151, 91))
    polygon([(140, 229), (184, 157), (224, 215), (255, 171), (286, 237)],
            (81, 135, 105))
    ellipse(248, 137, 18, 18, (247, 208, 118))


def draw_sofa():
    teal = (36, 105, 109)
    teal_light = (50, 130, 131)
    teal_hi = (72, 151, 145)

    # Short feet, lower rail and deep backrest.
    shape([(190, 645), (252, 645), (242, 727), (204, 727)], (115, 70, 47), 4)
    shape([(772, 645), (834, 645), (821, 727), (784, 727)], (115, 70, 47), 4)
    shape([(150, 418), (178, 337), (842, 337), (874, 418),
           (864, 670), (157, 670)], teal, 8)
    shape([(188, 393), (218, 361), (495, 361), (500, 526), (185, 526)],
          teal_light, 5)
    shape([(515, 361), (807, 361), (841, 396), (844, 526), (515, 526)],
          (44, 116, 119), 5)
    line([(206, 387), (481, 387)], teal_hi, 3)
    line([(535, 387), (810, 387)], teal_hi, 3)

    # Subtle upholstery tufting on the backrest.
    for x, y in ((255, 425), (405, 425), (595, 425), (755, 425)):
        ellipse(x, y, 5, 5, (31, 92, 96))
        ellipse(x-1, y-1, 2, 2, (91, 164, 153))

    # Distinct rolled arms and front rail.
    shape([(118, 451), (145, 411), (205, 411), (220, 455),
           (218, 657), (130, 657)], (43, 119, 120), 7)
    ellipse(163, 455, 46, 46, (54, 135, 135))
    shape([(818, 411), (877, 411), (905, 452), (894, 657),
           (806, 657), (804, 455)], (42, 115, 117), 7)
    ellipse(859, 455, 46, 46, (54, 135, 135))
    shape([(174, 620), (846, 620), (861, 682), (158, 682)], (31, 92, 96), 6)

    # Two sofa-coloured seat cushions; left cushion is intact.
    shape([(218, 520), (503, 520), (507, 623), (211, 623)],
          (50, 133, 132), 5)
    line([(243, 539), (480, 539)], teal_hi, 3)

    # Small tufting buttons on the intact left seat cushion.
    for x, y in ((263, 574), (355, 574), (451, 574)):
        ellipse(x, y, 5, 5, (31, 92, 96))
        ellipse(x-1, y-1, 2, 2, (99, 170, 155))

    # Right cushion with a large, visible jagged tear beside the dog.
    shape([(520, 520), (800, 520), (804, 620), (520, 623)],
          (44, 120, 121), 5)
    line([(548, 540), (765, 540)], teal_hi, 3)
    shape([(692, 558), (714, 535), (733, 552), (752, 526),
           (771, 550), (795, 539), (786, 565), (804, 583),
           (780, 592), (765, 578), (746, 602), (728, 582),
           (708, 596), (697, 577)], (67, 40, 34), 5)

    # Stuffing bursts out of the rip.
    puff(740, 531, 44)
    puff(775, 515, 34)
    puff(708, 519, 29)
    puff(797, 548, 27)

    # Torn teal flap hangs below the opening.
    shape([(711, 583), (735, 596), (729, 625), (746, 657),
           (727, 674), (704, 644), (700, 612)], (47, 126, 126), 5)

    # Loose threads from the ripped seam.
    for a, b in [((700, 562), (676, 548)), ((705, 582), (677, 591)),
                 ((785, 558), (811, 541)), ((789, 583), (814, 599)),
                 ((726, 594), (740, 613)), ((746, 594), (760, 614))]:
        line([a, b], (238, 226, 194), 2)


def draw_fluff():
    # Soft contact shadow beneath the dog, layered under the dog itself.
    ellipse(507, 813, 184, 36, (155, 104, 69))

    # Large mounds at the front corners and alongside both paws.
    piles = [
        (147, 689, 62), (202, 710, 52), (258, 685, 42),
        (847, 690, 63), (792, 714, 49), (746, 685, 38),
        (321, 739, 36), (686, 744, 38), (410, 774, 31),
        (618, 777, 34), (83, 915, 60), (156, 947, 48),
        (932, 906, 58), (865, 954, 44),
        # Airborne puffs at several heights.
        (103, 369, 29), (200, 304, 37), (379, 317, 26),
        (514, 270, 33), (766, 306, 38), (902, 354, 31),
        (91, 522, 38), (286, 474, 30), (821, 470, 34),
        (942, 565, 41), (357, 584, 26), (737, 611, 29),
        (284, 818, 27), (745, 832, 30),
        # Extra little tufts drifting through the air.
        (324, 226, 21), (604, 209, 25), (873, 264, 23),
        (132, 287, 20), (451, 385, 22), (851, 406, 24), (700, 240, 18),
        (247, 548, 20), (891, 686, 25),
    ]
    for x, y, r in piles:
        puff(x, y, r)

    # Feather-like wisps suggest the stuffing is still settling.
    for x, y, direction in [
        (266, 365, -1), (756, 376, 1), (176, 570, 1),
        (865, 610, -1), (338, 449, 1), (730, 282, -1),
        (419, 250, 1), (633, 331, -1), (949, 432, 1),
    ]:
        line(bezier((x, y), (x+direction*10, y-14),
                    (x+direction*23, y+10), (x+direction*34, y-4)),
             (230, 218, 188), 3)


def draw_dog():
    gold = (218, 145, 58)
    light = (241, 184, 89)
    dark_gold = (167, 91, 40)
    cream = (255, 239, 205)

    # Broad feathered tail curls out from behind the seated body.
    tail = bezier((648, 682), (730, 735), (817, 682), (790, 617), 32)
    line(tail, INK, 31)
    line(tail, gold, 23)
    line(bezier((755, 696), (792, 690), (811, 657), (795, 632)), light, 5)
    ellipse(790, 617, 24, 19, light)

    # Seated body and prominent cream chest.
    ellipse(504, 650, 155, 161, INK)
    ellipse(504, 643, 147, 154, gold)
    ellipse(493, 660, 115, 135, light)
    shape([(428, 543), (458, 532), (485, 552), (512, 539),
           (540, 557), (575, 560), (596, 612), (588, 704),
           (562, 754), (531, 777), (503, 757), (473, 770),
           (441, 739), (414, 685), (407, 605)], cream, 5)

    # Legs and paws; one paw rests on a scrap of teal upholstery.
    shape([(413, 674), (468, 680), (468, 812), (448, 844),
           (402, 841), (386, 819)], gold, 5)
    shape([(530, 675), (582, 661), (611, 805), (600, 842),
           (551, 845), (526, 815)], gold, 5)
    ellipse(426, 831, 48, 25, light)
    ellipse(579, 832, 49, 26, light)
    for x in (410, 435, 563, 590):
        line([(x, 837), (x-2, 823)], (173, 101, 48), 3)
    shape([(568, 820), (626, 808), (652, 830), (641, 849),
           (603, 843), (580, 851)], (46, 124, 125), 4)
    line([(632, 830), (649, 837), (661, 831)], (28, 82, 85), 3)

    # Long darker-golden ears hang beside the cheeks.
    shape([(380, 264), (341, 268), (307, 310), (301, 377),
           (314, 430), (347, 455), (381, 434), (399, 368),
           (399, 309)], dark_gold, 6)
    shape([(620, 264), (660, 268), (694, 310), (700, 377),
           (687, 430), (654, 455), (620, 434), (601, 368),
           (601, 309)], dark_gold, 6)
    ellipse(344, 371, 24, 58, (190, 108, 51))
    ellipse(657, 371, 24, 58, (190, 108, 51))
    line(bezier((353, 314), (336, 352), (338, 403), (353, 425)),
         (208, 132, 65), 3)
    line(bezier((649, 314), (666, 352), (664, 403), (649, 425)),
         (208, 132, 65), 3)

    # Broad rounded head, cheeks and cream muzzle.
    ellipse(500, 357, 166, 145, INK)
    ellipse(500, 350, 158, 137, gold)
    ellipse(500, 329, 130, 106, light)
    ellipse(430, 404, 70, 58, light)
    ellipse(570, 404, 70, 58, light)
    ellipse(500, 415, 97, 65, cream)
    ellipse(462, 425, 43, 32, (255, 247, 224))
    ellipse(538, 425, 43, 32, (255, 247, 224))

    # Soft rosy blush on both cheeks.
    ellipse(391, 414, 21, 10, (231, 151, 135))
    ellipse(609, 414, 21, 10, (231, 151, 135))

    # Sideways-up eyes, shifted away from the torn cushion.
    for x, pupil_x in ((439, 418), (561, 540)):
        ellipse(x, 346, 33, 38, INK)
        ellipse(x-2, 348, 26, 31, (255, 250, 229))
        ellipse(pupil_x, 337, 14, 20, (47, 43, 38))
        ellipse(pupil_x-5, 330, 7, 8, (255, 255, 247))

    # Raised worried eyebrows.
    line(bezier((406, 302), (416, 282), (438, 283), (454, 298)), INK, 7)
    line(bezier((546, 298), (562, 283), (584, 282), (594, 302)), INK, 7)
    line(bezier((409, 298), (422, 288), (441, 289), (450, 298)), light, 3)
    line(bezier((550, 298), (565, 289), (581, 288), (591, 298)), light, 3)

    # Black nose and tiny closed, sheepish smile.
    ellipse(500, 408, 30, 21, INK)
    ellipse(493, 401, 9, 4, (112, 80, 66))
    line(bezier((500, 426), (499, 436), (492, 441), (482, 440)), INK, 3)
    line(bezier((500, 426), (501, 436), (508, 441), (518, 439)), INK, 3)
    line(bezier((482, 440), (491, 446), (496, 442), (500, 440)), INK, 3)
    line(bezier((500, 440), (506, 445), (513, 443), (518, 439)), INK, 3)

    # Stuffing caught on the crown, ear and paw.
    puff(496, 207, 22)
    puff(337, 336, 13)
    puff(601, 824, 12)


def downsample():
    out = bytearray(W * H * 3)
    source_stride = CW * 3
    target_stride = W * 3
    for y in range(H):
        top = y * 2 * source_stride
        bottom = top + source_stride
        dst = y * target_stride
        for x in range(W):
            a = top + x * 6
            b = bottom + x * 6
            o = dst + x * 3
            out[o] = (pixels[a] + pixels[a+3] + pixels[b] + pixels[b+3]) >> 2
            out[o+1] = (pixels[a+1] + pixels[a+4] +
                        pixels[b+1] + pixels[b+4]) >> 2
            out[o+2] = (pixels[a+2] + pixels[a+5] +
                        pixels[b+2] + pixels[b+5]) >> 2
    return out


def make_png(rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(rgb[y*stride:(y+1)*stride])

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))

    ihdr = struct.pack(">2I5B", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    started = time.perf_counter()
    draw_background()
    draw_sofa()
    draw_fluff()
    draw_dog()
    image = make_png(downsample())
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        with open(path, "wb") as f:
            f.write(image)
    except OSError:
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "entry.png")
        with open(path, "wb") as f:
            f.write(image)
    print(f"Wrote {path}: {len(image)} bytes in {time.perf_counter()-started:.2f}s")


if __name__ == "__main__":
    main()
