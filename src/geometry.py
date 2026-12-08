# -*- coding: utf-8 -*-
"""Geometry helpers shared by the drawio / PNG / PDF generators."""

from collections import namedtuple

import spec

Rect = namedtuple("Rect", "x y w h")

KIND_SIZE = {
    "task": (spec.NODE_W, 80),
    "gateway": (132, 96),
    "timer": (spec.NODE_W, 88),
    "end": (spec.NODE_W, 56),
    "note": (spec.NODE_W, 76),
}

# vertical offset of a node inside its lane, by kind and position slot
POS_Y = {
    ("task", "single"): 82, ("task", "top"): 24, ("task", "bottom"): 140,
    ("gateway", "gw"): 20, ("gateway", "gw_bottom"): 136,
    ("gateway", "single"): 74, ("gateway", "bottom"): 136,
    ("timer", "single"): 78, ("timer", "top"): 22,
    ("end", "single"): 94, ("end", "bottom"): 150,
    ("note", "single"): 84, ("note", "bottom"): 140,
}

TIMER_R = 22
TIMER_CX = 28          # circle centre offset from node left edge
END_R = 19
END_CX = 26


def node_rect(n):
    w, h = KIND_SIZE[n["kind"]]
    x = spec.CONTENT_X + n["col"] * spec.COL_W + (spec.COL_W - w) // 2
    y = spec.LANES_Y + n["lane"] * spec.LANE_H + POS_Y[(n["kind"], n["pos"])]
    return Rect(x, y, w, h)


def node_rects():
    return {n["id"]: node_rect(n) for n in spec.NODES}


def cell_rect(n):
    """The drawable cell rectangle: circles for timer / end events."""
    r = node_rect(n)
    if n["kind"] == "timer":
        return Rect(r.x + TIMER_CX - TIMER_R, r.y + r.h / 2 - TIMER_R,
                    TIMER_R * 2, TIMER_R * 2)
    if n["kind"] == "end":
        return Rect(r.x + END_CX - END_R, r.y + 28 - END_R, END_R * 2, END_R * 2)
    return r


def port_point(n, side, frac=0.5):
    r = node_rect(n)
    if n["kind"] == "timer":
        cx, cy = r.x + TIMER_CX, r.y + r.h / 2
        off = TIMER_R
    elif n["kind"] == "end":
        cx, cy = r.x + END_CX, r.y + 28
        off = END_R
    else:
        cx, cy = r.x + r.w / 2, r.y + r.h / 2
        off = 0
    if side == "l":
        return (cx - off, cy) if off else (r.x, r.y + frac * r.h)
    if side == "r":
        return (cx + off, cy) if off else (r.x + r.w, r.y + frac * r.h)
    if side == "t":
        return (cx, cy - off) if off else (r.x + frac * r.w, r.y)
    if side == "b":
        return (cx, cy + off) if off else (r.x + frac * r.w, r.y + r.h)
    raise ValueError(side)


def _dedupe(pts):
    out = []
    for p in pts:
        if not out or (abs(p[0] - out[-1][0]) > 0.01 or abs(p[1] - out[-1][1]) > 0.01):
            out.append(p)
    # drop collinear middle points
    i = 1
    while i < len(out) - 1:
        a, b, c = out[i - 1], out[i], out[i + 1]
        if (abs(a[0] - b[0]) < 0.01 and abs(b[0] - c[0]) < 0.01) or \
           (abs(a[1] - b[1]) < 0.01 and abs(b[1] - c[1]) < 0.01):
            out.pop(i)
        else:
            i += 1
    return out


def edge_points(e, rects_by_id=None):
    rects_by_id = rects_by_id or node_rects()
    nodes = {n["id"]: n for n in spec.NODES}
    src, dst = nodes[e["src"]], nodes[e["dst"]]
    p0 = port_point(src, e.get("exit", "r"), e.get("exit_frac", 0.5))
    p1 = port_point(dst, e.get("entry", "l"), e.get("entry_frac", 0.5))
    pts = [p0]
    cx, cy = p0
    for axis, val in e.get("via", []):
        if axis == "x":
            cx = val
        else:
            cy = val
        pts.append((cx, cy))
    pts.append(p1)
    return _dedupe(pts)


def path_length(pts):
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        total += abs(a[0] - b[0]) + abs(a[1] - b[1])
    return total


def point_at(pts, ratio=0.5):
    target = path_length(pts) * ratio
    walked = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = abs(a[0] - b[0]) + abs(a[1] - b[1])
        if walked + seg >= target and seg > 0:
            t = (target - walked) / seg
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        walked += seg
    return pts[-1]


def edge_label_point(e, pts):
    if "label_at" in e:
        return tuple(e["label_at"])
    return point_at(pts, e.get("label_ratio", 0.5))


def all_edge_points():
    rects = node_rects()
    return {e["id"]: edge_points(e, rects) for e in spec.EDGES}