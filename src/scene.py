# -*- coding: utf-8 -*-
"""Builds the drawing primitive list shared by the PNG and PDF backends.

Every coordinate is in page units, origin at the top-left corner.  A backend
only has to know how to paint: rect, poly, ellipse, text, head.
"""

import math

import fonts
import geometry as geo
import spec

TITLE_SIZE = 12.0
BODY_SIZE = 9.5
GW_TITLE_SIZE = 11.0
GW_TAG_SIZE = 8.5
NOTE_TITLE_SIZE = 10.5
NOTE_BODY_SIZE = 9.0
TIMER_TITLE_SIZE = 10.5
TIMER_BODY_SIZE = 9.0
END_SIZE = 10.0
EDGE_LABEL_SIZE = 8.5


# --------------------------------------------------------------- helpers --
def rect(x, y, w, h, fill=None, stroke=None, sw=1.0, r=0, dash=None):
    return dict(op="rect", x=x, y=y, w=w, h=h, r=r, fill=fill,
                stroke=stroke, sw=sw, dash=dash)


def poly(pts, fill=None, stroke=None, sw=1.0, dash=None, close=False):
    return dict(op="poly", pts=list(pts), fill=fill, stroke=stroke,
                sw=sw, dash=dash, close=close)


def ellipse(x, y, w, h, fill=None, stroke=None, sw=1.0, dash=None):
    return dict(op="ellipse", x=x, y=y, w=w, h=h, fill=fill,
                stroke=stroke, sw=sw, dash=dash)


def text(x, y, s, size, bold=False, color=spec.INK, anchor="l"):
    return dict(op="text", x=x, y=y, text=s, size=size, bold=bold,
                color=color, anchor=anchor)


def head(x, y, angle, color=spec.EDGE, size=9.0):
    return dict(op="head", x=x, y=y, angle=angle, color=color, size=size)


def block(x, w, cy, title, body, tsize, bsize, align="c",
          tcolor=spec.INK, bcolor=spec.SUB, body_color_fn=None,
          line_gap=1.0):
    out = []
    lh_t = tsize * 1.34
    lh_b = bsize * 1.46
    total = lh_t + len(body) * lh_b * line_gap
    top = cy - total / 2.0
    tx = x + w / 2.0 if align == "c" else x
    anchor = "c" if align == "c" else "l"
    out.append(text(tx, top + tsize * 0.14, title, tsize, True, tcolor, anchor))
    y = top + lh_t
    for line in body:
        col = bcolor
        if body_color_fn:
            col = body_color_fn(line) or bcolor
        out.append(text(tx, y + bsize * 0.12, line, bsize, False, col, anchor))
        y += lh_b * line_gap
    return out


def _accent_if_pending(line):
    return spec.ACCENT if "待客户确认" in line else None


# ----------------------------------------------------------------- build --
def build():
    prims = []
    W, H = spec.PAGE_W, spec.PAGE_H

    prims.append(rect(0, 0, W, H, fill="#ffffff"))

    # ---- title block
    prims.append(text(spec.LANE_X, 20, spec.TITLE, 21, True, spec.INK))
    prims.append(text(spec.LANE_X, 54, spec.SUBTITLE, 10.2, False, spec.SUB))
    prims.append(text(spec.LANE_X, 76, spec.CHAIN, 9.2, False, spec.MUTED))
    prims.append(text(spec.LANE_X + spec.LANE_W, 34,
                       "建议值均标「待客户确认」｜ 金额单位：分（整数）",
                       9.6, True, spec.ACCENT, anchor="r"))

    # ---- lanes
    for i, lane in enumerate(spec.LANES):
        ly = spec.LANES_Y + i * spec.LANE_H
        fill = spec.LANE_FILL_A if i % 2 == 0 else spec.LANE_FILL_B
        prims.append(rect(spec.LANE_X, ly, spec.LANE_W, spec.LANE_H,
                          fill=fill, stroke=spec.LANE_BORDER, sw=1.0))
        prims.append(rect(spec.LANE_X, ly, spec.LANE_HEADER_W, spec.LANE_H,
                          fill=spec.LANE_HEAD_FILL, stroke=spec.LANE_BORDER, sw=1.0))
        chars = list(lane["name"])
        size = min(16.5, (spec.LANE_H - 28) / max(1, len(chars)))
        step = size * 1.16
        top = ly + (spec.LANE_H - step * len(chars)) / 2.0
        for k, ch in enumerate(chars):
            prims.append(text(spec.LANE_X + spec.LANE_HEADER_W / 2.0,
                              top + k * step + size * 0.12, ch, size, True,
                              spec.INK, anchor="c"))

    # ---- connectors (under the nodes)
    rects = geo.node_rects()
    nodes = {n["id"]: n for n in spec.NODES}
    label_prims = []
    for e in spec.EDGES:
        pts = geo.edge_points(e, rects)
        dash = (6, 4) if e.get("style") == "dashed" else None
        prims.append(poly(pts, stroke=spec.EDGE, sw=1.5, dash=dash))
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        prims.append(head(x1, y1, ang))
        if e.get("label"):
            lx, ly = geo.edge_label_point(e, pts)
            wpx = fonts.measure(e["label"], EDGE_LABEL_SIZE)
            label_prims.append(rect(lx - wpx / 2 - 3.5, ly - 7.5,
                                    wpx + 7, 15, fill="#ffffff", r=7))
            label_prims.append(text(lx, ly - 5.6, e["label"], EDGE_LABEL_SIZE,
                                    False, spec.EDGE, anchor="c"))

    # ---- nodes
    for n in spec.NODES:
        r = geo.node_rect(n)
        kind = n["kind"]
        if kind == "task":
            prims.append(rect(r.x, r.y, r.w, r.h, fill=spec.TASK_FILL,
                              stroke=spec.TASK_STROKE, sw=1.4, r=9))
            prims += block(r.x + 8, r.w - 16, r.y + r.h / 2.0,
                           n["title"], n["body"], TITLE_SIZE, BODY_SIZE)
        elif kind == "gateway":
            cx, cy = r.x + r.w / 2.0, r.y + r.h / 2.0
            prims.append(poly([(cx, r.y), (r.x + r.w, cy), (cx, r.y + r.h),
                               (r.x, cy)], fill=spec.GW_FILL,
                              stroke=spec.GW_STROKE, sw=1.6, close=True))
            prims += block(r.x, r.w, cy, n["title"], n["body"],
                           GW_TITLE_SIZE, GW_TAG_SIZE,
                           body_color_fn=lambda _l: spec.ACCENT)
        elif kind == "timer":
            c = geo.cell_rect(n)
            prims.append(ellipse(c.x, c.y, c.w, c.h, fill=spec.TIMER_FILL,
                                 stroke=spec.TIMER_STROKE, sw=2.2))
            cx, cy = c.x + c.w / 2.0, c.y + c.h / 2.0
            prims.append(poly([(cx, cy), (cx, cy - 12)], stroke=spec.TIMER_STROKE, sw=1.8))
            prims.append(poly([(cx, cy), (cx + 9, cy + 2)], stroke=spec.TIMER_STROKE, sw=1.8))
            prims += block(r.x + 58, r.w - 58, cy, n["title"], n["body"],
                           TIMER_TITLE_SIZE, TIMER_BODY_SIZE, align="l",
                           body_color_fn=_accent_if_pending)
        elif kind == "end":
            c = geo.cell_rect(n)
            prims.append(ellipse(c.x, c.y, c.w, c.h, fill=spec.END_FILL,
                                 stroke=spec.END_STROKE, sw=3.4))
            prims.append(text(r.x + 52, c.y + c.h / 2.0 - 4.0, n["title"],
                              END_SIZE, True, spec.INK))
        elif kind == "note":
            fold = 13
            pts = [(r.x, r.y), (r.x + r.w - fold, r.y),
                   (r.x + r.w, r.y + fold), (r.x + r.w, r.y + r.h),
                   (r.x, r.y + r.h)]
            prims.append(poly(pts, fill=spec.NOTE_FILL, stroke=spec.NOTE_STROKE,
                              sw=1.2, dash=(4, 3), close=True))
            prims.append(poly([(r.x + r.w - fold, r.y),
                               (r.x + r.w - fold, r.y + fold),
                               (r.x + r.w, r.y + fold)],
                              stroke=spec.NOTE_STROKE, sw=1.0, dash=(4, 3)))
            y = r.y + 8
            prims.append(text(r.x + 9, y, n["title"], NOTE_TITLE_SIZE, True,
                              spec.ACCENT))
            y += NOTE_TITLE_SIZE * 1.5
            for line in n["body"]:
                prims.append(text(r.x + 9, y, line, NOTE_BODY_SIZE, False,
                                  spec.SUB))
                y += NOTE_BODY_SIZE * 1.5

    # ---- edge labels on top of the shapes
    prims += label_prims

    # ---- legend
    prims += legend()
    return prims


def legend():
    out = []
    x0, y0 = spec.LANE_X, 1338
    w, h = spec.LANE_W, 148
    out.append(rect(x0, y0, w, h, fill="#ffffff", stroke=spec.LANE_BORDER, sw=1.0))
    out.append(text(x0 + 14, y0 + 10, "图例与说明", 11, True, spec.INK))

    sx = x0 + 16
    sy = y0 + 32
    samples = [
        ("task", 46, 26), ("gateway", 40, 26), ("timer", 24, 24),
        ("end", 24, 24), ("note", 46, 26),
    ]
    for (kind, sw_, sh_), (label) in zip(samples, [s[1] for s in spec.LEGEND_SHAPES]):
        if kind == "task":
            out.append(rect(sx, sy, sw_, sh_, fill=spec.TASK_FILL,
                            stroke=spec.TASK_STROKE, sw=1.3, r=5))
        elif kind == "gateway":
            cx, cy = sx + sw_ / 2.0, sy + sh_ / 2.0
            out.append(poly([(cx, sy), (sx + sw_, cy), (cx, sy + sh_), (sx, cy)],
                            fill=spec.GW_FILL, stroke=spec.GW_STROKE, sw=1.4,
                            close=True))
        elif kind == "timer":
            out.append(ellipse(sx + 5, sy + 1, 22, 22, fill=spec.TIMER_FILL,
                               stroke=spec.TIMER_STROKE, sw=2.0))
            out.append(poly([(sx + 16, sy + 12), (sx + 16, sy + 3)],
                            stroke=spec.TIMER_STROKE, sw=1.5))
            out.append(poly([(sx + 16, sy + 12), (sx + 22, sy + 13)],
                            stroke=spec.TIMER_STROKE, sw=1.5))
        elif kind == "end":
            out.append(ellipse(sx + 5, sy + 1, 22, 22, fill=spec.END_FILL,
                               stroke=spec.END_STROKE, sw=3.0))
        elif kind == "note":
            fold = 9
            out.append(poly([(sx, sy), (sx + sw_ - fold, sy), (sx + sw_, sy + fold),
                             (sx + sw_, sy + sh_), (sx, sy + sh_)],
                            fill=spec.NOTE_FILL, stroke=spec.NOTE_STROKE,
                            sw=1.1, dash=(3, 2), close=True))
        out.append(text(sx + sw_ + 9, sy + 6, label, 9.2, False, spec.SUB))
        sx += sw_ + 9 + fonts.measure(label, 9.2) + 26

    ly = sy + 40
    for i, line in enumerate(spec.LEGEND_LINES):
        out.append(text(x0 + 16, ly + i * 19, line, 9.0, False, spec.SUB))
    return out
