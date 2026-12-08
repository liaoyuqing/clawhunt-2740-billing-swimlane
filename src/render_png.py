# -*- coding: utf-8 -*-
"""Pillow backend: paints the scene into a PNG (supersampled for crisp edges)."""

import math

from PIL import Image, ImageDraw

import fonts
import scene
import spec

SCALE = 2


def _dashed_line(draw, pts, fill, width, dash, scale):
    on, off = dash
    on *= scale
    off *= scale
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        seg = math.hypot(dx, dy)
        if seg == 0:
            continue
        ux, uy = dx / seg, dy / seg
        pos = 0.0
        while pos < seg:
            end = min(pos + on, seg)
            draw.line([(x0 + ux * pos, y0 + uy * pos),
                       (x0 + ux * end, y0 + uy * end)],
                      fill=fill, width=width)
            pos = end + off


def _arrow(draw, x, y, angle, color, size, scale):
    ln = size * scale
    wd = size * 0.62 * scale
    ca, sa = math.cos(angle), math.sin(angle)
    tip = (x, y)
    left = (x - ln * ca + wd * sa, y - ln * sa - wd * ca)
    right = (x - ln * ca - wd * sa, y - ln * sa + wd * ca)
    draw.polygon([tip, left, right], fill=color)


def render(path, prims=None, scale=SCALE):
    prims = prims if prims is not None else scene.build()
    W, H = int(spec.PAGE_W * scale), int(spec.PAGE_H * scale)
    img = Image.new("RGB", (W, H), "#ffffff")
    draw = ImageDraw.Draw(img)

    for p in prims:
        op = p["op"]
        if op == "rect":
            box = [p["x"] * scale, p["y"] * scale,
                   (p["x"] + p["w"]) * scale, (p["y"] + p["h"]) * scale]
            r = p.get("r", 0) * scale
            kw = dict(fill=p.get("fill"), outline=p.get("stroke"),
                      width=max(1, int(round(p.get("sw", 1) * scale))))
            if r > 0:
                draw.rounded_rectangle(box, radius=r, **kw)
            else:
                draw.rectangle(box, **kw)
        elif op == "ellipse":
            box = [p["x"] * scale, p["y"] * scale,
                   (p["x"] + p["w"]) * scale, (p["y"] + p["h"]) * scale]
            draw.ellipse(box, fill=p.get("fill"), outline=p.get("stroke"),
                         width=max(1, int(round(p.get("sw", 1) * scale))))
        elif op == "poly":
            pts = [(x * scale, y * scale) for x, y in p["pts"]]
            w = max(1, int(round(p.get("sw", 1) * scale)))
            if p.get("fill"):
                draw.polygon(pts, fill=p["fill"])
            if p.get("stroke"):
                if p.get("dash"):
                    _dashed_line(draw, pts, p["stroke"], w, p["dash"], scale)
                    if p.get("close"):
                        _dashed_line(draw, [pts[-1], pts[0]], p["stroke"], w,
                                     p["dash"], scale)
                else:
                    draw.line(pts + ([pts[0]] if p.get("close") else []),
                              fill=p["stroke"], width=w, joint="curve")
        elif op == "text":
            f = fonts.pil_font(p["size"] * scale, p["bold"])
            anchor = {"l": "la", "c": "ma", "r": "ra"}[p.get("anchor", "l")]
            draw.text((p["x"] * scale, p["y"] * scale), p["text"],
                      font=f, fill=p["color"], anchor=anchor)
        elif op == "head":
            _arrow(draw, p["x"] * scale, p["y"] * scale, p["angle"],
                   p["color"], p.get("size", 9.0), scale)

    img.save(path, "PNG")
    return path
