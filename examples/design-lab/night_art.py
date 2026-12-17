"""Emit editable layout plans for the three-page night walk example."""

import json
from pathlib import Path

W = 13.33333
white = "FFFFFF"
dark = "0B111C"
cream = "FFF4DE"
orange = "FFAA56"
blue = "1146D4"
navy = "071D43"
lime = "DCFF58"
ink = "152940"
red = "BD3525"
plans = {}


def page(bg, fg, muted, accent):
    global layers, fields, F, M, A
    layers, fields = [], {}
    F, M, A = fg, muted, accent
    pages.append(dict(bg=bg, layers=layers, text=fields))


def t(key, x, y, w, h, size, c=None, b=0, a="L"):
    fields[key] = [x, y, w, h, size, c or F, b, a]


def header(x, y, w):
    t("section", x, y, w - 0.6, 0.35, 13, A, 1)
    t("page", x + w - 0.55, y, 0.55, 0.35, 13, A, 1, "R")


def item(i, x, y, w, s=16, align="L"):
    t(f"n{i}", x, y + 0.035, 0.51, 0.42, 16, A, 1)
    t(f"name{i}", x + 0.57, y, w - 0.57, 0.48, 20, F, 1)
    t(f"detail{i}", x, y + 0.54, w, 1.04, s, M, 0, align)


def art(sheet, i, x, y, w, h):
    u, v = (i % 2) * 0.5, (i // 2) * 0.5
    layers.append(
        [
            "picture",
            "art/" + sheet + ".png",
            x,
            y,
            w,
            h,
            u + 0.005,
            v + 0.005,
            u + 0.495,
            v + 0.495,
        ]
    )


def line(x, y, u, v, c, width=1):
    layers.append(["line", c, x, y, u, v, width])


def dot(x, y, r, c):
    layers.append(["oval", c, x - r, y - r, r * 2, r * 2])


def rect(x, y, w, h, c):
    layers.append(["rect", c, x, y, w, h])


pages = plans["film"] = []


def film():
    page(dark, cream, "DFE2E8", orange)


film()
art("film", 0, 0, 0, 6.65, 7.5)
header(7.1, 0.4, 5.78)
t("title", 7.06, 1, 5.74, 1.82, 49, F, 1)
t("lead", 7.1, 3, 5.7, 0.8, 16, M)
for i in range(3):
    y = 4.08 + i * 0.96
    line(7.1, y - 0.14, 12.88, y - 0.14, "505764", 0.7)
    t(f"n{i}", 7.1, y, 0.55, 0.52, 20, A)
    t(f"name{i}", 7.8, y, 0.92, 0.53, 20, F, 1)
    t(f"detail{i}", 8.86, y + 0.03, 3.64, 0.73, 15, M)
film()
art("film", 1, 0, 0, 8.7, 4.72)
art("film", 2, 8.76, 0, W - 8.76, 4.72)
header(0.48, 4.96, 12.36)
t("title", 0.45, 5.47, 5.51, 0.7, 32, F, 1)
t("lead", 0.48, 6.23, 5.6, 0.92, 15, M)
for i in range(3):
    x = 6.24 + i * 2.27
    t(f"n{i}", x, 5.5, 0.46, 0.38, 14, A)
    t(f"name{i}", x + 0.49, 5.44, 1.72, 0.47, 18, F, 1)
    t(f"detail{i}", x, 5.99, 2.08, 1.3, 13, M)
film()
art("film", 3, 8.12, 0, W - 8.12, 7.5)
header(0.51, 0.38, 7.07)
t("title", 0.47, 1, 7.47, 0.88, 36, F, 1)
t("lead", 0.51, 1.97, 7.48, 0.7, 16, M)
for i in range(6):
    x, y = 0.51 + (i % 2) * 3.68, 2.77 + (i // 2) * 1.5
    line(x, y - 0.09, x + 3.37, y - 0.09, "505764", 0.7)
    item(i, x, y, 3.38, 14)

pages = plans["route"] = []


def route(points):
    for a, b in zip(points, points[1:]):
        line(*a, *b, blue, 12)
    for x, y in points[1:-1]:
        dot(x, y, 0.0835, blue)


def station(i, x, y):
    dot(x, y, 0.35, blue)
    dot(x, y, 0.28, lime)
    t(f"n{i}", x - 0.24, y - 0.157, 0.48, 0.36, 15, navy, 1, "C")


def note(i, x, y, w):
    t(f"name{i}", x, y, w, 0.55, 23, blue, 1)
    t(f"detail{i}", x, y + 0.6, w, 1.06, 16, navy)


page("F3F6FC", navy, navy, blue)
for x in [1.18, 3.55, 6.83, 9.46, 11.97]:
    line(x, 2.55, x, 7.49, white, 14)
for y in [3.1, 4.7, 6.2]:
    line(0.01, y, 13.32, y, white, 14)
header(0.58, 0.35, 12.14)
t("title", 0.53, 0.94, 8, 0.97, 43, F, 1)
t("lead", 0.58, 1.96, 10, 0.54, 18)
route(
    [(0.01, 5.59), (3.56, 5.59), (4.99, 4.16), (7.78, 4.16), (9.2, 2.74), (13.32, 2.74)]
)
for i, (x, y) in enumerate([(1.18, 5.59), (5.43, 4.16), (9.6, 2.74)]):
    station(i, x, y)
    note(i, x - 0.56, y + 0.41 if i else y - 2.12, 3.53)
page(white, navy, navy, blue)
rect(0, 0, 6.44, 7.5, "E6EDF9")
for x in [0.01, 4.38]:
    for y in [0.01, 4.99]:
        rect(x, y, 2.05, 2.50, white)
for i in range(8):
    for x in [1.33, 4.54]:
        rect(x, 2.66 + i * 0.29, 0.56, 0.15, white)
    for y in [1.78, 5.18]:
        rect(2.14 + i * 0.29, y, 0.15, 0.56, white)
route([(0.01, 1.13), (1.01, 1.13), (3.19, 3.31), (3.19, 6.5), (6.41, 6.5)])
header(6.98, 0.38, 5.84)
t("title", 6.94, 1.06, 6.18, 0.8, 34, F, 1)
t("lead", 6.98, 1.97, 5.89, 0.81, 17)
for i, (x, y) in enumerate([(1.01, 1.13), (3.19, 3.31), (5.3, 6.5)]):
    station(i, x, y)
    note(i, 6.98, 2.81 + i * 1.47, 5.88)

page("F3F6FC", navy, navy, blue)
header(0.55, 0.36, 12.2)
t("title", 1, 0.92, 11.33, 0.91, 38, F, 1, "C")
t("lead", 1, 1.92, 11.33, 0.51, 17, F, 0, "C")
route(
    [
        (0.01, 3.04),
        (11.96, 3.04),
        (12.62, 3.7),
        (12.62, 4.74),
        (11.96, 5.4),
        (0.01, 5.4),
    ]
)
for i in range(6):
    x, y = 1.12 + 4 * (i if i < 3 else 5 - i), 3.04 + 2.36 * (i // 3)
    station(i, x, y)
    note(i, x - 0.33, y + 0.43, 3.72)

pages = plans["ink"] = []


def paper():
    page(white, ink, "344659", red)


paper()
art("ink", 0, 6.95, 0.06, 5.25, 5.25)
header(0.6, 0.39, 5.46)
t("title", 0.55, 1.41, 5.84, 2.07, 52, F, 1)
t("lead", 0.6, 3.78, 4.94, 0.95, 17, M)
for i in range(3):
    x = 0.6 + i * 4.15
    line(x, 5.33, x + 3.75, 5.33, ink, 1)
    item(i, x, 5.57, 3.73, 16)
paper()
header(0.6, 0.39, 12.13)
t("title", 0.5, 1, 12.33, 0.88, 39, F, 1, "C")
t("lead", 0.5, 1.98, 12.33, 0.54, 17, M, 0, "C")
art("ink", 1, 4.16, 2.59, 4.9, 4.9)
for i, (x, y) in enumerate([(0.6, 3.6), (9.66, 2.97), (9.66, 5.1)]):
    item(i, x, y, 3.22, 15)
paper()
header(0.6, 0.39, 12.13)
t("title", 0.56, 1.01, 12.11, 0.86, 38, F, 1)
t("lead", 0.6, 1.96, 12, 0.55, 17, M)
art("ink", 2, 4.19, 2.57, 4.91, 4.91)
for i in range(6):
    x, y = (0.6 if i < 3 else 9.52), 2.75 + (i % 3) * 1.52
    item(i, x, y, 3.3, 14)

for key in ["film", "ink"]:
    plans[key][0]["breaks"] = {"title": 5}
plans["film"][0]["breaks"].update(lead=9, detail0=5, detail1=5, detail2=5)
plans["ink"][0]["breaks"].update(lead=9)
for key in ["route", "ink"]:
    plans[key][0].setdefault("breaks", {}).update(detail0=5, detail1=5, detail2=5)
for key in plans:
    plans[key][2]["breaks"] = dict(detail0=10, detail3=9, detail5=14)
plans["film"][1]["breaks"] = dict(detail0=9, detail2=10)
plans["ink"][1]["breaks"] = dict(detail0=9, detail1=9, detail2=6)
if __name__ == "__main__":
    Path(__file__).with_name("night-plans.json").write_text(
        json.dumps(plans, ensure_ascii=False)
    )
